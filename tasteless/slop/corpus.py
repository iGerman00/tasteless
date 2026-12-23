"""Labelled training and test songs for the slop score. Songs by one creator stay on one side."""

from tasteless.scoring import *
import pickle
import hashlib

hh = lambda s: int(hashlib.md5(s.encode()).hexdigest()[:8], 16) / 2**32
cr = {}
for x in json.load(open(DS + "web.json")):
    if x["lyrics"]:
        w = toks(re.sub(r"\[[^\]]*\]", "", x["lyrics"][:900]))
        cr[" ".join(w[:25])] = x["creator"]
o = open(S + "slop/corpus.jsonl", "w")
n = collections.Counter()


def put(s, g, y, x):
    o.write(json.dumps([s, g, y, x["lines"], bool(x["four"])]) + "\n")
    n[s, g] += 1


A = pickle.load(open(O + "r_ai.pkl", "rb"))
for x in A:
    if x["src"] in ("udio", "riffusion", "arena"):
        put("unseen", x["src"], 1, x)
    else:
        put("test" if hh(str(cr.get(x["key"], x["key"]))) < 0.25 else "train", "suno" + x["m"][:4], 1, x)
del A
H = pickle.load(open(O + "r_hum.pkl", "rb"))
random.seed(4)
random.shuffle(H)
k = 0
for x in H:
    old = (x["src"] == "genius" and x["m"][:4] <= "2021") or x["m"] == "2022-11"
    if not old:
        continue
    k += 1
    if k > 85000:
        break
    put("test" if hh(x["key"]) < 0.25 else "train", "hum_" + x["src"], 0, x)
print(n)
