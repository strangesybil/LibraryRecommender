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

def get(url):
    time.sleep(DELAY) #be polite
    r=requests.get(url, params=None, headers=HEADERS, timeout=20)
    r.raise_for_status() #did it fail
    return r

soup = BeautifulSoup(get(DIRECTORY).text, "html.parser")

links = soup.select("div.h3 a")
for link in links: 
    h3=link.find_parent("div", class_="h3")
    title_div = h3.find_next_sibling("div")
    strong = title_div.find("strong") if title_div else None
    title = strong.get_text(strip=True) if strong else ""
    print(link.get_text(strip=True), "|", title, "|", link["href"])