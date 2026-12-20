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

HEADERS = {"User-Agent": "PanspermiaDocBot/1.0 (mailto:research@example.org)"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 5000:
        print("Cached:", os.path.basename(dest), os.path.getsize(dest))
        return True
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=90) as resp, open(dest, "wb") as f:
        while True:
            chunk = resp.read(131072)
            if not chunk:
                break
            f.write(chunk)
    print("Downloaded:", os.path.basename(dest), os.path.getsize(dest))
    return True


# 1. Fetch ISS Earth collection JSON to pick ~large.mp4
for name, cid in [
    ("iss_earth", "NHQ_2019_0626_Earth Views from the ISS"),
    ("bennu_tag", "GSFC_20201021_M13745_TAG"),
    ("bennu_capsule", "OSIRIS-REx 1st US Asteroid Sample Lands Soon (Official NASA Trailer)"),
    ("bennu_reveal", "jsc2023m000189_NASA_Revealing_The_OSIRIS-REx_ Asteroid_Sample_231011"),
]:
    curl = urllib.parse.quote(f"https://images-assets.nasa.gov/video/{cid}/collection.json", safe=":/")
    try:
        items = get_json(curl)
        pick = next((u for u in items if u.endswith("~large.mp4")), None) or next((u for u in items if u.endswith("~medium.mp4")), None) or next((u for u in items if u.endswith(".mp4")), None)
        if pick:
            # Prefer https
            pick = pick.replace("http://", "https://")
            pick_enc = urllib.parse.quote(pick, safe=":/~")
            download_file(pick_enc, os.path.join(VID_DIR, f"{name}.mp4"))
    except Exception as e:
        print("NASA ERR", name, e)
    time.sleep(0.4)

# 2. Polite Wikimedia download with 3s spacing
wiki_more = {
    "murchison.jpg": "https://upload.wikimedia.org/wikipedia/commons/4/4c/Murchison_crop.jpg",
    "ryugu.png": "https://upload.wikimedia.org/wikipedia/commons/d/d2/162173_Ryugu_brightened.png",
    "hayabusa2_sci.gif": "https://upload.wikimedia.org/wikipedia/commons/e/e1/Hayabusa2_SCI_impact_and_subsurface_sampling.gif",
}
for fname, u in wiki_more.items():
    time.sleep(3.2)
    try:
        download_file(u, os.path.join(IMG_DIR, fname))
    except Exception as e:
        print("WIKI ERR", fname, e)

# Also query exact imageinfo URL for File:Hayabusa2_SCI_impact_and_subsurface_sampling.gif & Hayabusa2-211211ka.jpg
time.sleep(3.2)
try:
    q = "https://commons.wikimedia.org/w/api.php?action=query&titles=File:Hayabusa2_SCI_impact_and_subsurface_sampling.gif|File:Hayabusa2-211211ka.jpg|File:Ryugu_touchdown_image.jpg&prop=imageinfo&iiprop=url&format=json"
    info = get_json(q)
    for pid, pd in info.get("query", {}).get("pages", {}).items():
        if "imageinfo" in pd:
            url = pd["imageinfo"][0]["url"]
            print("Found Commons asset:", pd["title"], "->", url)
            out_name = pd["title"].replace("File:", "").replace(" ", "_")
            time.sleep(3.0)
            download_file(url, os.path.join(IMG_DIR, out_name))
except Exception as e:
    print("Commons API err:", e)
