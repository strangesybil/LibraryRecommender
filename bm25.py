import json, math, re
from collections import Counter
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from collections import defaultdict
#scrape profiles
#get papers from openalex
#build bm25 for the papers

stop_words = ENGLISH_STOP_WORDS

def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in stop_words] 

with open("queries.json") as f:
    queries = json.load(f)

papers={}

with open("resources.jsonl") as f: 
    for line in f: 
        p = json.loads(line)
        papers[p["id"]]=p


termfreq={pid: Counter(tokenize((p["title"] or "")+" "+p["abstract"])) for pid, p in papers.items()}
print(len(termfreq), "papers that were tokenized")

#corpus stats
numPapers=len(termfreq)
total_terms = {pid: sum(c.values()) for pid, c in termfreq.items()}
avgdl = sum(total_terms.values()) / numPapers

df=Counter()
for c in termfreq.values():
    df.update(c.keys())

#now time for bm25

def bm25(query_tokens,pid,k1=1.2,b=0.75):
    score = 0
    d1=total_terms[pid]
    for q in query_tokens: 
        f=termfreq[pid].get(q,0)
        if f == 0: 
            continue
        idf = math.log((numPapers - df[q] + 0.5) / (df[q] + 0.5)+1)
        score += idf*((f*(k1+1)/(f+k1*(1-b+b*d1/avgdl))))
    return score

#okay now rank each professor's papers by how good they are ie. relevant
professor_papers = defaultdict(list) # first match to prof
for pid, p in papers.items():
    for name in p["matched"]: 
        professor_papers[name].append(pid)
print(len(professor_papers["Torsten Suel"]), "papers for Torsten, unranked")

def rank(name, k=10): #rank with bm25
    q = tokenize(" ".join(queries[name]))
    scored = [(bm25(q,pid),pid) for pid in professor_papers[name]]
    scored.sort(reverse=True)
    return scored[:k]

for score,pid in rank("Torsten Suel"): 
    print("Now, ranked: ",round(score, 2), papers[pid]["date"], "|", papers[pid]["title"])

years = [p["date"] for p in papers.values() if p["date"]]
min_y,max_y=min(years),max(years)
#query terms are the tfidf 
#now by recency
def recencyboost(pid):
    year = papers[pid]["date"] or min_y
    return (year-min_y)/(max_y-min_y) if max_y > min_y else 1.0


def rankboth(name, k=10, alpha=0.8): #recency is only a 20% bosost
    q = tokenize(" ".join(queries[name]))
    raw = {pid: bm25(q,pid) for pid in professor_papers[name]}
    top = max(raw.values()) or 1 #idk i neded to decide whether i want a diff algo for this instead
    without_recency = sorted(raw,key=raw.get,reverse=True)[:k]
    final = {pid: alpha*raw[pid]/top+(1-alpha)*recencyboost(pid) for pid in raw}
    now_boosted=sorted(final,key=final.get,reverse=True)[:k]
    return without_recency, now_boosted


rankings = {}


for name in queries: 
    if not professor_papers[name]:
        continue 
    withboost,withoutboost = rankboth(name)
    rankings[name]={
        "withboost": [{"id": pid, "title": papers[pid]["title"], "year": papers[pid]["date"]} for pid in withboost],
        "withoutboost": [{"id": pid, "title": papers[pid]["title"], "year": papers[pid]["date"]} for pid in withoutboost]
    }

with open("rankings.json", "w") as f:
    json.dump(rankings, f, indent=2)
print("Rankings locked for ", len(rankings), "professors")