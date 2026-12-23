"""How lines and openings differ: three chart figures that aren't in the other files."""

import json

from tasteless.corpus_tools import C, OUT, toks
from tasteless.paths import ROOT

I_OR_YOU = set("i im ive id ill me my mine you youre your youve youll youd".split())


def opens_with_in(songs):
    first = [(toks(next(line for line in s["lines"] if line)) or [""])[0] for s in songs]
    return 100 * first.count("in") / len(songs)


def lines_with_i_or_you(songs):
    lines = [set(toks(line)) for s in songs for line in s["lines"] if line]
    return 100 * sum(bool(line & I_OR_YOU) for line in lines) / len(lines)


if __name__ == "__main__":
    skeletons = {r[0]: r[1:3] for r in json.load(open(ROOT + "out/skel.json"))}
    result = {
        "opens_with_in": [opens_with_in(C[k]) for k in ("ai", "human")],
        "lines_with_i_or_you": [lines_with_i_or_you(C[k]) for k in ("ai", "human")],
        "two_words_in_two_words": skeletons["_ _ in _ _"],
    }
    json.dump(result, open(OUT + "lines.json", "w"))
    print(result)
