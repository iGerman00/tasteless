"""Score a much larger sample of lyrics with an id above CUT.
Usage: python -m tasteless.fetch.lrclib_recent 2182608"""

import sys
import requests
import zlib
import json
import time
import numpy as np
import multiprocessing as mp
import re
from tasteless.fetch.lrclib_tracks import vi, sl, val, U, D, P

CUT = int(sys.argv[1])


def work(q, k):
    from tasteless import lrclib_by_added as lr26

    ft = open(D + f"btr{k}.tsv", "w")
    fl = open(D + f"bly{k}.jsonl", "w")
    nt = nl = 0
    ex = 0
    while True:
        it = q.get()
        if it is None:
            break
        kind, b = it
        for a in range(0, len(b), P):
            g = b[a : a + P]
            n = g[3] << 8 | g[4]
            bad = 0
            for j in range(min(n, 300)):
                try:
                    o = g[8 + 2 * j] << 8 | g[9 + 2 * j]
                    L, i = vi(g, o)
                    rid, i = vi(g, i)
                    if kind == "l" and rid < CUT:
                        break
                    if L > 4061:
                        if kind == "t":
                            continue
                        K = 489 + ((L - 489) % 4092)
                        loc = K if K <= 4061 else 489
                    else:
                        loc = L
                    r = g[i : i + loc]
                    if len(r) < 40:
                        continue
                    h, x = vi(r, 0)
                    ts = []
                    while x < h and x < len(r) - 9:
                        t, x = vi(r, x)
                        ts.append(t)
                    if len(ts) < 8 or ts[1] < 13 or ts[1] % 2 == 0:
                        bad += 1
                        if bad > 2:
                            break
                        continue
                    if kind == "t":
                        p = h
                        c = []
                        for t in ts:
                            z = sl(t)
                            c.append(val(t, r[p : p + z]))
                            p += z
                        lid = c[8]
                        if isinstance(lid, int) and lid >= CUT and c[1]:
                            cl = lambda s: re.sub(r"[\t\n\r]", " ", (s or "").lower())
                            ft.write(f"{lid}\t{cl(c[1])}\t{cl(c[3])}\t{cl(c[5])}\t{int(c[7] or 0)}\n")
                            nt += 1
                    else:
                        if ts[1] < 613:
                            continue
                        s = r[h : h + sl(ts[1])]
                        if len(s) < 700 and len(s) < sl(ts[1]):
                            continue
                        s = s.decode("utf8", "ignore")
                        if sum(map(str.isascii, s[:400])) < 384:
                            continue
                        z = lr26.one(json.dumps([rid, s, None, 0]))
                        if z and z[2]:
                            fl.write(json.dumps([rid] + list(z[2])) + "\n")
                            nl += 1
                except Exception:
                    bad += 1
                    if bad > 2:
                        break
    ft.close()
    fl.close()
    print("worker", k, nt, nl, flush=True)


if __name__ == "__main__":
    q = mp.Queue(40)
    W = [mp.Process(target=work, args=(q, k)) for k in range(4)]
    [w.start() for w in W]
    rng = np.random.default_rng(5)
    d = zlib.decompressobj(31)
    off = 0
    tail = b""
    pg = 0
    cnt = [0, 0]
    t0 = time.time()
    last = 0
    err = 0
    B = {"t": [], "l": []}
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
                err = 0
                if n:
                    A = np.frombuffer(b, np.uint8, n * P).reshape(n, P)
                    nc = A[:, 3].astype(int) * 256 + A[:, 4]
                    leaf = (A[:, 0] == 13) & (A[:, 3] < 2)
                    for kk, m in (("t", leaf & (nc >= 8)), ("l", leaf & (nc < 8) & (rng.random(n) < 0.15))):
                        if m.any():
                            B[kk].append(A[m].tobytes())
                            cnt[kk == "l"] += int(m.sum())
                        if sum(map(len, B[kk])) > 4_000_000:
                            q.put((kk, b"".join(B[kk])))
                            B[kk] = []
                if time.time() - last > 30:
                    last = time.time()
                    print(round(time.time() - t0), "s", round(off / 1e9, 2), "GB", cnt, "q", q.qsize(), flush=True)
            break
        except Exception as e:
            err += 1
            print("retry", off, repr(e)[:100], flush=True)
            if err > 8:
                break
            time.sleep(3)
    for kk in B:
        if B[kk]:
            q.put((kk, b"".join(B[kk])))
    [q.put(None) for _ in W]
    [w.join() for w in W]
    print("done", off, pg, cnt)
