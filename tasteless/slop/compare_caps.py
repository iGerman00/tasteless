"""Compare ways to combine stretches and cap human credit."""

from tasteless.paths import ROOT
import pickle
import numpy as np
import collections
from sklearn.metrics import roc_auc_score

R = pickle.load(open(ROOT + "slop/ev.pkl", "rb"))


def sc(p, cap, k, agg):
    v = sorted((a + c - min(-b, cap + k * a) for a, b, c, _ in p), reverse=True)
    return v[0] if agg == "max" else sum(v[:2]) / len(v[:2]) if agg == "top2" else sum(v) / len(v)


for agg in ("mean", "top2", "max"):
    for cap, k in ((99, 0), (2, 0.5), (1.5, 0.4), (1, 0.3), (1, 0)):
        G = collections.defaultdict(list)
        for s, g, y, p in R:
            G[s, g].append(sc(p, cap, k, agg))
        hum = np.concatenate([G[k] for k in G if k[0] == "test" and k[1][:3] == "hum"])
        ai = np.concatenate([G[k] for k in G if k[0] == "test" and k[1][:4] == "suno"])
        t = np.quantile(hum, 0.95)
        ext = np.concatenate([v for k, v in G.items() if k[0] == "ext" and k[1][:2] == "sp"])
        r = lambda s, g: round(100 * float(np.mean(np.array(G[s, g]) > t)))
        print(
            agg,
            cap,
            k,
            "AUC %.3f" % roc_auc_score([1] * len(ai) + [0] * len(hum), np.r_[ai, hum]),
            "| catch@5%FPR",
            {g: r("test", g) for g in ("suno2024", "suno2025", "suno2026")},
            {g: r("unseen", g) for g in ("udio", "riffusion", "arena")},
            "| human flagged spotify",
            round(100 * float(np.mean(ext > t)), 1),
            "rock small",
            r("ext", "sp_Rock_small"),
            "hits",
            r("ext", "hits2024_25"),
            "| atk",
            {g: r("atk", g) for s, g in G if s == "atk"},
        )
