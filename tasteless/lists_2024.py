"""Write the final 2024 lists. CULL holds the words removed by hand."""

from tasteless.paths import ROOT
from tasteless.corpus_tools import *
from tasteless import families_2024 as fam
import random
import csv
import statistics as S

CULL = set(
    "paw fur feline whisker purr tail bark claw pumpkin snowflake furry snack coffee barn neighbor twitch chat slice fleet market boot toast delay lab outro cha spine tape fang coin math note cheer flavor spice frost brew feast crew engine jungle forest corner loop playground field stall layer mix map".split()
)
TH = {
    "Night & glow": "shadow glow skies midnight moonlight dawn twilight moonlit haze gleam golden starry starlit dusk gloom sunrise dim bright beam mist crimson hue flicker shimmer glimmer aglow glisten glint twinkle darkest darkened nighttime firefly lantern beacon brighter blaze ablaze glare fiery spark gray smoky eerie ghostly flare",
    "Whispers & echoes": "whisper echo silent silence secret laughter scream loud cries roar hum howl thunder hush chant sigh louder untold unsaid unseen hidden stillness quiet murmur creak chime growl rustle serenade lullaby hymn refrain chord",
    "Neon & machines": "neon digital electric pixel pixelated code binary circuit data virtual cyber sync glitch screen byte wire tech algorithm synthetic silicon matrix static steel iron laser urban concrete alley alleyway click core gear grit grime",
    "Rhythm & motion": "dance beat rhythm flow sway spin twirl rise chase soar flight step race twist glide pulse heartbeat symphony melody tune harmony bassline ballet trance swirl vibe pound thump stomp strut stride leap dive snare strum buzz surge swagger tap groove weave parade",
    "Epic & battle": "battle warrior legend legacy hero victory conquer throne reign courage brave fierce bold fate quest journey ancient realm rage shield armor forge doom wrath tale lore myth fearless relentless unstoppable unleash defy ignite clash strength rebel battlefield guardian fortress champion villain might decree supreme anthem banner destiny adventure treasure castle",
    "Cosmic & abstract": "every endless dream moment chaos void cosmic cosmos galaxy infinite boundless timeless eternal spirit divine magic mystery mystic embrace grace pure solace serene unity joy delight harmony untamed wild unfold unfurl unbound reborn anew forevermore vast wisdom profound path maze labyrinth realm despair dread wisdom bittersweet joyful glee",
    "Tangled & broken": "shatter crumble fracture fragment tangle entwine intertwine collide align blend bind thread woven haunt ghost phantom veil shroud cloak disguise linger tremble fade creep lurk prowl chill carve etched seam mend unwind blur stark hollow vein bond unite",
}
fams = [o for o in json.load(open(OUT + "fam.json")) if o["gmin"] >= 2 and o["unp"] >= 85 and o["ai"] / (o["bb"] + 0.02) >= 3 and o["f"] not in CULL]
t = {w: k for k, v in TH.items() for w in v.split()}
inv = collections.defaultdict(list)
for w, b in fam.B.items():
    if fam.V[w] >= 12:
        inv[b].append(w)
words = [
    dict(
        w=o["f"],
        forms=sorted(set(inv[o["f"]]) | {o["f"]}),
        ai=round(o["ai"], 1),
        h=round(o["human"], 2),
        x=round(o["ratio"]),
        u=round(o["user"], 1),
        t=t.get(o["f"], "Everything else"),
    )
    for o in sorted(fams, key=lambda o: -o["ai"])
]
print("words", len(words), collections.Counter(w["t"] for w in words))
print("ELSE", [w["w"] for w in words if w["t"] == "Everything else"])
# phrases
FW = set(
    "the a an and or but of to in on at by for with from into i you he she it we they me him her us my your his our their its is are was were be im youre so not no this that all as".split()
)
P = [x for x in json.load(open(OUT + "phrases.json")) if x[4] >= 8 and x[1] >= 0.25 and sum(w not in FW for w in x[0].split()) >= 1]
P = [x for x in P if len(x[0].split()) >= 3 or (sum(w not in FW for w in x[0].split()) == 2)]
keep = []
for x in sorted(P, key=lambda x: -len(x[0].split())):
    if any(f" {x[0]} " in f" {y[0]} " and x[1] < 1.35 * y[1] for y in keep):
        continue
    if x[0].split()[-1] in ("the", "a", "of", "and", "so", "we", "i", "our", "my", "in", "where"):
        continue
    keep.append(x)
keep.sort(key=lambda x: -x[1] * math.log(x[4]))
ph = [dict(p=x[0], ai=round(x[1], 2), h=round(x[2], 3), x=round(x[4])) for x in keep]
print("phrases", len(ph), " | ".join(p["p"] for p in ph[:230]))
rh = [
    dict(p=x[0], ai=round(x[1], 2), h=round(x[2], 3), x=round(x[4]))
    for x in sorted(json.load(open(OUT + "rhymes.json")), key=lambda x: -x[1])
    if x[4] >= 8 and x[1] >= 0.4
]
print("rhymes", len(rh))
# rule test on held-out half
rng = random.Random(1)
half = {k: [rng.random() < 0.5 for _ in C[k]] for k in ("ai", "human")}


def df(k):
    I = [i for i in range(N[k]) if half[k][i]]
    return collections.Counter(x for i in I for x in fam.F[k][i]), len(I)


a, na = df("ai")
h, nh = df("human")
ship = {f for w in words for f in [w["w"]] if a[f] / na >= 0.005 and (a[f] / na) / ((h[f] + 0.5) / nh) >= 4}
f2 = {x: w["w"] for w in words for x in w["forms"]}
cnt = lambda w, sel: len({f2[x] for x in w[:150] if x in f2 and f2[x] in sel})
bb = [toks(x["Lyrics"]) for x in csv.DictReader(open(ROOT + "human/billboard.csv", encoding="utf-8", errors="replace")) if x["Lyrics"]]
T = {
    "ai": [s["w"] for s, z in zip(C["ai"], half["ai"]) if not z],
    "human": [s["w"] for s, z in zip(C["human"], half["human"]) if not z],
    "user": [s["w"] for s in C["user"]],
    "billboard": [x for x in bb if len(x) >= 60],
}
full = {w["w"] for w in words}
rule = {}
for k, v in T.items():
    c = [cnt(w, full) for w in v]
    rule[k] = dict(
        n=len(c),
        med=S.median(c),
        hist=[round(100 * sum((x == i if i < 25 else x >= 25) for x in c) / len(c), 2) for i in range(26)],
        **{f"ge{m}": round(100 * sum(x >= m for x in c) / len(c), 1) for m in (3, 4, 5, 6, 8, 10)},
    )
    print(
        k,
        {a: b for a, b in rule[k].items() if a != "hist"},
        "train-selected-only ge5/ge8",
        [round(100 * sum(cnt(w, ship) >= m for w in v) / len(v), 1) for m in (5, 8)],
    )
miss = [dict(w=w, h=round(h, 1), a=round(a, 1)) for w, h, a in json.load(open(OUT + "missing.json")) if w != "x"][:60]
json.dump(dict(words=words, phrases=ph[:260], rhymes=rh, rule=rule, miss=miss), open(OUT + "page.json", "w"), separators=(",", ":"))
