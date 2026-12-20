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

HEADERS = {"User-Agent": "ScaleUniverseDocBot/1.2 (educational-research)"}


def get_json(url, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print(f"JSON attempt {attempt+1} failed: {e}")
            time.sleep(5 * (attempt + 1))
    return None


def download_file(url, dest, retries=3):
    if os.path.exists(dest) and os.path.getsize(dest) > 5000:
        print("Cached:", os.path.basename(dest), os.path.getsize(dest))
        return True
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=90) as r, open(dest, "wb") as f:
                while True:
                    chunk = r.read(131072)
                    if not chunk:
                        break
                    f.write(chunk)
            print("Downloaded:", os.path.basename(dest), os.path.getsize(dest))
            return True
        except Exception as e:
            print(f"DL attempt {attempt+1} failed for {os.path.basename(dest)}: {e}")
            time.sleep(6 * (attempt + 1))
    return False


# 1. Fast Direct NASA Video API Clips (prefer ~medium.mp4 or ~orig if reasonable)
nasa_clips = [
    ("sdo_sun_flare", "GSFC_20160426_SDO_m12224_SolarFlare_4K"),
    ("hst_cosmic_web", "GSFC_20080520_HST_m10223_COS"),
]
for name, cid in nasa_clips:
    curl = urllib.parse.quote(f"https://images-assets.nasa.gov/video/{cid}/collection.json", safe=":/")
    items = get_json(curl)
    if items:
        pick = (
            next((u for u in items if u.endswith("~medium.mp4")), None)
            or next((u for u in items if u.endswith("~large.mp4")), None)
            or next((u for u in items if u.endswith(".mp4")), None)
        )
        if pick:
            pick_enc = urllib.parse.quote(pick.replace("http://", "https://"), safe=":/~")
            download_file(pick_enc, os.path.join(VID_DIR, f"{name}.mp4"))

# 2. Polite Wikimedia Commons query (single batch call -> URLs, then 4.5s spaced downloads!)
wanted_titles = [
    "File:Earth rotation during Galileo flyby (PIA00114) (color-adjusted).webm",
    "File:The Heliosphere Within The Milky Way Galaxy (SVS20406 - MilkyWayZoom 30fps proRes wStars).webm",
    "File:Star-formation in the Milky Way, zoom out ESA512492.webm",
    "File:Nearby Superclusters.webm",
    "File:Hubble Ultra Deep Field Video near constellation Fornax.webm",
    "File:VY Canis Majoris.jpg",
    "File:IC 1101.jpg",
    "File:Large-scale structure of light distribution in the universe.jpg",
]

time.sleep(2.5)
titles_param = urllib.parse.quote("|".join(wanted_titles))
info = get_json(
    f"https://commons.wikimedia.org/w/api.php?action=query&titles={titles_param}&prop=imageinfo&iiprop=url|size&format=json"
)
if info:
    pages = info.get("query", {}).get("pages", {})
    for pid, pd in pages.items():
        if "imageinfo" not in pd:
            print("Missing imageinfo:", pd.get("title"))
            continue
        ii = pd["imageinfo"][0]
        url = ii["url"]
        size = ii.get("size", 0)
        title = pd["title"]
        ext = os.path.splitext(url.split("?")[0])[1].lower()
        print("Commons:", title, f"{size/1e6:.2f}MB", url)
        # Keep under 85 MB per clip
        if size > 85_000_000:
            print("  Skipping huge file (>85MB):", title)
            continue
        short_map = {
            "Earth": "galileo_earth.webm",
            "Heliosphere": "nasa_milkyway_zoom.webm",
            "ESA512492": "esa_milkyway_zoom.webm",
            "Superclusters": "laniakea_superclusters.webm",
            "Fornax": "hubble_deepfield_zoom.webm",
            "VY Canis": "vy_canis_majoris_real.jpg",
            "IC 1101": "ic1101_real.jpg",
            "Large-scale": "cosmic_web_real.jpg",
        }
        out_name = None
        for k, v in short_map.items():
            if k in title:
                out_name = v
                break
        if not out_name:
            out_name = "".join(c if c.isalnum() else "_" for c in title[5:32]) + ext
        out_dir = VID_DIR if ext in (".webm", ".mp4", ".gif") else IMG_DIR
        time.sleep(4.2)
        download_file(url, os.path.join(out_dir, out_name))
