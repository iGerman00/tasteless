# Data

Only metadata and lyrics were used. No audio was downloaded or analysed. None of these datasets are included here, and each has its own terms. Hugging Face files are pinned to the commit used.

| Dataset | Used for | Stated licence |
|---|---|---|
| [nyuuzyou/suno](https://huggingface.co/datasets/nyuuzyou/suno) | Suno lyrics from 2024, including those Suno wrote itself | CC0 1.0 |
| [ai-music/ai-music-deduplicated](https://huggingface.co/datasets/ai-music/ai-music-deduplicated) | Suno, Udio, Riffusion, Sonauto and Mureka metadata | MIT |
| [webshart/suno-various-94k](https://huggingface.co/datasets/webshart/suno-various-94k) | Suno songs from late 2025 and 2026 | Source rights retained |
| [music-arena/music-arena-dataset](https://huggingface.co/datasets/music-arena/music-arena-dataset) | Blind battles between music models | CC BY 4.0 |
| [theelderemo/genius-lyrics-cleaned](https://huggingface.co/datasets/theelderemo/genius-lyrics-cleaned) | Human lyrics, 1960–2021 (3 of 10 files) | MIT |
| [walkerkq/musiclyrics](https://github.com/walkerkq/musiclyrics) | Billboard lyrics, 1964–2015 | None stated |
| [ernestchu/lrclib-20250319](https://huggingface.co/datasets/ernestchu/lrclib-20250319) | LRCLIB lyrics up to March 2025 (11 of 75 files) | None stated |
| [Rubixnet/lrclib-db-dump](https://huggingface.co/datasets/Rubixnet/lrclib-db-dump) | LRCLIB up to August 2026, streamed | None stated |
| [Exgeds/almost-a-million-spotify-tracks](https://huggingface.co/datasets/Exgeds/almost-a-million-spotify-tracks) | Release dates for part of LRCLIB | Not checked |
| [alpha31476/spotify-metadata-parquet](https://huggingface.co/datasets/alpha31476/spotify-metadata-parquet) | Titles, release dates and followers, to late 2025 | None stated |
| [maicomputer/yt-music-indexonly](https://huggingface.co/datasets/maicomputer/yt-music-indexonly) | YouTube Music titles, to 2024 | None stated |
| [bwandowando, Spotify songs with lyrics](https://www.kaggle.com/datasets/bwandowando/spotify-songs-with-attributes-and-lyrics) | Pre-AI check | See Kaggle |
| [serkantysz, 490K Spotify songs](https://www.kaggle.com/datasets/serkantysz/490k-spotify-song-audio-embeddings-and-metadata) | Red cards by genre before AI (the songs table only) | See Kaggle |
| [serkantysz, top 10K Spotify songs](https://www.kaggle.com/datasets/serkantysz/annas-archive-top-10k-spotify-songs-metadata-2025) | Hits from 2024 and 2025 | See Kaggle |
| [batudev, Spotify global chart lyrics](https://www.kaggle.com/datasets/batudev/spotify-global-chart-totals-and-lyrics) | A second check on hits | See Kaggle |

The project started from a question about [Falln87/suno-audio](https://huggingface.co/datasets/Falln87/suno-audio), which is a sample of nyuuzyou/suno.

The upload shares on the page come from [Deezer (June 2025)](https://newsroom-deezer.com/2025/06/deezer-launches-worlds-first-ai-tagging-system-for-music-streaming/), [Deezer (July 2026)](https://newsroom-deezer.com/2026/07/ai-music-exceeds-50-percent-daily-uploads-deezer/) and [Mneemo's round-up](https://www.mneemo.com/blog/how-much-music-is-ai-generated-2026/), which also covers TIDAL.

## Gaps

- No large set of SoundCloud lyrics or music transcriptions turned up.
- The release date data ends in late 2025, so 2026 releases aren't covered.
- A dataset can disappear or change. The totals in `results/` are kept so the page can still be checked.
