"""Red card rate by Spotify release date and by artist size, from the large LRCLIB sample."""

from tasteless.paths import ROOT
import json
import glob
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import pickle

S = ROOT + "ds/"
O = ROOT + "out/"
c = duckdb.connect()
c.execute("set threads=4")
import array

c.execute("set memory_limit='7GB'")
c.execute(f"set temp_directory='{S}tmpd'")
A = [array.array("q") for _ in range(6)]
for f in glob.glob(S + "bly?.jsonl"):
    for l in open(f):
        try:
            x = json.loads(l)
        except Exception:
            continue
        for a, v in zip(A, (x[0], x[1], x[2], x[3], hash(x[4]) & (2**62 - 1), len(x[5]))):
            a.append(v)
import numpy as np

c.register("z0", pa.table({k: np.frombuffer(a, np.int64) for k, a in zip(("lid", "o", "a", "n", "ky", "hl"), A)}))
c.execute("create table z as select * from z0")
print("scored", len(A[0]), flush=True)
c.execute(f"create table lt as select * from read_parquet('{S}btracks.parquet')")
c.execute(f"create table rm as select * from read_parquet('{S}spm/brm.parquet')")
c.execute(f"create table an as select rowid,name,label from read_parquet('{S}spm/labels.parquet') l semi join rm on l.rowid=rm.album_rowid")
c.execute(
    """create table j as select lid,any_value(o) o,any_value(a) a,any_value(n) n,min(m) m,max(popularity) pop,any_value(ky) ky,any_value(lt.artist) artist,any_value(an.label) lab,any_value(hl) hl from z join lt using(lid) join rm on rm.name=lt.name and abs(rm.dur-lt.dur)<=2 join an on an.rowid=rm.album_rowid and lower(an.name)=lt.album group by lid"""
)
c.execute("create table u as select * from (select *,row_number() over(partition by ky order by m,lid) rn from j) where rn=1")
R = {}
P = "(m//12)||'Q'||((m%12)//3+1)"
for b, w in (("all", "true"), ("pop0-4", "pop<5"), ("pop5-29", "pop between 5 and 29"), ("pop30+", "pop>=30")):
    q = c.execute(
        f"select {P} p,count(*),round(100*avg((a>=10)::int),2),round(100*avg((o>=8)::int),2),round(100*avg((n>=5)::int),2),count(distinct artist),count(distinct artist) filter(a>=10),sum((hl>0)::int) from u where {w} and m<2026*12 group by 1 order by 1"
    ).fetchall()
    R[b] = q
    print(b)
    [print("  ", *r) for r in q]
q = c.execute(
    f"select {P} p,count(*),round(100*avg((a>=10)::int),2) from (select *,row_number() over(partition by artist order by hash(lid)) k from u) where k=1 and m<2026*12 group by 1 order by 1"
).fetchall()
R["one"] = q
print("one song per artist", q)
q = c.execute(
    f"select {P} p,count(*),round(100*avg((a>=10)::int),2) from (select *,row_number() over(partition by artist,m order by hash(lid)) k from u) where k<=2 and m<2026*12 group by 1 order by 1"
).fetchall()
print("max 2/artist/month", q)
pickle.dump(R, open(O + "join2.pkl", "wb"))

c.execute(
    f"create table ar as select lower(name) artist,max(followers_total) f from read_parquet('{S}spm/artists.parquet') x semi join u on lower(x.name)=u.artist group by 1"
)
c.execute(
    "create table v as select u.*,case when f is null then 'unmatched' when f<1000 then 'a <1k' when f<100000 then 'b 1k-100k' else 'c 100k+' end b,(m//12)||'H'||((m%12)//6+1) h from u left join ar using(artist) where m<2026*12"
)
c.execute(f"copy (select lid,h,m,b,a,o,n,artist,pop from v) to '{O}v.parquet'")
q = c.execute("select b,h,count(*),round(100*avg((a>=10)::int),2),count(distinct artist) from v group by 1,2 order by 1,2").fetchall()
for r in q:
    print(*r)
T = {r[0]: 0 for r in q}
for r in q:
    T[r[0]] += r[2]
N = sum(T.values())
print("fixed-mix rate by half-year", {h: round(sum(T[b] * x for b, hh, _, x, _ in q if hh == h) / N, 2) for h in sorted({r[1] for r in q})})

q = c.execute(f"select (m//12)||' Q'||((m%12)//3+1) q,b,count(*),avg((a>=10)::int)*100 from '{O}v.parquet' group by 1,2").fetchall()
R = {}
for a, b, n, p in q:
    k = {"a": "s", "b": "m", "c": "l"}.get(b[0]) if b[1] == " " else None
    if k:
        R.setdefault(a, dict(q=a))[k] = round(p, 2) if n >= 200 else None
        R[a]["n" + k] = n
R = [R[k] for k in sorted(R)]
json.dump(R, open(O + "size.json", "w"))
[print(x) for x in R]

J1 = pickle.load(open(O + "join.pkl", "rb"))
J2 = pickle.load(open(O + "join2.pkl", "rb"))
lab = lambda p: p[0][:4] + " " + p[0][4:]
json.dump(
    [dict(q=lab(p), a=p[2], n=p[1]) for p in J1["lr2", "all"] if p[0].startswith("2022")] + [dict(q=lab(p), a=p[2], n=p[1]) for p in J2["all"]],
    open(O + "rel.json", "w"),
)
