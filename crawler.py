import json
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://engineering.nyu.edu"
DIRECTORY = BASE+ "/staff-directory"
HEADERS = {"User-Agent: LibraryRecommenderNYU (rk5656@nyu.edu)"}
DELAY = 1.5 #politeness
MAILTO = "rk5656@nyu.edu"

def get(url):
    time.sleep(DELAY) #be polite
    r=requests.get(url, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status() #did it fail
    return r


#faculty 