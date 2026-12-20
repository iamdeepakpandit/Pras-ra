import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
VIDEO_DIR = os.path.join(ROOT, "assets", "video")
SPRITE_DIR = os.path.join(ROOT, "assets", "sprites")
os.makedirs(SPRITE_DIR, exist_ok=True)

JOBS = [
    # (src, out, ss, to, cols, rows, tw, th, crop_expr)
    ("galileo_earth.webm", "galileo_earth_roll.jpg", 0.2, 21.6, 6, 4, 340, 340, "crop=340:340:70:10"),
    ("sdo_sun_flare.mp4", "sdo_sun_spin.jpg", 6.5, 13.4, 6, 4, 420, 420, "crop=700:700:290:10"),
    ("sdo_sun_flare.mp4", "sdo_sun_flare.jpg", 23.8, 34.8, 6, 4, 480, 270, None),
    ("esa_milkyway_zoom.webm", "esa_milkyway_zoomout.jpg", 1.2, 15.8, 6, 5, 480, 270, None),
    ("hst_cosmic_web.mp4", "hst_galaxy_pullback.jpg", 9.0, 29.0, 6, 4, 480, 270, None),
    ("hst_cosmic_web.mp4", "hst_cosmic_web.jpg", 132.0, 184.0, 6, 5, 480, 270, None),
    ("hubble_deepfield_zoom.webm", "hubble_deepfield.jpg", 22.8, 34.5, 6, 4, 480, 270, None),
]

for src_name, out_name, ss, to, cols, rows, tw, th, crop in JOBS:
    src = os.path.join(VIDEO_DIR, src_name)
    out = os.path.join(SPRITE_DIR, out_name)
    total = cols * rows
    dur = to - ss
    fps = total / dur
    parts = [f"fps={fps:.5f}"]
    if crop:
        parts.append(crop)
    parts.append(f"scale={tw}:{th}:flags=lanczos")
    parts.append(f"tile={cols}x{rows}")
    vf = ",".join(parts)
    cmd = [
        "ffmpeg", "-y", "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}",
        "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "3", out
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Built {out_name} ({cols}x{rows} @ {tw}x{th})")

print("All scale sprites extracted!")
