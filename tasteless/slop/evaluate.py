"""Score held-out songs, and attack the score with padding, stuffing and swapping."""

from tasteless.slop.train import *

V, Wt, b0, fr = pickle.load(open(S + "slop/model.pkl", "rb"))
WT = dict(zip(V, Wt[:-4]))
ST = Wt[-4:]
HW = [k[2:] for k in sorted(WT, key=WT.get) if k[0] == "w"][:60]


def parts(ls, four):
    o = []
    for a in wins(ls)[:14]:
        f, s = feats(a, four)
        v = [WT[k] for k in f if k in WT]
        o.append((sum(x for x in v if x > 0), sum(x for x in v if x < 0), sum(s[i] * ST[i] for i in range(4)) + b0, tuple(sorted(v)[-10:])))
    return o


def atk(ls, H, r):
    n = len(ls)
    h = H[r.randrange(len(H))]
    il = [z for i in range(max(n, len(h))) for z in (ls[i : i + 1] + h[i : i + 1])]
    st = [" ".join(r.sample(HW, 6)) for _ in range(8)]
    each = [l + " " + r.choice(HW) for l in ls]
    q = parts(ls, False)
    dele = []
    c = [(WT.get("w:" + B.get(x, x), 0), x) for l in ls for x in W.findall(l)]
    top = {x for _, x in sorted(set(c))[::-1][:10]}
    dele = [" ".join(r.choice(HW) if x in top else x for x in W.findall(l)) for l in ls]
    return dict(append=ls + h, interleave=il, swearpile=st + ls, word_per_line=each, swap10=dele)


def job2(a):
    l, H, sd = a
    s, g, y, ls, four = json.loads(l)
    r = random.Random(sd)
    if not wins(ls):
        return None
    o = [(s, g, y, parts(ls, four))]
    if H and y:
        for k, v in atk(ls, H, r).items():
            o.append(("atk", k, 1, parts(v, False)))
        o.append(("atk", "none(no stanza)", 1, parts(ls, False)))
    return o


if __name__ == "__main__":
    L = [l for l in open(S + "slop/corpus.jsonl") if not l.startswith('["train"')]
    random.seed(3)
    random.shuffle(L)
    hu = [l for l in L if ", 0, [" in l[:40]][:7000]
    ai = [l for l in L if ", 1, [" in l[:40]]
    g = collections.defaultdict(list)
    for l in ai:
        g[json.loads(l)[1]].append(l)
    E = open(S + "slop/ext.jsonl").readlines()
    H = [json.loads(l)[3] for l in hu[:400]]
    J = [(l, None, 0) for l in hu + E] + [(l, H if i < 500 else None, i) for v in g.values() for i, l in enumerate(v[:2000])]
    with Pool(4) as P:
        R = [z for x in P.imap_unordered(job2, J, 100) if x for z in x]
    pickle.dump(R, open(S + "slop/ev.pkl", "wb"))
    print(len(R))
