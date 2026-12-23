"""Shared helpers for the 2024 corpus."""

from tasteless.paths import ROOT
import pickle
import re
import collections
import json
import math

C = pickle.load(open(ROOT + "out/corp.pkl", "rb"))
OUT = ROOT + "out/"
W = re.compile(r"[a-z]+(?:'[a-z]+)*")
norm = lambda s: s.lower().replace("’", "").replace("'", "").replace("‘", "")
toks = lambda l: W.findall(norm(l))
N = {k: len(v) for k, v in C.items()}


def table(sets, mn=0.003, rmin=3, extra=None):
    """sets: corpus->list of set per song. returns rows feature, pct ai, human, user, ratio"""
    cnt = {k: collections.Counter(x for s in v for x in s) for k, v in sets.items()}
    r = []
    for f, n in cnt["ai"].items():
        if n / N["ai"] < mn:
            continue
        h = cnt["human"][f]
        ratio = ((n + 0.5) / N["ai"]) / ((h + 0.5) / N["human"])
        if ratio >= rmin:
            r.append((f, 100 * n / N["ai"], 100 * h / N["human"], 100 * cnt["user"][f] / N["user"], ratio))
    return sorted(r, key=lambda x: -x[4]), cnt


def show(r, n, key=None):
    for x in (sorted(r, key=key) if key else r)[:n]:
        print(f"{x[0]!s:<38}{x[1]:6.2f}% {x[2]:6.3f}% u{x[3]:6.2f}% x{x[4]:.0f}")
