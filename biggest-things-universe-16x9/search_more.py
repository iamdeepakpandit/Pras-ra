import json
import urllib.request

HEADERS = {"User-Agent": "ScaleUniverseDocBot/1.0"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


nasa_queries = [
    ("NASA SDO", "https://images-api.nasa.gov/search?q=SDO&media_type=video"),
    ("NASA Sun", "https://images-api.nasa.gov/search?q=Sun%20solar%20flare&media_type=video"),
    ("NASA Deep Field", "https://images-api.nasa.gov/search?q=Deep%20Field%20Hubble&media_type=video"),
    ("NASA Galaxy", "https://images-api.nasa.gov/search?q=galaxy%20zoom&media_type=video"),
    ("NASA Blue Marble", "https://images-api.nasa.gov/search?q=Earth%20horizon&media_type=video"),
    ("NASA Universe", "https://images-api.nasa.gov/search?q=observable%20universe&media_type=video"),
]

for label, u in nasa_queries:
    print("===", label, "===")
    try:
        res = get_json(u)
        for it in res.get("collection", {}).get("items", [])[:5]:
            d = it["data"][0]
            print(" ", d.get("nasa_id"), "|", d.get("title"))
    except Exception as e:
        print("  ERR:", e)

print("=== Commons Video Searches ===")
for term in ["SDO+Sun+4K+webm", "Milky+Way+zoom+webm", "Laniakea+webm", "Hubble+Ultra+Deep+Field", "Earth+rotation+webm"]:
    try:
        res = get_json(f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srsearch={term}&srlimit=5&format=json")
        print("Term:", term, "->", [x["title"] for x in res.get("query", {}).get("search", [])])
    except Exception as e:
        print("ERR:", term, e)
