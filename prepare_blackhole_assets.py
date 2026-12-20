import os
import subprocess
from PIL import Image

REF_IMG = r'C:/Users/c-deepak.sharma/.gemini/antigravity/brain/3759684c-fdf0-4dc2-b3c3-1242e27e3e2f/.user_uploaded/media_1795778386741_06417b59.jpg'
REF_VID = r'C:/Users/c-deepak.sharma/.gemini/antigravity/brain/3759684c-fdf0-4dc2-b3c3-1242e27e3e2f/.user_uploaded/media_1795778386760_05dbb61d.mp4'

OUT_DIR = 'assets/blackhole/astronaut'
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs('assets/blackhole/video', exist_ok=True)

img = Image.open(REF_IMG)
w, h = img.size
print(f'Astronaut reference image size: {w}x{h}')

# Bounding box coordinates based on the layout:
# The image is 1536x1024 or similar aspect ratio.
# 1. Full Body Astronaut (Front View on the left):
# X: roughly 5% to 32% of width, Y: roughly 7% to 98% of height
full_body = img.crop((int(w * 0.05), int(h * 0.07), int(w * 0.32), int(h * 0.98)))
full_body.save(os.path.join(OUT_DIR, 'astronaut_full_front.png'))
print('Saved astronaut_full_front.png:', full_body.size)

# 2. Face Close-up (top-right quadrant):
# Notice "FACE CLOSE-UP" box: X: ~64% to 83%, Y: ~14% to 38%
face = img.crop((int(w * 0.645), int(h * 0.13), int(w * 0.825), int(h * 0.38)))
face.save(os.path.join(OUT_DIR, 'astronaut_face_closeup.png'))
print('Saved astronaut_face_closeup.png:', face.size)

# 3. Helmet Detail (top right corner):
# "HELMET DETAIL" box: X: ~83% to 99%, Y: ~4% to 38%
helmet = img.crop((int(w * 0.83), int(h * 0.04), int(w * 0.99), int(h * 0.38)))
helmet.save(os.path.join(OUT_DIR, 'astronaut_helmet_detail.png'))
print('Saved astronaut_helmet_detail.png:', helmet.size)

# 4. Upper Torso & Head (Front view close-up):
upper_body = img.crop((int(w * 0.08), int(h * 0.07), int(w * 0.29), int(h * 0.45)))
upper_body.save(os.path.join(OUT_DIR, 'astronaut_upper_body.png'))
print('Saved astronaut_upper_body.png:', upper_body.size)

# 5. Extract 60fps high quality frames or loop from the reference video
out_loop = 'assets/blackhole/video/blackhole_loop_9x16.mp4'
# We can crop the 1280x720 video into vertical 9:16 or scale and center the glowing accretion disk:
# In vertical 9:16, 720 width x 1280 height, or pad with starfield to 1080x1920
cmd = [
    'ffmpeg', '-y', '-i', REF_VID,
    '-vf', 'scale=1080:608,pad=1080:1920:0:656:color=black',
    '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p',
    out_loop
]
subprocess.run(cmd, check=True)
print(f'Processed black hole vertical video loop at {out_loop}')
