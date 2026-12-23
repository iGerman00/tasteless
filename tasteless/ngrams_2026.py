"""Compare word sequences between 2024, 2026 and human lyrics."""

from tasteless.paths import ROOT
import pickle
import collections
import json
import math
import re
import random

O = ROOT + "out/"
A = pickle.load(open(O + "r_ai.pkl", "rb"))
random.seed(1)


def m(x):
    return x["m"] or ""


G = {
    "s24": [x for x in A if x["src"].startswith("suno") and "2024-07" <= m(x) <= "2024-12"],
    "s26": [x for x in A if x["src"] == "suno_web" and m(x) >= "2026-04"],
    "s55": [x for x in A if x["src"] == "suno_web" and x["model"] == "v5.5"],
    "udio": [x for x in A if x["src"] == "udio"],
    "ar26": [x for x in A if x["src"] == "arena" and m(x) >= "2026-02"],
    "riff": [x for x in A if x["src"] == "riffusion"],
}
H = pickle.load(open(O + "r_hum.pkl", "rb"))
G["hum"] = random.sample([x for x in H if (x["src"] == "genius" and m(x) <= "2021") or x["m"] == "2022-11"], 24000)
del H
N = {k: len(v) for k, v in G.items()}
print(N)


def ng(x):
    w = 0
    o = set()
    for l in x["lines"]:
        t = l.split()
        w += len(t)
        for n in (1, 2, 3, 4):
            for i in range(len(t) - n + 1):
                o.add(" ".join(t[i : i + n]))
        if w >= 150:
            break
    return o


C = {k: collections.Counter(g for x in v for g in ng(x)) for k, v in G.items()}
p = lambda k, g: 100 * C[k][g] / N[k]
r = lambda k, g: ((C[k][g] + 0.5) / N[k]) / ((C["hum"][g] + 0.5) / N["hum"])


def out(gs, t, n):
    print("\n##", t)
    print(" | ".join(f"{g} {p('s26', g):.1f}/{p('s24', g):.1f}/{p('hum', g):.2f}" for g in gs[:n]))


U = [g for g, c in C["s26"].items() if c / N["s26"] >= 0.008]
for n, k in ((1, 150), (2, 90), (3, 80), (4, 40)):
    u = [g for g in U if len(g.split()) == n and r("s26", g) >= 3.5]
    out(sorted([g for g in u if p("s26", g) > 1.35 * p("s24", g)], key=lambda g: -r("s26", g) * math.sqrt(p("s26", g))), f"{n}gram RISING 26/24/hum", k)
    out(sorted(u, key=lambda g: -p("s26", g) * math.log(r("s26", g))), f"{n}gram STILL overused 2026", 45)
d = [g for g, c in C["s24"].items() if c / N["s24"] >= 0.03 and " " not in g and r("s24", g) >= 4]
out(sorted(d, key=lambda g: p("s26", g) / p("s24", g)), "FALLING", 60)
print(
    "\n## ARENA 2026 LM",
    " | ".join(
        f"{g} {p('ar26', g):.1f}/{p('hum', g):.2f}"
        for g in sorted([g for g, c in C["ar26"].items() if c >= 14 and r("ar26", g) >= 5], key=lambda g: -p("ar26", g) * math.log(r("ar26", g)))[:110]
    ),
)
print(
    "\n## UDIO",
    " | ".join(
        f"{g} {p('udio', g):.1f}/{p('hum', g):.2f}"
        for g in sorted([g for g, c in C["udio"].items() if c / N["udio"] >= 0.02 and r("udio", g) >= 4], key=lambda g: -p("udio", g) * math.log(r("udio", g)))[
            :60
        ]
    ),
)
pickle.dump((C, N), open(O + "new.pkl", "wb"))
