import os, shutil, subprocess
from PIL import Image

src_video = "openfilm_nightguard_part2_4k/openfilm_nightguard_part2_4k.mp4"
dest_video = "1.final content/the_night_guard_part2_horror_storyboard_4k.mp4"
os.makedirs("1.final content", exist_ok=True)

shutil.copyfile(src_video, dest_video)
print(f"Copied 4K Part 2 video to: {dest_video} ({os.path.getsize(dest_video)} bytes)")

# Generate sample frames from the 4K render
os.makedirs("scratch/contact_part2_4k", exist_ok=True)
timestamps = [5, 14, 24, 32, 42, 56]
frame_paths = []

for idx, ts in enumerate(timestamps):
    out_frame = f"scratch/contact_part2_4k/frame_{idx}.jpg"
    cmd = ["ffmpeg", "-y", "-ss", str(ts), "-i", dest_video, "-vframes", "1", "-q:v", "2", out_frame]
    subprocess.run(cmd, check=True)
    frame_paths.append(out_frame)

# 4K contact sheet: 3840x2160 canvas (each tile 1280x1080)
w, h = 1280, 1080
grid = Image.new("RGB", (w * 3, h * 2))

for i, p in enumerate(frame_paths):
    img = Image.open(p).resize((w, h), Image.Resampling.LANCZOS)
    x = (i % 3) * w
    y = (i // 3) * h
    grid.paste(img, (x, y))

contact_sheet_path = "1.final content/night_guard_part2_4k_contact_sheet.png"
grid.save(contact_sheet_path, quality=92)
print("Part 2 4K contact sheet saved to:", contact_sheet_path)
