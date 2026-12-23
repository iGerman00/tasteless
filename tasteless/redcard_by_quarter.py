"""Trim the 2026 list by hand (CUL) and compute red card rates by platform, model and quarter."""

from tasteless.scoring import *
import pickle

CUL = set("male female tempo version measure chip drum bass guitar piano tap note drew hand bassline screen rail".split())
new = [w for w in json.load(open(O + "new26.json")) if w["w"] not in CUL]
NF = {f: w["w"] for w in new for f in w["forms"]}


def sc(w):
    w = w[:150]
    o = {F[x] for x in w if x in F}
    n = {"2:" + NF[x] for x in w if x in NF and x not in F}
    n2 = {NF[x] for x in w if x in NF}
    return len(o), len(o | n), len(n2)


A = pickle.load(open(O + "r_ai.pkl", "rb"))
res = {}


def q(m):
    return f"{m[:4]}Q{(int(m[5:7]) - 1) // 3 + 1}"


def agg(name, g, out=res):
    if len(g) < 100:
        return
    s = [sc(x["w"] if isinstance(x, dict) else x) for x in g]
    n = len(s)
    out[name] = dict(
        n=n,
        old=round(100 * sum(a >= 8 for a, b, c in s) / n, 1),
        red=round(100 * sum(b >= 10 for a, b, c in s) / n, 1),
        yel=round(100 * sum(b >= 7 for a, b, c in s) / n, 1),
        new5=round(100 * sum(c >= 5 for a, b, c in s) / n, 1),
        medo=sorted(a for a, b, c in s)[n // 2],
        medn=sorted(c for a, b, c in s)[n // 2],
        four=round(100 * sum(x["four"] for x in g) / n, 1) if isinstance(g[0], dict) else None,
    )
    print(name, out[name])


G = collections.defaultdict(list)
for x in A:
    if not x["m"]:
        continue
    if x["src"] == "arena":
        G["arena", x["m"][:4] + ("H1" if x["m"][5:] < "07" else "H2")].append(x)
        continue
    G[x["src"], q(x["m"])].append(x)
    G["all_" + x["src"], "all"].append(x)
    if x["src"].startswith("suno") and x["model"]:
        G["model", x["model"]].append(x)
    if x["src"].startswith("suno"):
        G["suno", q(x["m"])].append(x)
for k in sorted(G):
    agg(" ".join(k), G[k])
H = pickle.load(open(O + "r_hum.pkl", "rb"))
G = collections.defaultdict(list)
for x in H:
    if x["src"] == "genius" and x["m"] >= "1960":
        G["genius", x["m"] if x["m"] >= "2010" else x["m"][:3] + "0s"].append(x)
    if x["src"] == "genius" and x["m"] <= "2021":
        G["genius", "<=2021"].append(x)
    if x["src"] == "lrclib":
        G["lrclib", x["m"]].append(x)
del H
for k in sorted(G):
    agg(" ".join(k), G[k])
C = pickle.load(open(O + "corp.pkl", "rb"))
agg("SUNO-AI 2024 lyrics", [s["w"] for s in C["ai"] if len(s["w"]) >= 100])
agg("matched human", [s["w"] for s in C["human"] if len(s["w"]) >= 100])
json.dump(res, open(O + "time.json", "w"))
json.dump(new, open(O + "new26f.json", "w"))
print(len(new), "new words;", sum(not w["both"] for w in new), "not in old")
