import json
import os
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
MEDIA_DIR = os.path.join(ROOT, "assets", "media")
IMG_DIR = os.path.join(ROOT, "assets", "images")
os.makedirs(MEDIA_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)

HEADERS = {"User-Agent": "DocumentaryAssembler/1.0 (https://example.org)"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


print("=== NASA VIDEO SEARCH ===")
nasa_queries = [
    "OSIRIS-REx Bennu sample return capsule",
    "OSIRIS-REx TAG sampling Bennu",
    "Hayabusa2 Ryugu",
    "early Earth bombardment asteroid",
    "ISS Earth orbit night stars",
]
for q in nasa_queries:
    url = "https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(q)
    data = get_json(url)
    items = data.get("collection", {}).get("items", [])[:5]
    print(f"\nQuery: {q} ({len(items)} shown)")
    for it in items:
        d = it["data"][0]
        nid = d.get("nasa_id")
        title = d.get("title")
        href = it.get("href")
        print(f"  - {nid} | {title} | {href}")

print("\n=== WIKIMEDIA COMMONS SEARCH ===")
wiki_queries = [
    "Svante Arrhenius portrait",
    "Fred Hoyle",
    "Chandra Wickramasinghe",
    "Francis Crick",
    "Murchison meteorite",
    "Hayabusa2 Ryugu",
    "Tardigrade SEM",
]
for q in wiki_queries:
    url = (
        "https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6"
        "&format=json&srlimit=5&srsearch=" + urllib.parse.quote(q)
    )
    data = get_json(url)
    hits = data.get("query", {}).get("search", [])
    print(f"\nWiki: {q}")
    for h in hits:
        print("  -", h["title"])
