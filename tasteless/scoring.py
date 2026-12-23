"""The red card rule: load the lists, clean lyrics, count cliches."""

from tasteless.paths import ROOT
import re
import json
import collections
import glob
import random

S = ROOT
O = S + "out/"
DS = S + "ds/"
W = re.compile(r"[a-z]+")
norm = lambda s: re.sub(r"['’‘]", "", s.lower())
toks = lambda l: W.findall(norm(l))
STOP = set(
    "the a an and of to in i you me my your we is it on for with that be are im its this no not but so all like just from when what can will do dont youre".split()
)
PG = json.load(open(O + "page.json"))
F = {f: w["w"] for w in PG["words"] for f in w["forms"]}
PH = {tuple(p["p"].split()) for p in PG["phrases"][:260]}
PN = sorted({len(p) for p in PH})
RH = {r["p"] for r in PG["rhymes"]}


def parse(t):
    if not t or len(t) < 250:
        return None
    t = t[:9000]
    if "Ã" in t or "â\x80" in t:
        try:
            t = t.encode("latin1").decode("utf8")
        except Exception:
            pass
    L = []
    for l in t.replace("\r", "").split("\n"):
        l = re.sub(r"\[[^\]]*\]", "", l).strip()
        L.append(l)
    T = [toks(l) for l in L]
    w = [x for l in T for x in l]
    n = sum(map(bool, T))
    J = "".join(L)
    if len(w) < 100 or len(w) > 1500 or n < 8 or len(w) / n > 16 or len(J) < 200:
        return None
    if sum(x in STOP for x in w) / len(w) < 0.15 or sum(map(str.isascii, J)) / len(J) < 0.96:
        return None
    f = len({F[x] for x in w[:150] if x in F})
    c = 0
    st = []
    E = []
    for q in T + [[]]:
        if q:
            c += 1
            E.append(q[-1])
        elif c:
            st.append(c)
            c = 0
    ph = {g for q in T for n in PN for i in range(len(q) - n + 1) if (g := tuple(q[i : i + n])) in PH}
    rh = sum(" / ".join(sorted((E[i], E[i + d]))) in RH for i in range(len(E)) for d in (1, 2) if i + d < len(E))
    return dict(f=f, w=w[:400], four=len(st) > 2 and all(x == 4 for x in st), ph=len(ph), rh=rh, key=" ".join(w[:25]), lines=[" ".join(q) for q in T if q][:60])
