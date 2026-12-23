"""Build docs/index.html and data/tasteless-red-flags.csv from results/ and web/. Needs no downloads."""

import csv
import json
from pathlib import Path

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
    copy = json.loads((REPO / "web/copy.json").read_text())
    lists, turns, tracks = load("lists_2024"), load("turns_2026"), load("word_tracks")
    lines = [r for r in load("copy_paste_lines")["rows"] if r["s26"] and r["l"] not in SKIPPED_LINES]
    lines.sort(key=lambda r: -r["s26"] if r["s26"] > r["s24"] else 1000 - r["s24"])
    return dict(
        slop=load("slop_model"),
        size=load("redcard_by_artist_size"),
        sizemax=25,
        upd=copy["updated"],
        game=attack_text(load("slop_attacks")),
        rel=load("redcard_by_release"),
        relmax=7,
        flood=load("title_flood"),
        floodtxt=copy["title_flood"],
        yt=load("youtube_titles"),
        hero=lines,
        track={w: tracks[w] for w in TRACKED},
        pf=platforms(load("redcard_by_quarter")),
        titles=load("echoes_titles")["rows"],
        turns=[[title, note, turns[k]["s24"], turns[k]["s26"], turns[k]["hum"]] for k, title, note in TURNS],
        rhymes=lists["rhymes"],
        miss=lists["miss"],
        leak=copy["release_dates"],
        time=timeline(load("redcard_by_quarter"), load("lrclib_by_added")),
        words=[{k: v for k, v in w.items() if k not in "uh"} for w in lists["words"]],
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
    web = {name: (REPO / "web" / name).read_text() for name in ("index.html", "style.css", "app.js")}
    data = json.dumps(page_data(), separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c")
    html = web["index.html"].replace("__CSS__", web["style.css"]).replace("__JS__", web["app.js"]).replace("__DATA__", data)
    (REPO / "docs/index.html").write_text(html)
    write_flags()
    print("built docs/index.html", len(html) // 1024, "KB")
