import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW_MP4 = os.path.join(ROOT, "out_raw.mp4")
FINAL_MP4 = r"c:\Users\c-deepak.sharma\Desktop\content\1.final content\space_boil_vacuum_9x16.mp4"
CONTACT = os.path.join(ROOT, "cache", "final_9x16_contact.jpg")
os.makedirs(os.path.dirname(FINAL_MP4), exist_ok=True)
os.makedirs(os.path.dirname(CONTACT), exist_ok=True)

subprocess.run(
    [
        "ffmpeg", "-y", "-i", RAW_MP4,
        "-vf", "eq=contrast=1.05:saturation=1.08:brightness=-0.01",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", FINAL_MP4,
    ],
    check=True,
)
subprocess.run(
    [
        "ffmpeg", "-y", "-i", FINAL_MP4,
        "-vf", "fps=12/39.0,scale=360:640,tile=4x3",
        "-frames:v", "1", "-update", "1", CONTACT,
    ],
    check=True,
)
print("Final 9:16 Space Boil master + contact sheet ready:", FINAL_MP4)
