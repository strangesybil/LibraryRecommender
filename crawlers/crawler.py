import json
import time
import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://engineering.nyu.edu"
DIRECTORY = BASE+ "/staff-directory"
HEADERS = {"User-Agent": "LibraryRecommenderNYU (rk5656@nyu.edu)"}
DELAY = 1.5 #politeness
MAILTO = "rk5656@nyu.edu"

def get(url, params=None,retries=3):
    for attempt in range(retries):
        try: 
            time.sleep(DELAY) #be polite
            r=requests.get(url, params=params, headers=HEADERS, timeout=20)
            r.raise_for_status() #did it fail
            return r
        except requests.RequestException as e:
            print("  retry", attempt + 1, "for", url, "-", type(e).__name__)
    raise RuntimeError(f"Failed to get {url} after {retries} attempts")


#faculty 
def get_faculty(max_pages):

# CHECKPOINT 1: print len(people) and the first 5. Make sure no /staff/ URLs got
# in and that names and titles look right.
    #create dictionary for each faculty member (name, title, url)
    people = []
    seen = set()
    for page in range(max_pages):
        params={"page": page}
        soup = BeautifulSoup(get(DIRECTORY, params).text, "html.parser")
        links=soup.select("div.h3 a")
        new_on_this_page = 0
        for link in links: 
            if "/faculty/" not in link["href"]:
                continue
            url=urljoin(BASE, link["href"])
            if url in seen:
                continue
            h3=link.find_parent("div", class_="h3")
            title_div = h3.find_next_sibling("div")
            strong = title_div.find("strong") if title_div else None
            title = strong.get_text(strip=True) if strong else ""
            seen.add(url)
            people.append({"name": link.get_text(strip=True), "title": title, "url": url})
            new_on_this_page += 1
        if new_on_this_page == 0:
            break  
    
    return people

def scrape_profile(person): 
    soup = BeautifulSoup(get(person["url"]).text, "html.parser")
    el=soup.select_one("div.field--name-field-styled-text")
    text=el.get_text(" ",strip=True) if el else ""
    person["bio"]=re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    label=soup.find(string=lambda s: s and "Research Interests" in s)
    ri=soup.select_one("div.field--name-field-research-interests .field__item")
    person["research_interests"]=ri.get_text("",strip=True) if ri else ""
    return person

#links for each faculty member
with open("faculty_links.json") as f: 
    people = json.load(f)
print("Loaded:", len(people))#profiles for faculty members
failed = []
for i,p in enumerate(people):
    if "research_interests" in p: 
        continue
    try: 
        scrape_profile(p)
    except RuntimeError:
        p["research_interests"]=""
        failed.append(p["url"])
    if i%25==0:
        print(i,"done")
        with open("faculty_links.json", "w") as f:
            json.dump(people, f, indent=2)

with open("faculty_links.json","w") as f: 
    json.dump(people, f,indent=2)

kept = [p for p in people if len(p.get("bio", "")) + len(p.get("research_interests", "")) > 50]
print("Kept:", len(kept)," Failed:", len(failed))