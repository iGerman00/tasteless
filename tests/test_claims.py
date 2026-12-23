"""Check the numbers written into the page text and charts against results/."""

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
HTML = " ".join((REPO / "docs/index.html").read_text().split())
DATA = json.loads((REPO / "docs/data.js").read_text().split("window.TASTELESS = ", 1)[1].rstrip(";\n"))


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
    assert f"about {round(base)} in every" in HTML
    assert f"it was {round(peak['v'])}, from {peak['lb']:,} different labels" in HTML
    assert f"{round(peak['v'] / base)}×</b>" in HTML


def test_artist_size():
    rows = load("redcard_by_artist_size")

    def rate(key, *names):
        q = quarters(rows, *names)
        return sum(r[key] * r["n" + key] for r in q) / sum(r["n" + key] for r in q)

    early, late = ("2023 Q1", "2023 Q2"), ("2025 Q3", "2025 Q4")
    assert f"from {round(rate('s', *early))}% of songs released in early 2023 to {round(rate('s', *late))}%" in HTML
    assert f"from {round(rate('l', *early))}% to {round(rate('l', *late))}%" in HTML
    assert f"1 in {round(100 / rate('s', *late))}</b>" in HTML
    assert f"it was 1 in {round(100 / rate('s', *early))}." in HTML


def test_page_data_is_current():
    from tasteless.build_page import page_data

    assert DATA == json.loads(json.dumps(page_data())), "run python -m tasteless.build_page"


def test_file_versions_are_current():
    from tasteless.build_page import stamp_versions

    html = (REPO / "docs/index.html").read_text()
    assert html.count("?v=") == 8
    assert stamp_versions(html) == html, "run python -m tasteless.build_page"


def test_red_card_lines():
    # The introduction says no human song contains them, and that they were posted by many accounts.
    app = (REPO / "docs/app.js").read_text()
    lines = re.findall(r"'([^']+)'", app[app.index("const lines = [") :].split("]")[0])
    rows = {r["l"]: r for r in DATA["hero"]}
    assert len(lines) == 7
    assert all(rows[line]["hum"] == 0 and rows[line]["s26"] >= 15 for line in lines)
    assert f"{DATA['human_songs']:,} human lyrics" in HTML
    for line, count in re.findall(r"“([^”]+)”</span><span>(\d+)", (REPO / "tools/embed.html").read_text()):
        assert rows[line]["s26"] == int(count), line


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
