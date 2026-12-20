import os, shutil, subprocess
from PIL import Image

src_video = "openfilm_nightguard_part1/openfilm_nightguard_part1.mp4"
dest_video = "1.final content/the_night_guard_part1_horror_storyboard.mp4"
os.makedirs("1.final content", exist_ok=True)

shutil.copyfile(src_video, dest_video)
print(f"Copied video to: {dest_video} ({os.path.getsize(dest_video)} bytes)")

# Generate 6 sample frames: 2s (Clip 1A), 15s (Clip 1B), 26s (Clip 1C), 38s (Clip 1D - Reveal), 48s (Clip 1E - Ext), 56s (Clip 1E - Corridor/Desk)
os.makedirs("scratch/contact_part1", exist_ok=True)
timestamps = [2, 15, 26, 38, 48, 56]
frame_paths = []

for idx, ts in enumerate(timestamps):
    out_frame = f"scratch/contact_part1/frame_{idx}.jpg"
    cmd = ["ffmpeg", "-y", "-ss", str(ts), "-i", dest_video, "-vframes", "1", "-q:v", "2", out_frame]
    subprocess.run(cmd, check=True)
    frame_paths.append(out_frame)

w, h = 640, 360
grid = Image.new("RGB", (w * 3, h * 2))

for i, p in enumerate(frame_paths):
    img = Image.open(p).resize((w, h), Image.Resampling.LANCZOS)
    x = (i % 3) * w
    y = (i // 3) * h
    grid.paste(img, (x, y))

contact_sheet_path = "1.final content/night_guard_part1_contact_sheet.png"
grid.save(contact_sheet_path, quality=92)
print("Contact sheet saved to:", contact_sheet_path)
