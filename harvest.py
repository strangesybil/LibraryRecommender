import json 
import time 
import requests
import os
API_KEY=os.environ["OPENALEX_KEY"]

MAILTO="rk5656@nyu.edu" #faster poilite queue
WORKS = "https://api.openalex.org/works"


with open("queries.json") as f: 
    queries=json.load(f)

def rebuild_abstract(inv): #because the abstract is intiialu in an inverated index
    if not inv: #check if we have an abstract avail or not
          return ""
    words={}
    for word, positions in inv.items():
        for p in positions:
            words[p] = word
    return " ".join(words[i] for i in sorted(words)) #wort the dict keys


def search_works(terms,n):
    params = {
            "search": " OR ".join(f'"{t}"' for t in terms),
            "filter": "publication_year:>2023,has_abstract:true",
            "per-page":n,
            "select": "id,title,publication_year,type,cited_by_count,abstract_inverted_index,publication_date,referenced_works",
            "mailto": MAILTO,
            "api_key": API_KEY,
        }
    r = requests.get(WORKS, params=params, timeout=30)
    if r.status_code==429:
        time.sleep(30)
        r=requests.get(WORKS,params=params, timeout=30)
        r.raise_for_status()
    suggested_works=[]
    for w in r.json()["results"]:
        suggested_works.append({
            "id":w["id"],
            "title":w["title"],
            "date":w["publication_year"],
            "type":w["type"],
            "citations":w["cited_by_count"],
            "abstract":rebuild_abstract(w["abstract_inverted_index"]),
            "references": w["referenced_works"]
        })
    return suggested_works

with open("queries.json") as f: 
    queries=json.load(f)

def save(resources):
    with open("resources.jsonl", "w") as f:
        for p in resources.values():
            f.write(json.dumps(p) + "\n")

resources = {} #dupes
failed=[]
try:
    with open("resources.jsonl") as f:
        for line in f:
            p=json.loads(line)
            resources[p["id"]] = p
except FileNotFoundError:
    pass

already_loaded = {name for p in resources.values() for name in p.get("matched", [])}
print("Done ", len(resources), " papers | ",len(already_loaded), "acquired")
for i, (name, terms) in enumerate(queries.items()):
    if not terms:
        continue
    if name in already_loaded:       # ← add this: skip professors already harvested
        continue
    try:
        papers = search_works(terms[:5], n=25) #most impt 5 terms
    except requests.exceptions.RequestException as e:
        failed.append(name)
        if len(failed) <= 3:
            print("FAILED:", name, "-", e)
        continue

    for p in papers:
        if p["id"] not in resources:
            p["matched"] = []
            resources[p["id"]] = p
        resources[p["id"]]["matched"].append(name)

    time.sleep(0.2)
    if i % 50 == 0:
        print(i, "professors |", len(resources), "papers so far")
        save(resources)

save(resources)

print("Papers:", len(resources), "| Failed:", len(failed))