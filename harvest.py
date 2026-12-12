import json 
import time 
import requests

MAILTO="rk5656@nyu.edu" #faster poilite queue
WORKS = "https://api.openalex.org/works"

params = {
    "search": "information retrieval",
    "filter": "publication_year:>2023",
    "per-page": 5,
    "select": "id,title,publication_year,type,cited_by_count,abstract_inverted_index",
    "mailto": MAILTO
}

r = requests.get(WORKS, params=params, timeout=30)
r.raise_for_status()
for w in r.json()["results"]:
    print(w["publication_year"], "|", w["type"], "|", w["title"])
    time.sleep(1)  # polite delay between requests