"""Score every AI and human lyric set. Usage: python -m tasteless.corpora ai|hum"""

import sys
from tasteless.scoring import *
import pickle
import duckdb
from multiprocessing import Pool

rows = []  # src,month,model,user,title,text,ai


def tar(k):
    for f in glob.glob(DS + f"tar/{k}*.jsonl"):
        for l in open(f):
            try:
                yield json.loads(l)
            except Exception:
                pass


w = sys.argv[1]
if w == "ai":
    for x in tar("suno_suno"):
        rows.append(("suno_gold", x["created_at"][:7], x.get("major_model_version"), x.get("user_id"), x["title"], (x.get("metadata") or {}).get("prompt")))
    for x in tar("udio"):
        rows.append(("udio", (x.get("created_at") or "")[:7], None, x.get("user_id"), x["title"], x.get("lyrics")))
    for x in tar("riff"):
        rows.append(("riffusion", x["created_at"][:7], x.get("model_display_name"), x.get("author_id"), x["title"], x.get("lyrics")))
    for x in json.load(open(DS + "web.json")):
        rows.append(("suno_web", x["created_at"][:7], x["major_model_version"], x["creator"], x["title"], x["lyrics"]))
    for x in json.load(open(DS + "arena.json")):
        if x.get("lyrics"):
            rows.append(("arena", x["date"][:7], f"{x['system_a']}|{x['system_b']}", x["battle_uuid"], x["prompt"][:80], x["lyrics"]))
else:
    c = duckdb.connect()
    c.sql("set threads=4")
    c.sql(
        f"create temp table sp as select lower(name) n,lower(album_name) al,coalesce(lower(track_artists),'') ar,duration_ms/1000 d,min(album_release_date) r from read_csv('{DS}sp/tracks.csv',header=true,all_varchar=false,ignore_errors=true,types={{'album_release_date':'VARCHAR'}}) where name is not null group by all"
    )
    c.sql(
        f"create temp table l as select id,left(created_at,7) m,artist_name a,name nm,name_lower n,album_name_lower al,duration d,plain_lyrics p from read_parquet('{DS}lrc/*.parquet') where length(plain_lyrics) between 300 and 9000"
    )
    q = c.sql(
        "select r,a,nm,p from (select l.*,min(sp.r) r from l join sp on l.n=sp.n and abs(l.d-sp.d)<3 and (l.al=sp.al or contains(sp.ar,lower(l.a))) group by all) where r is not null"
    ).fetchall()
    print("joined", len(q), flush=True)
    rows = [("spotify", r[:4], None, a, n, p) for r, a, n, p in q]
    q = c.sql("select m,a,nm,p from (select *,row_number() over(partition by m order by hash(id)) k from l) where k<=9000").fetchall()
    rows += [("lrclib", m, None, a, n, p) for m, a, n, p in q]
    q = c.sql(
        f"select year,artist,title,lyrics from '{S}human/t*.parquet' where year between 1960 and 2024 and length(lyrics)>300 using sample 12% (system,3)"
    ).fetchall()
    rows += [("genius", str(y), None, a, n, p) for y, a, n, p in q]
random.seed(3)
rows.sort(key=lambda r: (r[0], r[5] or "", r[4] or "", str(r[3]), str(r[1])))  # so the seed always gives the same order
random.shuffle(rows)
print(collections.Counter(r[0] for r in rows), flush=True)
if __name__ == "__main__":
    with Pool(2) as P:
        Z = P.map(parse, [r[5] for r in rows], 400)
    seen = set()
    cap = collections.Counter()
    R = []
    for r, z in zip(rows, Z):
        if not z or (r[0], z["key"]) in seen:
            continue
        seen.add((r[0], z["key"]))
        cap[r[0], r[3]] += 1
        if cap[r[0], r[3]] > 5:
            continue
        R.append(dict(src=r[0], m=r[1], model=r[2], title=r[4] or "", **z))
    pickle.dump(R, open(O + f"r_{w}.pkl", "wb"))
    print("kept", collections.Counter(x["src"] for x in R))

    def q(m, s):
        y = m[:4]
        return y if s in ("genius", "spotify") else m if s in ("arena", "lrclib", "spotify") else f"{y}Q{(int(m[5:7]) - 1) // 3 + 1}"

    G = collections.defaultdict(list)
    for x in R:
        if x["m"] and len(x["m"]) >= 4:
            G[x["src"], q(x["m"], x["src"])].append(x)
    for k in sorted(G):
        g = G[k]
        n = len(g)
        if n >= 40 and not (k[0] in ("genius", "spotify") and int(k[1]) < 2010):
            print(
                *k,
                n,
                "red%.1f med%d ph>=2 %.1f rh>=2 %.1f four%.1f"
                % (
                    100 * sum(x["f"] >= 8 for x in g) / n,
                    sorted(x["f"] for x in g)[n // 2],
                    100 * sum(x["ph"] >= 2 for x in g) / n,
                    100 * sum(x["rh"] >= 2 for x in g) / n,
                    100 * sum(x["four"] for x in g) / n,
                ),
            )
    if w == "ai":
        M = collections.defaultdict(list)
        for x in R:
            M[x["src"], x["model"]].append(x["f"] >= 8)
        for k, v in sorted(M.items(), key=str):
            if len(v) >= 60:
                print(k, len(v), round(100 * sum(v) / len(v), 1))
