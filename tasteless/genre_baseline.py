"""Pre-2023 red card rate by genre and artist size."""

from tasteless import hits_check as n5
from tasteless.paths import ROOT
import csv
import io
import zipfile
import collections
import pickle
from multiprocessing import Pool

S = n5.S


def c():
    for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(S + "n2/a.zip").open("data.csv"), "utf8", errors="ignore")):
        w = (r["lyrics"] or "").split()
        if len(w) > 20:
            yield "charts", "\n".join(" ".join(w[i : i + 7]) for i in range(0, len(w), 7)), None


def g():
    for r in csv.DictReader(open(S + "n3/songs.csv", encoding="utf8", errors="ignore")):
        y = n5.num(r["year"])
        if y and y <= 2022 and len(r["lyrics"] or "") > 100:
            yield "g", r["lyrics"], (r["genre"], n5.num(r["total_artist_followers"]))


if __name__ == "__main__":
    with Pool(2) as P:
        d = {x[2][3]: x[2] for x in P.imap_unordered(n5.go, c(), 200) if x}
        print("charts", len(d), "red", sum(z[1] >= 10 for z in d.values()), "new5", sum(z[2] >= 5 for z in d.values()))
        d = {x[2][3]: x for x in P.imap_unordered(n5.go, g(), 500) if x}
        G = collections.defaultdict(lambda: [0] * 4)
        for _, (ge, f), z in d.values():
            s = (f or 0) < 1e5
            G[ge][2 * s] += 1
            G[ge][2 * s + 1] += z[1] >= 10
        print("pre-2023 red% by genre: n, red%  (100k+ | <100k followers)")
        for k, v in sorted(G.items(), key=lambda t: -sum(t[1])):
            print("  ", k, v[0], round(100 * v[1] / max(1, v[0]), 2), "|", v[2], round(100 * v[3] / max(1, v[2]), 2))
    R = pickle.load(open(ROOT + "out/n5.pkl", "rb"))
    h = [(m, z) for k, m, z in R if k == "top10k" and m[0] and m[0] >= 2024]
    print("hits 2024-25 (before dedupe)", len(h), "red", sum(z[1] >= 10 for _, z in h))
