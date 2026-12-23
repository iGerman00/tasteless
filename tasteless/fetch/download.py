"""Download the files that can be fetched whole. No audio.

Every Hugging Face file is pinned to a commit. Kaggle always serves its latest version.
Files that already exist are skipped, so this can be run again after a failure.
"""

import io
import shutil
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from tasteless.paths import WORK

HF = "https://huggingface.co/datasets/{}/resolve/{}/{}"
KAGGLE = "https://www.kaggle.com/api/v1/datasets/download/"
SUNO = ("nyuuzyou/suno", "dd95495c415eea043c250f12da595de2ad4cad7f")
GENIUS = ("theelderemo/genius-lyrics-cleaned", "2a6c82329e467f3a7be78dee6ed2a90b29d78201")
LRCLIB = ("ernestchu/lrclib-20250319", "5cf7586cdeafabf22d6f5af0291dcc9da3751112")
WEB = ("webshart/suno-various-94k", "4ce029abf8fdcdd5fb75712da1afee5e6a5e8bc2")
TRACKS = ("Exgeds/almost-a-million-spotify-tracks", "9db58980eda8311340381e808494a2552188afb2")
LRCLIB_SHARDS = ("00", "10", "16", "22", "25", "32", "42", "50", "58", "66", "74")

FILES = {
    "suno/suno.parquet": HF.format(*SUNO, "data/train-00000-of-00001.parquet"),
    "human/billboard.csv": "https://raw.githubusercontent.com/walkerkq/musiclyrics/master/billboard_lyrics_1964-2015.csv",
    "ds/sp/tracks.csv": HF.format(*TRACKS, "tracks.csv"),
    "ds/kg1/a.zip": KAGGLE + "bwandowando/spotify-songs-with-attributes-and-lyrics",
    "ds/n1/a.zip": KAGGLE + "serkantysz/annas-archive-top-10k-spotify-songs-metadata-2025",
    "ds/n2/a.zip": KAGGLE + "batudev/spotify-global-chart-totals-and-lyrics",
}
FILES |= {f"human/t{i}.parquet": HF.format(*GENIUS, f"data/train-0000{i}-of-00010.parquet") for i in (0, 4, 8)}
FILES |= {f"ds/lrc/{i}.parquet": HF.format(*LRCLIB, f"data/train-000{i}-of-00075.parquet") for i in LRCLIB_SHARDS}
FILES |= {f"ds/web/{i:05d}.json": HF.format(*WEB, f"original/suno-various-94k-{i:05d}.json") for i in range(85)}


def save(item):
    name, url = item
    path = WORK / name
    if path.exists():
        return
    part = Path(str(path) + ".part")
    for attempt in range(6):
        try:
            with requests.get(url, stream=True, timeout=60) as r:
                r.raise_for_status()
                r.raw.decode_content = True
                with open(part, "wb") as f:
                    shutil.copyfileobj(r.raw, f, 1 << 20)
            part.rename(path)
            print("saved", name, flush=True)
            return
        except requests.RequestException as e:
            print("retry", name, e, flush=True)
            time.sleep(20 * (attempt + 1))
    raise SystemExit(f"could not download {url}")


class RangeFile(io.RawIOBase):
    """Read a remote file in pieces, so one table can be taken out of a large zip."""

    def __init__(self, url):
        r = requests.get(url, headers={"Range": "bytes=0-0"}, stream=True, timeout=30)
        self.size, self.url, self.pos = int(r.headers["content-range"].split("/")[1]), r.url, 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = offset + (0, self.pos, self.size)[whence]
        return self.pos

    def readinto(self, buffer):
        if self.pos >= self.size:
            return 0
        end = min(self.size, self.pos + len(buffer)) - 1
        r = requests.get(self.url, headers={"Range": f"bytes={self.pos}-{end}"}, timeout=60)
        r.raise_for_status()
        buffer[: len(r.content)] = r.content
        self.pos += len(r.content)
        return len(r.content)


def songs_490k():
    """Take songs.csv out of a 2.5 GB zip that is mostly audio embeddings."""
    path = WORK / "ds/n3/songs.csv"
    if path.exists():
        return
    url = KAGGLE + "serkantysz/490k-spotify-song-audio-embeddings-and-metadata"
    part = Path(str(path) + ".part")
    with zipfile.ZipFile(io.BufferedReader(RangeFile(url), 1 << 24)) as z, z.open("songs.csv") as f, open(part, "wb") as o:
        shutil.copyfileobj(f, o, 1 << 22)
    part.rename(path)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(save, FILES.items()))
    songs_490k()
