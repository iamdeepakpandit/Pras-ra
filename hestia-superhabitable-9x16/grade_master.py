import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
os.makedirs(os.path.join(PARENT, "1.final content"), exist_ok=True)
raw = os.path.join(ROOT, "out_raw.mp4")
out = os.path.join(PARENT, "1.final content", "hestia_superhabitable_9x16.mp4")
contact = os.path.join(ROOT, "cache", "final_9x16_contact.jpg")

# Rich Celestial Obsidian shadows + luminous Turquoise/Amber highlights cinema curve
vf = (
    "curves="
    "master='0/0 0.14/0.115 0.50/0.51 0.85/0.89 1/1':"
    "red='0/0 0.18/0.165 0.55/0.562 1/1':"
    "green='0/0 0.18/0.182 0.52/0.525 1/1':"
    "blue='0/0.008 0.18/0.195 0.58/0.565 1/0.99',"
    "eq=contrast=1.04:saturation=1.08"
)

subprocess.run([
    "ffmpeg", "-y", "-i", raw,
    "-vf", vf,
    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
    "-c:a", "copy", "-movflags", "+faststart",
    out
], check=True)

subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate", out], check=True)
subprocess.run([
    "ffmpeg", "-y", "-i", out,
    "-vf", "fps=0.327,scale=270:480,tile=4x4",
    "-frames:v", "1", contact
], check=True)
print("Mastered 9:16 Hestia + contact sheet ready:", out)
