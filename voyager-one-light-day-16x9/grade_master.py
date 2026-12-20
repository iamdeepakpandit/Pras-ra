import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
os.makedirs(os.path.join(PARENT, "1.final content"), exist_ok=True)
raw = os.path.join(ROOT, "out_raw.mp4")
out = os.path.join(PARENT, "1.final content", "we_just_lost_real_time_contact_16x9.mp4")
contact = os.path.join(ROOT, "cache", "final_16x9_contact.jpg")

# Deep Cosmic Obsidian shadows + Golden Record Warm Amber & Pale Blue Dot Cyan highlights
vf = (
    "curves="
    "master='0/0 0.14/0.115 0.50/0.51 0.85/0.895 1/1':"
    "red='0/0 0.18/0.168 0.55/0.568 1/1':"
    "green='0/0 0.18/0.180 0.52/0.522 1/1':"
    "blue='0/0.008 0.18/0.194 0.58/0.565 1/0.99',"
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
    "-vf", "fps=0.098,scale=480:270,tile=4x4",
    "-frames:v", "1", contact
], check=True)
print("Mastered 16:9 Voyager + contact sheet ready:", out)
