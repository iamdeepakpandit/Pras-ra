import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import os

os.makedirs("openfilm_aarav_bholu/assets/images", exist_ok=True)
W, H = 1080, 1920

def make_plate(idx, y_center=960, scale_factor=1.65, top_fill_color=(12, 22, 50), bot_fill_color=(8, 14, 32)):
    src = cv2.imread(f"assets/aarav_bholu/clean_plates/frame_{idx}_art.png")
    sh, sw = src.shape[:2]
    
    # 1. Scale source to fill ~1200px width for impactful 3D character presence
    target_w = int(W * scale_factor)
    aspect = sh / float(sw)
    target_h = int(target_w * aspect)
    scaled = cv2.resize(src, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
    
    # 2. Build full 1080x1920 canvas with smooth ambient lighting gradient
    canvas = np.zeros((H, W, 3), dtype=np.float32)
    t_r, t_g, t_b = top_fill_color
    b_r, b_g, b_b = bot_fill_color
    
    for y in range(H):
        t = y / float(H)
        canvas[y, :, 0] = t_b * (1 - t) + b_b * t
        canvas[y, :, 1] = t_g * (1 - t) + b_g * t
        canvas[y, :, 2] = t_r * (1 - t) + b_r * t
        
    canvas = np.clip(canvas, 0, 255).astype(np.uint8)
    
    # 3. Paste position
    px = (W - target_w) // 2
    py = int(y_center - target_h / 2)
    
    # 4. Soft vertical blend mask (feather top and bottom 18%)
    mask = np.ones((target_h, target_w), dtype=np.float32)
    feather = int(target_h * 0.16)
    for i in range(feather):
        alpha = i / float(feather)
        mask[i, :] = alpha
        mask[target_h - 1 - i, :] = alpha
        
    # Apply to canvas
    for c in range(3):
        # canvas bounds
        cy0 = max(0, py)
        cy1 = min(H, py + target_h)
        cx0 = max(0, px)
        cx1 = min(W, px + target_w)
        
        # scaled bounds
        sy0 = max(0, -py)
        sy1 = sy0 + (cy1 - cy0)
        sx0 = max(0, -px)
        sx1 = sx0 + (cx1 - cx0)
        
        m = mask[sy0:sy1, sx0:sx1]
        canvas[cy0:cy1, cx0:cx1, c] = (
            scaled[sy0:sy1, sx0:sx1, c] * m +
            canvas[cy0:cy1, cx0:cx1, c] * (1.0 - m)
        )
        
    # 5. Convert to PIL for reference-level color grade
    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    
    # Pixar color enhancement
    vibrant = ImageEnhance.Color(pil_img).enhance(1.26)
    crisp = ImageEnhance.Contrast(vibrant).enhance(1.15)
    sharp = crisp.filter(ImageFilter.UnsharpMask(radius=2.0, percent=125, threshold=2))
    
    out_p = f"openfilm_aarav_bholu/assets/images/plate_{idx}_final.png"
    sharp.save(out_p, quality=96)
    print(f"Generated {out_p}: {sharp.size}")

configs = {
    # 1. Midnight Bedroom: deep midnight sky blue
    1: {"y": 940, "scale": 1.75, "top": (15, 30, 68), "bot": (8, 16, 40)},
    # 2. Startled Aarav: centered close up
    2: {"y": 920, "scale": 1.78, "top": (16, 28, 64), "bot": (10, 20, 48)},
    # 3. Hallway tiptoe
    3: {"y": 950, "scale": 1.80, "top": (12, 22, 52), "bot": (18, 20, 36)},
    # 4. Looming shadow
    4: {"y": 940, "scale": 1.82, "top": (14, 20, 50), "bot": (28, 22, 22)},
    # 5. Kitchen Glowing Eyes (wide crop, scale 1.6)
    5: {"y": 980, "scale": 1.65, "top": (8, 14, 32), "bot": (4, 8, 18)},
    # 6. Bholu & Laddoo Box
    6: {"y": 930, "scale": 1.78, "top": (14, 28, 65), "bot": (16, 18, 35)},
    # 7. Dosti: warm amber kitchen
    7: {"y": 940, "scale": 1.75, "top": (38, 32, 42), "bot": (45, 34, 20)}
}

for i in range(1, 8):
    c = configs[i]
    make_plate(i, y_center=c["y"], scale_factor=c["scale"], top_fill_color=c["top"], bot_fill_color=c["bot"])
