import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(ROOT, "assets", "images")
VID_DIR = os.path.join(ROOT, "assets", "video")
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(VID_DIR, exist_ok=True)

HEADERS = {"User-Agent": "PanspermiaDocumentaryBot/1.1 (educational-research)"}


def get_json(url, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print(f"JSON attempt {attempt+1} failed for {url[:80]}: {e}")
            time.sleep(5 * (attempt + 1))
    return None


def download_file(url, dest, retries=3):
    if os.path.exists(dest) and os.path.getsize(dest) > 5000:
        print("Cached:", os.path.basename(dest), os.path.getsize(dest))
        return True
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
                while True:
                    chunk = r.read(131072)
                    if not chunk:
                        break
                    f.write(chunk)
            print("Downloaded:", os.path.basename(dest), os.path.getsize(dest))
            return True
        except Exception as e:
            print(f"DL attempt {attempt+1} failed for {os.path.basename(dest)}: {e}")
            time.sleep(5 * (attempt + 1))
    return False


# 1. NASA OSIRIS-REx capsule landing & sample reveal search
print("--- NASA Capsule Landing Search ---")
nasa_q = get_json("https://images-api.nasa.gov/search?q=OSIRIS-REx%20capsule%20Utah&media_type=video")
if nasa_q:
    for item in nasa_q.get("collection", {}).get("items", [])[:6]:
        d = item["data"][0]
        print("NASA:", d.get("nasa_id"), "|", d.get("title"))

# Try downloading the short OSIRIS-REx capsule landing / recovery video if found
for item in (nasa_q or {}).get("collection", {}).get("items", [])[:3]:
    cid = item["data"][0]["nasa_id"]
    if any(k in item["data"][0].get("title", "").lower() for k in ["land", "recovery", "touch", "capsule", "utah", "highlight"]):
        curl = urllib.parse.quote(f"https://images-assets.nasa.gov/video/{cid}/collection.json", safe=":/")
        items = get_json(curl)
        if items:
            # Prefer ~medium.mp4 or ~large.mp4 (skip multi-GB originals if medium exists)
            pick = next((u for u in items if u.endswith("~medium.mp4")), None) or next((u for u in items if u.endswith("~large.mp4")), None) or next((u for u in items if u.endswith(".mp4")), None)
            if pick:
                pick_enc = urllib.parse.quote(pick.replace("http://", "https://"), safe=":/~")
                safe_name = "bennu_utah_" + "".join(c if c.isalnum() else "_" for c in cid[:22]) + ".mp4"
                download_file(pick_enc, os.path.join(VID_DIR, safe_name))
                break

# 2. Wikimedia Commons Hayabusa2 & Ryugu footage/photos (5s polite spacing)
print("--- Wikimedia Commons Hayabusa2 Search ---")
time.sleep(4)
search_url = "https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srsearch=Hayabusa2+Ryugu&srlimit=15&format=json"
res = get_json(search_url)
titles = [x["title"] for x in (res or {}).get("query", {}).get("search", [])]
print("Found Commons titles:", titles)

wanted = [
    "File:Hayabusa2 ascends from asteroid Ryugu.webm",
    "File:Hayabusa2 sample return capsule entering atmosphere.jpg",
    "File:Ryugu touchdown image.jpg",
    "File:Hayabusa2-211211ka.jpg",
]
for t in titles:
    if (".webm" in t.lower() or "touchdown" in t.lower() or "capsule" in t.lower()) and t not in wanted:
        wanted.append(t)
wanted = wanted[:6]

time.sleep(4)
titles_param = urllib.parse.quote("|".join(wanted))
info = get_json(f"https://commons.wikimedia.org/w/api.php?action=query&titles={titles_param}&prop=imageinfo&iiprop=url|size&format=json")
for pid, pd in (info or {}).get("query", {}).get("pages", {}).items():
    if "imageinfo" in pd:
        ii = pd["imageinfo"][0]
        url = ii["url"]
        size = ii.get("size", 0)
        ext = os.path.splitext(url.split("?")[0])[1].lower()
        print("Commons:", pd["title"], size, ext, url)
        if size < 60_000_000:
            time.sleep(4)
            out_dir = VID_DIR if ext in (".webm", ".mp4", ".gif") else IMG_DIR
            clean_name = "hayabusa2_" + "".join(c if c.isalnum() else "_" for c in pd["title"].replace("File:", ""))[:32] + ext
            download_file(url, os.path.join(out_dir, clean_name))
