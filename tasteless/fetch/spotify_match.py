"""Spotify tracks with cliche titles, and candidates for the sampled LRCLIB tracks."""

from tasteless.paths import ROOT
import requests
import io
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import time
import json
import glob
from concurrent.futures import ThreadPoolExecutor as T

S = ROOT + "ds/"
B = "https://huggingface.co/datasets/alpha31476/spotify-metadata-parquet/resolve/4c86e30f0be01ded0983887a883dd585df671152/spotify_clean/"
t0 = time.time()
c = duckdb.connect()
c.execute("set threads=3")
L = []
for f in glob.glob(S + "tr?.jsonl"):
    for l in open(f):
        try:
            x = json.loads(l)
        except Exception:
            continue
        if len(x) > 9 and isinstance(x[8], (int, float)) and x[2]:
            L.append((x[0], x[2].lower(), (x[4] or "").lower(), (x[6] or "").lower(), int(x[8]), x[9] if isinstance(x[9], int) else None))
t = pa.table({k: [r[i] for r in L] for i, k in enumerate(("tid", "name", "artist", "album", "dur", "lid"))})
pq.write_table(t, S + "lrtracks.parquet")
print("lr tracks", len(L), flush=True)
c.register("lt", t)
c.execute("create table ln as select distinct name,unnest([dur-2,dur-1,dur,dur+1,dur+2]) d from lt")
RX = r"(?i)^(echoes|whispers|whispering|neon|velvet|shadows|beneath the|ethereal|midnight|chasing|the weight of|fractured|static|glimmer|hushed|moonlit|starlit)\b"


def g(p, cols):
    for k in range(7):
        try:
            r = requests.get(B + p, timeout=60)
            r.raise_for_status()
            return pq.read_table(io.BytesIO(r.content), columns=cols)
        except Exception as e:
            time.sleep(2 * k + 1)
            x = e
    raise x


f = lambda i: g(f"tracks/part-{i:06d}.parquet", ["name", "album_rowid", "popularity", "external_id_isrc", "duration_ms"])
A, R = [], []
with T(5) as p:
    for s in range(0, 977, 12):
        for t in p.map(f, range(s, min(s + 12, 977))):
            c.register("t", t)
            A.append(c.execute("select name,album_rowid,popularity,external_id_isrc from t where regexp_matches(name,?)", [RX]).to_arrow_table())
            R.append(
                c.execute(
                    "select lower(t.name) name,album_rowid,popularity,duration_ms//1000 dur from t semi join ln on lower(t.name)=ln.name and t.duration_ms//1000=ln.d"
                ).to_arrow_table()
            )
        if s % 120 == 0:
            print(s, round(time.time() - t0), [sum(x.num_rows for x in z) for z in (A, R)], flush=True)
    for n, z in (("hits", A), ("lrm", R)):
        pq.write_table(pa.concat_tables(z), S + f"spm/{n}.parquet")
    pq.write_table(
        pa.concat_tables(p.map(lambda i: g(f"albums/part-{i:06d}.parquet", ["rowid", "name", "label", "total_tracks"]), range(224))), S + "spm/labels.parquet"
    )
print("done", time.time() - t0)
