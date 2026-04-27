#beautiful soup reads HTML, and organizes it amongst other things

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin #imports urlib to make relative URL's, full

url = "https://github.com/jojosrepositories"

response = requests.get(url)

if response.status_code == 200:
    soup = BeautifulSoup(response.text, "lxml") # beautiful soup argues response.text and lxml, a parsing-library

    full_urls = []
    page_jumps = []
    relative_urls = []

    for link in soup.find_all("a"): # a-tag finds all "links"
        href = link.get("href") # extracts links from a-tags, href = hyper text link location

        if not href:
            continue

        # Page-jump links
        if href.startswith("#"):
            page_jumps.append(href)

        # Full URLs
        elif href.startswith("http"): # else-if
            full_urls.append(href)

        # Relative URLs
        else:
            full_url = urljoin(url, href) # full url argues the url and hyperlink
            relative_urls.append(full_url)

    print("FULL URLS:")
    print("\n".join(full_urls)) # .join "joins" all items into one string

    print("\nPAGE-JUMP LINKS:")
    print("\n".join(page_jumps))

    print("\nRELATIVE → FULL URLS:")
    print("\n".join(relative_urls))

else:
    print("Failed to retrieve page")