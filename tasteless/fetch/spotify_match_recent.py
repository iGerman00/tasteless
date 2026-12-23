"""Spotify release dates for the larger LRCLIB sample."""

from tasteless.paths import ROOT
import requests
import io
import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import time
from concurrent.futures import ThreadPoolExecutor as T

S = ROOT + "ds/"
B = "https://huggingface.co/datasets/alpha31476/spotify-metadata-parquet/resolve/4c86e30f0be01ded0983887a883dd585df671152/spotify_clean/"
t0 = time.time()
M = np.load(S + "spm/month.npy")
c = duckdb.connect()
c.execute("set threads=4;set memory_limit='10GB'")
import json
import glob

lid = [int(l[1 : l.index(",")]) for f in glob.glob(S + "bly?.jsonl") for l in open(f) if "," in l]
c.register("q", pa.table({"lid": sorted(set(lid))}))
c.execute(
    f"create table lt as select * from read_csv('{S}btr?.tsv',delim='\t',header=false,quote='',escape='',ignore_errors=true,columns={{'lid':'BIGINT','name':'VARCHAR','artist':'VARCHAR','album':'VARCHAR','dur':'INTEGER'}}) semi join q using(lid)"
)
print("lyrics", len(lid), "with track", c.execute("select count(*),count(distinct lid) from lt").fetchall(), round(time.time() - t0), flush=True)
c.execute(f"copy lt to '{S}btracks.parquet'")
c.execute("create table ln as select distinct name,unnest([dur-2,dur-1,dur,dur+1,dur+2]) d from lt")


def f(i):
    for k in range(7):
        try:
            r = requests.get(B + f"tracks/part-{i:06d}.parquet", timeout=60)
            r.raise_for_status()
            t = pq.read_table(io.BytesIO(r.content), columns=["name", "album_rowid", "popularity", "duration_ms"])
            break
        except Exception as e:
            time.sleep(2 * k + 1)
            if k == 6:
                raise
    m = M[t["album_rowid"].to_numpy()]
    return t.append_column("m", pa.array(m.astype(np.int32))).filter(pa.array(m >= 2023 * 12))


R = []
with T(5) as p:
    for s in range(0, 977, 12):
        for t in p.map(f, range(s, min(s + 12, 977))):
            c.register("t", t)
            R.append(
                c.execute(
                    "select lower(t.name) name,album_rowid,popularity,m,duration_ms//1000 dur from t semi join ln on lower(t.name)=ln.name and t.duration_ms//1000=ln.d"
                ).to_arrow_table()
            )
        if s % 240 == 0:
            print(s, round(time.time() - t0), sum(x.num_rows for x in R), flush=True)
pq.write_table(pa.concat_tables(R), S + "spm/brm.parquet")
print("done", time.time() - t0)
