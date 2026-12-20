import os, shutil, subprocess
from PIL import Image

src_video = "openfilm_aarav_bholu/openfilm_aarav_bholu.mp4"
dest_video = "1.final content/aarav_aur_aadhi_raat_ka_bhoot_9x16.mp4"
os.makedirs("1.final content", exist_ok=True)

if os.path.exists(src_video):
    shutil.copyfile(src_video, dest_video)
    print(f"Copied final MP4 to: {dest_video} ({os.path.getsize(dest_video)} bytes)")

    # Sample timestamps across the 7 scenes
    # Scene 1: 2.5s (Bedroom peace)
    # Scene 2: 7.5s (Startled wakeup)
    # Scene 3: 13.0s (Hallway tiptoe)
    # Scene 4: 19.0s (Looming wall shadow)
    # Scene 5: 28.0s (Kitchen glowing eyes)
    # Scene 6: 41.0s (Bholu & laddoo box)
    # Scene 7: 54.0s (Dosti & eating laddoos)
    timestamps = [2.5, 7.5, 13.0, 19.0, 28.0, 41.0, 54.0]
    frame_paths = []
    os.makedirs("scratch/contact_aarav_bholu", exist_ok=True)

    for idx, ts in enumerate(timestamps):
        out_f = f"scratch/contact_aarav_bholu/scene_{idx+1}.jpg"
        cmd = ["ffmpeg", "-y", "-ss", str(ts), "-i", dest_video, "-vframes", "1", "-q:v", "2", out_f]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        frame_paths.append(out_f)

    # 7-frame horizontal contact strip / grid
    # Each vertical frame resized to 360x640
    tw, th = 360, 640
    # Arrange in 2 rows: Row 1 has 4 frames (1440x640), Row 2 has 3 frames centered (1440x640)
    sheet = Image.new("RGB", (tw * 4, th * 2), (5, 8, 16))
    for i, p in enumerate(frame_paths):
        im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
        if i < 4:
            sheet.paste(im, (i * tw, 0))
        else:
            col = i - 4
            sheet.paste(im, ((col * tw) + (tw // 2), th))

    contact_path = "1.final content/aarav_aur_aadhi_raat_ka_bhoot_contact_sheet.png"
    sheet.save(contact_path, quality=92)
    print("Contact sheet saved to:", contact_path)
else:
    print(f"Waiting for {src_video} to finish rendering...")
