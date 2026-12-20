import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

W, H = 1080, 1920

def refine_plate_6():
    # Load raw crop 6
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_6.png")
    h, w = img.shape[:2]
    
    # Precise mask for Frame 6:
    # 1. Top banner: 0..46
    # 2. Bottom banner: 242..h
    # 3. POP burst: x: 125..280, y: 35..160
    # 4. Bubble on right: x: 380..512, y: 0..115
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:46, :] = 255
    mask[242:h, :] = 255
    mask[35:160, 125:280] = 255
    mask[0:115, 380:w] = 255
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
    # Crop borders
    art = cleaned[8:244, 2:w-2]
    
    # Scale so BOTH Aarav and Bholu fit comfortably inside 1080
    # Art width is ~508. If we scale to width 1080 exactly:
    target_w = 1080
    aspect = art.shape[0] / float(art.shape[1])
    target_h = int(target_w * aspect)
    scaled = cv2.resize(art, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
    
    # Build 1080x1920 canvas
    canvas = np.zeros((H, W, 3), dtype=np.float32)
    top_color = (14, 26, 62) # BGR
    bot_color = (12, 16, 32)
    for y in range(H):
        t = y / float(H)
        canvas[y, :, 0] = top_color[0] * (1 - t) + bot_color[0] * t
        canvas[y, :, 1] = top_color[1] * (1 - t) + bot_color[1] * t
        canvas[y, :, 2] = top_color[2] * (1 - t) + bot_color[2] * t
        
    canvas = np.clip(canvas, 0, 255).astype(np.uint8)
    
    # Paste centered at y = 920
    py = 920 - target_h // 2
    feather = int(target_h * 0.14)
    mask_blend = np.ones((target_h, target_w), dtype=np.float32)
    for i in range(feather):
        alpha = i / float(feather)
        mask_blend[i, :] = alpha
        mask_blend[target_h - 1 - i, :] = alpha
        
    for c in range(3):
        canvas[py:py+target_h, :, c] = (
            scaled[:, :, c] * mask_blend +
            canvas[py:py+target_h, :, c] * (1.0 - mask_blend)
        )
        
    pil_img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    vibrant = ImageEnhance.Color(pil_img).enhance(1.28)
    crisp = ImageEnhance.Contrast(vibrant).enhance(1.16)
    sharp = crisp.filter(ImageFilter.UnsharpMask(radius=2.0, percent=130, threshold=2))
    
    out_p = "openfilm_aarav_bholu/assets/images/plate_6_ref.png"
    sharp.save(out_p, quality=96)
    print("Refined Plate 6 saved to:", out_p)

refine_plate_6()
