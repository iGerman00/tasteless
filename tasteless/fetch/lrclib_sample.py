"""Stream the LRCLIB SQLite dump and decode a 2.5% sample of its lyric pages."""

from tasteless.paths import ROOT
import requests
import zlib
import json
import random
import time
import sys

U = "https://huggingface.co/datasets/Rubixnet/lrclib-db-dump/resolve/e9d7625ffb60c7d5de3085bd1549e2d2226f950b/lrclib-db-dump-20260828T090200Z.sqlite3.gz"
D = ROOT + "ds/"
random.seed(9)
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


def page(b, out):
    n = b[3] << 8 | b[4]
    for k in range(min(n, 60)):
        o = b[8 + 2 * k] << 8 | b[9 + 2 * k]
        if o < 8 or o > P - 10:
            return
        L, i = vi(b, o)
        rid, i = vi(b, i)
        if L > 4061:
            K = 489 + ((L - 489) % 4092)
            loc = K if K <= 4061 else 489
        else:
            loc = L
        r = b[i : i + loc]
        if len(r) < 40:
            continue
        h, j = vi(r, 0)
        ts = []
        while j < h and j < len(r) - 9:
            t, j = vi(r, j)
            ts.append(t)
        if len(ts) not in (9, 10, 11, 12) or ts[1] < 13 or ts[1] % 2 == 0:
            continue
        if ts[1] < 613:
            continue
        q = h
        col = []
        for t in ts:
            z = sl(t)
            col.append(r[q : q + z])
            q += z
        s = col[1]
        if len(s) < 700 and len(s) < sl(ts[1]):
            continue
        dt = next((c.decode("latin1") for c, t in zip(col[3:], ts[3:]) if t >= 45 and c[:2] == b"20" and c[4:5] == b"-"), None) if loc == L else None
        out.write(json.dumps([rid, s.decode("utf8", "ignore"), dt, sl(ts[1])]) + "\n")


f = open(D + "lr26.jsonl", "w")
d = zlib.decompressobj(31)
off = 0
tail = b""
pg = 0
t0 = time.time()
last = 0
u = None
err = 0
while True:
    try:
        r = requests.get(U, headers={"Range": f"bytes={off}-"}, stream=True, timeout=40)
        if r.status_code != 206:
            raise IOError(r.status_code)
        for ch in r.iter_content(1 << 20):
            off += len(ch)
            b = tail + d.decompress(ch)
            n = len(b) // P
            for k in random.sample(range(n), round(n * 0.025)) if n > 40 else []:
                a = k * P
                if b[a] == 13:
                    try:
                        page(b[a : a + P], f)
                    except IndexError:
                        pass
            tail = b[n * P :]
            pg += n
            err = 0
            if time.time() - last > 30:
                last = time.time()
                print(round(time.time() - t0), "GB", round(off / 1e9, 2), "pages", pg, flush=True)
                f.flush()
        break
    except Exception as e:
        err += 1
        print("retry", off, repr(e)[:100], flush=True)
        if err > 8:
            break
        time.sleep(3)
print("done", off, pg)
