"""Write docs/data.js, which the page reads, and data/tasteless-red-flags.csv from results/. Needs no downloads."""

import csv
import hashlib
import json
import re
from pathlib import Path

UPDATED = "23 December 2026"  # when the slop model was last trained
REPO = Path(__file__).resolve().parent.parent

# Music terms that leak in from prompts and section labels.
MUSIC_TERMS = set(
    "chorus vocal vocals verse intro outro bridge guitar bass bassline synth drum drums piano solo riff instrumental tempo "
    "acoustic electric sub title fade beat drop strings male female version".split()
)
# Lines left off the hero card because they repeat another line, or because humans use them too.
SKIPPED_LINES = {
    "your phone face down",
    "i dont need permission",
    "i dont need a sign",
    "bills on the table",
    "every road leads back to you",
    "bare feet on the floor",
    "through the highs and through the lows",
    "in the shadows of the night",
    "say my name once",
    "whispers in the night",
    "your laugh hit hard",
}
TRACKED = "shadow whisper echo dance secret endless laughter chaos name whole room quiet scar kept boot fold".split()
SWEARS = {"bitch", "fuck", "fucking", "shit"}
CONTRACTIONS = {"ive": "I've", "id": "I'd", "youve": "you've", "ill": "I'll", "im": "I'm", "didnt": "didn't", "cause": "'cause"}
# Copy-paste lines that are the same idea reworded: the line to lead with, then its variations.
LINE_VARIATIONS = {
    "i dont need perfect": ["i dont need a crown"],
    "your name on my tongue": ["your name in my mouth"],
    "dust on my boots": ["mud on my boots", "salt on my skin", "ash on my tongue"],
    "the room goes still": ["when the room goes quiet"],
    "if the world gets loud": ["when the world gets loud"],
    "your shoes by the door": ["your boots by the door"],
    "like it knows my name": ["like it knew my name"],
    "your coat on the chair": ["your jacket on the chair"],
    "every scar became a lesson": ["every scar became a story"],
    "shadows dance": ["shadows play"],
}
# How Suno writes when it's given only a description: key in turns_2024 or lines_2024, title, example.
WRITTEN_TURNS = [
    ("with every X", "With every X / in every X", "“Finding joy in every place”"),
    ("X and Y intertwine/collide/align", "Things collide, ignite, align, intertwine, unite", "“In a world where dreams collide”"),
    ("two_words_in_two_words", "Two words + “in” + two words", "“Justice burns in hollow sight”"),
    ("opens_with_in", "The song opens with “In…”", "“In the dark where shadows creep”"),
    ("every X a Y", "Every X a Y", "“Every step a story told”"),
    ("in the X we Y", "In the X we Y", "“In the dark we find our light”"),
    ("from the X to the Y", "From X to Y", "A sweep across two extremes"),
    ("through the X and the Y", "Through the X and the Y", "“Through the highs and through the lows”"),
    ("possessive abstraction (heart's/night's/city's X)", "The night’s embrace, the city’s glow", "A place or time gets a body or a mood"),
    ("we rise / we stand / well rise", "We rise, shine, soar, stand tall", "The chorus as a pep talk"),
    ("where X meet(s)/collide", "Where X meets, collides, dwells, blooms", "“Where beauty meets the vast”"),
    ("dance as metaphor (X dance)", "Shadows, stars or flames dance", "“Shadows dance”"),
    ("body as weather/fire (heart on fire, soul ablaze)", "Hearts on fire, souls ablaze", "“Hearts on fire”"),
]
STRUCTURE = [
    ("all4", "Every section is exactly four lines"),
    ("rhymed", "Lines that rhyme exactly with a neighbour"),
    ("sch_AABB", "Four-line sections rhymed AABB"),
    ("lines_with_i_or_you", "Lines containing I or you"),
    ("oh", "Songs with an “oh”, “yeah” or “la”"),
    ("quest", "Songs with a question mark"),
    ("immrep", "Songs that repeat a line back to back"),
    ("profan", "Songs that curse"),
]
TURNS = [
    ("every scar/mile/crack", "Every scar, every mile", "every + scar, road, promise, breath, storm…"),
    ("household props", "By the door, on the counter", "Proof of humanity through furniture"),
    ("whole room/world/town", "The whole room, the whole world", "Something always happens to all of it"),
    ("dust/rust on", "Dust on my, salt on your", "Also mud, ash, rust, rain and blood"),
    ("learned to/taught me", "I learned to, you taught me", "Therapy, in couplets"),
    ("my name in your mouth", "My name in your mouth", "Or on your tongue, or like a…"),
    ("small/quiet things", "Small things, quiet hours", "One small light, the quiet kind"),
    ("I kept/still keep the", "I kept the…", "Nobody throws anything away"),
    ("say my name", "Say my name", "Slow, soft, or once"),
    ("like a prayer/secret/promise", "Like a prayer, like a secret", "Also like a scar, a ghost, a hymn"),
    ("laugh as thing", "Your laugh", "It hits hard"),
    ("echoes of", "Echoes of, echoes in", "The 2024 signature"),
    ("whispers in/of", "Whispers in the…", "Dark, wind or night"),
    ("shadows dance/play/creep", "Shadows dance, shadows play", "Shadows no longer have the energy"),
    ("where X collide/meet", "Where dreams collide", "Where anything meets anything"),
]


