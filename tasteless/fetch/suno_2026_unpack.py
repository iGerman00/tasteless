"""Collect the 2026 Suno metadata shards into one file."""

from tasteless.paths import ROOT
import json
import glob
import collections
from multiprocessing import Pool

O = ROOT + "ds/"


def f(p):
    return [x["json_metadata"] for x in json.load(open(p))["files"].values() if x.get("json_metadata")]


if __name__ == "__main__":
    with Pool(4) as P:
        v = [y for x in P.map(f, sorted(glob.glob(O + "web/*.json"))) for y in x]
    json.dump(v, open(O + "web.json", "w"))
    print(len(v), v[0].keys(), {k: str(x)[:100] for k, x in v[5].items()})
    print(sorted(collections.Counter(x["created_at"][:7] for x in v).items()))
    for k in ("model", "model_name", "major_model_version", "version"):
        if k in v[0]:
            print(k, collections.Counter(str(x.get(k)) for x in v).most_common(12))
    print("lyr", sum(len(x.get("lyrics") or "") > 200 for x in v), "uniq", len({x.get("lyrics") for x in v}))
