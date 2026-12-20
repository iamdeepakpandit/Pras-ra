import os
import random
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PLATES_DIR = "assets/blackhole/plates"
SPRITES_DIR = "assets/blackhole/sprites"
os.makedirs(PLATES_DIR, exist_ok=True)
os.makedirs(SPRITES_DIR, exist_ok=True)
W, H = 1080, 1920

# 1. Create clean alpha cutout for astronaut
def make_astronaut_cutouts():
    src_path = "assets/blackhole/astronaut/astronaut_full_front.png"
    img = Image.open(src_path).convert("RGBA")
    arr = np.array(img)

    # Studio gray background in the reference is ~ (100-115, 102-117, 108-123)
    r = arr[:, :, 0].astype(int)
    g = arr[:, :, 1].astype(int)
    b = arr[:, :, 2].astype(int)

    # Detect gray background
    is_gray = (np.abs(r - g) < 14) & (np.abs(g - b) < 14) & (r > 80) & (r < 135)
    
    # Simple flood-fill / mask refinement from corners
    mask = np.ones((arr.shape[0], arr.shape[1]), dtype=np.uint8) * 255
    # Mark borders that match gray as background
    h_a, w_a = is_gray.shape
    border_mask = np.zeros((h_a + 2, w_a + 2), dtype=np.uint8)
    
    # Seed floodfill from outer edges
    gray_uint8 = is_gray.astype(np.uint8) * 255
    cv2.floodFill(gray_uint8, border_mask, (0, 0), 128)
    cv2.floodFill(gray_uint8, border_mask, (w_a - 1, 0), 128)
    cv2.floodFill(gray_uint8, border_mask, (0, h_a - 1), 128)
    cv2.floodFill(gray_uint8, border_mask, (w_a - 1, h_a - 1), 128)

    bg_region = (gray_uint8 == 128)
    arr[bg_region, 3] = 0

    cutout = Image.fromarray(arr)
    # Smooth edges slightly
    alpha = cutout.split()[3].filter(ImageFilter.GaussianBlur(1))
    cutout.putalpha(alpha)
    cutout_path = os.path.join(SPRITES_DIR, "astronaut_cutout.png")
    cutout.save(cutout_path)
    print(f"Saved astronaut cutout: {cutout_path} ({cutout.size})")

    # Also prepare the close-up face sprite
    face_src = "assets/blackhole/astronaut/astronaut_face_closeup.png"
    face_img = Image.open(face_src).convert("RGBA")
    face_arr = np.array(face_img)
    # Circular mask for face
    fh, fw = face_arr.shape[:2]
    face_mask = Image.new("L", (fw, fh), 0)
    fm_draw = ImageDraw.Draw(face_mask)
    fm_draw.ellipse([5, 5, fw - 5, fh - 5], fill=255)
    face_mask = face_mask.filter(ImageFilter.GaussianBlur(3))
    face_img.putalpha(face_mask)
    face_path = os.path.join(SPRITES_DIR, "astronaut_face_cutout.png")
    face_img.save(face_path)
    print(f"Saved astronaut face cutout: {face_path}")

# 2. Extract reference blackhole high-res frame
def get_ref_blackhole_plate():
    # Use frame 3 from our extracted reference video
    ref_f = "reference_blackhole/frame_3.jpg"
    im = Image.open(ref_f).convert("RGBA")
    return im