def load(name):
    return json.loads((REPO / "results" / f"{name}.json").read_text())


def pick(rows, *keys):
    return [{k: r[k] for k in keys} for r in rows]


def phrases_2026():
    rows = [r for r in pick(load("phrases_2026"), "p", "ai", "x") if not MUSIC_TERMS & set(r["p"].split())]
    # Drop a phrase that sits inside a longer one with nearly the same rate.
    inside = lambda a, b: a is not b and f" {a['p']} " in f" {b['p']} " and b["ai"] >= 0.9 * a["ai"]
    return [r for r in rows if not any(inside(r, other) for other in rows)][:260]


def timeline(rates, lrclib):
    quarters = {k.split()[1] for k in rates if k.startswith("suno 2")} | {q for q in lrclib if lrclib[q]["n"] >= 500}
    rows = []
    for q in sorted(q for q in quarters if q >= "2023Q4"):
        a, h = rates.get("suno " + q), lrclib.get(q)
        h = h if h and h["n"] >= 500 else None
        rows.append(dict(q=f"{q[:4]} {q[4:]}", red=a and a["red"], old=a and a["old"], n=a and a["n"], h=h and round(h["red"], 1)))
    return rows


def platforms(rates):
    red, songs = (lambda k: rates[k]["red"]), (lambda k: f"{rates[k]['n']:,} songs")
    rows = [
        ["Suno, left to its own devices", "User typed only a description, 2024", red("SUNO-AI 2024 lyrics")],
        ["Music Arena, late 2025", "Blind model battles, " + songs("arena 2025H2"), red("arena 2025H2")],
        ["Udio", songs("all_udio all"), red("all_udio all")],
        ["Riffusion", songs("all_riffusion all"), red("all_riffusion all")],
    ]
    rows += [["Suno " + m, songs("model " + m), red("model " + m)] for m in ("v3", "v3.5", "v4", "v4.5", "v5", "v5.5")]
    return rows + [["Humans, 1960–2021", songs("genius <=2021"), red("genius <=2021")]]


