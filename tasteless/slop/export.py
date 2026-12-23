"""Calibrate the percentage and export the model for the web page."""

from tasteless.paths import ROOT
from tasteless.slop.train import *
import csv

V, Wt, b0, fr = pickle.load(open(S + "slop/model.pkl", "rb"))
WT = dict(zip(V, Wt[:-4]))
R = pickle.load(open(S + "slop/ev.pkl", "rb"))
CAP, K = 1, 0.3


def sc(p):
    v = sorted((a + c - min(-b, CAP + K * a) for a, b, c, _ in p), reverse=True)
    return sum(v[:2]) / len(v[:2])


G = collections.defaultdict(list)
for s, g, y, p in R:
    G[s, g].append(sc(p))
hum = np.concatenate([v for k, v in G.items() if k[0] == "test" and k[1][:3] == "hum"])
ai = np.concatenate([v for k, v in G.items() if k[0] == "test" and k[1][:4] == "suno"])
mid = float(np.quantile(hum, 0.95))
T_ = float((mid - np.median(hum)) / np.log(0.93 / 0.07))
T2 = float((np.median(ai) - mid) / np.log(0.85 / 0.15))


def pc(a):
    a = np.array(a, float) - mid
    return 100 / (1 + np.exp(-a / np.where(a > 0, T2, T_)))


print("mid", mid, "T", T_)
names = [("Humans, up to 2022", hum), ("Hit songs, 2024–25", G["ext", "hits2024_25"]), ("Small rock and metal acts, up to 2021", G["ext", "sp_Rock_small"])] + [
    (n, G[k])
    for n, k in (
        ("Suno, 2024", ("test", "suno2024")),
        ("Suno, 2025", ("test", "suno2025")),
        ("Suno, 2026", ("test", "suno2026")),
        ("Udio", ("unseen", "udio")),
        ("Riffusion", ("unseen", "riffusion")),
        ("Music Arena", ("unseen", "arena")),
    )
]
val = []
for n, v in names:
    p = pc(v)
    val.append([n, len(p), round(float((p >= 50).mean() * 100), 1), round(float(np.median(p)), 0), round(float((p >= 80).mean() * 100), 1)])
    print(val[-1], "quartiles", np.quantile(p, [0.1, 0.25, 0.75, 0.9]).round())
print({k[1]: (len(v), round(float((pc(v) >= 50).mean() * 100), 1), round(float(np.median(pc(v))))) for k, v in G.items() if k[0] in ("atk", "ext")})


def jb(l):
    s = set()
    for x in json.loads(l)[3]:
        s.update(W.findall(x))
    return s


if __name__ == "__main__":
    tr = [l for l in open(S + "slop/corpus.jsonl") if l.startswith('["train"')]
    C = collections.Counter()
    with Pool(4) as P:
        for s in P.imap_unordered(jb, tr, 1000):
            C.update(s)
    inv = collections.defaultdict(set)
    for x, n in C.items():
        if n >= 8:
            inv[B.get(x, x)].add(x)
    w = [[k[2:], sorted(inv[k[2:]] | {k[2:]}), round(WT[k] * 100), *fr[k]] for k in V if k[0] == "w"]
    p = [[k[2:], round(WT[k] * 100), *fr[k]] for k in V if k[0] == "p"]
    r = [[k[2:], round(WT[k] * 100), *fr[k]] for k in V if k[0] == "r"]
    t = [[k, T[k].pattern, round(WT["t:" + k] * 100), *fr["t:" + k]] for k in T if "t:" + k in WT]
    base = set(x["w"] for x in PG["words"]) | {x["w"] for x in json.load(open(O + "new26f.json"))}
    tg = {f for a in w if a[2] > 0 for f in a[1] if len(f) >= 5} | {
        f for x in PG["words"] + json.load(open(O + "new26f.json")) for f in x["forms"] if len(f) >= 5
    }

    def ed(x):
        s = [(x[:i], x[i:]) for i in range(len(x) + 1)]
        a = "abcdefghijklmnopqrstuvwxyz"
        return (
            {l + r[1:] for l, r in s if r}
            | {l + r[1] + r[0] + r[2:] for l, r in s if len(r) > 1}
            | {l + c + r[1:] for l, r in s if r for c in a}
            | {l + c + r for l, r in s for c in a}
        )

    safe = sorted(x for x, n in C.items() if n >= 6 and len(x) >= 4 and x not in tg and ed(x) & tg)
    print("targets", len(tg), "safe", len(safe))
    d = dict(
        w=w,
        p=p,
        r=r,
        t=t,
        st=[float(x) for x in Wt[-4:]],
        b=b0,
        mid=mid,
        T=T_,
        T2=T2,
        cap=CAP,
        k=K,
        safe=" ".join(safe),
        val=val,
        n=[int(sum(", 1, [" in l[:40] for l in tr)), int(sum(", 0, [" in l[:40] for l in tr))],
    )
    json.dump(d, open(O + "slop.json", "w"), separators=(",", ":"), ensure_ascii=False)
    print("KB", len(json.dumps(d, separators=(",", ":"))) // 1024, d["n"])
    with open(ROOT + "out/tasteless-slop-indicators.csv", "w", newline="") as f:
        c = csv.writer(f)
        c.writerow(["type", "indicator", "forms", "weight (+ slop, - human)", "pct_ai_songs", "pct_human_songs"])
        for a in w:
            c.writerow(["word", a[0], " ".join(a[1]), a[2] / 100, a[3], a[4]])
        for a in p:
            c.writerow(["phrase", a[0], "", a[1] / 100, a[2], a[3]])
        for a in r:
            c.writerow(["rhyme", a[0], "", a[1] / 100, a[2], a[3]])
        for a in t:
            c.writerow(["turn", a[0], "", a[2] / 100, a[3], a[4]])
    te = [l for l in open(S + "slop/corpus.jsonl") if l.startswith('["test"')]
    random.seed(8)
    te = random.sample(te, 400)
    o = []
    from tasteless.slop.evaluate import parts

    for l in te:
        x = json.loads(l)
        if wins(x[3]) and sum(len(set(a.split())) for a in set(x[3])) >= 60:
            o.append(dict(t="\n".join(x[3]), s=float(pc([sc(parts(x[3], False))])[0]), y=x[2]))
    json.dump(o, open(O + "par2.json", "w"))
    g = {k: round(float((pc(G["atk", k]) >= 50).mean() * 100)) for k in ("none(no stanza)", "append", "swearpile", "interleave", "word_per_line", "swap10")}
    n = len(G["atk", "append"])
    g["none"] = g.pop("none(no stanza)")
    json.dump(dict(songs=n, **g), open(O + "attacks.json", "w"))
    print(n, g)
