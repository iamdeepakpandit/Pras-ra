import json
import os
import subprocess
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(ROOT, "cache", "raw_clips")
os.makedirs(TMP, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}

QUERIES = [
    ("milkyway", "Milky Way center Sagittarius A*"),
    ("nebula", "Carina nebula flight Webb"),
    ("galaxies", "Hubble Ultra Deep Field zoom"),
    ("accretion", "black hole accretion disk simulation"),
]


def search_and_grab(tag: str, query: str):
    url = "https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(query)
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))
    for item in data.get("collection", {}).get("items", [])[:12]:
        nid = item.get("data", [{}])[0].get("nasa_id", "")
        low = nid.lower()
        if low.startswith("ksc_") or "briefing" in low or "conference" in low or "interview" in low or "13043" in low or "overview_1080" in low:
            continue
        href = item.get("href")
        if not href:
            continue
        try:
            with urllib.request.urlopen(urllib.request.Request(href, headers=HEADERS), timeout=15) as r2:
                assets = json.loads(r2.read().decode("utf-8"))
            mp4s = [a for a in assets if isinstance(a, str) and a.endswith(".mp4")]
            pick = next((m for m in mp4s if "~large" in m), None) or next((m for m in mp4s if "~medium" in m), None) or (mp4s[0] if mp4s else None)
            if pick:
                out_mp4 = os.path.join(TMP, f"{tag}.mp4")
                out_grid = os.path.join(ROOT, "cache", f"{tag}_grid.jpg")
                print(f"[{tag}] Downloading {nid} -> {pick}")
                urllib.request.urlretrieve(pick, out_mp4)
                subprocess.run(
                    ["ffmpeg", "-y", "-i", out_mp4, "-vf", "fps=1/8,scale=320:180,tile=4x2", "-frames:v", "1", "-update", "1", out_grid],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                return True
        except Exception:
            continue
    print(f"[{tag}] No suitable hit found for: {query}")
    return False


for tag, q in QUERIES:
    search_and_grab(tag, q)
print("Extra NASA cosmic grids complete.")
