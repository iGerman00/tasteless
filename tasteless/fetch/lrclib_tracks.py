"""Stream the same dump again for the track rows of the sampled lyrics."""

from tasteless.paths import ROOT
import requests
import zlib
import json
import time
import sys
import numpy as np
import multiprocessing as mp

U = "https://huggingface.co/datasets/Rubixnet/lrclib-db-dump/resolve/e9d7625ffb60c7d5de3085bd1549e2d2226f950b/lrclib-db-dump-20260828T090200Z.sqlite3.gz"
D = ROOT + "ds/"
P = 4096


def vi(b, i):
    v = 0
    for k in range(8):
        c = b[i]
        i += 1
        v = v << 7 | c & 127
        if c < 128:
            return v, i
    return v << 8 | b[i], i + 1


def sl(t):
    return {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 6, 6: 8, 7: 8, 8: 0, 9: 0}.get(t, (t - 12) // 2 if t >= 12 else 0)


def val(t, c):
    if t in (1, 2, 3, 4, 5, 6):
        return int.from_bytes(c, "big", signed=True)
    if t == 7:
        import struct

        return struct.unpack(">d", c)[0]
    if t == 8:
        return 0
    if t == 9:
        return 1
    if t >= 13 and t % 2:
        return c.decode("utf8", "ignore")
    return None


def work(q, k):
    ids = set(json.loads(l)[0] for l in open(D + "lr26.jsonl"))
    f = open(D + f"tr{k}.jsonl", "w")
    ex = 0
    tot = 0
    while True:
        b = q.get()
        if b is None:
            break
        for a in range(0, len(b), P):
            g = b[a : a + P]
            n = g[3] << 8 | g[4]
            bad = 0
            for j in range(min(n, 300)):
                try:
                    o = g[8 + 2 * j] << 8 | g[9 + 2 * j]
                    L, i = vi(g, o)
                    rid, i = vi(g, i)
                    if L > 4061 or i + L > P:
                        continue
                    r = g[i : i + L]
                    h, x = vi(r, 0)
                    ts = []
                    while x < h:
                        t, x = vi(r, x)
                        ts.append(t)
                    if len(ts) < 8 or ts[1] < 13 or ts[1] % 2 == 0:
                        bad += 1
                    else:
                        p = h
                        c = []
                        for t in ts:
                            z = sl(t)
                            c.append(val(t, r[p : p + z]))
                            p += z
                        tot += 1
                        if ex < 6 and k == 0 and j == 0:
                            ex += 1
                            print("EX", rid, c, flush=True)
                        if any(type(v) is int and v > 1000 and v in ids for v in c[6:]):
                            f.write(json.dumps([rid] + c) + "\n")
                    if bad > 2:
                        break
                except Exception:
                    bad += 1
                if bad > 2:
                    break
    f.close()
    print("worker", k, "rows seen", tot, flush=True)


if __name__ == "__main__":
    q = mp.Queue(60)
    W = [mp.Process(target=work, args=(q, k)) for k in range(3)]
    [w.start() for w in W]
    d = zlib.decompressobj(31)
    off = 0
    tail = b""
    pg = sel = 0
    t0 = time.time()
    last = 0
    err = 0
    buf = []
    while True:
        try:
            r = requests.get(U, headers={"Range": f"bytes={off}-"}, stream=True, timeout=40)
            if r.status_code != 206:
                raise IOError(r.status_code)
            for ch in r.iter_content(1 << 20):
                off += len(ch)
                b = tail + d.decompress(ch)
                n = len(b) // P
                tail = b[n * P :]
                pg += n
                if n:
                    A = np.frombuffer(b, np.uint8, n * P).reshape(n, P)
                    m = (A[:, 0] == 13) & (A[:, 3].astype(int) * 256 + A[:, 4] >= 8) & (A[:, 3] < 2)
                    if m.any():
                        sel += int(m.sum())
                        buf.append(A[m].tobytes())
                    if sum(map(len, buf)) > 4_000_000:
                        q.put(b"".join(buf))
                        buf = []
                err = 0
                if time.time() - last > 30:
                    last = time.time()
                    print(round(time.time() - t0), "s", round(off / 1e9, 2), "GB pages", pg, "sel", sel, "q", q.qsize(), flush=True)
            break
        except Exception as e:
            err += 1
            print("retry", off, repr(e)[:100], flush=True)
            if err > 8:
                break
            time.sleep(3)
    if buf:
        q.put(b"".join(buf))
    [q.put(None) for _ in W]
    [w.join() for w in W]
    print("done", off, pg, sel)