def build_plate_1():
    # Scene 1: Approaching the Black Hole from space
    # Base 9:16 deep space
    base = Image.new("RGBA", (W, H), (4, 5, 14, 255))
    draw = ImageDraw.Draw(base)

    # Deep starfield
    np.random.seed(77)
    for _ in range(400):
        x = np.random.randint(0, W)
        y = np.random.randint(0, H)
        r = np.random.choice([1, 1, 2, 3])
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, np.random.randint(150, 255)))

    # Overlay the reference 3D black hole
    bh = get_ref_blackhole_plate() # 1280x720
    # Scale black hole to span full width in upper-center (y: 350 to 1250)
    bh_w = int(W * 1.35)
    bh_h = int(bh_w * (bh.height / bh.width))
    bh_scaled = bh.resize((bh_w, bh_h), Image.Resampling.LANCZOS)

    # Feathered blend
    bh_x = (W - bh_w) // 2
    bh_y = 380
    base.alpha_composite(bh_scaled, (bh_x, bh_y))

    # Glowing accretion light haze
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow)
    g_draw.ellipse([W//2 - 380, bh_y + bh_h//2 - 180, W//2 + 380, bh_y + bh_h//2 + 180], fill=(245, 158, 11, 45))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    base = Image.alpha_composite(base, glow)

    out_p = os.path.join(PLATES_DIR, "plate_1_approach.png")
    base.save(out_p)
    print(f"Saved {out_p}")

def build_plate_2():
    # Scene 2: Gravitational Time Dilation - Cockpit View with Glitching Horizon
    base = Image.new("RGBA", (W, H), (15, 8, 12, 255))
    draw = ImageDraw.Draw(base)

    # Redshift space gradient (space turning deep red/amber due to gravitational redshift)
    for y in range(H):
        fac = y / H
        r = int(55 * fac + 10)
        g = int(12 * fac + 4)
        b = int(18 * fac + 8)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    # Warped black hole seen through cockpit window
    bh = get_ref_blackhole_plate()
    bh_w = int(W * 1.5)
    bh_h = int(bh_w * (bh.height / bh.width))
    bh_scaled = bh.resize((bh_w, bh_h), Image.Resampling.LANCZOS)
    # Tint red
    bh_arr = np.array(bh_scaled)
    bh_arr[:, :, 0] = np.clip(bh_arr[:, :, 0] * 1.25, 0, 255)
    bh_arr[:, :, 2] = np.clip(bh_arr[:, :, 2] * 0.55, 0, 255)
    bh_red = Image.fromarray(bh_arr)
    base.alpha_composite(bh_red, ((W - bh_w) // 2, 250))

    out_p = os.path.join(PLATES_DIR, "plate_2_dilation.png")
    base.save(out_p)
    print(f"Saved {out_p}")

def build_plate_3():
    # Scene 3: Event Horizon (Point of No Return) - Sky compressing into a concentrated ring
    base = Image.new("RGBA", (W, H), (2, 2, 4, 255))
    draw = ImageDraw.Draw(base)

    # Extreme gravitational lensing ring (The universe behind compressed into a ring)
    cx, cy = W // 2, 850
    # Pitch black event horizon taking over 70% of the screen
    for r in range(450, 480, 2):
        alpha = int(255 * (1.0 - (r - 450) / 30.0))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 230, 160, alpha), width=3)

    # Bright photon ring
    draw.ellipse([cx - 445, cy - 445, cx + 445, cy + 445], outline=(255, 255, 255, 255), width=6)
    # Infinite black void inside
    draw.ellipse([cx - 440, cy - 440, cx + 440, cy + 440], fill=(0, 0, 0, 255))

    out_p = os.path.join(PLATES_DIR, "plate_3_horizon.png")
    base.save(out_p)
    print(f"Saved {out_p}")

def build_plate_4():
    # Scene 4: Spaghettification (Tidal Forces stretching space vertically)
    base = Image.new("RGBA", (W, H), (5, 3, 10, 255))
    draw = ImageDraw.Draw(base)

    # Vertical light streaks representing intense tidal shear and relativistic elongation
    np.random.seed(99)
    for _ in range(120):
        lx = np.random.randint(0, W)
        ly = np.random.randint(0, H)
        length = np.random.randint(300, 900)
        thick = np.random.randint(1, 4)
        col = random.choice([
            (255, 180, 50, np.random.randint(80, 180)),
            (240, 240, 255, np.random.randint(100, 220)),
            (200, 100, 255, np.random.randint(60, 140))
        ])
        draw.line([(lx, ly), (lx, ly + length)], fill=tuple(col), width=thick)

    # Swirling vortex core at bottom
    vortex_y = 1600
    for r in range(100, 700, 40):
        draw.ellipse([W//2 - r, vortex_y - r//3, W//2 + r, vortex_y + r//3], outline=(255, 150, 30, 80), width=4)

    out_p = os.path.join(PLATES_DIR, "plate_4_spaghetti.png")
    base.save(out_p)
    print(f"Saved {out_p}")

def build_plate_5():
    # Scene 5: The Central Singularity - Infinite Density / Beyond Known Physics
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    draw = ImageDraw.Draw(base)

    cx, cy = W // 2, 900

    # Concentric multidimensional geometry rings
    for r in range(40, 650, 45):
        alpha = int(180 * (1.0 - r / 650.0))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(147, 197, 253, alpha), width=3)
        # Tilted hyper-space ring
        draw.ellipse([cx - r * 1.2, cy - r * 0.4, cx + r * 1.2, cy + r * 0.4], outline=(253, 224, 71, alpha), width=2)

    # Blinding white central singularity point with lens flares
    draw.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill=(255, 255, 255, 255))
    # Flare rays
    draw.line([(cx - 400, cy), (cx + 400, cy)], fill=(255, 255, 255, 180), width=4)
    draw.line([(cx, cy - 400), (cx, cy + 400)], fill=(255, 255, 255, 180), width=4)
    draw.line([(cx - 250, cy - 250), (cx + 250, cy + 250)], fill=(192, 132, 252, 140), width=2)
    draw.line([(cx - 250, cy + 250), (cx + 250, cy - 250)], fill=(192, 132, 252, 140), width=2)

    out_p = os.path.join(PLATES_DIR, "plate_5_singularity.png")
    base.save(out_p)
    print(f"Saved {out_p}")

if __name__ == "__main__":
    make_astronaut_cutouts()
    build_plate_1()
    build_plate_2()
    build_plate_3()
    build_plate_4()
    build_plate_5()
