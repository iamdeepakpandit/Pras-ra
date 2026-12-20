import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ScienceDoc/1.0"}


def search_commons(query, file_type="video", limit=6):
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
    time.sleep(2.5)
    info_url = (
        "https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo"
        f"&titles={urllib.parse.quote('|'.join(titles))}&iiprop=url|size|mime&format=json"
    )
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


extra2 = {}
for kind, cq in [
    ("video", "flint"),
    ("video", "blacksmith"),
    ("video", "microscope"),
    ("video", "laser"),
    ("video", "transistor"),
    ("video", "smartphone"),
]:
    time.sleep(3.5)
    try:
        res = search_commons(cq, kind, 6)
        extra2[f"{kind}:{cq}"] = res
        print(f"[Commons {kind}: {cq}] -> {len(res)}", flush=True)
        for r in res[:4]:
            print(f"   {r['title']} | {r['size']/1e6:.2f}MB | {r['width']}x{r['height']}", flush=True)
    except Exception as e:
        print(f"Commons err {cq}: {e}", flush=True)

with open(os.path.join(ROOT, "media_catalog_extra2.json"), "w", encoding="utf-8") as f:
    json.dump(extra2, f, indent=2)
