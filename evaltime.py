import json, random, csv
random.seed(42)
with open("rankings.json", "r") as f:
    rankings = json.load(f)

papers = {}

with open("resources.jsonl") as f: 
    for line in f:
        p = json.loads(line)
        papers[p["id"]] = p

sample = ["Torsten Suel"]+random.sample([n for n in rankings if n!="Torsten Suel"],4) #choosing prof. torsten and a few oterhs for eval

rows = []
for name in sample: 
    rows = []
for name in sample:
    mix = {d["id"] for d in rankings[name]["withoutboost"]} | {d["id"] for d in rankings[name]["withboost"]} #putting boosted and bm25 papers together and making sure there are no dupes
    mix = list(mix)
    random.shuffle(mix)
    for pid in mix:
        rows.append([name, pid, papers[pid]["title"], papers[pid]["date"], papers[pid]["abstract"][:500], ""])

with open("judgments.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["professor", "id", "title", "year", "abstract", "relevant"])
    w.writerows(rows)
print("Professor:", sample)
print("Evaluate these papers:", len(rows))

