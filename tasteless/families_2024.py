"""Group word forms into families (shadow, shadows) and keep those over-used in every genre."""

from tasteless.paths import ROOT
from tasteless.corpus_tools import *
import csv

V = collections.Counter(w for v in C.values() for s in v for w in set(s["w"]))


def base(w):
    c = []
    for suf, rep in (
        ("ies", "y"),
        ("es", "e"),
        ("es", ""),
        ("s", ""),
        ("ied", "y"),
        ("ed", "e"),
        ("ed", ""),
        ("ing", "e"),
        ("ing", ""),
        ("in", ""),
        ("in", "e"),
    ):
        if (
            w not in ("chain", "chains", "spines", "tapes", "clothes", "stories")
            and w.endswith(suf)
            and len(w) - len(suf) >= (4 if suf == "in" else 3)
            and not w.endswith("ss")
        ):
            b = w[: -len(suf)] + rep
            c.append(b)
            if suf in ("ed", "ing") and len(b) > 3 and b[-1] == b[-2:-1]:
                c.append(b[:-1])
    c = [b for b in c if V[b] >= max(20, V[w] * 0.05)]
    return max(c, key=lambda b: V[b]) if c else w


B = {w: base(w) for w in V}
B = {w: B.get(b, b) for w, b in B.items()}
F = {k: [{B[w] for w in s["w"]} for s in v] for k, v in C.items()}
if __name__ == "__main__":
    r, cnt = table(F, 0.006, 4)
    G = ["pop", "rock", "rap", "country", "rb"]
    idx = {k: {g: [i for i, s in enumerate(C[k]) if s["genre"] == g] for g in G} for k in ("ai", "human")}
    gc = {k: {g: collections.Counter(x for i in idx[k][g] for x in F[k][i]) for g in G} for k in idx}
    bb = [toks(x["Lyrics"])[:150] for x in csv.DictReader(open(ROOT + "human/billboard.csv", encoding="utf-8", errors="replace")) if x["Lyrics"]]
    bb = [{B.get(w, w) for w in x} for x in bb if len(x) >= 60]
    bc = collections.Counter(x for z in bb for x in z)
    D = [{B.get(w, w) for w in toks(s["desc"])} for s in C["ai"]]
    un = collections.Counter(x for z, d in zip(F["ai"], D) for x in z - d)
    mem = collections.defaultdict(list)
    wa = collections.Counter(w for s in C["ai"] for w in set(s["w"]))
    for w, n in wa.most_common():
        if n >= 12:
            mem[B[w]].append(w)
    out = []
    for f, a, h, u, x in r:
        gr = {g: ((gc["ai"][g][f] + 0.5) / len(idx["ai"][g])) / ((gc["human"][g][f] + 0.5) / len(idx["human"][g])) for g in G}
        b = 100 * bc[f] / len(bb)
        out.append(dict(f=f, forms=mem[f], ai=a, human=h, user=u, ratio=x, bb=b, unp=100 * un[f] / cnt["ai"][f], gmin=min(gr.values()), g=gr))
    json.dump(out, open(OUT + "fam.json", "w"))
    k = [o for o in out if o["gmin"] >= 2 and o["unp"] >= 85 and o["ai"] / (o["bb"] + 0.02) >= 3]
    print(len(out), len(k))
    print(" ".join(f"{o['f']}[{'|'.join(o['forms'][1:4])}]{o['ai']:.1f}/{o['human']:.2f}" for o in sorted(k, key=lambda o: -o["ai"])))
    print("DROPPED", " ".join(f"{o['f']}({o['unp']:.0f},{o['gmin']:.1f})" for o in out if o not in k))
