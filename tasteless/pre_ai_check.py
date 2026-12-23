"""Red card rate of a Spotify lyrics set that ends in early 2023."""

from tasteless.scoring import *
import zipfile
import io
import csv
import pickle
from multiprocessing import Pool

csv.field_size_limit(10**9)
new = json.load(open(O + "new26f.json"))
NF = {f: w["w"] for w in new for f in w["forms"]}
HL = [r["l"] for r in json.load(open(O + "hero.json"))["rows"] if r["hum"] == 0 and r["s26"]]


def one(a):
    i, t = a
    w = toks(re.sub(r"\[[^\]]*\]", " ", t[:4000]))
    if len(w) < 100 or sum(x in STOP for x in w) / len(w) < 0.15 or sum(map(str.isascii, t)) / len(t) < 0.96:
        return None
    v = w[:150]
    o = {F[x] for x in v if x in F}
    n = {"2:" + NF[x] for x in v if x in NF and x not in F}
    j = " ".join(w)
    return i, len(o), len(o | n), len({NF[x] for x in v if x in NF}), " ".join(w[:25]), [h for h in HL if h in j]


def rd():
    z = zipfile.ZipFile(DS + "kg1/a.zip")
    for r in csv.reader(io.TextIOWrapper(z.open("songs_with_attributes_and_lyrics.csv"), "utf8", errors="ignore")):
        if len(r) == 17 and len(r[16]) > 250:
            yield r[0], r[16]


if __name__ == "__main__":
    with Pool(2) as p:
        R = [x for x in p.imap_unordered(one, rd(), 2000) if x]
    pickle.dump(R, open(O + "kg1.pkl", "wb"))
    n = len(R)
    print(n, "red", 100 * sum(x[2] >= 10 for x in R) / n, "hero", sum(bool(x[5]) for x in R))
    json.dump(dict(n=n, red=round(100 * sum(x[2] >= 10 for x in R) / n, 2)), open(O + "pre_ai.json", "w"))
