"""Sample Music Arena battles, dropping listening data."""

from tasteless.paths import ROOT
import requests
import json
import re
import time
import threading
from concurrent.futures import ThreadPoolExecutor as T

O = ROOT + "ds/"
B = "https://huggingface.co/api/datasets/music-arena/music-arena-dataset/tree/4dbe538410a1c14eb65270839c6fcd150c65c9fe/"
t0 = time.time()
L = threading.local()


def S():
    if not hasattr(L, "s"):
        L.s = requests.Session()
    return L.s


def ls(p):
    u = B + p + "?limit=1000"
    o = []
    while u:
        r = S().get(u, timeout=30)
        o += [x["path"] for x in r.json() if x["path"].endswith(".json")]
        u = r.links.get("next", {}).get("url")
    return o


ds = [x["path"] for x in requests.get(B + "battle_data", timeout=30).json() if x["type"] == "directory"]
with T(12) as ex:
    F = list(ex.map(ls, ds))
print({d.split("/")[-1]: len(f) for d, f in zip(ds, F)}, flush=True)
import random

random.seed(1)
Q = [x for f in F for x in (random.sample(f, min(len(f), 320)))]
bad = [0]


def get(p):
    if time.time() - t0 > 95:
        return None
    for k in range(3):
        try:
            r = S().get("https://huggingface.co/datasets/music-arena/music-arena-dataset/resolve/4dbe538410a1c14eb65270839c6fcd150c65c9fe/" + p, timeout=20)
            if r.status_code == 200:
                d = r.json()
                return {k: v for k, v in d.items() if not k.startswith("listen_data")} | {"m": p.split("/")[1]}
            bad[0] += 1
            time.sleep(3)
        except Exception:
            time.sleep(1)


with T(40) as ex:
    R = [x for x in ex.map(get, Q) if x]
json.dump(R, open(O + "arena.json", "w"))
print(len(Q), len(R), "bad", bad)
