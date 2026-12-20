import json
import time
import urllib.parse
import urllib.request

HEADERS = {"User-Agent": "PanspermiaDocumentaryBot/1.0 (mailto:contact@example.org)"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


for q in ["OSIRIS-REx capsule Utah", "asteroid impact", "Earth horizon ISS", "tardigrade", "Hayabusa"]:
    url = "https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(q)
    data = get_json(url)
    items = data.get("collection", {}).get("items", [])[:4]
    print(f"\nNASA VIDEO [{q}]:")
    for it in items:
        d = it["data"][0]
        print(" ", d.get("nasa_id"), "|", d.get("title"), "|", it.get("href"))
    time.sleep(0.25)

print("\n=== ARCHIVE.ORG NASA/JAXA VIDEO SEARCH ===")
for q in ["Hayabusa2 Ryugu", "OSIRIS-REx capsule", "Murchison meteorite"]:
    url = (
        "https://archive.org/advancedsearch.php?q="
        + urllib.parse.quote(q)
        + "&fl[]=identifier,title,mediatype&rows=5&output=json"
    )
    data = get_json(url)
    docs = data.get("response", {}).get("docs", [])
    print(f"\nArchive [{q}]:")
    for doc in docs:
        print(" ", doc.get("mediatype"), "|", doc.get("identifier"), "|", doc.get("title"))
    time.sleep(0.25)
