"""Words over-used in Suno-written lyrics, and human words Suno avoids."""

from tasteless.paths import ROOT
from tasteless.corpus_tools import *
import csv

sets = {k: [set(s["w"]) for s in v] for k, v in C.items()}
r, cnt = table(sets, 0.0025, 2.5)
nt = {k: collections.Counter(x for s, z in zip(v, sets[k]) for x in z - set(toks(s["title"]))) for k, v in C.items()}
descw = [set(toks(s["desc"])) for s in C["ai"]]
unp = collections.Counter(x for z, d in zip(sets["ai"], descw) for x in z if x not in d)
bb = [
    set(x["Lyrics"].lower().split())
    for x in csv.DictReader(open(ROOT + "human/billboard.csv", encoding="utf-8", errors="replace"))
    if x["Lyrics"] and len(x["Lyrics"].split()) > 50
]
bc = collections.Counter(x for z in bb for x in z)
rows = []
for f, a, h, u, x in r:
    xt = ((nt["ai"][f] + 0.5) / N["ai"]) / ((nt["human"][f] + 0.5) / N["human"])
    rows.append(dict(w=f, ai=a, human=h, user=u, ratio=x, ratio_nt=xt, unprompted=unp[f] / cnt["ai"][f], bb=100 * bc[f] / len(bb)))
json.dump(rows, open(OUT + "words.json", "w"))
print(
    "n words ratio>=3",
    sum(x["ratio"] >= 3 for x in rows),
    ">=5",
    sum(x["ratio"] >= 5 for x in rows),
    ">=10",
    sum(x["ratio"] >= 10 for x in rows),
    "survive title-excl>=3",
    sum(x["ratio"] >= 3 and x["ratio_nt"] >= 3 for x in rows),
    "billboard songs",
    len(bb),
)
print("TOP by ratio")
print(" ".join(f"{x['w']}({x['ai']:.1f}/{x['human']:.2f})" for x in rows[:170]))
print("TOP by prevalence, ratio>=3")
print(
    " ".join(f"{x['w']}({x['ai']:.1f}%,x{x['ratio']:.1f},unp{x['unprompted'] * 100:.0f})" for x in sorted(rows, key=lambda x: -x["ai"]) if x["ratio"] >= 3)[
        :6000
    ]
)
for w in "shadows whispers whisper plays static digital neon echoes echo dance".split():
    print(w, *[round(100 * cnt[k][w] / N[k], 2) for k in cnt], "bb", round(100 * bc[w] / len(bb), 2))
miss = sorted(
    ((w, 100 * n / N["human"], 100 * cnt["ai"][w] / N["ai"]) for w, n in cnt["human"].items() if n / N["human"] > 0.03),
    key=lambda x: (x[2] + 0.02) / (x[1] + 0.02),
)
json.dump(miss[:300], open(OUT + "missing.json", "w"))
print("MISSING", " ".join(f"{w}({h:.1f}/{a:.1f})" for w, h, a in miss[:90]))
