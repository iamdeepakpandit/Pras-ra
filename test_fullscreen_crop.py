import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import os

os.makedirs("assets/aarav_bholu/viewport_9x16_test", exist_ok=True)
W, H = 1080, 1920

# Let's test on Frame 2 (Startled Aarav)
img2 = cv2.imread("assets/aarav_bholu/clean_plates/frame_2_art.png")
sh, sw = img2.shape[:2]

# Scale so height is 1920
scale = H / float(sh) # 1920 / 236 = 8.135
new_w = int(sw * scale) # 508 * 8.135 = 4132 px
scaled = cv2.resize(img2, (new_w, H), interpolation=cv2.INTER_LANCZOS4)

# In Frame 2, Aarav is centered in the plate (around x = sw * 0.45)
# In scaled coordinates, Aarav center x is:
aarav_cx = int(new_w * 0.45)
# Extract 1080 width centered on Aarav
x0 = max(0, aarav_cx - W // 2)
x1 = x0 + W
crop_9x16 = scaled[:, x0:x1]

cv2.imwrite("assets/aarav_bholu/viewport_9x16_test/test_frame_2_fullscreen.png", crop_9x16)
print(f"Fullscreen 9:16 crop shape: {crop_9x16.shape}")
