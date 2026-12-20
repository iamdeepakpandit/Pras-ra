import os
import subprocess
from PIL import Image

SRC_VID = r'C:/Users/c-deepak.sharma/.gemini/antigravity/brain/3759684c-fdf0-4dc2-b3c3-1242e27e3e2f/.user_uploaded/media_1795780512643_b4dcb5ca.mp4'
OUT_FRAMES = 'assets/blackhole/falling_frames'
os.makedirs(OUT_FRAMES, exist_ok=True)

# 1. Extract 24 fps frames
cmd = f'ffmpeg -y -i "{SRC_VID}" -r 24 "{OUT_FRAMES}/frame_%04d.jpg"'
subprocess.run(cmd, shell=True, check=True)
frames = os.listdir(OUT_FRAMES)
print(f'Extracted {len(frames)} frames from falling astronaut video')

# 2. Convert and center-crop/scale into 9:16 vertical video at 1080x1920
# In 1280x720, the astronaut and blackhole are centered.
# We can create a vertical master 1080x1920 video with deep space stars on top and bottom,
# and high-res scaling in the center:
OUT_VERTICAL_VID = 'assets/blackhole/video/falling_astronaut_vertical_1080x1920.mp4'
os.makedirs('assets/blackhole/video', exist_ok=True)

# Scale width to 1080 (height becomes 608), then pad to 1920 with starfield or black background
# Or crop: 720x1280 scaled to 1080x1920
# Let's create an option that keeps the full black hole accretion disk (scale 1080:608 with pad 1080:1920):
cmd_pad = [
    'ffmpeg', '-y', '-i', SRC_VID,
    '-vf', 'scale=1080:608,pad=1080:1920:0:656:color=black',
    '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p',
    OUT_VERTICAL_VID
]
subprocess.run(cmd_pad, check=True)
print(f'Created padded vertical video at {OUT_VERTICAL_VID}')

# Also let's create a cropped zoom version (for close-up falling action in scenes 2 and 4):
OUT_CROP_VID = 'assets/blackhole/video/falling_astronaut_crop_1080x1920.mp4'
cmd_crop = [
    'ffmpeg', '-y', '-i', SRC_VID,
    '-vf', 'crop=500:720:390:0,scale=1080:1920',
    '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p',
    OUT_CROP_VID
]
subprocess.run(cmd_crop, check=True)
print(f'Created cropped zoom vertical video at {OUT_CROP_VID}')
