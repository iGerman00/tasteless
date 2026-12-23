"""Run the pipeline in order.

    python -m tasteless.run fetch      downloads and streams the datasets (hours, about 31 GB)
    python -m tasteless.run analyse    word lists, red cards and charts
    python -m tasteless.run score      trains, tests and exports the slop score
    python -m tasteless.run publish    copies the totals to results/ and data/, then builds the page

"analyse" rebuilds the word lists, then swaps in the published ones so its results can be compared with the page.
Add --new-lists to keep the rebuilt lists instead.
"""

import subprocess
import sys

STAGES = {
    # The first lists are needed before the larger LRCLIB sample can be scored, so fetch.lrclib_recent sits in "analyse".
    "fetch": [
        "fetch.download",
        "fetch.suno_2026_unpack",
        "fetch.ai_music_metadata 1100 riffusion,udio,sonauto,mureka,suno,suno_extended",
        "fetch.music_arena",
        "fetch.lrclib_sample",
        "fetch.lrclib_tracks",
        "fetch.spotify_albums",
        "fetch.spotify_match",
        "fetch.youtube_titles",
    ],
    "analyse": [
        "corpus_2024",
        "words_2024",
        "phrases_2024",
        "rhymes_2024",
        "turns_2024",
        "lines_2024",
        "families_2024",
        "lists_2024",
        "published_lists 2024",
        "corpora ai",
        "corpora hum",
        "ngrams_2026",
        "words_2026",
        "published_lists 2026",
        "redcard_by_quarter",
        "phrases_2026",
        "copy_paste_lines",
        "titles",
        "title_flood",
        "lrclib_by_added",
        "lrclib_scores",
        "release_dates_2022",
        "fetch.lrclib_recent 2182608",
        "fetch.spotify_match_recent",
        "release_dates",
        "pre_ai_check",
        "hits_check",
        "genre_baseline",
    ],
    "score": ["slop.corpus", "slop.external", "slop.train", "slop.evaluate", "slop.compare_caps", "slop.export"],
    "publish": ["collect_results", "build_page"],
}

if __name__ == "__main__":
    new_lists = "--new-lists" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--new-lists"]
    if len(args) != 1 or args[0] not in STAGES:
        raise SystemExit(__doc__)
    for step in STAGES[args[0]]:
        if new_lists and step.startswith("published_lists"):
            continue
        print(f"\n=== {step}", flush=True)
        subprocess.run([sys.executable, "-m", *f"tasteless.{step}".split()], check=True)
