import json
import urllib.parse
import urllib.request

HEADERS = {"User-Agent": "ScaleUniverseDocBot/1.0"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


queries = [
    ("NASA SDO Sun video", "https://images-api.nasa.gov/search?q=SDO%20Sun%20Thermonuclear&media_type=video"),
    ("NASA Solar flares video", "https://images-api.nasa.gov/search?q=Solar%20Dynamics%20Observatory%204K&media_type=video"),
    ("NASA Milky Way pan video", "https://images-api.nasa.gov/search?q=Milky%20Way%20galactic%20center&media_type=video"),
    ("NASA Hubble galaxy video", "https://images-api.nasa.gov/search?q=Hubble%20galaxy%20zoom&media_type=video"),
    ("NASA Cosmic Web video", "https://images-api.nasa.gov/search?q=cosmic%20web%20galaxies%20simulation&media_type=video"),
    ("NASA Blue Marble Earth video", "https://images-api.nasa.gov/search?q=Blue%20Marble%20Earth%20spinning&media_type=video"),
]

for label, u in queries:
    print("===", label, "===")
    try:
        res = get_json(u)
        for it in res.get("collection", {}).get("items", [])[:4]:
            d = it["data"][0]
            print(" ", d.get("nasa_id"), "|", d.get("title"))
    except Exception as e:
        print("  ERR:", e)

print("=== Wikimedia Commons checks ===")
wiki_q = "https://commons.wikimedia.org/w/api.php?action=query&titles=File:VY_Canis_Majoris.jpg|File:Abell_2029.jpg|File:IC_1101.jpg|File:Laniakea_Supercluster.jpg|File:Large-scale_structure_of_light_distribution_in_the_universe.jpg|File:Observable_universe_logarithmic_illustration.png&prop=imageinfo&iiprop=url|size&format=json"
try:
    w = get_json(wiki_q)
    for pid, pd in w.get("query", {}).get("pages", {}).items():
        if "imageinfo" in pd:
            ii = pd["imageinfo"][0]
            print(" ", pd["title"], ii.get("size"), ii["url"])
except Exception as e:
    print("  WIKI ERR:", e)
