import os
import shutil
import subprocess
from PIL import Image

src_video = r'openfilm_blackhole\openfilm_blackhole.mp4'
dest_video = r'1.final content\what_if_you_fall_in_blackhole_9x16.mp4'
os.makedirs(r'1.final content', exist_ok=True)
shutil.copyfile(src_video, dest_video)
print(f'Copied {src_video} -> {dest_video} ({os.path.getsize(dest_video):,} bytes)')

# Extract frames for contact sheet: 4.5s (Approach), 14.0s (Time Dilation), 24.0s (Event Horizon), 34.0s (Spaghettification), 44.0s (Singularity)
timestamps = [4.5, 14.0, 24.0, 34.0, 44.0]
os.makedirs(r'assets\blackhole\contact_frames', exist_ok=True)
frame_paths = []
for i, ts in enumerate(timestamps):
    out_frame = f'assets/blackhole/contact_frames/frame_{i+1}.png'
    cmd = f'ffmpeg -y -ss {ts} -i "{dest_video}" -vframes 1 -q:v 2 "{out_frame}"'
    subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    frame_paths.append(out_frame)
    print(f'Extracted frame at {ts}s -> {out_frame}')

# Stitch contact sheet horizontally
imgs = [Image.open(p) for p in frame_paths]
thumb_w, thumb_h = 360, 640
thumbs = [im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS) for im in imgs]

sheet = Image.new('RGB', (thumb_w * len(thumbs) + 20 * (len(thumbs) - 1) + 40, thumb_h + 40), color=(12, 14, 24))
x = 20
for th in thumbs:
    sheet.paste(th, (x, 20))
    x += thumb_w + 20

sheet_path = r'1.final content\blackhole_cartoon_contact_sheet.png'
sheet.save(sheet_path, quality=95)
print(f'Saved contact sheet to {sheet_path}')

# FFprobe stream inspection
probe_cmd = f'ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name,duration -of default=noprint_wrappers=1 "{dest_video}"'
res = subprocess.run(probe_cmd, shell=True, capture_output=True, text=True)
print('Video stream info:\n' + res.stdout)
probe_a = f'ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels -of default=noprint_wrappers=1 "{dest_video}"'
res_a = subprocess.run(probe_a, shell=True, capture_output=True, text=True)
print('Audio stream info:\n' + res_a.stdout)
