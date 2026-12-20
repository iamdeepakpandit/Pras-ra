import json
import os
import subprocess
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
CLIPS = os.path.join(ROOT, "assets", "clips")
TMP = os.path.join(ROOT, "cache", "raw_clips")
os.makedirs(CLIPS, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}

# 1. Transcode user's attached 16:9 clip (1920x1080, 30fps, -g 5 -bf 0, muted)
ATTACHED = r"C:\Users\c-deepak.sharma\.gemini\antigravity\brain\4112e092-8290-4573-b8b4-466ece4271f7\.user_uploaded\media_1797621658446_bddbb5f2.mp4"
subprocess.run(
    [
        "ffmpeg", "-y", "-i", ATTACHED,
        "-vf", "scale=1920:1080:flags=lanczos,fps=30",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-g", "5", "-bf", "0", "-pix_fmt", "yuv420p",
        os.path.join(CLIPS, "attached_clip.mp4"),
    ],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)


def fetch_nasa_hd(query: str, out_raw: str):
    url = "https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(query)
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))
    for item in data.get("collection", {}).get("items", [])[:15]:
        nid = item.get("data", [{}])[0].get("nasa_id", "")
        if nid.lower().startswith("ksc_"):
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
                print(f"Downloading [{nid}] -> {pick}")
                urllib.request.urlretrieve(pick, out_raw)
                return True
        except Exception:
            continue
    return False


raw_jwst = os.path.join(TMP, "jwst_deep_field.mp4")
if fetch_nasa_hd("Webb deep field galaxies", raw_jwst):
    subprocess.run(
        ["ffmpeg", "-y", "-i", raw_jwst, "-vf", "fps=1/6,scale=320:180,tile=4x2", "-frames:v", "1", "-update", "1", os.path.join(ROOT, "cache", "jwst_grid.jpg")],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

raw_bh = os.path.join(TMP, "gsfc_blackhole.mp4")
if fetch_nasa_hd("supermassive black hole GSFC", raw_bh):
    subprocess.run(
        ["ffmpeg", "-y", "-i", raw_bh, "-vf", "fps=1/6,scale=320:180,tile=4x2", "-frames:v", "1", "-update", "1", os.path.join(ROOT, "cache", "bh_grid.jpg")],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
print("Attached clip + raw NASA downloads done.")
