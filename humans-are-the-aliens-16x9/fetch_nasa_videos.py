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

HEADERS = {"User-Agent": "PanspermiaDocumentaryBot/1.0 (https://example.org; contact@example.org)"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 5000:
        print("Cached:", os.path.basename(dest), os.path.getsize(dest))
        return
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            f.write(chunk)
    print("Downloaded:", os.path.basename(dest), os.path.getsize(dest))


# 1. Inspect NASA Video collections for Bennu TAG + Bennu Capsule Return + ISS Earth orbit
nasa_collections = {
    "bennu_tag": "https://images-assets.nasa.gov/video/GSFC_20201021_M13745_TAG/collection.json",
    "bennu_trailer": "https://images-assets.nasa.gov/video/OSIRIS-REx 1st US Asteroid Sample Lands Soon (Official NASA Trailer)/collection.json",
    "bennu_houston": "https://images-assets.nasa.gov/video/jsc2023m000177_OSIRIS-REx_Sample _Return_Capsule_Lands_in_Houston_230925/collection.json",
    "bennu_reveal": "https://images-assets.nasa.gov/video/jsc2023m000189_NASA_Revealing_The_OSIRIS-REx_ Asteroid_Sample_231011/collection.json",
    "dart_impact": "https://images-assets.nasa.gov/video/20220926-GSFC-DARTs_Impact_with_Asteroid_Dimorphos_REV1a/collection.json",
}

for key, curl in nasa_collections.items():
    safe_url = urllib.parse.quote(curl, safe=":/")
    try:
        urls = get_json(safe_url)
        mp4s = [u for u in urls if u.lower().endswith(".mp4")]
        print(f"\n[{key}] mp4 candidates:")
        for m in mp4s:
            print(" ", m)
    except Exception as e:
        print(f"[{key}] err: {e}")
    time.sleep(0.25)

# Also search NASA video for ISS Earth orbit timelapse
for q in ["ISS Earth view orbit", "Earth from International Space Station", "asteroid belt cosmos"]:
    url = "https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(q)
    data = get_json(url)
    items = data.get("collection", {}).get("items", [])[:3]
    print(f"\nNASA search [{q}]:")
    for it in items:
        print(" ", it["data"][0].get("nasa_id"), "|", it["data"][0].get("title"), "|", it.get("href"))
    time.sleep(0.25)

# 2. Download verified Wikipedia / Wikimedia images (Scientists + Murchison + Ryugu + Tardigrade + Hayabusa2)
wiki_imgs = {
    "arrhenius.jpg": "https://upload.wikimedia.org/wikipedia/commons/6/6c/Arrhenius2.jpg",
    "hoyle.jpg": "https://upload.wikimedia.org/wikipedia/commons/6/65/Fred_Hoyle_1967.jpg",
    "wickramasinghe.jpg": "https://upload.wikimedia.org/wikipedia/commons/1/15/Chandra-Wickramasinghe.jpg",
    "crick.jpg": "https://upload.wikimedia.org/wikipedia/commons/9/99/Francis_Crick_crop.jpg",
    "murchison.jpg": "https://upload.wikimedia.org/wikipedia/commons/4/4c/Murchison_crop.jpg",
    "ryugu.png": "https://upload.wikimedia.org/wikipedia/commons/d/d2/162173_Ryugu_brightened.png",
    "tardigrade.png": "https://upload.wikimedia.org/wikipedia/commons/2/20/SEM_image_of_Milnesium_tardigradum_in_active_state_-_journal.pone.0045682.g001-2_%28white_background%29.png",
}

print("\n=== DOWNLOADING ARCHIVAL IMAGES ===")
for fname, u in wiki_imgs.items():
    try:
        download_file(u, os.path.join(IMG_DIR, fname))
    except Exception as e:
        print("IMG ERR", fname, e)
    time.sleep(0.5)

# Check Hayabusa2 Wikipedia page images via API for JAXA touchdown/capsule real footage or images
try:
    h_imgs = get_json("https://en.wikipedia.org/w/api.php?action=query&titles=Hayabusa2&prop=images&imlimit=30&format=json")
    pages = h_imgs["query"]["pages"]
    print("\n=== HAYABUSA2 WIKIPEDIA FILES ===")
    for pid, pinfo in pages.items():
        for im in pinfo.get("images", []):
            print(" ", im["title"])
except Exception as e:
    print("Hayabusa2 API err:", e)
