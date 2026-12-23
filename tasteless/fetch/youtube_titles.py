"""Cliche titles per 100,000 YouTube Music songs, by year."""

from tasteless.paths import ROOT
import requests
import io
import duckdb
import time
import pickle
import collections
import multiprocessing as mp

B = "https://huggingface.co/datasets/maicomputer/yt-music-indexonly/resolve/659c2e5dc3f52840c7cec5416d4d0ca613e52131/"


def f(i):
    import pyarrow.parquet as pq

    for k in range(6):
        try:
            r = requests.get(B + f"{i:06d}.parquet", timeout=60)
            if r.status_code == 404:
                return i, None
            r.raise_for_status()
            t = pq.read_table(io.BytesIO(r.content), columns=["title", "views", "year"])
            break
        except Exception:
            time.sleep(2 * k + 1)
            if k == 5:
                return i, "bad"
    c = duckdb.connect()
    c.execute("set threads=1")
    c.register("t", t)
    return i, c.execute(r"""select year,case when views<100 then 0 when views<10000 then 1 else 2 end v,count(*),sum(regexp_matches(x,'^echoes (of|in)\b')::int),sum(regexp_matches(x,'^whispers (of|in)\b')::int),sum(regexp_matches(x,'^neon\b')::int),sum(regexp_matches(x,'^velvet\b')::int),sum(regexp_matches(x,'^midnight\b')::int),sum(regexp_matches(x,'^chasing\b')::int)
    from (select year,views,lower(title) x from t where year between 2015 and 2025 and regexp_full_match(title,'[ -~]+')) group by 1,2""").fetchall()


if __name__ == "__main__":
    C = collections.defaultdict(lambda: [0] * 7)
    bad = []
    n = 0
    with mp.Pool(4) as p:
        for i, r in p.imap_unordered(f, range(157)):
            if not isinstance(r, list):
                bad.append((i, r))
                continue
            n += 1
            for y, v, *z in r:
                for k, a in enumerate(z):
                    C[y, v][k] += int(a or 0)
    pickle.dump(dict(C), open(ROOT + "out/yt.pkl", "wb"))
    print("files", n, "bad", bad)
    print("year n echoes whispers neon velvet midnight chasing per100k")
    for y in range(2015, 2026):
        t = [sum(C[y, v][k] for v in (0, 1, 2)) for k in range(7)]
        if t[0]:
            print(y, t[0], [round(1e5 * x / t[0], 1) for x in t[1:]], "echoes by views", [round(1e5 * C[y, v][1] / max(1, C[y, v][0]), 1) for v in (0, 1, 2)])
    import json

    NAMES = ["Echoes of, Echoes in", "Whispers of, Whispers in", "Neon", "Velvet", "Midnight", "Chasing"]
    rate = lambda y, k: round(1e5 * sum(C[y, v][k] for v in (0, 1, 2)) / sum(C[y, v][0] for v in (0, 1, 2)), 1)
    json.dump([[n, "", rate(2022, k), rate(2024, k)] for k, n in enumerate(NAMES, 1)], open(ROOT + "out/yt.json", "w"))
