"""Copy the totals the page needs from the work folder to results/. No lyrics are copied."""

import json
import shutil

from tasteless.paths import REPO, WORK

FILES = {
    "page.json": "lists_2024.json",
    "new26f.json": "words_2026.json",
    "ph26.json": "phrases_2026.json",
    "turns26.json": "turns_2026.json",
    "track.json": "word_tracks.json",
    "hero.json": "copy_paste_lines.json",
    "time.json": "redcard_by_quarter.json",
    "lr26.json": "lrclib_by_added.json",
    "rel.json": "redcard_by_release.json",
    "size.json": "redcard_by_artist_size.json",
    "flood.json": "title_flood.json",
    "yt.json": "youtube_titles.json",
    "ti2.json": "echoes_titles.json",
    "turns.json": "turns_2024.json",
    "lines.json": "lines_2024.json",
    "struct.json": "structure_2024.json",
    "hits.json": "hits.json",
    "pre_ai.json": "pre_ai_check.json",
    "slop.json": "slop_model.json",
    "attacks.json": "slop_attacks.json",
}

if __name__ == "__main__":
    (REPO / "results").mkdir(exist_ok=True)
    for source, name in FILES.items():
        data = json.loads((WORK / "out" / source).read_text())
        (REPO / "results" / name).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    shutil.copy(WORK / "out/tasteless-slop-indicators.csv", REPO / "data/tasteless-slop-indicators.csv")
