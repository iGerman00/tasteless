"""Build the 2024 corpus: Suno-written lyrics, user-written Suno lyrics, and human lyrics matched on genre and length."""

from tasteless.paths import ROOT
import duckdb
import re
import random
import pickle
import collections

random.seed(7)
c = duckdb.connect()
STOP = set(
    "the a an and of to in i you me my your we is it on for with that be are im its this no not but so all like just from when what can will do dont youre".split()
)
W = re.compile(r"[a-z]+(?:'[a-z]+)*")


def norm(s):
    return s.lower().replace("’", "").replace("'", "").replace("‘", "")


def lines(t):
    out = []
    tags = []
    for l in t.replace("\r", "").split("\n"):
        l = l.strip()
        if not l:
            out.append("")
            continue
        m = re.fullmatch(r"[\[\(\{]\s*([^\]\)\}]*)[\]\)\}]\s*:?", l)
        if m and l[0] == "[":
            tags.append(m.group(1).lower().strip())
            out.append("")
            continue
        out.append(re.sub(r"\[[^\]]*\]", "", l).strip())
    return out, tags


def ok(ls):
    w = [x for l in ls for x in W.findall(norm(l))]
    L = [l for l in ls if l]
    if len(w) < 60 or len(w) > 900 or len(L) < 8:
        return None
    if len(w) / len(L) > 14:
        return None
    s = sum(x in STOP for x in w) / len(w)
    if s < 0.15 or sum(map(str.isascii, "".join(L))) / len("".join(L)) < 0.97:
        return None
    return w


def parse(t):
    ls, tags = lines(t)
    return ls, tags, ok(ls)


from multiprocessing import Pool


def genre(t):
    t = (t or "").lower()
    for g, k in (
        ("rap", r"\brap|hip.?hop|trap\b|drill|grime|phonk"),
        ("country", r"country|bluegrass|americana|folk"),
        ("rb", r"r&b|rnb|soul|funk|gospel|motown"),
        ("rock", r"rock|metal|punk|grunge|emo\b|core\b"),
    ):
        if re.search(k, t):
            return g
    return "pop"


rows = c.sql(
    f"""select min(id),min(title),p,min(g),min(t),min(u),g is not null ai,max(pc) from (select id,title,metadata_prompt p,metadata_gpt_description_prompt g,metadata_tags t,user_id u,play_count pc from '{ROOT}suno/suno.parquet' where length(metadata_prompt)>200 and metadata_type='gen' and metadata_task is null) group by p,ai,g"""
).fetchall()
D = collections.defaultdict(list)
seen = set()
pu = collections.Counter()
rows.sort(key=lambda r: (r[2], r[6]))  # the database returns rows in any order; sort so the seed always picks the same songs
random.shuffle(rows)
P = Pool(4)
rows = rows[:110000]
for (i, t, p, g, tg, u, ai, pc), (ls, tags, w) in zip(rows, P.imap(parse, [r[2] for r in rows], 500)):
    if p in seen:
        continue
    if not w:
        continue
    k = (u, ai)
    pu[k] += 1
    if pu[k] > 10:
        continue
    seen.add(p)
    D["ai" if ai else "user"].append(dict(id=i, title=t or "", lines=ls, tags=tags, w=w, genre=genre(tg), desc=g, plays=pc))
print({k: len(v) for k, v in D.items()}, flush=True)
b = lambda s: (s["genre"], min(len(s["w"]) // 25, 24))
need = collections.Counter(map(b, D["ai"]))
N = len(D["ai"])
pool = collections.defaultdict(list)
pa = collections.Counter()
hs = set()
h = c.sql(
    f"select title,artist,tag,year,lyrics from '{ROOT}human/t*.parquet' where year between 1960 and 2021 and length(lyrics) between 250 and 5500 using sample 45% (system,7)"
).fetchall()
h.sort(key=lambda r: (r[4], r[0] or "", r[1] or ""))
random.shuffle(h)
for (t, a, g, y, l), (ls, tags, w) in zip(h, P.imap(parse, [r[4] for r in h], 500)):
    if pa[a] >= 15:
        continue
    if not w:
        continue
    k = " ".join(w[:40])
    if k in hs:
        continue
    hs.add(k)
    pa[a] += 1
    s = dict(title=t or "", artist=a, year=y, lines=ls, tags=tags, w=w, genre=g)
    pool[b(s)].append(s)
del rows, h, seen, hs
P.close()
P.join()
r = min(len(pool[k]) / n for k, n in need.items() if n >= 150)
r = min(r, 1.0)
print("match ratio", r)
D["human"] = [s for k, n in need.items() for s in pool[k][: max(1, round(n * r))]]
D["human_all_years"] = None
del D["human_all_years"]
for k, v in D.items():
    print(k, len(v), "words med", sorted(len(s["w"]) for s in v)[len(v) // 2], collections.Counter(s["genre"] for s in v))
print("human years", sorted(s["year"] for s in D["human"])[:: max(1, len(D["human"]) // 8)])
pickle.dump(dict(D), open(ROOT + "out/corp.pkl", "wb"))
