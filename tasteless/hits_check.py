"""Red card rate of hit songs and of a 490K Spotify set."""

from tasteless.paths import ROOT
import zipfile
import io
import csv
import json
import collections
import sqlite3
import pickle
import shutil
import os
from multiprocessing import Pool

csv.field_size_limit(10**8)
S = ROOT + "ds/"
from tasteless import lrclib_by_added as lr26


def go(x):
    k, t, m = x
    if sum(map(str.isascii, t[:400])) < 0.96 * len(t[:400]):
        return None
    z = lr26.one(json.dumps([0, t, None, 0]))
    return (k, m, z[2]) if z and z[2] else None


def num(v):
    try:
        return int(float(v))
    except Exception:
        return None


def src():
    z = zipfile.ZipFile(S + "n1/a.zip")
    for r in csv.DictReader(io.TextIOWrapper(z.open("data/songs.csv"), "utf8", errors="ignore")):
        yield (
            "top10k",
            r["lyrics"] or "",
            (num(r["release_date"][:4]), num(r["popularity"]), num(r["total_artist_followers"]), r["release_date"], r["artist_names"]),
        )
    z = zipfile.ZipFile(S + "n2/a.zip")
    for r in csv.DictReader(io.TextIOWrapper(z.open("data.csv"), "utf8", errors="ignore")):
        yield "charts", r["lyrics"] or "", (None, None, None, "", r["artist name"])
    for r in csv.DictReader(open(S + "n3/songs.csv", encoding="utf8", errors="ignore")):
        yield "k490", r["lyrics"] or "", (num(r["year"]), num(r["popularity"]), num(r["total_artist_followers"]), r["id"], r["artists"])


if __name__ == "__main__":
    raw = collections.Counter()

    def cnt():
        for x in src():
            raw[x[0]] += 1
            if len(x[1]) > 100:
                yield x

    with Pool(4) as P:
        R = [x for x in P.imap_unordered(go, cnt(), 500) if x]
    pickle.dump(R, open(ROOT + "out/n5.pkl", "wb"))
    print("raw", dict(raw))
    G = collections.defaultdict(list)
    for k, m, z in R:
        G[k].append((m, z))

    def rep(n, g):
        if g:
            print(
                f"  {n}: n={len(g)} red={100 * sum(z[1] >= 10 for _, z in g) / len(g):.2f}% new5={100 * sum(z[2] >= 5 for _, z in g) / len(g):.2f}% hero={sum(bool(z[4]) for _, z in g)}"
            )

    for k, g in G.items():
        d = {}
        for m, z in g:
            d.setdefault(z[3], (m, z))
        g = list(d.values())
        print(k)
        rep("all", g)
        rep("<=2021", [x for x in g if x[0][0] and x[0][0] <= 2021])
        for y in range(2022, 2027):
            rep(y, [x for x in g if x[0][0] == y])
        if k == "k490":
            for lab, a, b in (("<1k", 0, 1e3), ("1k-100k", 1e3, 1e5), ("100k+", 1e5, 1e12)):
                h = [x for x in g if x[0][2] is not None and a <= x[0][2] < b]
                rep(lab + " <=2022", [x for x in h if x[0][0] and x[0][0] <= 2022])
                rep(lab + " 2023+", [x for x in h if x[0][0] and x[0][0] >= 2023])
    h = [(m, z) for m, z in G["top10k"] if m[0] and m[0] >= 2024]
    json.dump(dict(n=len(h), red=sum(z[1] >= 10 for _, z in h)), open(ROOT + "out/hits.json", "w"))
