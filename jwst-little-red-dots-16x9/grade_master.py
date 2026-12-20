import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW_MP4 = os.path.join(ROOT, "out_raw.mp4")
FINAL_MP4 = r"c:\Users\c-deepak.sharma\Desktop\content\1.final content\we_found_objects_that_break_time_16x9.mp4"
CONTACT = os.path.join(ROOT, "cache", "final_16x9_contact.jpg")
os.makedirs(os.path.dirname(FINAL_MP4), exist_ok=True)
os.makedirs(os.path.dirname(CONTACT), exist_ok=True)

subprocess.run(
    [
        "ffmpeg", "-y", "-i", RAW_MP4,
        "-vf", "eq=contrast=1.05:saturation=1.07:brightness=-0.01",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", FINAL_MP4,
    ],
    check=True,
)
subprocess.run(
    [
        "ffmpeg", "-y", "-i", FINAL_MP4,
        "-vf", "fps=16/112.1,scale=480:270,tile=4x4",
        "-frames:v", "1", "-update", "1", CONTACT,
    ],
    check=True,
)
print("Final 16:9 JWST Little Red Dots master + contact sheet ready:", FINAL_MP4)
