import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ScienceDoc/1.0"}


def search_archive(query, rows=6):
    q = f"({query}) AND mediatype:movies"
    url = (
        "https://archive.org/advancedsearch.php?"
        f"q={urllib.parse.quote(q)}&fl[]=identifier,title,downloads&rows={rows}&output=json"
    )
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for doc in data.get("response", {}).get("docs", []):
        ident = doc["identifier"]
        meta_url = f"https://archive.org/metadata/{ident}/files"
        req2 = urllib.request.Request(meta_url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req2, timeout=20) as r2:
                files = json.loads(r2.read().decode("utf-8")).get("result", [])
            mp4s = [f for f in files if f.get("name", "").lower().endswith(".mp4") and int(f.get("size", 0) or 0) < 80_000_000]
            if mp4s:
                mp4s.sort(key=lambda x: int(x.get("size", 0) or 0), reverse=True)
                best = mp4s[0]
                out.append({
                    "identifier": ident,
                    "title": doc.get("title", ""),
                    "url": f"https://archive.org/download/{ident}/{urllib.parse.quote(best['name'])}",
                    "size": int(best.get("size", 0) or 0),
                })
        except Exception:
            pass
    return out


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


extra = {"archive": {}, "commons_extra": {}}
for aq in [
    "semiconductor silicon wafer",
    "molten metal furnace",
    "vacuum tube electronics",
    "optical lens glass",
    "transistor computer",
]:
    try:
        res = search_archive(aq, 4)
        extra["archive"][aq] = res
        print(f"[Archive: {aq}] -> {len(res)}")
        for r in res[:3]:
            print(f"   {r['identifier']} | {r['size']/1e6:.1f}MB | {r['title']}")
    except Exception as e:
        print(f"Archive err {aq}: {e}")

for kind, cq in [
    ("video", "silicon wafer"),
    ("video", "semiconductor"),
    ("video", "photolithography"),
    ("video", "vacuum tube"),
    ("video", "glassblowing"),
    ("video", "fire sparks"),
    ("bitmap", "silicon wafer"),
    ("bitmap", "photolithography"),
]:
    time.sleep(3.5)
    try:
        res = search_commons(cq, kind, 6)
        extra["commons_extra"][f"{kind}:{cq}"] = res
        print(f"[Commons {kind}: {cq}] -> {len(res)}")
        for r in res[:3]:
            print(f"   {r['title']} | {r['size']/1e6:.2f}MB | {r['width']}x{r['height']}")
    except Exception as e:
        print(f"Commons err {cq}: {e}")

with open(os.path.join(ROOT, "media_catalog_extra.json"), "w", encoding="utf-8") as f:
    json.dump(extra, f, indent=2)
