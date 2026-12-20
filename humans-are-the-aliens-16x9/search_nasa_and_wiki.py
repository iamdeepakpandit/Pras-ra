import json
import time
import urllib.parse
import urllib.request

HEADERS = {"User-Agent": "PanspermiaDocumentaryBot/1.0 (https://example.org; contact@example.org)"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


print("=== NASA EXTRA VIDEOS ===")
for q in ["Earth horizon ISS 4K", "meteor Earth atmosphere", "Ryugu", "astrobiology life space", "OSIRIS-REx Utah desert"]:
    url = "https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(q)
    data = get_json(url)
    items = data.get("collection", {}).get("items", [])[:4]
    print(f"\n[{q}]")
    for it in items:
        d = it["data"][0]
        print(" ", d.get("nasa_id"), "|", d.get("title"), "|", it.get("href"))
    time.sleep(0.25)

print("\n=== NASA REAL IMAGES (Bennu / Ryugu / Murchison / Earth) ===")
for q in ["Ryugu Hayabusa2", "Murchison meteorite", "Bennu asteroid surface", "OSIRIS-REx capsule Utah"]:
    url = "https://images-api.nasa.gov/search?media_type=image&q=" + urllib.parse.quote(q)
    data = get_json(url)
    items = data.get("collection", {}).get("items", [])[:3]
    print(f"\n[IMG: {q}]")
    for it in items:
        d = it["data"][0]
        links = it.get("links", [])
        thumb = links[0].get("href") if links else ""
        print(" ", d.get("nasa_id"), "|", d.get("title"), "|", thumb)
    time.sleep(0.25)

print("\n=== WIKIPEDIA PAGE IMAGES (Scientists + Murchison + Ryugu + Tardigrade) ===")
pages = [
    "Svante_Arrhenius",
    "Fred_Hoyle",
    "Chandra_Wickramasinghe",
    "Francis_Crick",
    "Murchison_meteorite",
    "Hayabusa2",
    "162173_Ryugu",
    "Tardigrade",
]
for p in pages:
    try:
        data = get_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{p}")
        orig = data.get("originalimage", {}).get("source")
        thumb = data.get("thumbnail", {}).get("source")
        print(f"  {p}: orig={orig} | thumb={thumb}")
    except Exception as e:
        print(f"  {p}: ERR {e}")
    time.sleep(0.4)
