"""Count exact lines across Suno accounts and human songs."""

from tasteless.paths import ROOT
import duckdb
import json
import re
import collections

S = ROOT
L = """i dont need perfect|if the world gets loud|like it knows my name|like it knew my name|say my name slow|say my name once|your name on my tongue|your name in my mouth|your shoes by the door|your boots by the door|your coat on the chair|your jacket on the chair|the room goes still|when the room goes quiet|when the world gets loud|every scar became a story|every scar became a lesson|every road leads back to you|your laugh hits hard|your laugh hit hard|phone face down|your phone face down|coffee in a paper cup|salt on my skin|ash on my tongue|dust on my boots|mud on my boots|bills on the table|bare feet on the floor|i dont need a crown|i dont need a sign|i dont need permission|like a match in rain|if i fall i rise|every heartbeat calls your name|in the silence of the night|whispers in the dark|in the shadows of the night|shadows dance|shadows play|neon dreams|echoes of the past|chasing shadows in the night|through the highs and through the lows|where dreams collide|whispers in the night""".split(
    "|"
)
c = duckdb.connect()
c.sql("set threads=4")
n = "replace(replace(lower(%s),'''',''),'’','')"
sel = ",".join(f"sum(contains(x,'{l}')::int)" for l in L)
g = c.sql(f"select count(*),{sel} from (select {n % 'lyrics'} x from '{S}human/t*.parquet' where year between 1900 and 2021)").fetchall()[0]
h = c.sql(
    f"select count(*),{sel} from (select {n % 'plain_lyrics'} x from '{S}ds/lrc/00.parquet' where created_at<'2022-12' and plain_lyrics is not null)"
).fetchall()[0]
W = [(x["creator"], x["created_at"], re.sub("['’‘]", "", x["lyrics"].lower())) for x in json.load(open(S + "ds/web.json")) if x["lyrics"]]
p = [
    (u, re.sub("['’‘]", "", t.lower()))
    for u, t in c.sql(
        f"select user_id,min(metadata_prompt) from '{S}suno/suno.parquet' where length(metadata_prompt)>200 group by user_id,left(metadata_prompt,60) order by hash(user_id,min(metadata_prompt)) limit 80000"
    ).fetchall()
]
r = []
n26 = sum(d >= "2026" for _, d, _ in W)
print("genius", g[0], "lrclib22", h[0], "suno26", n26, "suno24", len(p))
for i, l in enumerate(L):
    a = {u for u, d, t in W if d >= "2026" and l in t}
    b = {u for u, t in p if l in t}
    r.append(dict(l=l, s26=len(a), s24=len(b), hum=int(g[i + 1] + h[i + 1])))
    print(r[-1])
json.dump(dict(hum=g[0] + h[0], s26=n26, s24=len(p), rows=r), open(S + "out/hero.json", "w"))
