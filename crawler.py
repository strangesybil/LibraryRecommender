import json
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://engineering.nyu.edu"
DIRECTORY = BASE+ "/staff-directory"
HEADERS = {"User-Agent": "LibraryRecommenderNYU (rk5656@nyu.edu)"}
DELAY = 1.5 #politeness
MAILTO = "rk5656@nyu.edu"

def get(url, params=None):
    time.sleep(DELAY) #be polite
    r=requests.get(url, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status() #did it fail
    return r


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

people=get_faculty(max_pages=2)
print(len(people))
for p in people[:5]:
    print(p)