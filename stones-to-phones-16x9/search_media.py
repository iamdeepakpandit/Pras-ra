import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ScienceDoc/1.0"}


def search_commons(query, file_type="video", limit=10):
    q = f"{query} filetype:{file_type}" if file_type else query
    url = (
        "https://commons.wikimedia.org/w/api.php?action=query&list=search"
        f"&srsearch={urllib.parse.quote(q)}&srnamespace=6&srlimit={limit}&format=json"
    )
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    titles = [item["title"] for item in data.get("query", {}).get("search", [])]
    if not titles:
        return []
    info_url = (
        "https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo"
        f"&titles={urllib.parse.quote('|'.join(titles))}&iiprop=url|size|mime&format=json"
    )
    time.sleep(1.0)
    req2 = urllib.request.Request(info_url, headers=HEADERS)
    with urllib.request.urlopen(req2, timeout=20) as resp2:
        info = json.loads(resp2.read().decode("utf-8"))
    out = []
    for p in info.get("query", {}).get("pages", {}).values():
        ii = p.get("imageinfo", [{}])[0]
        if ii.get("url"):
            out.append({
                "title": p.get("title"),
                "url": ii["url"],
                "size": ii.get("size", 0),
                "width": ii.get("width", 0),
                "height": ii.get("height", 0),
                "mime": ii.get("mime", ""),
            })
    return out


def search_nasa_videos(query, limit=6):
    url = f"https://images-api.nasa.gov/search?q={urllib.parse.quote(query)}&media_type=video&page_size={limit}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for item in data.get("collection", {}).get("items", []):
        d = item["data"][0]
        nasa_id = d["nasa_id"]
        out.append({"nasa_id": nasa_id, "title": d.get("title", "")})
    return out


COMMONS_Q = [
    ("video", "spark"),
    ("video", "foundry"),
    ("video", "molten"),
    ("video", "electric arc"),
    ("video", "tesla coil"),
    ("video", "silicon wafer"),
    ("video", "semiconductor"),
    ("video", "photolithography"),
    ("video", "microchip"),
    ("video", "vacuum tube"),
    ("video", "smartphone"),
    ("video", "glassblowing"),
    ("bitmap", "photolithography wafer"),
    ("bitmap", "microprocessor die"),
    ("bitmap", "flint stone"),
]

results = {"commons": {}, "nasa": {}}
for kind, q in COMMONS_Q:
    try:
        res = search_commons(q, kind, 6)
        results["commons"][f"{kind}:{q}"] = res
        print(f"[Commons {kind}: {q}] -> {len(res)}")
        for r in res[:4]:
            print(f"   {r['title']} | {r['size']/1e6:.2f}MB | {r['width']}x{r['height']}")
        time.sleep(1.8)
    except Exception as e:
        print(f"Err {q}: {e}")

for nq in ["silicon wafer cleanroom", "microchip spacecraft", "laser plasma vacuum"]:
    try:
        res = search_nasa_videos(nq, 4)
        results["nasa"][nq] = res
        print(f"[NASA: {nq}] -> {len(res)}")
        for r in res:
            print(f"   {r['nasa_id']} | {r['title']}")
    except Exception as e:
        print(f"NASA Err {nq}: {e}")

with open(os.path.join(ROOT, "media_catalog.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
