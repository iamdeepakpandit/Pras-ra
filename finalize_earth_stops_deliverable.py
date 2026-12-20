import os
import shutil
import subprocess
from PIL import Image

src_video = r'openfilm_earth_stops\openfilm_earth_stops.mp4'
dest_video = r'1.final content\what_if_earth_stops_spinning_9x16.mp4'
os.makedirs(r'1.final content', exist_ok=True)
shutil.copyfile(src_video, dest_video)
print(f'Copied {src_video} -> {dest_video} ({os.path.getsize(dest_video):,} bytes)')

# Extract frames for contact sheet:
# Shot 1: 5.0s (Cinematic 3D & 1,037 MPH Velocity)
# Shot 2: 15.0s (Vox Archival & Supersonic Building Collapse)
# Shot 3: 27.0s (Isometric 2.5D Mega-Tsunami Deluge)
# Shot 4: 39.0s (Dark HUD & 7 Billion Casualty Ticker)
# Shot 5: 50.0s (Kinetic Typography & Apocalyptic Resolution)
timestamps = [5.0, 15.0, 27.0, 39.0, 50.0]
os.makedirs(r'assets\earth_stops\contact_frames', exist_ok=True)
frame_paths = []
for i, ts in enumerate(timestamps):
    out_frame = f'assets/earth_stops/contact_frames/frame_{i+1}.png'
    cmd = f'ffmpeg -y -ss {ts} -i "{dest_video}" -vframes 1 -q:v 2 "{out_frame}"'
    subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    frame_paths.append(out_frame)
    print(f'Extracted frame at {ts}s -> {out_frame}')

# Stitch contact sheet horizontally
imgs = [Image.open(p) for p in frame_paths]
thumb_w, thumb_h = 360, 640
thumbs = [im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS) for im in imgs]

sheet = Image.new('RGB', (thumb_w * len(thumbs) + 20 * (len(thumbs) - 1) + 40, thumb_h + 40), color=(10, 14, 24))
x = 20
for th in thumbs:
    sheet.paste(th, (x, 20))
    x += thumb_w + 20

sheet_path = r'1.final content\earth_stops_ultimate_contact_sheet.png'
sheet.save(sheet_path, quality=95)
print(f'Saved contact sheet to {sheet_path}')

# FFprobe inspection
probe_cmd = f'ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name,duration -of default=noprint_wrappers=1 "{dest_video}"'
res = subprocess.run(probe_cmd, shell=True, capture_output=True, text=True)
print('Video stream info:\n' + res.stdout)
probe_a = f'ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels -of default=noprint_wrappers=1 "{dest_video}"'
res_a = subprocess.run(probe_a, shell=True, capture_output=True, text=True)
print('Audio stream info:\n' + res_a.stdout)
