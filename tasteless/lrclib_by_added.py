"""Red card rate of LRCLIB lyrics by the date they were added."""

from tasteless.scoring import *
import bisect
from multiprocessing import Pool

new = json.load(open(O + "new26f.json"))
NF = {f: w["w"] for w in new for f in w["forms"]}
HL = [r["l"] for r in json.load(open(O + "hero.json"))["rows"] if r["hum"] == 0 and r["s26"]]


def one(l):
    try:
        rid, t, dt, ln = json.loads(l)
    except Exception:
        return None
    z = parse(t[:3500])
    if not z:
        return rid, dt, None
    w = z["w"][:150]
    o = {F[x] for x in w if x in F}
    n = {"2:" + NF[x] for x in w if x in NF and x not in F}
    n2 = {NF[x] for x in w if x in NF}
    j = re.sub("['’‘]", "", t.lower())
    return rid, dt, (len(o), len(o | n), len(n2), z["key"], [h for h in HL if h in j])


if __name__ == "__main__":
    L = open(DS + "lr26.jsonl").readlines()
    print(len(L))
    with Pool(4) as P:
        R = [x for x in P.imap_unordered(one, L, 1000) if x]
    K = sorted((r, d[:7]) for r, d, _ in R if d)
    print("ids", K[0], K[-1], "dated", len(K))
    ids = [k[0] for k in K]

    # local median date by rowid
    def dt(r, d):
        if d:
            return d[:7]
        i = bisect.bisect(ids, r)
        s = sorted(k[1] for k in K[max(0, i - 4) : i + 5])
        return s[len(s) // 2]

    G = collections.defaultdict(list)
    DD = collections.defaultdict(list)
    seen = set()
    hl = collections.Counter()
    for r, d, z in R:
        if not z or z[3] in seen:
            continue
        seen.add(z[3])
        m = dt(r, d)
        q = f"{m[:4]}Q{(int(m[5:7]) - 1) // 3 + 1}"
        G[q].append(z)
        d and DD[m].append(z)
        for h in z[4]:
            hl[q, h] += 1
    o = {}
    for q in sorted(G):
        g = G[q]
        n = len(g)
        o[q] = dict(
            n=n,
            old=round(100 * sum(a[0] >= 8 for a in g) / n, 2),
            red=round(100 * sum(a[1] >= 10 for a in g) / n, 2),
            new5=round(100 * sum(a[2] >= 5 for a in g) / n, 2),
        )
        print(q, o[q])
    [
        print(
            "dated",
            m,
            len(g),
            "red",
            round(100 * sum(a[1] >= 10 for a in g) / len(g), 2),
            "new5",
            round(100 * sum(a[2] >= 5 for a in g) / len(g), 2),
            "hero lines",
            sum(bool(a[4]) for a in g),
        )
        for m, g in sorted(DD.items())
        if m >= "2025"
    ]
    print({q: sum(v for (a, _), v in hl.items() if a == q) for q in G})
    print(hl.most_common(30))
    json.dump(o, open(O + "lr26.json", "w"))
