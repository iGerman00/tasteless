"""Human test songs the model never trains on."""

from tasteless.scoring import *
import csv
import zipfile
import io

csv.field_size_limit(10**8)
random.seed(9)
n = collections.Counter()
o = open(S + "slop/ext.jsonl", "w")


def put(g, t):
    p = parse(t)
    if p:
        o.write(json.dumps(["ext", g, 0, p["lines"], bool(p["four"])]) + "\n")
        n[g] += 1


for r in csv.DictReader(open(DS + "n3/songs.csv", encoding="utf8", errors="ignore")):
    if random.random() < 0.045 and r["year"][:4] <= "2021":
        put("sp_" + r["genre"] + ("_small" if float(r["total_artist_followers"] or 0) < 1e5 else "_big"), r["lyrics"])
for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(DS + "n1/a.zip").open("data/songs.csv"), "utf8", errors="ignore")):
    if r["release_date"][:4] >= "2024":
        put("hits2024_25", r["lyrics"] or "")
print(n)
