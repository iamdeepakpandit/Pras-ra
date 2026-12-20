import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
os.makedirs(os.path.join(PARENT, "1.final content"), exist_ok=True)
raw = os.path.join(ROOT, "out_raw.mp4")
out = os.path.join(PARENT, "1.final content", "deadliest_place_mariana_9x16.mp4")
contact = os.path.join(ROOT, "cache", "final_9x16_contact.jpg")

# Abyssal cold cyan-obsidian shadows + rich underwater sonar highlights
vf = (
    "curves="
    "master='0/0 0.14/0.11 0.50/0.51 0.85/0.89 1/1':"
    "red='0/0 0.18/0.155 0.55/0.545 1/1':"
    "green='0/0 0.18/0.185 0.52/0.525 1/1':"
    "blue='0/0.01 0.18/0.205 0.58/0.575 1/0.99',"
    "eq=contrast=1.05:saturation=1.08"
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
    "-vf", "fps=0.313,scale=270:480,tile=4x4",
    "-frames:v", "1", contact
], check=True)
print("Mastered 9:16 + contact sheet ready:", out)
