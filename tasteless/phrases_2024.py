"""Phrases of 2 to 5 words over-used in Suno-written lyrics."""

from tasteless.corpus_tools import *


def grams(s):
    o = set()
    for l in s["lines"]:
        t = toks(l)
        for n in (2, 3, 4, 5):
            for i in range(len(t) - n + 1):
                o.add(" ".join(t[i : i + n]))
    return o


sets = {k: [grams(s) for s in v] for k, v in C.items()}
r, cnt = table(sets, 0.002, 4)
json.dump(r, open(OUT + "phrases.json", "w"))
for n in (2, 3, 4, 5):
    q = [x for x in r if x[0].count(" ") == n - 1]
    print("##", n, len(q))
    show(q, 45 if n > 2 else 70, key=lambda x: -x[1] * math.log(x[4]))
