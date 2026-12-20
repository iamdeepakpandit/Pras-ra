import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
VIDEO_DIR = os.path.join(ROOT, "assets", "video")
SPRITE_DIR = os.path.join(ROOT, "assets", "sprites")
os.makedirs(SPRITE_DIR, exist_ok=True)

# Clean old un-trimmed sprites first
for f in os.listdir(SPRITE_DIR):
    if f.endswith(".jpg"):
        os.remove(os.path.join(SPRITE_DIR, f))

JOBS = [
    # (src, out, ss, to, cols, rows, tw, th, crop_expr)
    ("nasa_chip.mp4", "nasa_chip_penny.jpg", 79.85, 82.10, 4, 3, 480, 270, None),
    ("nasa_laser.mp4", "real_keyboard_dark.jpg", 0.25, 2.20, 4, 3, 480, 270, None),
    ("nasa_laser.mp4", "real_fiber_bokeh.jpg", 2.90, 3.92, 4, 3, 480, 270, None),
    ("nasa_laser.mp4", "real_circuit_rack.jpg", 4.30, 5.55, 4, 3, 480, 270, None),
    ("nasa_laser.mp4", "real_earth_lights_orbit.jpg", 11.15, 13.55, 4, 3, 480, 270, None),
    ("nasa_laser.mp4", "real_cleanroom_mirror.jpg", 108.10, 115.40, 5, 3, 480, 270, None),
    ("nasa_earth_night.mp4", "nasa_earth_night_globe.jpg", 7.80, 12.90, 5, 4, 480, 270, "crop=1280:520:0:0"),
    ("clip_forging.webm", "real_forging_sparks.jpg", 8.75, 11.90, 5, 4, 480, 270, None),
    ("clip_forging.webm", "real_forging_weld.jpg", 2.65, 4.10, 4, 3, 480, 270, None),
    ("clip_arc_flash.webm", "real_arc_flash.jpg", 6.10, 7.75, 4, 3, 480, 270, None),
    ("clip_tesla_coil.webm", "real_tesla_plasma.jpg", 25.60, 32.80, 5, 4, 480, 270, None),
    ("clip_molten_metal.webm", "real_liquid_metal.jpg", 22.00, 34.00, 5, 4, 480, 270, "crop=1200:675:360:220"),
    ("clip_5nm_transistor.webm", "real_fab_rails.jpg", 12.60, 16.00, 4, 3, 480, 270, "crop=1920:830:0:0"),
    ("clip_5nm_transistor.webm", "real_tem_nanosheet.jpg", 36.45, 38.65, 4, 3, 480, 270, "crop=1920:860:0:20"),
    ("nasa_laser.mp4", "real_sat_optics_dark.jpg", 50.60, 53.50, 4, 3, 480, 270, "crop=1140:560:70:40"),
]

for src_name, out_name, ss, to, cols, rows, tw, th, crop in JOBS:
    src = os.path.join(VIDEO_DIR, src_name)
    out = os.path.join(SPRITE_DIR, out_name)
    if not os.path.exists(src):
        print(f"[SKIP MISSING] {src_name}")
        continue
    total = cols * rows
    dur = max(0.5, to - ss)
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
