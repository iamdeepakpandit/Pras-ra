import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import os

os.makedirs("assets/aarav_bholu/cinematic_9x16_plates", exist_ok=True)
W, H = 1080, 1920

# First, let's make sure the raw storyboard crops are impeccably inpainted
def clean_plate_6_perfect():
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_6.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    # top banner
    mask[0:50, 0:240] = 255
    # bottom banner
    mask[240:h, :] = 255
    # POP text burst (approx x: 130..290, y: 55..185)
    mask[65:185, 135:285] = 255
    # speech bubble on right (approx x: 380..512, y: 135..235)
    mask[135:235, 375:512] = 255
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
    # 2nd pass over any leftover boundary
    mask2 = np.zeros((h, w), dtype=np.uint8)
    mask2[70:180, 140:280] = 255
    cleaned = cv2.inpaint(cleaned, mask2, inpaintRadius=5, flags=cv2.INPAINT_NS)
    
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_6_clean.png", art)
    print("Perfected Plate 6 clean:", art.shape)

def clean_plate_7_perfect():
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_7.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:50, 0:240] = 255
    mask[240:h, :] = 255
    # speech bubble (approx x: 195..325, y: 125..215)
    mask[125:215, 195:330] = 255
    cleaned = cv2.inpaint(img, mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_7_clean.png", art)
    print("Perfected Plate 7 clean:", art.shape)

clean_plate_6_perfect()
clean_plate_7_perfect()

# Now build true full-bleed 1080x1920 compositions matching the reference video staging
# In 9:16, the camera frames the characters with vertical authority (height 1920)
def build_cinematic_vertical_plate(plate_idx, crop_box, bg_tint):
    in_path = f"assets/aarav_bholu/clean_plates/plate_{plate_idx}_clean.png"
    img = Image.open(in_path).convert("RGBA")
    
    # 1. Base environment layer: Scale image to fill height completely (H = 1920)
    # Aspect ratio scaling to cover 1080x1920 completely
    scale_to_cover = max(W / img.width, H / img.height)
    cov_w = int(img.width * scale_to_cover * 1.15)
    cov_h = int(img.height * scale_to_cover * 1.15)
    cov_img = img.resize((cov_w, cov_h), Image.Resampling.LANCZOS)
    
    # Crop central 1080x1920 for full-bleed background environment
    cx = (cov_w - W) // 2
    cy = (cov_h - H) // 2
    bg_full = cov_img.crop((cx, cy, cx + W, cy + H))
    
    # Apply depth of field (subtle blur to background environment, like cinema lens)
    bg_dof = bg_full.filter(ImageFilter.GaussianBlur(radius=14))
    
    # Apply color grade tint
    tint_layer = Image.new("RGBA", (W, H), bg_tint)
    bg_graded = Image.blend(bg_dof, tint_layer, alpha=0.35)
    
    # 2. Focused Character / Action Layer
    # Crop the exact region of interest from the clean plate
    # crop_box is normalized (x0, y0, x1, y1) in 0..1
    x0 = int(crop_box[0] * img.width)
    y0 = int(crop_box[1] * img.height)
    x1 = int(crop_box[2] * img.width)
    y1 = int(crop_box[3] * img.height)
    action_crop = img.crop((x0, y0, x1, y1))
    
    # Scale action crop so characters are large and prominent (width 1000..1080px)
    action_w = int(W * 1.02)
    action_aspect = action_crop.height / action_crop.width
    action_h = int(action_w * action_aspect)
    action_scaled = action_crop.resize((action_w, action_h), Image.Resampling.LANCZOS)
    
    # Sharpen character details
    action_sharp = action_scaled.filter(ImageFilter.UnsharpMask(radius=2.5, percent=140, threshold=3))
    
    # Soft vertical feathering
    mask = Image.new("L", (action_w, action_h), 255)
    mask_arr = np.array(mask)
    feather_top = int(action_h * 0.18)
    feather_bot = int(action_h * 0.18)
    for i in range(feather_top):
        mask_arr[i, :] = int(255 * (i / float(feather_top)))
    for i in range(feather_bot):
        mask_arr[action_h - 1 - i, :] = int(255 * (i / float(feather_bot)))
    soft_mask = Image.fromarray(mask_arr)
    
    # Composite action layer onto full-bleed graded background
    pos_x = (W - action_w) // 2
    pos_y = int(H * crop_box[4]) # y-placement fraction
    
    comp = bg_graded.copy()
    comp.paste(action_sharp, (pos_x, pos_y), soft_mask)
    
    # 3. Reference-Grade Color Vibrance & Contrast
    comp_rgb = comp.convert("RGB")
    enh_color = ImageEnhance.Color(comp_rgb)
    vibrant = enh_color.enhance(1.25)
    
    enh_contrast = ImageEnhance.Contrast(vibrant)
    crisp = enh_contrast.enhance(1.15)
    
    out_path = f"assets/aarav_bholu/cinematic_9x16_plates/plate_{plate_idx}_cinema.png"
    crisp.save(out_path, quality=96)
    print(f"Built Cinematic Plate {plate_idx}: {out_path} ({W}x{H})")

# Custom framing for each shot: (x0, y0, x1, y1, y_placement)
shot_framings = {
    # 1. Bedroom: Aarav sleeping + clock
    1: ([0.0, 0.0, 1.0, 1.0, 0.28], (8, 20, 50, 255)),
    # 2. Startled Aarav: centered close-up on scared expression & blanket
    2: ([0.1, 0.0, 0.95, 1.0, 0.26], (12, 22, 58, 255)),
    # 3. Hallway tiptoe: Aarav holding flashlight in perspective
    3: ([0.0, 0.0, 0.95, 1.0, 0.28], (10, 18, 45, 255)),
    # 4. Looming shadow: Aarav shining beam at giant clawed ghost shadow
    4: ([0.0, 0.0, 1.0, 1.0, 0.28], (15, 16, 42, 255)),
    # 5. Kitchen glowing eyes: Aarav shining flashlight into dark kitchen
    5: ([0.0, 0.0, 1.0, 1.0, 0.32], (4, 8, 22, 255)),
    # 6. Bholu & Laddoo Box: Aarav + floating glowing Bholu
    6: ([0.0, 0.0, 1.0, 1.0, 0.28], (8, 24, 60, 255)),
    # 7. Dosti: Aarav smiling + Bholu eating golden laddoo
    7: ([0.0, 0.0, 1.0, 1.0, 0.28], (42, 34, 25, 255))
}

for i in range(1, 8):
    cfg, tint = shot_framings[i]
    build_cinematic_vertical_plate(i, cfg, tint)