def page_data():
    lists, turns, tracks = load("lists_2024"), load("turns_2026"), load("word_tracks")
    lines = [r for r in load("copy_paste_lines")["rows"] if r["s26"] and r["l"] not in SKIPPED_LINES]
    lines.sort(key=lambda r: -r["s26"] if r["s26"] > r["s24"] else 1000 - r["s24"])
    lines_2024 = load("lines_2024")
    moulds = {r[0]: r[1:3] for r in load("turns_2024")} | lines_2024
    structure = {k: [100 * v["ai"], 100 * v["human"]] for k, v in load("structure_2024").items()} | lines_2024
    words = [{**w, "w": "crooked" if w["w"] == "crook" else w["w"]} for w in lists["words"]]
    rounded = lambda pair: [round(v, 3) for v in pair]
    return dict(
        human_songs=load("copy_paste_lines")["hum"],
        top_words=pick(sorted(words, key=lambda w: -w["ai"])[:7], "w", "ai", "h"),
        written_turns=[[title, note, *rounded(moulds[k])] for k, title, note in WRITTEN_TURNS],
        structure=[[title, "", *rounded(structure[k])] for k, title in STRUCTURE],
        slop=load("slop_model"),
        size=load("redcard_by_artist_size"),
        upd=UPDATED,
        game=attack_text(load("slop_attacks")),
        rel=load("redcard_by_release"),
        flood=load("title_flood"),
        yt=load("youtube_titles"),
        hero=lines,
        line_variations=LINE_VARIATIONS,
        track={w: tracks[w] for w in TRACKED},
        pf=platforms(load("redcard_by_quarter")),
        titles=load("echoes_titles")["rows"],
        turns=[[title, note, turns[k]["s24"], turns[k]["s26"], turns[k]["hum"]] for k, title, note in TURNS],
        rhymes=lists["rhymes"],
        miss=[{**r, "w": CONTRACTIONS.get(r["w"], r["w"])} for r in lists["miss"] if r["w"] not in SWEARS][:40],
        time=timeline(load("redcard_by_quarter"), load("lrclib_by_added")),
        words=[{k: v for k, v in w.items() if k not in "uh"} for w in words],
        new=pick(load("words_2026"), "w", "forms", "ai", "x"),
        phrases=pick([p for p in lists["phrases"] if p["p"] != "oo yeah"], "p", "ai", "x"),
        ph26=phrases_2026(),
    )


def attack_text(a):
    return (
        f"We tried to cheat it with {a['songs']:,} AI songs, {a['none']}% of which scored 50% or more once their verse breaks were removed. "
        f"Adding a whole human song at the end left {a['append']}%. Piling on 48 very human words left {a['swearpile']}%. "
        f"Shuffling in a human song line by line left {a['interleave']}%, and adding a human word to every line left {a['word_per_line']}%. "
        f"Replacing a song’s ten worst words everywhere with very human ones does work, leaving {a['swap10']}%. "
        "At that point you’ve edited your lyrics, which was the idea."
    )


def stamp_versions(html):
    """Add a fingerprint to each file index.html loads, so browsers never mix a new page with an old cached stylesheet or script."""

    def stamp(match):
        name = match[2]
        return f'{match[1]}{name}?v={hashlib.sha256((REPO / "docs" / name).read_bytes()).hexdigest()[:8]}"'

    return re.sub(r'((?:href|src|content)="(?:https://tasteless\.igerman\.cc/)?)([\w-]+\.(?:css|js|png|svg))(?:\?v=\w+)?"', stamp, html)


def write_flags():
    lists, kept = load("lists_2024"), {p["p"] for p in phrases_2026()}
    rows = [["2024", "word", w["w"], " ".join(w["forms"]), w["ai"], w["h"], w["x"]] for w in lists["words"]]
    rows += [["2026", "word", w["w"], " ".join(w["forms"]), w["ai"], w["h"], w["x"]] for w in load("words_2026")]
    rows += [["2024", "phrase", p["p"], "", p["ai"], p["h"], p["x"]] for p in lists["phrases"]]
    rows += [["2026", "phrase", p["p"], "", p["ai"], p["h"], p["x"]] for p in load("phrases_2026") if p["p"] in kept]
    rows += [["2024", "rhyme", p["p"], "", p["ai"], p["h"], p["x"]] for p in lists["rhymes"]]
    with open(REPO / "data/tasteless-red-flags.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["era", "type", "flag", "forms", "pct_suno_songs", "pct_human_songs", "times_overused"])
        out.writerows(rows)


if __name__ == "__main__":
    data = json.dumps(page_data(), separators=(",", ":"), ensure_ascii=False)
    (REPO / "docs/data.js").write_text(f"// Written by tasteless/build_page.py. Edit that or results/ instead.\nwindow.TASTELESS = {data};\n")
    page = REPO / "docs/index.html"
    page.write_text(stamp_versions(page.read_text()))
    write_flags()
    print("built docs/data.js", len(data) // 1024, "KB")
