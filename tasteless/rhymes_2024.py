"""Rhyme pairs and song structure."""

from tasteless.corpus_tools import *
import pronouncing as P
import functools
import statistics as S


@functools.lru_cache(None)
def rp(w):
    p = P.phones_for_word(w)
    return frozenset(P.rhyming_part(x) for x in p)


@functools.lru_cache(None)
def syl(w):
    p = P.phones_for_word(w)
    return P.syllable_count(p[0]) if p else max(1, len(re.findall("[aeiouy]+", w)))


rh = lambda a, b: a != b and bool(rp(a) & rp(b))


def ana(s):
    st = []
    cur = []
    for l in s["lines"] + [""]:
        t = toks(l)
        if t:
            cur.append(t)
        elif cur:
            st.append(cur)
            cur = []
    pairs = set()
    sch = collections.Counter()
    q = 0
    for b in st:
        e = [t[-1] for t in b]
        for i in range(len(e)):
            for d in (1, 2):
                if i + d < len(e) and rh(e[i], e[i + d]):
                    pairs.add(" / ".join(sorted((e[i], e[i + d]))))
        if len(b) == 4:
            q += 1
            a, b_, c, d = e
            k = (
                "AABB"
                if rh(a, b_) and rh(c, d)
                else "ABAB"
                if rh(a, c) and rh(b_, d)
                else "AAAA"
                if rh(a, b_) and rh(b_, c)
                else "xAxA"
                if rh(b_, d)
                else "other"
            )
            if rh(a, b_) and rh(b_, c) and rh(c, d):
                k = "AAAA"
            sch[k] += 1
    L = [t for b in st for t in b]
    sy = [sum(map(syl, t)) for t in L]
    w = s["w"]
    raw = [l for l in s["lines"] if l]
    e = [t[-1] for t in L]
    rl = sum(any(rh(e[i], e[j]) for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(e)) for i in range(len(e))) / len(e)
    return (
        pairs,
        dict(
            quatrain=q / len(st),
            all4=float(q == len(st)),
            rhymed=rl,
            sylmean=S.mean(sy),
            sylcv=S.pstdev(sy) / S.mean(sy),
            wpl=len(w) / len(L),
            ttr=len(set(w[:120])) / min(120, len(w)),
            digits=float(any(re.search(r"\d", l) for l in raw)),
            paren=float(any("(" in l for l in raw)),
            quest=float(any("?" in l for l in raw)),
            oh=float(any(x in ("oh", "ooh", "yeah", "la", "na", "ah", "uh", "hey") for x in w)),
            profan=float(any(x in w for x in ("fuck", "shit", "bitch", "fuckin", "damn", "ass", "fucking"))),
            repline=1 - len(set(map(tuple, L))) / len(L),
            immrep=float(any(L[i] == L[i + 1] for i in range(len(L) - 1))),
            stanzas=len(st),
            she=float(any(x in w for x in ("she", "her", "he", "his", "him"))),
            said=float(any(x in w for x in ("said", "told", "says", "called"))),
            quat_n=q,
            **{"s_" + k: v for k, v in sch.items()},
        ),
        " ".join(re.sub(r"\d+|:.*", "", t).strip() or t for t in s["tags"]),
    )


if __name__ == "__main__":
    from multiprocessing import Pool

    A = {}
    with Pool(2) as p:
        for k in C:
            A[k] = p.map(ana, C[k], 300)
    r, c = table({k: [x[0] for x in v] for k, v in A.items()}, 0.002, 2)
    json.dump(r, open(OUT + "rhymes.json", "w"))
    print("RHYME", len(r))
    show(r, 60, key=lambda x: -x[1] * math.log(x[4]))
    print("most common human", [(a, round(100 * n / N["human"], 2)) for a, n in c["human"].most_common(15)])
    print("most common ai", [(a, round(100 * n / N["ai"], 2), round(100 * c["human"][a] / N["human"], 2)) for a, n in c["ai"].most_common(25)])
    st = {}
    for f in ("quatrain all4 rhymed sylmean sylcv wpl ttr digits paren quest oh profan repline immrep stanzas she said").split():
        st[f] = {k: S.mean(x[1][f] for x in v) for k, v in A.items()}
    for z in ("AABB", "ABAB", "AAAA", "xAxA", "other"):
        st["sch_" + z] = {k: sum(x[1].get("s_" + z, 0) for x in v) / sum(x[1]["quat_n"] for x in v) for k, v in A.items()}
    json.dump(st, open(OUT + "struct.json", "w"))
    for f, v in st.items():
        print(f, {k: round(x, 3) for k, x in v.items()})
    for k in A:
        print(k, [(t, round(100 * n / N[k], 1)) for t, n in collections.Counter(x[2] for x in A[k]).most_common(7)])
