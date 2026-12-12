import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

to_ignore = ["professor","adjunct","assistant","received","honor","degree","doctor","tandon","school","university","engineering","research","phd"]
stop_words = list(ENGLISH_STOP_WORDS.union(to_ignore))
#load scraped faculty profiles
with open("faculty_kept.json") as f: 
    people=json.load(f)

#who are they and what are their interests
names=[p["name"] for p in people]
info=[p["interests"] for p in people]
print(len(info), info[0][:200])

#now TF-IDF
vec=TfidfVectorizer(stop_words=stop_words,ngram_range=(1,2),max_df=0.5, min_df=2)
X=vec.fit_transform(info)
terms=vec.get_feature_names_out()
print(X.shape)


weights=X[0].toarray()[0]
print(len(weights), weights.max())
    