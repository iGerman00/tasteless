"""Sentence moulds that get refilled with different nouns."""

from tasteless.corpus_tools import *

F = set(
    "the a an and or but nor of to in on at by for with without from into through under over above below beneath between beyond behind where when while as like than then so if not no never every each all just only i you he she it we they me him her us them my your his our their its is are was were be been am will would can could cant wont dont aint isnt arent im youre were theyre ive weve its thats theres this that these those here there what who how why until till now still up down out off away together forever".split()
)


def skel(s):
    o = set()
    for l in s["lines"]:
        t = toks(l)
        if 3 <= len(t) <= 10:
            k = " ".join(x if x in F else "_" for x in t)
            if 1 <= k.count("_") and k.count("_") < len(t):
                o.add(k)
    return o


sets = {k: [skel(s) for s in v] for k, v in C.items()}
r, cnt = table(sets, 0.004, 2.5)
json.dump(r, open(OUT + "skel.json", "w"))
print("SKEL", len(r))
show(r, 70, key=lambda x: -x[1] * math.log(x[4]))
R = {  # hand-named turns, tested not assumed
    "in the X of the Y": r"\bin the \w+ of (?:the|a|my|your|our)\b",
    "X in the Y (line = noun in the noun)": r"^\w+ in the \w+$",
    "where X meet(s)/collide": r"\bwhere (?:the )?\w+ (?:\w+ )?(?:meets?|collides?|dwells?|lies?|sleeps?|roams?|blooms?|grows?)\b",
    "like a X in the Y": r"\blike an? \w+ in (?:the|a)\b",
    "not just X": r"\bnot just\b|\bmore than just\b|\bisnt just\b",
    "no X no Y": r"\bno \w+(?: \w+)? no \w+",
    "with every X": r"\b(?:with|in) every \w+",
    "every X a Y": r"\bevery \w+ (?:is )?an? \w+",
    "through the X and the Y": r"\bthrough (?:the )?\w+ and (?:the )?\w+",
    "X and Y intertwine/collide/align": r"\b(?:intertwined?|collided?|align(?:ed)?|entwined?|unite[ds]?|ignite[ds]?)\b",
    "from the X to the Y": r"\bfrom (?:the )?\w+ to (?:the )?\w+",
    "-ing fragment opens line": r"^\w{2,}ing\b",
    "we rise / we stand / well rise": r"\b(?:we|well|ill|i) (?:will )?(?:rise|stand tall|shine|soar|ignite)\b",
    "possessive abstraction (heart's/night's/city's X)": r"\b(?:hearts|nights|citys|loves|moons|lifes|suns|souls|worlds|deaths|natures|winters|times|dreams|oceans) (?:embrace|glow|light|song|call|beat|desire|gaze|kiss|breath|cold|sweet|gentle|delight|flow|domain|dance|refrain|tune|heart|grace|might|hum|pulse|sigh)\b",
    "X plays (shadows play, melody plays)": r"\b(?:shadows?|music|melody|melodies|memories|radio|song|guitars?|bass|light|lights|children|sunlight) plays?\b",
    "body as weather/fire (heart on fire, soul ablaze)": r"\b(?:hearts?|souls?|minds?|eyes) (?:on fire|ablaze|aflame|ignites?|burns?|aglow|alight)\b",
    "dance as metaphor (X dance)": r"\b(?:shadows?|stars?|lights?|flames?|leaves|fireflies|moonlight|waves|dreams|whispers|raindrops|neon) (?:dance[ds]?|dancing)\b",
    "in the X we Y": r"^in (?:the|this|a) \w+ (?:we|i|you)\b",
}
RX = {k: re.compile(v) for k, v in R.items()}


def tr(s):
    L = [" ".join(toks(l)) for l in s["lines"] if l]
    return {k for k, x in RX.items() if any(x.search(l) for l in L)}


sets = {k: [tr(s) for s in v] for k, v in C.items()}
r, c = table(sets, 0, 0)
json.dump(r, open(OUT + "turns.json", "w"))
print("TURNS")
show(r, 40)
