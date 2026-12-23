"""2026 phrases and turns of phrase."""

from tasteless.scoring import *
import math
import pickle


def cut(x):
    o = []
    n = 0
    for l in x["lines"]:
        o.append(l)
        n += l.count(" ") + 1
        if n >= 150:
            break
    return o


R = {
    "whole room/world/town": r"\bwhole (?:damn )?(?:room|world|town|street|crowd|city|house|place|sky|night|block|floor)\b",
    "my name in your mouth": r"\b(?:my|your|his|her) name (?:in|on|off|like|from|down) ",
    "say my name": r"\bsay (?:my|your) name\b",
    "household props": r"\b(?:by|on|in|at|down) the (?:door|sink|table|counter|hallway|kitchen|chair|floor|porch|couch|stairs|shelf|stove|fridge|windowsill|doorway|dashboard)\b",
    "X full of Y": r"\b(?:pocket|pockets|mouth|chest|hands|heart|head|lungs|suitcase|room|house) full of\b",
    "still here/standing": r"\bstill (?:here|standing|breathing|burning|alive)\b",
    "I kept/still keep the": r"\bi (?:still )?(?:kept|keep) (?:the|your|a|my|that)\b",
    "learned to/taught me": r"\b(?:learn(?:ed)? (?:how )?to|taught me)\b",
    "like a prayer/secret/promise": r"\blike an? (?:prayer|secret|promise|confession|hymn|sermon|scar|bruise|wound|ghost|warning|psalm|dare)\b",
    "every scar/mile/crack": r"\bevery (?:scar|mile|crack|bruise|road|promise|heartbeat|breath|step|storm|tear|smile|word)\b",
    "not X but/just Y": r"\b(?:not|aint|isnt) (?:a|the|just)? ?\w+ (?:its|but|just)\b",
    "dont need X just Y": r"\bdont (?:need|want) (?:a |the |no |your )?\w+(?: \w+)?(?: i)? (?:just|only)\b|\bi dont need (?:perfect|forever|much)\b",
    "one X at a time": r"\bone \w+ at a time\b",
    "small/quiet things": r"\b(?:quiet|small|little) (?:things?|hours?|ways?|moments?|miracles?|kind|light|room)\b",
    "let the X Y": r"\blet the \w+ \w+",
    "dust/rust on": r"\b(?:dust|rust|mud|salt|ash|blood|dirt|rain) (?:on|in) (?:my|the|your)\b",
    "laugh as thing": r"\byour laugh\b",
    "shadows dance/play/creep": r"\bshadows? (?:dance|play|creep|fall|whisper|sway)\w*\b",
    "echoes of": r"\bechoes? (?:of|in|through)\b",
    "whispers in/of": r"\bwhispers? (?:in|of|through)\b",
    "where X collide/meet": r"\bwhere (?:the )?\w+ (?:collide|meet|play|dwell|roam|hide|creep)s?\b",
}
R = {k: re.compile(v) for k, v in R.items()}
A = pickle.load(open(O + "r_ai.pkl", "rb"))
G = {
    "s24": [x for x in A if x["src"].startswith("suno") and "2024-07" <= x["m"] <= "2024-12"],
    "s26": [x for x in A if x["src"] == "suno_web" and x["m"] >= "2026-04"],
    "udio": [x for x in A if x["src"] == "udio"],
}
H = pickle.load(open(O + "r_hum.pkl", "rb"))
Hu = [x for x in H if x["src"] == "lrclib" or x["m"] <= "2021"]
random.seed(2)
G["hum"] = random.sample(Hu, 24000)
res = {}
for k, v in G.items():
    c = [cut(x) for x in v]
    for n, r in R.items():
        res.setdefault(n, {})[k] = round(100 * sum(any(r.search(l) for l in z) for z in c) / len(c), 2)
for n, d in sorted(res.items(), key=lambda x: -x[1]["s26"] / (x[1]["hum"] + 0.05)):
    print(n, d)
json.dump(res, open(O + "turns26.json", "w"))
hl = collections.Counter(l for x in Hu for l in set(x["lines"]))
T = json.load(open(DS + "web.json"))
d = collections.defaultdict(set)
for x in T:
    if x["created_at"] >= "2026" and x["lyrics"]:
        for l in set(re.sub(r"\[[^\]]*\]", "", x["lyrics"]).split("\n")):
            t = toks(l)
            if 4 <= len(t) <= 9:
                d[" ".join(t)].add(x["creator"])
print("human songs checked", len(Hu))
z = [(l, len(u), hl[l]) for l, u in d.items() if len(u) >= 9 and hl[l] <= 1]
z.sort(key=lambda x: -x[1])
print(" | ".join(f"{l} {n}/{h}" for l, n, h in z[:170]))
C, Nn = pickle.load(open(O + "new.pkl", "rb"))
r = lambda g: ((C["s26"][g] + 0.5) / Nn["s26"]) / ((C["hum"][g] + 0.5) / Nn["hum"])
P = [g for g, c in C["s26"].items() if " " in g and c / Nn["s26"] >= 0.0025 and r(g) >= 7 and c / Nn["s26"] > 1.4 * C["s24"][g] / Nn["s24"]]
P.sort(key=lambda g: -C["s26"][g] * math.log(r(g))) if 0 else P.sort(key=lambda g: -C["s26"][g] / Nn["s26"] * min(r(g), 60) ** 0.5)
print(len(P), " | ".join(f"{g} {100 * C['s26'][g] / Nn['s26']:.1f}x{r(g):.0f}" for g in P[:230]))
json.dump(
    [
        dict(
            p=g, ai=round(100 * C["s26"][g] / Nn["s26"], 2), b=round(100 * C["s24"][g] / Nn["s24"], 2), h=round(100 * C["hum"][g] / Nn["hum"], 3), x=round(r(g))
        )
        for g in P
    ],
    open(O + "ph26.json", "w"),
)
