import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(ROOT, "assets", "video")
SPR = os.path.join(ROOT, "assets", "sprites")
os.makedirs(SPR, exist_ok=True)


def make_sheet(src_name, out_name, ss, dur, cols=8, rows=8, tw=480, th=270, crop=None):
    src = os.path.join(VID, src_name)
    out = os.path.join(SPR, out_name)
    n = cols * rows
    fps = n / float(dur)
    vf_parts = [f"fps={fps:.4f}"]
    if crop:
        vf_parts.append(crop)
    vf_parts.append(f"scale={tw}:{th}:force_original_aspect_ratio=increase")
    vf_parts.append(f"crop={tw}:{th}")
    vf_parts.append(f"tile={cols}x{rows}")
    vf = ",".join(vf_parts)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", src,
        "-vf", vf, "-frames:v", "1", "-q:v", "4", out
    ]
    subprocess.run(cmd, check=True)
    print(f"Created {out_name}: {cols}x{rows} ({n} frames, {tw*cols}x{th*rows}) | {os.path.getsize(out)} bytes")


# 1. NASA OSIRIS-REx real asteroid approach & surface plume touchdown (Bennu) - cropped cleanly to SamCam frame
make_sheet("bennu_tag.mp4", "bennu_tag_plume.jpg", ss=22.4, dur=10.5, cols=8, rows=8, tw=400, th=400, crop="crop=1060:1060:430:10")
# Clean asteroid rotation + approach clip from bennu_tag
make_sheet("bennu_tag.mp4", "bennu_spin.jpg", ss=2.5, dur=6.0, cols=8, rows=6, tw=480, th=270)
# Capsule recovery / spacecraft cleanroom from bennu_capsule
make_sheet("bennu_capsule.mp4", "bennu_capsule_cleanroom.jpg", ss=18.2, dur=3.8, cols=6, rows=6, tw=480, th=270)
# Real cleanroom engineers opening capsule inside glovebox (no talking heads)
make_sheet("bennu_reveal.mp4", "bennu_dust_reveal.jpg", ss=1810.0, dur=10.0, cols=6, rows=6, tw=480, th=270)
# Extract high-res still frame of actual Bennu sample carbon grains plate at 2534s
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-ss", "2534.0", "-i", os.path.join(VID, "bennu_reveal.mp4"),
    "-frames:v", "1", "-q:v", "2", os.path.join(ROOT, "assets", "images", "bennu_grains_real.jpg")
], check=True)
print("Extracted bennu_grains_real.jpg")

# 2. JAXA Hayabusa2 REAL Ryugu CAM-H touchdown + debris blast + ascent!
make_sheet("hayabusa2_Movie_before_and_after_touchdown.webm", "ryugu_cam_touchdown.jpg",
           ss=0.5, dur=32.0, cols=8, rows=8, tw=400, th=320, crop="crop=560:448:70:21")

# 3. Real ISS Orbital Earth Horizon (crop out top 140px to remove corner title text completely)
make_sheet("iss_earth.mp4", "iss_earth_blue.jpg", ss=706.0, dur=12.0, cols=8, rows=6, tw=480, th=270, crop="crop=1280:580:0:140")
make_sheet("iss_earth.mp4", "iss_earth_limb.jpg", ss=1756.0, dur=12.0, cols=8, rows=6, tw=480, th=270, crop="crop=1280:580:0:140")
