# Reproducing Tasteless

```bash
pip install -r requirements.txt
```

```bash
python -m tasteless.run fetch
```

```bash
python -m tasteless.run analyse
```

```bash
python -m tasteless.run score
```

Downloads and working files go in `work/`, which git ignores. Set `TASTELESS_WORK` to put them somewhere else.

| Stage | What it needs |
|---|---|
| `fetch` | About 31 GB of disk. It also streams a 46 GB LRCLIB dump twice without saving it. |
| `analyse` | 16 GB of memory. One step streams the LRCLIB dump again. The other steps took about 17 minutes on 4 cores. |
| `score` | 16 GB of memory and about 5 minutes |

`python -m tasteless.run publish` copies your totals over `results/` and rebuilds the page. Do that on a branch, because it replaces the published numbers.

## What was checked

After the code was tidied up for this repository, `analyse` and `score` were run again from the downloaded data, except the step that streams the LRCLIB dump. The files in `fetch` and that streaming step weren't downloaded a second time in full. Every pinned file was checked to exist, and each streaming script was started and seen to return data.

These came out identical to the published totals:

- "Echoes of…" releases on Spotify by quarter
- red cards by release date
- red cards by artist size
- hits from 2024 and 2025

These came out close. The published page was computed from 58,939 AI songs, partway through the download. The rerun used all 146,527.

| | Published | Rerun |
|---|---|---|
| Red card: lyrics Suno wrote itself | 88.7% | 88.7% |
| Red card: Udio | 65.5% | 67.2% |
| Red card: Riffusion | 54.8% | 52.1% |
| Red card: Suno v4 | 52.4% | 52.8% |
| Red card: humans, 1960–2021 | 2.0% | 2.0% |
| Slop score of 50% or more: hits | 3.2% | 4.5% |
| Slop score of 50% or more: small rock and metal acts | 8.3% | 9.0% |
| Slop score of 50% or more: Suno 2024, 2025, 2026 | 72, 71, 77% | 75, 71, 75% |
| Slop score of 50% or more: Udio | 80% | 84% |
| Slop score of 50% or more: Riffusion | 82% | 78% |
| Slop score of 50% or more: Music Arena | 86% | 85% |
| Still 50% or more after swapping the ten worst words | 12% | 18% |

## Why a rerun isn't exact

- **The 2024 lists come from a random sample.** The published run didn't fix the order of the songs before sampling, so its exact sample can't be drawn again. That's fixed now, and new runs repeat exactly. A new sample keeps about 92% of the flagged words and phrases and 93% of the rhymes. Words near a cut-off come and go.
- **So `analyse` uses the published lists.** It rebuilds them, then puts the published ones in their place so the later numbers can be compared. To keep your own, add `--new-lists`:

```bash
python -m tasteless.run analyse --new-lists
```

- **The metadata download stops on a timer.** `fetch.ai_music_metadata` reads as many songs as it can in 1,100 seconds, so a faster connection gets more. `fetch.music_arena` has a time limit too.
- **Kaggle can't be pinned.** It always serves the latest version.
- **Two charts have numbers typed in by hand.** They're the sentence moulds and the song structure bars in `web/app.js`. `tests/test_claims.py` fails if they stop matching `results/`.
