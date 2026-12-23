"""Read only the JSON members of the ai-music tar files with range requests, skipping all audio.
Usage: python -m tasteless.fetch.ai_music_metadata SECONDS platform,platform"""

from tasteless.paths import ROOT
import requests
import json
import sys
import time
import os
import re
from concurrent.futures import ThreadPoolExecutor as T

H = "https://huggingface.co"
R = "ai-music/ai-music-deduplicated"
REV = "3cded89823b6d33bf016510fe5b9237384039fba"
OUT = ROOT + "ds/tar/"
LIM = float(sys.argv[1])
want = sys.argv[2].split(",")
t0 = time.time()
fs = [x["path"] for x in requests.get(f"{H}/api/datasets/{R}/tree/{REV}?recursive=true&limit=1000", timeout=40).json() if x["path"].endswith(".tar")]
pl = lambda p: re.sub(r"_\d+\.tar$", "", p.split("/")[-1])
fs = [f for f in fs if pl(f) in want]


def chain(p):
    s = requests.Session()
    out = OUT + p.replace("/", "_") + ".jsonl"
    st = out + ".pos"
    off = int(open(st).read()) if os.path.exists(st) else 0
    n = 0
    audio = 0
    u = None
    err = 0
    with open(out, "a") as f:
        while time.time() - t0 < LIM:
            try:
                if u is None:
                    u = s.head(f"{H}/datasets/{R}/resolve/{REV}/{p}", allow_redirects=True, timeout=20).url
                r = s.get(u, headers={"Range": f"bytes={off}-{off + 12287}"}, timeout=20)
                if r.status_code != 206:
                    err += 1
                    u = None
                    if err > 4:
                        break
                    time.sleep(2 * err)
                    continue
                b = r.content
                i = 0
                while i + 512 <= len(b):
                    h = b[i : i + 512]
                    if h[257:262] != b"ustar":
                        if h.strip(b"\0") == b"":
                            off = -1
                        break
                    z = int(h[124:136].strip(b"\0 ") or b"0", 8)
                    nm = h[:100].strip(b"\0").decode("latin1")
                    nx = i + 512 + (z + 511) // 512 * 512
                    if nm.endswith(".json"):
                        if i + 512 + z > len(b):
                            d = s.get(u, headers={"Range": f"bytes={off + i + 512}-{off + i + 511 + z}"}, timeout=20).content if i == 0 or z > 11000 else None
                            if d is None:
                                break
                        else:
                            d = b[i + 512 : i + 512 + z]
                        f.write(json.dumps(json.loads(d)) + "\n")
                        n += 1
                    i = nx
                    if not nm.endswith(".json") and i > len(b):
                        break
                if off < 0:
                    break
                if i == 0:
                    err += 1
                if err > 5:
                    break
                off += i
            except Exception as e:
                err += 1
                u = None
                if err > 6:
                    print(p, repr(e)[:150])
                    break
    open(st, "w").write(str(max(off, 0)))
    return p, n, err


import collections

C = collections.Counter()
with T(110) as ex:
    for p, n, e in ex.map(chain, fs):
        C[pl(p)] += n
        C[pl(p) + "_err"] += e
print(len(fs), dict(C), round(time.time() - t0))
