import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
VIDEO_DIR = os.path.join(ROOT, "assets", "video")
IMG_DIR = os.path.join(ROOT, "assets", "images")
os.makedirs(VIDEO_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DocScience/1.0 (mailto:research@example.com)"}


def search_commons(query, file_type="video", limit=8):
    # Search Wikimedia Commons File namespace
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
    time.sleep(1.5)
    req2 = urllib.request.Request(info_url, headers=HEADERS)
    with urllib.request.urlopen(req2, timeout=20) as resp2:
        info = json.loads(resp2.read().decode("utf-8"))
    results = []
    for page in info.get("query", {}).get("pages", {}).values():
        ii = page.get("imageinfo", [{}])[0]
        if ii.get("url"):
            results.append({
                "title": page.get("title"),
                "url": ii["url"],
                "size": ii.get("size", 0),
                "mime": ii.get("mime", ""),
                "width": ii.get("width", 0),
                "height": ii.get("height", 0),
            })
    return results


def download(url, out_path, max_mb=70):
    if os.path.exists(out_path) and os.path.getsize(out_path) > 5000:
        print("CACHED:", os.path.basename(out_path))
        return True
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        cl = int(resp.headers.get("Content-Length", "0") or "0")
        if cl > max_mb * 1024 * 1024:
            print(f"SKIP > {max_mb}MB ({cl/1e6:.1f}MB):", os.path.basename(out_path))
            return False
        data = resp.read()
    with open(out_path, "wb") as f:
        f.write(data)
    print(f"DOWNLOADED: {os.path.basename(out_path)} ({len(data)/1e6:.2f} MB)")
    return True


QUERIES = [
    ("video", "flint sparks fire", "flint_sparks"),
    ("video", "molten metal bronze pouring foundry", "molten_bronze"),
    ("video", "high voltage electric arc plasma", "electric_arc"),
    ("video", "vacuum tube glowing electronics", "vacuum_tube"),
    ("video", "silicon wafer cleanroom semiconductor", "silicon_wafer"),
    ("video", "microchip processor wafer microscope", "microchip_zoom"),
    ("video", "quartz crystal sand microscope", "quartz_sand"),
    ("bitmap", "silicon wafer lithography euv", "wafer_photo"),
    ("bitmap", "vintage vacuum tube glowing", "tube_photo"),
    ("bitmap", "smartphone processor die macro", "chip_die_photo"),
]

found_log = {}
for kind, q, tag in QUERIES:
    try:
        res = search_commons(q, kind, limit=6)
        found_log[tag] = res
        print(f"\n=== {tag} ({q}) -> {len(res)} matches ===")
        for r in res:
            print(f"  {r['title']} | {r['size']/1e6:.2f}MB | {r['width']}x{r['height']} | {r['mime']}")
        time.sleep(3.0)
    except Exception as e:
        print(f"Error on {tag}: {e}")
        time.sleep(3.0)

with open(os.path.join(ROOT, "commons_search.json"), "w", encoding="utf-8") as f:
    json.dump(found_log, f, indent=2)
print("\nSearch complete!")
