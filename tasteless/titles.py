"""How many titles start with "Echoes of", by platform."""

from tasteless.paths import ROOT
import json
import duckdb
import glob
import collections

S = ROOT
T = collections.defaultdict(set)
U = {"suno_suno": "user_id", "udio": "user_id", "riff": "author_id", "sonauto": "artist_id", "mureka": "song_id"}
for k in U:
    for f in glob.glob(S + f"ds/tar/{k}*.jsonl"):
        for l in open(f):
            try:
                x = json.loads(l)
            except Exception:
                continue
            t = (x.get("title") or "").lower().strip()
            if t:
                T[k].add((t, x.get(U[k])))
for x in json.load(open(S + "ds/web.json")):
    if x["created_at"] >= "2026" and x["title"]:
        T["web26"].add((x["title"].lower().strip(), x["creator"]))
for t, a in duckdb.sql(f"select title,artist from '{S}human/t*.parquet' where year between 1960 and 2021 and title is not null").fetchall():
    T["human"].add((t.lower().strip(), a))
R = {}
for k, v in T.items():
    e = sum(t.startswith("echoes of") for t, _ in v)
    R[k] = (len(v), e)
    c = collections.Counter(t for t, _ in v)
    print(
        k,
        len(v),
        e,
        round(100 * e / len(v), 4),
        "1 in",
        round(len(v) / max(e, 1)),
        {
            t: c[t]
            for t in (
                "echoes of the past",
                "echoes of tomorrow",
                "echoes of the abyss",
                "echoes of the night",
                "neon dreams",
                "neon pulse",
                "neon static",
                "neon horizon",
                "city dreams",
            )
        },
    )
nm = [
    ("udio", "Udio"),
    ("mureka", "Mureka"),
    ("sonauto", "Sonauto"),
    ("riff", "Riffusion"),
    ("web26", "Suno, 2026"),
    ("suno_suno", "Suno, 2024–25"),
    ("human", "Humans, 1960–2021"),
]
json.dump(dict(rows=[[n, f"{R[k][0]:,} titles", round(100 * R[k][1] / R[k][0], 4)] for k, n in nm]), open(S + "out/ti2.json", "w"))
