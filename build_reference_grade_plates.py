import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import os

os.makedirs("openfilm_aarav_bholu/assets/images", exist_ok=True)
W, H = 1080, 1920

def create_reference_grade_plate(plate_idx, y_center_ratio, zoom_factor, top_palette, bottom_palette):
    img_bgr = cv2.imread(f"assets/aarav_bholu/clean_plates/plate_{plate_idx}_pristine.png")
    ih, iw = img_bgr.shape[:2]
    
    # 1. Scale the pristine artwork so characters fill the screen width/height authoritatively
    # zoom_factor around 2.15 to 2.4 makes the character take center stage just like the reference video!
    scale = (W / float(iw)) * zoom_factor
    new_w = int(iw * scale)
    new_h = int(ih * scale)
    scaled_bgr = cv2.resize(img_bgr, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
    
    # 2. Build seamless 1080x1920 canvas
    # Top and bottom margins will be filled by extending the edge textures and gradients smoothly
    canvas = np.zeros((H, W, 3), dtype=np.float32)
    
    # Placement
    paste_x = (W - new_w) // 2
    paste_y = int(H * y_center_ratio - (new_h / 2.0))
    
    # Extract top strip and bottom strip colors from the scaled image
    top_strip = scaled_bgr[:15, :, :].mean(axis=(0, 1))
    bot_strip = scaled_bgr[-15:, :, :].mean(axis=(0, 1))
    
    # Fill vertical ambient gradient
    for y in range(H):
        if y < paste_y:
            t = y / float(max(1, paste_y))
            # blend from top_palette to top_strip
            color = top_palette * (1.0 - t) + top_strip * t
        elif y > paste_y + new_h:
            t = (y - (paste_y + new_h)) / float(max(1, H - (paste_y + new_h)))
            # blend from bot_strip to bottom_palette
            color = bot_strip * (1.0 - t) + bottom_palette * t
        else:
            color = (top_strip + bot_strip) * 0.5
        canvas[y, :, :] = color
        
    canvas = np.clip(canvas, 0, 255).astype(np.uint8)
    
    # 3. Create vertical environmental fill from scaled image edge repetition
    # Stretch top row upwards with soft blur to create wall/curtain/ceiling extension
    top_edge = scaled_bgr[:8, :, :]
    top_stretch = cv2.resize(top_edge, (W, max(1, paste_y + 40)), interpolation=cv2.INTER_LINEAR)
    top_stretch = cv2.GaussianBlur(top_stretch, (41, 41), 0)
    
    # Stretch bottom row downwards with soft blur to create floor/bedspread/counter extension
    bot_edge = scaled_bgr[-8:, :, :]
    bot_stretch = cv2.resize(bot_edge, (W, max(1, H - (paste_y + new_h) + 40)), interpolation=cv2.INTER_LINEAR)
    bot_stretch = cv2.GaussianBlur(bot_stretch, (41, 41), 0)
    
    if paste_y > 0:
        canvas[:paste_y+40, :] = top_stretch[:paste_y+40, :]
    if paste_y + new_h < H:
        canvas[paste_y+new_h-40:, :] = bot_stretch[-(H - (paste_y+new_h-40)):, :]
        
    # 4. Alpha blend the crisp foreground action onto the canvas
    # Create feathered vertical mask
    mask = np.ones((new_h, new_w), dtype=np.float32)
    feather_size = int(new_h * 0.14)
    for i in range(feather_size):
        alpha = i / float(feather_size)
        mask[i, :] = np.minimum(mask[i, :], alpha)
        mask[new_h - 1 - i, :] = np.minimum(mask[new_h - 1 - i, :], alpha)
    # Horizontal feathering if wider than W
    if new_w > W:
        h_feather = (new_w - W) // 2 + 30
        for j in range(h_feather):
            alpha = j / float(h_feather)
            mask[:, j] = np.minimum(mask[:, j], alpha)
            mask[:, new_w - 1 - j] = np.minimum(mask[:, new_w - 1 - j], alpha)
            
    # Crop or paste region
    for c in range(3):
        # source slices
        sy0 = max(0, -paste_y)
        sy1 = min(new_h, H - paste_y)
        sx0 = max(0, -paste_x)
        sx1 = min(new_w, W - paste_x)
        
        # dest slices
        dy0 = max(0, paste_y)
        dy1 = min(H, paste_y + new_h)
        dx0 = max(0, paste_x)
        dx1 = min(W, paste_x + new_w)
        
        m_slice = mask[sy0:sy1, sx0:sx1]
        canvas[dy0:dy1, dx0:dx1, c] = (
            scaled_bgr[sy0:sy1, sx0:sx1, c] * m_slice +
            canvas[dy0:dy1, dx0:dx1, c] * (1.0 - m_slice)
        )
        
    # 5. Reference Video Color Grading: High Saturation, Clean Contrast, Rich Vibrance
    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    
    # Boost color vibrance
    vibrant = ImageEnhance.Color(pil_img).enhance(1.28)
    
    # Boost contrast
    crisp = ImageEnhance.Contrast(vibrant).enhance(1.16)
    
    # Sharpness
    sharp = crisp.filter(ImageFilter.UnsharpMask(radius=2.0, percent=130, threshold=2))
    
    # Save master plate
    out_path = f"openfilm_aarav_bholu/assets/images/plate_{plate_idx}_ref.png"
    sharp.save(out_path, quality=96)
    print(f"Saved Reference-Grade Plate {plate_idx}: {out_path} ({W}x{H})")

if __name__ == "__main__":
    # Custom tuned framing & palettes (BGR) for the 7 scenes
    # top_palette, bottom_palette in BGR
    configs = {
        # 1. Bedroom: deep starry indigo ceiling to rich blue bed quilt
        1: {"y": 0.50, "zoom": 1.25, "top": np.array([45, 20, 10]), "bot": np.array([55, 25, 12])},
        # 2. Startled Aarav: centered close-up on scared expression
        2: {"y": 0.48, "zoom": 1.28, "top": np.array([50, 22, 12]), "bot": np.array([60, 28, 14])},
        # 3. Hallway tiptoe: long hallway perspective
        3: {"y": 0.52, "zoom": 1.24, "top": np.array([38, 18, 10]), "bot": np.array([42, 22, 16])},
        # 4. Looming shadow: ominous wall
        4: {"y": 0.50, "zoom": 1.26, "top": np.array([40, 18, 12]), "bot": np.array([25, 22, 26])},
        # 5. Kitchen Glowing Eyes: deep kitchen shadows
        5: {"y": 0.52, "zoom": 1.15, "top": np.array([20, 10, 5]), "bot": np.array([16, 8, 4])},
        # 6. Bholu & Laddoo Box: Aarav & glowing ghost
        6: {"y": 0.50, "zoom": 1.26, "top": np.array([48, 22, 10]), "bot": np.array([32, 18, 14])},
        # 7. Dosti: warm golden kitchen
        7: {"y": 0.50, "zoom": 1.25, "top": np.array([35, 30, 42]), "bot": np.array([22, 34, 48])}
    }
    
    for i in range(1, 8):
        c = configs[i]
        create_reference_grade_plate(i, c["y"], c["zoom"], c["top"], c["bot"])
