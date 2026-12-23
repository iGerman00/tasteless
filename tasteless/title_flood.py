"""Spotify releases with an Echoes or Whispers title, by quarter."""

from tasteless.paths import ROOT
import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import json

S = ROOT + "ds/spm/"
M = np.load(S + "month.npy")
al = np.bincount(M[M > 0], minlength=2028 * 12)
h = pq.read_table(S + "hits.parquet", columns=["name", "album_rowid"])
h = h.append_column("m", pa.array(M[h["album_rowid"].to_numpy()].astype(np.int32)))
c = duckdb.connect()
c.execute("set memory_limit='6GB'")
c.register("h", h)
c.execute(f"create table l as select rowid,label from read_parquet('{S}labels.parquet') x semi join h on x.rowid=h.album_rowid")
F = []
for y, q, a, lb, nx in c.execute(
    "select m//12,(m%12)//3+1,count(distinct album_rowid),count(distinct label),count(distinct album_rowid) filter(label<>'Just Relax Records') from h left join l on l.rowid=album_rowid where regexp_matches(lower(name),'^(echoes|whispers) (of|in)\\b') and m between 2019*12 and 2025*12+11 group by 1,2 order by 1,2"
).fetchall():
    n = int(al[y * 12 + 3 * q - 3 : y * 12 + 3 * q].sum())
    F.append(dict(q=f"{y} Q{q}", v=round(1e5 * a / n, 1), al=a, lb=lb, n=n, x=round(1e5 * nx / n, 1)))
    print(F[-1])
json.dump(F, open(ROOT + "out/flood.json", "w"))
