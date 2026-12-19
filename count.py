import json 


with open("queries.json") as f: 
      queries=json.load(f)

with open("resources.jsonl") as f: 
      resources={p["id"]: p for p in map(json.loads,f)}

found = {}
for p in resources.values():
    for name in p["matched"]:
            found[name]=found.get(name,0)+1

searched=[name for name, t in queries.items() if t]
print("searched", len(searched))
print("skipped (they had no terms)", len(queries) - len(searched))
print("Did not find anything for them to read", sum(1 for name in searched if name not in found))