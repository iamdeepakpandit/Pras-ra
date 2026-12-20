import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import os

os.makedirs("assets/aarav_bholu/vertical_plates", exist_ok=True)
W, H = 1080, 1920

def create_vertical_plate(plate_num, y_offset=480, scale_factor=1.65):
    in_path = f"assets/aarav_bholu/clean_plates/plate_{plate_num}_clean.png"
    img = Image.open(in_path).convert("RGBA")
    
    # 1. Background layer: Fill 1080x1920 by scaling and blurring the scene plate
    # This creates a completely color-matched, atmospheric environment
    bg = img.resize((W, H), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(radius=36))
    
    # Darken background slightly for contrast
    enhancer = ImageEnhance.Brightness(bg)
    bg = enhancer.enhance(0.55)
    
    # 2. Foreground plate: Scale to fit 1080 width with margin or fill
    fg_w = int(W * 1.05)
    aspect = img.height / img.width
    fg_h = int(fg_w * aspect)
    fg = img.resize((fg_w, fg_h), Image.Resampling.LANCZOS)
    
    # Create soft vignette / edge feathering mask for seamless integration
    mask = Image.new("L", (fg_w, fg_h), 255)
    mask_arr = np.array(mask)
    # Feather top and bottom 24 pixels
    feather = 28
    for i in range(feather):
        alpha = int(255 * (i / feather))
        mask_arr[i, :] = np.minimum(mask_arr[i, :], alpha)
        mask_arr[fg_h - 1 - i, :] = np.minimum(mask_arr[fg_h - 1 - i, :], alpha)
    # Feather left and right 16 pixels
    for j in range(16):
        alpha = int(255 * (j / 16))
        mask_arr[:, j] = np.minimum(mask_arr[:, j], alpha)
        mask_arr[:, fg_w - 1 - j] = np.minimum(mask_arr[:, fg_w - 1 - j], alpha)
    
    soft_mask = Image.fromarray(mask_arr)
    
    # Composite onto 1080x1920
    comp = Image.new("RGBA", (W, H))
    comp.paste(bg, (0, 0))
    
    paste_x = (W - fg_w) // 2
    paste_y = y_offset
    comp.paste(fg, (paste_x, paste_y), soft_mask)
    
    # Also save separate fg and bg so the web shots can independently animate them with parallax!
    out_comp = f"assets/aarav_bholu/vertical_plates/plate_{plate_num}_comp.png"
    out_fg = f"assets/aarav_bholu/vertical_plates/plate_{plate_num}_fg.png"
    out_bg = f"assets/aarav_bholu/vertical_plates/plate_{plate_num}_bg.png"
    
    comp.convert("RGB").save(out_comp, quality=95)
    fg.save(out_fg)
    bg.convert("RGB").save(out_bg, quality=92)
    print(f"Created vertical plate {plate_num}: comp={out_comp}, fg={out_fg}")

if __name__ == "__main__":
    # Custom y offsets tuned for each composition to frame action in prime 9:16 zone
    offsets = {
        1: 520, # Bedroom bed
        2: 500, # Startled Aarav
        3: 490, # Hallway
        4: 480, # Looming shadow
        5: 560, # Glowing eyes in dark kitchen
        6: 520, # Bholu & laddoo box
        7: 520  # Dosti & eating laddoos
    }
    for i in range(1, 8):
        create_vertical_plate(i, y_offset=offsets[i])
