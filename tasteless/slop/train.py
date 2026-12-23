"""Train the slop model: logistic regression whose weights must agree with their own evidence."""

from tasteless.scoring import *
import pickle
import numpy as np
import time
from multiprocessing import Pool
from scipy.sparse import csr_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

B = pickle.load(open(O + "B26.pkl", "rb"))["B"]
SLUR = re.compile(r"nigg|fagg|\bcoon|retard|tranny|kike|spic\b|chink|dyke")
BAD = set(
    "suno com www http mm mmm mmmm hmm ohhh ohh ooh oooh ahh en se que ma la el de un una es mi te le les je ich und da na di x th s t b c d e f g h j k l m n p q r v w y z dat ol cos coz cuz trynna tryna imma ima aye ay yea yuh yeh til everytime everyday alright allright colour colours rapper somethin nothin nuthin em ya u ur gon chorus vocal vocals verse intro outro bridge guitar bass bassline synth drum drums piano solo riff instrumental tempo acoustic electric sub title fade fades beat drop strings male female version pre final post refrain hook repeat lyrics lyric soft choir spoken pause swell swells tag break embed contributors translations backing harmonies ad libs lib".split()
)
T = {
    "By the door, on the counter": r"\b(?:by|on|in|at|down) the (?:door|sink|table|counter|hallway|kitchen|chair|floor|porch|couch|stairs|shelf|stove|fridge|windowsill|doorway|dashboard)\b",
    "The whole room, the whole world": r"\bwhole (?:damn )?(?:room|world|town|street|crowd|city|house|place|sky|night|block|floor)\b",
    "Every scar, every mile": r"\bevery (?:scar|road|mile|crack|promise|breath|storm|step|heartbeat|word|shadow|tear|whisper|note|beat|moment|glance|star|corner|line)\b",
    "My name in your mouth": r"\b(?:my|your) name (?:in|on|off|like) ",
    "Say my name": r"\bsay (?:my|your) name\b",
    "I learned to, you taught me": r"\b(?:i learned (?:to|how)|taught me (?:to|how))\b",
    "Dust on my, salt on your": r"\b(?:dust|mud|ash|ashes|rust|rain|blood|salt|smoke) (?:on|in) (?:my|your|the|our)\b",
    "I kept the": r"\bi (?:still )?(?:kept|keep) (?:the|your|my)\b",
    "Small things, quiet hours": r"\b(?:small|quiet|little) (?:light|things|hours|kind|way|room|spaces|places|miracles)\b",
    "Like a prayer, like a secret": r"\blike a (?:prayer|secret|promise|scar|ghost|hymn|wound|storm|flame|melody)\b",
    "Echoes of, whispers in": r"\b(?:echoes|whispers|shadows) (?:of|in)\b",
    "Shadows dance": r"\b(?:shadows|stars|lights|flames|neon) (?:dance|play|creep|fall|flicker|collide|fade)\b",
    "Where dreams collide": r"\bwhere (?:\w+ ){1,3}(?:collide|meet|meets|begin|align|intertwine)\b",
    "Not X, just Y": r"\b(?:not|aint|isnt) (?:a|the|about|for)? ?(?:\w+ ){1,3}(?:just|its|but) ",
}
T = {k: re.compile(v) for k, v in T.items()}
PRON = set("you your youre youve youll youd yours i im ive ill id me my mine u ya".split())
L0 = 150


def wins(lines):
    seen = set()
    D = []
    for l in lines:
        q = W.findall(l)
        if q and " ".join(q) not in seen:
            seen.add(" ".join(q))
            D.append(q)
    out = []
    i = 0
    nw = sum(map(len, D))
    while i < len(D):
        w = []
        n = 0
        j = i
        while j < len(D) and n < L0:
            w.append(D[j])
            n += len(D[j])
            j += 1
        if n < 100 and out:
            break
        out.append(w)
        if j >= len(D):
            break
        n = 0
        while i < j and n < 50:
            n += len(D[i])
            i += 1
    return out


def feats(w, four=False):
    f = set()
    n = 0
    pr = 0
    E = []
    for q in w:
        n += len(q)
        pr += sum(x in PRON for x in q)
        E.append(q[-1])
        for i, x in enumerate(q):
            f.add("w:" + B.get(x, x))
            if i + 1 < len(q):
                f.add("p:" + x + " " + q[i + 1])
            if i + 2 < len(q):
                f.add("p:" + x + " " + q[i + 1] + " " + q[i + 2])
        s = " ".join(q) + " "
        for k, r in T.items():
            if r.search(s):
                f.add("t:" + k)
    for i in range(len(E)):
        for d in (1, 2):
            if i + d < len(E) and E[i] != E[i + d]:
                f.add("r:" + " / ".join(sorted((E[i], E[i + d]))))
    L = [len(q) for q in w]
    m = sum(L) / len(L)
    sd = (sum((a - m) ** 2 for a in L) / len(L)) ** 0.5
    f = [x for x in f if not (SLUR.search(x) or set(re.split(r"[ :/]+", x)[1:]) & BAD)]
    return f, [max(0, 0.35 - sd / m) / 0.35, min(pr / n, 0.2) / 0.2, min(n, L0) / L0, float(four)]


