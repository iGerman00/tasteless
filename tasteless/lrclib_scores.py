"""Score every sampled LRCLIB lyric."""

from tasteless.scoring import *
import pickle
from tasteless import lrclib_by_added as lr26
from multiprocessing import Pool

if __name__ == "__main__":
    L = open(DS + "lr26.jsonl").readlines()
    with Pool(3) as p:
        R = [
            (
                r,
                d,
            )
            + z
            for r, d, z in (x for x in p.imap_unordered(lr26.one, L, 2000) if x)
            if z
        ]
    pickle.dump(R, open(O + "lr27.pkl", "wb"))
    print(len(R))
