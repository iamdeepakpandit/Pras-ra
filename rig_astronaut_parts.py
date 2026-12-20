import os
import cv2
import numpy as np
from PIL import Image, ImageFilter

REF_IMG = r'C:/Users/c-deepak.sharma/.gemini/antigravity/brain/3759684c-fdf0-4dc2-b3c3-1242e27e3e2f/.user_uploaded/media_1795778386741_06417b59.jpg'
RIG_DIR = 'assets/blackhole/rig'
os.makedirs(RIG_DIR, exist_ok=True)

img = Image.open(REF_IMG).convert("RGBA")
W_img, H_img = img.size

def remove_gray_bg(pil_img, tol=16):
    arr = np.array(pil_img)
    r = arr[:, :, 0].astype(int)
    g = arr[:, :, 1].astype(int)
    b = arr[:, :, 2].astype(int)
    # The background is neutral gray around (90-120)
    is_gray = (np.abs(r - g) < tol) & (np.abs(g - b) < tol) & (r > 75) & (r < 135)
    
    h_a, w_a = is_gray.shape
    border_mask = np.zeros((h_a + 2, w_a + 2), dtype=np.uint8)
    gray_uint8 = is_gray.astype(np.uint8) * 255
    cv2.floodFill(gray_uint8, border_mask, (0, 0), 128)
    cv2.floodFill(gray_uint8, border_mask, (w_a - 1, 0), 128)
    cv2.floodFill(gray_uint8, border_mask, (0, h_a - 1), 128)
    cv2.floodFill(gray_uint8, border_mask, (w_a - 1, h_a - 1), 128)
    
    arr[gray_uint8 == 128, 3] = 0
    res = Image.fromarray(arr)
    # Smooth edges
    alpha = res.split()[3].filter(ImageFilter.GaussianBlur(1.2))
    res.putalpha(alpha)
    return res

# 1. Full Body Astronaut (clean transparent cutout)
full_body = img.crop((int(W_img * 0.04), int(H_img * 0.07), int(W_img * 0.33), int(H_img * 0.98)))
full_clean = remove_gray_bg(full_body, tol=15)
full_clean.save(os.path.join(RIG_DIR, 'astronaut_full_clean.png'))

# 2. Extract Head & Face Close-up
# Coordinates of face close-up:
face = img.crop((int(W_img * 0.65), int(H_img * 0.14), int(W_img * 0.82), int(H_img * 0.37)))
face_clean = remove_gray_bg(face, tol=14)
face_clean.save(os.path.join(RIG_DIR, 'astronaut_head_live.png'))

# 3. Extract Helmet with Gold Visor
helmet = img.crop((int(W_img * 0.835), int(H_img * 0.05), int(W_img * 0.985), int(H_img * 0.365)))
helmet_clean = remove_gray_bg(helmet, tol=14)
helmet_clean.save(os.path.join(RIG_DIR, 'astronaut_helmet_live.png'))

# 4. Extract Torso / Chest with NASA Meatball Badge & Life Support
torso = full_clean.crop((
    int(full_clean.width * 0.18),
    int(full_clean.height * 0.06),
    int(full_clean.width * 0.82),
    int(full_clean.height * 0.48)
))
torso.save(os.path.join(RIG_DIR, 'rig_torso.png'))

# 5. Extract Left Arm (Screen Left / Astronaut's Right Arm)
arm_left = full_clean.crop((
    0,
    int(full_clean.height * 0.10),
    int(full_clean.width * 0.32),
    int(full_clean.height * 0.52)
))
arm_left.save(os.path.join(RIG_DIR, 'rig_arm_left.png'))

# 6. Extract Right Arm (Screen Right / Astronaut's Left Arm)
arm_right = full_clean.crop((
    int(full_clean.width * 0.68),
    int(full_clean.height * 0.10),
    full_clean.width,
    int(full_clean.height * 0.52)
))
arm_right.save(os.path.join(RIG_DIR, 'rig_arm_right.png'))

# 7. Extract Legs & Boots
legs = full_clean.crop((
    int(full_clean.width * 0.10),
    int(full_clean.height * 0.44),
    int(full_clean.width * 0.90),
    full_clean.height
))
legs.save(os.path.join(RIG_DIR, 'rig_legs.png'))

print("All dynamic rig parts extracted successfully to", RIG_DIR)
