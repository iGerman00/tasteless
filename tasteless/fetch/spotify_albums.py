"""Release month of every Spotify album, and follower counts of every artist."""

from tasteless.paths import ROOT
import requests
import io
import numpy as np
import pyarrow.parquet as pq
import pyarrow as pa
import time
from concurrent.futures import ThreadPoolExecutor as T

S = ROOT + "ds/spm/"
B = "https://huggingface.co/datasets/alpha31476/spotify-metadata-parquet/resolve/4c86e30f0be01ded0983887a883dd585df671152/spotify_clean/"
t0 = time.time()


def g(p, cols):
    for k in range(6):
        try:
            r = requests.get(B + p, timeout=60)
            r.raise_for_status()
            return pq.read_table(io.BytesIO(r.content), columns=cols)
        except Exception as e:
            time.sleep(2 * k + 1)
            x = e
    raise x


M = np.zeros(62_000_000, np.int16)


def alb(i):
    t = g(f"albums/part-{i:06d}.parquet", ["rowid", "release_date", "release_date_precision"])
    r = t["rowid"].to_numpy()
    d = t["release_date"].to_pylist()
    pr = t["release_date_precision"].to_pylist()
    m = np.array(
        [(int(x[:4]) * 12 + int(x[5:7]) - 1) if x and p != "year" and len(x) >= 7 else 0 for x, p in zip(d, pr)],
        np.int32,
    )
    m[(m < 1900 * 12) | (m > 2027 * 12)] = 0
    M[r] = m.astype(np.int16)
    return len(r)


with T(6) as p:
    print("albums", sum(p.map(alb, range(224))), time.time() - t0, flush=True)
np.save(S + "month.npy", M)
with T(6) as p:
    pq.write_table(
        pa.concat_tables(p.map(lambda i: g(f"artists/part-{i:06d}.parquet", ["name", "followers_total", "popularity"]), range(59))), S + "artists.parquet"
    )
v, c = np.unique(M[M > 0] // 12, return_counts=True)
print(dict(zip(v.tolist()[-12:], c.tolist()[-12:])), time.time() - t0)
