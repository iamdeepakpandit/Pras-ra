import os, shutil, subprocess
from PIL import Image

src_video = "openfilm_nightguard_cinematic/openfilm_nightguard_cinematic.mp4"
dest_video = "1.final content/the_night_guard_cinematic_storyboard.mp4"
os.makedirs("1.final content", exist_ok=True)

shutil.copyfile(src_video, dest_video)
print(f"Copied video to: {dest_video} ({os.path.getsize(dest_video)} bytes)")

# Generate 6 sample frames for contact sheet: 2s, 15s, 38s, 50s, 88s, 130s
os.makedirs("scratch/contact_cinematic", exist_ok=True)
timestamps = [2, 15, 38, 50, 88, 130]
frame_paths = []

for idx, ts in enumerate(timestamps):
    out_frame = f"scratch/contact_cinematic/frame_{idx}.jpg"
    cmd = ["ffmpeg", "-y", "-ss", str(ts), "-i", dest_video, "-vframes", "1", "-q:v", "2", out_frame]
    subprocess.run(cmd, check=True)
    frame_paths.append(out_frame)

# Combine into 3x2 contact sheet (1920x1080 canvas or high-res grid)
w, h = 640, 360
grid = Image.new("RGB", (w * 3, h * 2))

for i, p in enumerate(frame_paths):
    img = Image.open(p).resize((w, h), Image.Resampling.LANCZOS)
    x = (i % 3) * w
    y = (i // 3) * h
    grid.paste(img, (x, y))

contact_sheet_path = "1.final content/night_guard_cinematic_storyboard_contact_sheet.png"
grid.save(contact_sheet_path, quality=92)
print("Contact sheet saved to:", contact_sheet_path)
