import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import os

os.makedirs("assets/aarav_bholu/fullbleed_plates", exist_ok=True)
W, H = 1080, 1920

def extend_vertical_scene(plate_num, top_color, bottom_color, zoom_scale=1.65, y_center=960, blur_feather=50):
    in_path = f"assets/aarav_bholu/clean_plates/plate_{plate_num}_clean.png"
    img = Image.open(in_path).convert("RGBA")
    
    # 1. Scale image to fill width generously
    target_w = int(W * zoom_scale)
    aspect = img.height / img.width
    target_h = int(target_w * aspect)
    scaled = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # 2. Canvas base 1080x1920 with vertical gradient matching scene
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    canvas_arr = np.zeros((H, W, 4), dtype=np.uint8)
    
    # Gradient interpolation from top_color to bottom_color
    r1, g1, b1 = top_color
    r2, g2, b2 = bottom_color
    for y in range(H):
        t = y / float(H)
        canvas_arr[y, :, 0] = int(r1 * (1 - t) + r2 * t)
        canvas_arr[y, :, 1] = int(g1 * (1 - t) + g2 * t)
        canvas_arr[y, :, 2] = int(b1 * (1 - t) + b2 * t)
        canvas_arr[y, :, 3] = 255
        
    canvas = Image.fromarray(canvas_arr)
    
    # 3. Create full-bleed environment background by stretching and diffusing scene plate
    # This ensures seamless color matching and realistic ambient lighting across all 1920 pixels
    bg_diffused = img.resize((W, H), Image.Resampling.LANCZOS)
    bg_diffused = bg_diffused.filter(ImageFilter.GaussianBlur(radius=45))
    # Blend diffused environment onto gradient base
    canvas = Image.blend(canvas, bg_diffused, alpha=0.7)
    
    # 4. Now paste scaled sharp foreground plate with feathered blend
    # Center x and y
    paste_x = (W - target_w) // 2
    paste_y = y_center - (target_h // 2)
    
    # Create soft edge mask for smooth transition
    mask = Image.new("L", (target_w, target_h), 255)
    mask_arr = np.array(mask)
    feather_y = int(target_h * 0.22)
    feather_x = int(target_w * 0.08)
    
    for i in range(feather_y):
        alpha = int(255 * (i / float(feather_y)))
        mask_arr[i, :] = np.minimum(mask_arr[i, :], alpha)
        mask_arr[target_h - 1 - i, :] = np.minimum(mask_arr[target_h - 1 - i, :], alpha)
        
    for j in range(feather_x):
        alpha = int(255 * (j / float(feather_x)))
        mask_arr[:, j] = np.minimum(mask_arr[:, j], alpha)
        mask_arr[:, target_w - 1 - j] = np.minimum(mask_arr[:, target_w - 1 - j], alpha)
        
    soft_mask = Image.fromarray(mask_arr)
    
    # Paste onto canvas
    canvas.paste(scaled, (paste_x, paste_y), soft_mask)
    
    # 5. Color enhancement: Increase saturation & contrast to match Pixar/reference style
    enh_color = ImageEnhance.Color(canvas.convert("RGB"))
    vibrant = enh_color.enhance(1.28) # 28% more color vibrance
    
    enh_contrast = ImageEnhance.Contrast(vibrant)
    final_img = enh_contrast.enhance(1.18) # 18% crisper contrast
    
    out_path = f"assets/aarav_bholu/fullbleed_plates/plate_{plate_num}_fullbleed.png"
    final_img.save(out_path, quality=95)
    print(f"Generated Full-Bleed Plate {plate_num}: {out_path} ({W}x{H})")

if __name__ == "__main__":
    # Custom color anchors and framing for each scene
    settings = {
        # 1. Midnight Bedroom: deep indigo night sky to cozy blue carpet
        1: {"top": (10, 25, 55), "bottom": (5, 12, 30), "scale": 1.75, "y": 920},
        # 2. Sudden Knock: dark bedroom with warm wood/moonlight tones
        2: {"top": (15, 30, 65), "bottom": (8, 15, 35), "scale": 1.78, "y": 900},
        # 3. Hallway Tiptoe: deep shadows with hallway wallpaper & floor runner
        3: {"top": (8, 18, 42), "bottom": (18, 22, 38), "scale": 1.82, "y": 940},
        # 4. Looming Shadow: ominous dark wall to arched doorway warm glow
        4: {"top": (12, 20, 48), "bottom": (28, 22, 20), "scale": 1.80, "y": 930},
        # 5. Kitchen Glowing Eyes: pitch kitchen shadows with faint moonlight reflection
        5: {"top": (5, 10, 24), "bottom": (4, 8, 18), "scale": 1.95, "y": 960},
        # 6. Bholu Struggling: neon blue ghost aura contrasting with kitchen shelves
        6: {"top": (10, 24, 52), "bottom": (12, 18, 30), "scale": 1.78, "y": 920},
        # 7. Dosti & Eating Laddoos: warm golden kitchen bounce, glowing besan laddoos
        7: {"top": (35, 32, 45), "bottom": (48, 36, 22), "scale": 1.76, "y": 930}
    }
    
    for i in range(1, 8):
        cfg = settings[i]
        extend_vertical_scene(
            plate_num=i,
            top_color=cfg["top"],
            bottom_color=cfg["bottom"],
            zoom_scale=cfg["scale"],
            y_center=cfg["y"]
        )
