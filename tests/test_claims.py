"""Check the numbers written into the page text and charts against results/."""

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HTML = (REPO / "web/index.html").read_text()
APP = (REPO / "web/app.js").read_text()
COPY = json.loads((REPO / "web/copy.json").read_text())


def load(name):
    return json.loads((REPO / "results" / f"{name}.json").read_text())


def quarters(rows, *names):
    return [r for r in rows if r["q"] in names]


def test_headline_numbers():
    titles = {r[0]: r[2] for r in load("echoes_titles")["rows"]}
    assert f"1 in {round(100 / titles['Udio'])}</b>" in HTML
    assert f"it’s 1 in {round(100 / titles['Humans, 1960–2021'], -3):,.0f}" in HTML
    assert f"{round(load('redcard_by_quarter')['SUNO-AI 2024 lyrics']['red'])}%</b>" in HTML


def test_title_flood():
    rows = load("title_flood")
    y22 = [r for r in rows if r["q"].startswith("2022")]
    base = 1e5 * sum(r["al"] for r in y22) / sum(r["n"] for r in y22)
    peak = next(r for r in rows if r["q"] == "2024 Q4")
    assert f"about {round(base)} in every" in COPY["title_flood"]
    assert f"it was {round(peak['v'])}, from {peak['lb']:,} different labels" in COPY["title_flood"]
    assert f"{round(peak['v'] / base)}×</b>" in HTML


def test_artist_size():
    rows = load("redcard_by_artist_size")

    def rate(key, *names):
        q = quarters(rows, *names)
        return sum(r[key] * r["n" + key] for r in q) / sum(r["n" + key] for r in q)

    early, late = ("2023 Q1", "2023 Q2"), ("2025 Q3", "2025 Q4")
    assert f"from {round(rate('s', *early))}% of songs released in early 2023 to {round(rate('s', *late))}%" in COPY["release_dates"]
    assert f"from {round(rate('l', *early))}% to {round(rate('l', *late))}%" in COPY["release_dates"]
    assert f"1 in {round(100 / rate('s', *late))}</b>" in HTML
    assert f"it was 1 in {round(100 / rate('s', *early))}." in HTML


def chart(name):
    return [float(a) for a in re.search(rf"bars\('{name}',\[(.*?)\]\]", APP, re.S)[1].replace("]", ",").split(",") if re.fullmatch(r"\d*\.?\d+", a)]


def test_suno_written_charts():
    extra = [v for pair in load("lines_2024").values() for v in pair]
    turns = [v for r in load("turns_2024") for v in r[1:3]] + extra
    for v in chart("tl"):
        assert any(abs(v - t) < 0.006 for t in turns), v
    structure = [100 * v[k] for v in load("structure_2024").values() for k in ("ai", "human")] + extra
    for v in chart("sl"):
        assert any(abs(v - s) < 0.06 for s in structure), v


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield k
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


def test_no_lyrics_in_repo():
    # Nothing longer than one line of a song may be stored. (The model file packs word lists into long strings.)
    for path in REPO.glob("results/*.json"):
        if path.name != "slop_model.json":
            longest = max((s for s in strings(json.loads(path.read_text()))), key=lambda s: len(s.split()), default="")
            assert len(longest.split()) <= 12, (path.name, longest)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(name, "ok")