def job(l):
    import hashlib

    s, g, y, ls, four = json.loads(l)
    w = wins(ls)
    if not w:
        return None
    if s == "train":
        r = random.Random(int(hashlib.md5(l.encode()).hexdigest()[:8], 16))
        a = w[r.randrange(len(w))]
        if r.random() < 0.25:
            k = max(4, int(len(a) * r.uniform(0.35, 1)))
            a = a[:k]
        w = [a]
    return s, g, y, [feats(a, four) for a in w[:12]]


if __name__ == "__main__":
    t0 = time.time()
    L = open(S + "slop/corpus.jsonl").readlines()
    tr = [l for l in L if l.startswith('["train"')]
    random.seed(1)
    random.shuffle(tr)
    del L
    with Pool(4) as P:
        R = [x for x in P.imap(job, tr, 500) if x]
    y = np.array([r[2] for r in R])
    print("train", len(R), y.mean(), round(time.time() - t0), flush=True)
    ca = collections.Counter()
    ch = collections.Counter()
    for r in R:
        (ca if r[2] else ch).update(r[3][0][0])
    na = y.sum()
    nh = len(y) - na

    def keep(k):
        a, h = ca[k], ch[k]
        pa, ph = (a + 1) / na, (h + 1) / nh
        q = max(pa, ph) / min(pa, ph)
        n = a + h
        if k[0] == "t":
            return True
        if k[0] == "w":
            return n >= 250 and q >= 1.35 and len(k) > 3
        if k[0] == "p":
            return n >= 130 and q >= 2.6
        return n >= 90 and q >= 2.5

    V = [k for k in set(ca) | set(ch) if keep(k)]
    V.sort()
    ix = {k: i for i, k in enumerate(V)}
    print("features", len(V), collections.Counter(k[0] for k in V), flush=True)

    def mat(rows):
        I = [0]
        J = []
        D = []
        for f, s in rows:
            for x in f:
                if x in ix:
                    J.append(ix[x])
                    D.append(1.0)
            for i, v in enumerate(s):
                J.append(len(V) + i)
                D.append(v)
            I.append(len(J))
        return csr_matrix((D, J, I), shape=(len(I) - 1, len(V) + 4))

    X = mat([r[3][0] for r in R])
    m = LogisticRegression(C=0.05, max_iter=300, class_weight="balanced").fit(X, y)
    w = m.coef_[0]
    print("fit", round(time.time() - t0), "struct even/pron/len/four", w[-4:], "b", m.intercept_)
    sdv = np.array([((ca[k] + ch[k]) / len(y)) ** 0.5 for k in V])
    im = abs(w[:-4]) * sdv
    V = [V[i] for i in np.argsort(-im)[:2600] if abs(w[i]) >= 0.06] + [k for k in V if k[0] == "t"]
    V = sorted(set(V))
    ix = {k: i for i, k in enumerate(V)}
    X = mat([r[3][0] for r in R])
    m = LogisticRegression(C=0.05, max_iter=300, class_weight="balanced").fit(X, y)
    w = m.coef_[0]
    print("pruned", len(V), collections.Counter(k[0] for k in V), "struct", w[-4:], m.intercept_)
    for _ in range(8):
        ok = [i for i, k in enumerate(V) if w[i] * ((ca[k] + 1) / na - (ch[k] + 1) / nh) > 0 and abs(w[i]) >= 0.03]
        if len(ok) == len(V):
            break
        V = [V[i] for i in ok]
        ix = {k: i for i, k in enumerate(V)}
        X = mat([r[3][0] for r in R])
        m = LogisticRegression(C=0.05, max_iter=300, class_weight="balanced").fit(X, y)
        w = m.coef_[0]
        print("sign-consistent", len(V), flush=True)
    fr = {k: (round(100 * ca[k] / na, 2), round(100 * ch[k] / nh, 2)) for k in V}
    pickle.dump((V, w, float(m.intercept_[0]), fr), open(S + "slop/model.pkl", "wb"))
    o = np.argsort(w[:-4])
    print("HUMAN", " | ".join(f"{V[i]} {w[i]:.2f}" for i in o[:60]))
    print("AI", " | ".join(f"{V[i]} {w[i]:.2f}" for i in o[::-1][:60]))
