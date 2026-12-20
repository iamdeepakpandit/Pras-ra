import os
import subprocess
import json

ROOT = os.path.dirname(os.path.abspath(__file__))
VIDEO_DIR = os.path.join(ROOT, "assets", "video")
CONTACT_DIR = os.path.join(ROOT, "cache", "contacts")
os.makedirs(CONTACT_DIR, exist_ok=True)

VIDEOS = [
    "sdo_sun_flare.mp4",
    "hst_cosmic_web.mp4",
    "galileo_earth.webm",
    "hubble_deepfield_zoom.webm",
    "laniakea_superclusters.webm",
    "esa_milkyway_zoom.webm",
    "nasa_milkyway_zoom.webm",
]

meta = {}
for v in VIDEOS:
    path = os.path.join(VIDEO_DIR, v)
    if not os.path.exists(path):
        print(f"MISSING: {v}")
        continue
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ], text=True).strip())
    dim = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=s=x:p=0", path
    ], text=True).strip()
    meta[v] = {"duration": dur, "dim": dim}
    print(f"{v}: {dur:.2f}s ({dim})")

    # 16 evenly spaced frames across full clip, 4x4 contact sheet with timestamp overlay
    step = max(0.2, dur / 16.5)
    out_jpg = os.path.join(CONTACT_DIR, f"contact_{os.path.splitext(v)[0]}.jpg")
    vf = (
        f"fps=1/{step:.4f},scale=480:270:force_original_aspect_ratio=decrease,"
        f"pad=480:270:(ow-iw)/2:(oh-ih)/2:black,"
        f"drawtext=text='%{{pts\\:hms}}':x=8:y=8:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.7,"
        f"tile=4x4"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", path, "-frames:v", "1", "-vf", vf, "-q:v", "4", out_jpg
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

with open(os.path.join(CONTACT_DIR, "video_meta.json"), "w") as f:
    json.dump(meta, f, indent=2)
print("Done contact sheets.")
