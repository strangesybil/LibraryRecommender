import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
import re

to_ignore = ["nyu", "polytechnic","professor","dr","adjunct","assistant","received","honor","degree","doctor","tandon","school","university","engineering","research","phd"]
             
rkeep=["research", "focus", "interest", "work on", "works on", "working on",
        "areas", "studies", "develop", "design", "investigat"]
stop_words = list(ENGLISH_STOP_WORDS.union(to_ignore))
#load scraped faculty profiles
with open("faculty_kept.json") as f: 
    people=json.load(f)

def hone_research(bio):
    sentences=re.split(r"(?<=[.!?])\s+", bio)
    keep = [s for s in sentences if any(c in s.lower() for c in rkeep)]
    return " ".join(keep) if keep else bio

#who are they and what are their interests
names=[p["name"] for p in people]
info=[" ".join([p["research_interests"]]*2+[hone_research(p["bio"])]) for p in people]
print(len(info), info[0][:200])

#now TF-IDF
vec=TfidfVectorizer(stop_words=stop_words,ngram_range=(1,2),max_df=0.5, min_df=2)
X=vec.fit_transform(info)
terms=vec.get_feature_names_out()
print(X.shape)


queries = {}
for i in range(len(names)):
    weights = X[i].toarray()[0]
    top = weights.argsort()[-15:][::-1]
    queries[names[i]] = [terms[j] for j in top if weights[j] > 0]

with open("queries.json","w") as f:
    json.dump(queries,f,indent=2)

print(sum(1 for t in queries.values() if not t), "empty queries")
