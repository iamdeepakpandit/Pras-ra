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

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch_hd_nasa_mp4(query: str, out_raw: str):
    url = "https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))
    for item in data.get("collection", {}).get("items", [])[:15]:
        nasa_id = item.get("data", [{}])[0].get("nasa_id", "")
        if nasa_id.lower().startswith("ksc_"):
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
                print(f"Downloading [{nasa_id}] -> {pick}")
                urllib.request.urlretrieve(pick, out_raw)
                return True
        except Exception:
            continue
    return False


def transcode_9x16(src: str, dst: str, ss: float, dur: float):
    subprocess.run(
        [
            "ffmpeg", "-y", "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", src,
            "-vf", "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920,fps=30,eq=contrast=1.06:saturation=1.08",
            "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-g", "5", "-bf", "0",
            "-pix_fmt", "yuv420p", dst,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


# 1. Real ISS Spacewalk footage (outer space EVA)
raw_eva = os.path.join(TMP, "iss_spacewalk.mp4")
if fetch_hd_nasa_mp4("ISS spacewalk astronaut helmet", raw_eva):
    transcode_9x16(raw_eva, os.path.join(CLIPS, "real_eva_spacewalk.mp4"), 12.0, 6.0)

# 2. Real NASA Vacuum Chamber / Spacesuit Test footage
raw_vac = os.path.join(TMP, "vacuum_chamber.mp4")
if fetch_hd_nasa_mp4("Johnson Space Center vacuum chamber spacesuit test", raw_vac):
    transcode_9x16(raw_vac, os.path.join(CLIPS, "real_vacuum_chamber.mp4"), 10.0, 6.0)

for fn in sorted(os.listdir(CLIPS)):
    print("Clip ready:", fn, os.path.getsize(os.path.join(CLIPS, fn)), "bytes")
