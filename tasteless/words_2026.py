"""Words that rose between late 2024 and mid-2026."""

from tasteless.scoring import *
import pickle


def genre(t):
    t = (t or "").lower()
    for g, k in (
        ("rap", r"\brap|hip.?hop|trap\b|drill|grime|phonk"),
        ("country", r"country|bluegrass|americana|folk|blues"),
        ("rb", r"r&b|rnb|soul|funk|gospel|motown"),
        ("rock", r"rock|metal|punk|grunge|emo\b|core\b"),
    ):
        if re.search(k, t):
            return g
    return "pop"


cap = {}
for x in json.load(open(DS + "web.json")):
    if x["created_at"] >= "2026-04" and x["lyrics"]:
        w = toks(re.sub(r"\[[^\]]*\]", "", x["lyrics"][:900]))
        cap[" ".join(w[:25])] = genre(x["caption"])
A = pickle.load(open(O + "r_ai.pkl", "rb"))
random.seed(1)
s26 = [x for x in A if x["src"] == "suno_web" and x["m"] >= "2026-04"]
s24 = [x for x in A if x["src"].startswith("suno") and "2024-07" <= x["m"] <= "2024-12"]
for x in s26:
    x["g"] = cap.get(x["key"], "pop")
H = pickle.load(open(O + "r_hum.pkl", "rb"))
hum = random.sample([x for x in H if (x["src"] == "genius" and x["m"] <= "2021") or x["m"] == "2022-11"], 40000)
del H
print(collections.Counter(x["g"] for x in s26))
V = collections.Counter(w for v in (s26, s24, hum) for x in v for w in set(x["w"][:150]))


def base(w):
    c = []
    if w in ("chains", "stories", "clothes"):
        return w
    for suf, rep in (("ies", "y"), ("es", "e"), ("es", ""), ("s", ""), ("ied", "y"), ("ed", "e"), ("ed", ""), ("ing", "e"), ("ing", ""), ("in", "")):
        if w.endswith(suf) and len(w) - len(suf) >= (4 if suf == "in" else 3) and not w.endswith("ss"):
            b = w[: -len(suf)] + rep
            c.append(b)
            if suf in ("ed", "ing") and len(b) > 3 and b[-1] == b[-2]:
                c.append(b[:-1])
    c = [b for b in c if V[b] >= max(20, V[w] * 0.05)]
    return max(c, key=lambda b: V[b]) if c else w


B = {w: base(w) for w in V}
B = {w: B.get(b, b) for w, b in B.items()}
fs = lambda x: {B[w] for w in x["w"][:150]}
for v in (s26, s24, hum):
    for x in v:
        x["fs"] = fs(x)
        x["tr"] = random.random() < 0.5


def df(v):
    c = collections.Counter(f for x in v for f in x["fs"])
    n = len(v)
    return lambda f: (c[f] + 0.5) / n, c


def pick(tr):
    a = [x for x in s26 if not tr or x["tr"]]
    h = [x for x in hum if not tr or x["tr"]]
    pa, ca = df(a)
    ph, _ = df(h)
    p4, _ = df(s24)
    G = {g: df([x for x in a if x["g"] == g])[0] for g in ("rap", "country", "rb", "rock", "pop")}
    nc = df([x for x in a if x["g"] != "country"])[0]
    return [
        (f, 100 * pa(f), 100 * p4(f), 100 * ph(f), pa(f) / ph(f), min(g(f) / ph(f) for g in G.values()), nc(f) / ph(f))
        for f, c in ca.items()
        if pa(f) >= 0.007 and pa(f) / ph(f) >= 2.7 and min(g(f) / ph(f) for g in G.values()) >= 1.4 and nc(f) / ph(f) >= 2.3 and pa(f) >= 1.3 * p4(f)
    ]


CUL = set("pre chorus vocal title final riff synth intro verse outro bridge drop".split())
new = [x for x in pick(False) if x[0] not in CUL]
new.sort(key=lambda x: -x[1])
print(len(new), " ".join(f"{f}:{a:.1f}/{b:.1f}/{h:.1f}" for f, a, b, h, *_ in new))
ntr = {x[0] for x in pick(True)} - CUL
old = {F[f] for f in F}


def sc(v, S, te=True):
    return [len({F[w] for w in x["w"][:150] if w in F} | {"*" + f for f in x["fs"] & S if f not in F}) for x in v if not te or not x["tr"]]


def scn(v, S):
    return [len({f for f in x["fs"] & S}) for x in v if not x["tr"]]


for nm, fn in (("old+new", sc), ("new only", scn)):
    for k, v in (
        ("hum", hum),
        ("s24", s24),
        ("s26", s26),
        ("v5.5", [x for x in s26 if x["model"] == "v5.5"]),
        ("v5", [x for x in s26 if x["model"] == "v5"]),
        ("v4.5-all", [x for x in s26 if x["model"] == "v4.5-all"]),
    ):
        c = fn(v, ntr)
        print(nm, k, {t: round(100 * sum(y >= t for y in c) / len(c), 1) for t in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12)})
inv = collections.defaultdict(list)
for w, b in B.items():
    if V[w] >= 6:
        inv[b].append(w)
json.dump(
    [dict(w=f, forms=sorted(set(inv[f]) | {f}), ai=round(a, 1), b=round(b, 1), h=round(h, 2), x=round(r, 1), both=f in F) for f, a, b, h, r, *_ in new],
    open(O + "new26.json", "w"),
)
pb, _ = df(s26)
p4, _ = df(s24)
ph, _ = df(hum)
track = {
    f: [round(100 * q(f), 1) for q in (p4, pb, ph)]
    for f in "shadow whisper echo neon dream dance endless laughter chaos secret quiet boot coffee room scar dust porch kitchen hallway grin kept borrow fold static hum name chest hold every whole".split()
}
json.dump(track, open(O + "track.json", "w"))
print("TRACK", track)
pickle.dump(dict(B=B), open(O + "B26.pkl", "wb"))
