"""Red card rate by Spotify release date from the small LRCLIB sample. Only its 2022 rows are used."""

from tasteless.paths import ROOT
import pickle
import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import json

S = ROOT + "ds/"
O = ROOT + "out/"
M = np.load(S + "spm/month.npy")
c = duckdb.connect()
c.execute("set threads=4")


def mo(t):
    return t.append_column("m", pa.array(M[t["album_rowid"].to_numpy()].astype(np.int32)))


per = "case when m<2022*12 then (m//12)::varchar else (m//12)||'Q'||((m%12)//3+1) end"


def show(q):
    for r in c.execute(q).fetchall():
        print(*r)


RES = {}


# lyrics
def lyr(nm):
    print("==", nm, "by release")
    for b, w in (("all", "true"), ("pop0-4", "pop<5"), ("pop5-29", "pop between 5 and 29"), ("pop30+", "pop>=30")):
        q = c.execute(
            f"select {per} p,count(*),round(100*avg((a>=10)::int),2),round(100*avg((o>=8)::int),2),round(100*avg((n>=5)::int),2),round(100*avg((a>=7)::int),2) from {nm} where {w} and m between 2015*12 and 2025*12+11 group by 1 order by 1"
        ).fetchall()
        RES[nm, b] = q
        print(b, " | ".join(f"{r[0]} n{r[1]} {r[2]}/{r[3]}/{r[4]}" for r in q if r[1] >= 100))


Z = pickle.load(open(O + "lr27.pkl", "rb"))
c.register(
    "zr",
    pa.table(
        {
            "lid": [x[0] for x in Z],
            "dt": [x[1] for x in Z],
            "o": [x[2] for x in Z],
            "a": [x[3] for x in Z],
            "n": [x[4] for x in Z],
            "ky": [x[5] for x in Z],
            "hl": [len(x[6]) for x in Z],
        }
    ),
)
c.register("lt", pq.read_table(S + "lrtracks.parquet"))
c.register("rm", mo(pq.read_table(S + "spm/lrm.parquet")))
an = pq.read_table(S + "spm/labels.parquet", columns=["rowid", "name"])
c.register("an", an)
c.execute(
    """create table lr as select lid,any_value(o) o,any_value(a) a,any_value(n) n,min(m) m,max(popularity) pop,any_value(ky) ky from zr join lt using(lid) join rm on rm.name=lt.name and abs(rm.dur-lt.dur)<=2 join an on an.rowid=rm.album_rowid and lower(an.name)=lt.album where m>0 group by lid"""
)
c.execute("create table lr2 as select * from (select *,row_number() over(partition by ky order by m) rn from lr) where rn=1")
print("lr", c.execute("select count(*) from lr2").fetchall())
lyr("lr2")
pickle.dump(RES, open(O + "join.pkl", "wb"))
