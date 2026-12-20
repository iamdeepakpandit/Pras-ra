import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PLATES_DIR = "assets/earth_stops/images"
os.makedirs(PLATES_DIR, exist_ok=True)
W, H = 1080, 1920

def draw_hud_grid(draw, grid_size=60, color=(24, 38, 62, 85)):
    for x in range(grid_size, W, grid_size):
        draw.line([x, 0, x, H], fill=color, width=1)
    for y in range(grid_size, H, grid_size):
        draw.line([0, y, W, y], fill=color, width=1)

def draw_hud_reticles(draw, color=(56, 189, 248, 160)):
    for cx, cy in [(100, 220), (W - 100, 220), (100, H - 220), (W - 100, H - 220)]:
        draw.line([cx - 24, cy, cx + 24, cy], fill=color, width=2)
        draw.line([cx, cy - 24, cx, cy + 24], fill=color, width=2)
        draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], outline=color, width=1)

def create_plate_1():
    # Plate 1: Dark HUD Earth Spin & Velocity
    img = Image.new("RGBA", (W, H), (3, 6, 14, 255))
    draw = ImageDraw.Draw(img)

    # Stars
    np.random.seed(101)
    for _ in range(350):
        sx = np.random.randint(0, W)
        sy = np.random.randint(0, H)
        sb = np.random.randint(140, 240)
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(sb, sb, sb, sb))

    draw_hud_grid(draw, 60, (20, 32, 54, 75))
    draw_hud_reticles(draw, (56, 189, 248, 140))

    # Dark 3D Earth sphere centered in frame
    cx, cy = W // 2, 950
    er = 440

    # Atmospheric Glow
    for r in range(er + 80, er, -8):
        alpha = int(60 * (1.0 - (r - er) / 80))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(14, 116, 144, alpha))

    # Earth Body
    draw.ellipse([cx - er, cy - er, cx + er, cy + er], fill=(10, 25, 50, 255))
    # Deep blue/cyan continents
    cont_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(cont_img)
    c_draw.polygon([(cx - 180, cy - 220), (cx - 40, cy - 240), (cx + 80, cy - 140), (cx - 20, cy + 80), (cx - 140, cy + 180), (cx - 240, cy + 40)], fill=(16, 75, 95, 230))
    c_draw.polygon([(cx + 40, cy - 180), (cx + 260, cy - 160), (cx + 340, cy + 40), (cx + 180, cy + 140), (cx + 80, cy - 20)], fill=(20, 85, 105, 230))
    cont_blur = cont_img.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(img, cont_blur)

    # Cyber HUD Velocity Arc
    vec_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(vec_img)
    v_draw.arc([cx - er - 40, cy - 110, cx + er + 40, cy + 110], start=10, end=170, fill=(245, 158, 11, 230), width=6)
    img = Image.alpha_composite(img, vec_img)

    out_p = os.path.join(PLATES_DIR, "plate_1.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_2():
    # Plate 2: Dark HUD Supersonic Inertial Shear (Replaces paper/beige collage!)
    img = Image.new("RGBA", (W, H), (4, 7, 16, 255))
    draw = ImageDraw.Draw(img)

    draw_hud_grid(draw, 50, (22, 36, 60, 80))
    draw_hud_reticles(draw, (239, 68, 68, 150))

    # Dark tactical radar backdrop circle
    draw.ellipse([W // 2 - 420, 950 - 420, W // 2 + 420, 950 + 420], outline=(30, 48, 78, 120), width=2)
    draw.ellipse([W // 2 - 250, 950 - 250, W // 2 + 250, 950 + 250], outline=(30, 48, 78, 100), width=2)

    # Streamline vector tracks rushing horizontally across
    for y in range(550, 1350, 60):
        draw.line([40, y, W - 40, y], fill=(239, 68, 68, 45), width=1)

    out_p = os.path.join(PLATES_DIR, "plate_2.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_3():
    # Plate 3: Dark HUD Oceanic Displacement Matrix
    img = Image.new("RGBA", (W, H), (4, 8, 18, 255))
    draw = ImageDraw.Draw(img)

    draw_hud_grid(draw, 60, (24, 42, 70, 90))
    draw_hud_reticles(draw, (14, 165, 233, 160))

    # Bathymetric / Depth contour rings
    cx, cy = W // 2, 950
    for r in range(480, 80, -40):
        draw.ellipse([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], outline=(14, 165, 233, 70), width=2)

    out_p = os.path.join(PLATES_DIR, "plate_3.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_4():
    # Plate 4: Dark HUD Planetary Extinction Terminal
    img = Image.new("RGBA", (W, H), (5, 8, 16, 255))
    draw = ImageDraw.Draw(img)

    draw_hud_grid(draw, 60, (22, 35, 55, 90))
    draw_hud_reticles(draw, (239, 68, 68, 160))

    # Red Emergency Threat Perimeter
    alert = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a_draw = ImageDraw.Draw(alert)
    a_draw.rectangle([24, 24, W - 24, H - 24], outline=(239, 68, 68, 180), width=4)
    for i in range(12):
        alpha = int(35 * (1 - i / 12))
        a_draw.rectangle([24 + i * 2, 24 + i * 2, W - 24 - i * 2, H - 24 - i * 2], outline=(239, 68, 68, alpha), width=2)
    img = Image.alpha_composite(img, alert)

    out_p = os.path.join(PLATES_DIR, "plate_4.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_5():
    # Plate 5: Kinetic Extinction Earth & Blood-Red Atmosphere
    img = Image.new("RGBA", (W, H), (2, 3, 7, 255))
    draw = ImageDraw.Draw(img)

    # Stars
    np.random.seed(88)
    for _ in range(450):
        sx = np.random.randint(0, W)
        sy = np.random.randint(0, H)
        sb = np.random.randint(140, 255)
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(sb, sb, sb, sb))

    draw_hud_grid(draw, 80, (18, 25, 40, 50))

    # Giant Drowned Earth limb at bottom
    cx, cy = W // 2, 2600
    er = 1600

    # Toxic auroral glow
    for r in range(er + 120, er, -8):
        alpha = int(55 * (1 - (r - er) / 120))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(185, 28, 28, alpha))

    # Drowned dark blue-grey planet body
    draw.ellipse([cx - er, cy - er, cx + er, cy + er], fill=(6, 14, 28, 255))

    # Flickering extinction aurora ribbon
    aurora = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    aur_draw = ImageDraw.Draw(aurora)
    for r in range(er + 60, er + 10, -5):
        alpha = int(80 * (1 - (r - er - 10) / 50))
        aur_draw.arc([cx - r, cy - r, cx + r, cy + r], start=210, end=330, fill=(239, 68, 68, alpha), width=12)

    aur_blur = aurora.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, aur_blur)
    img = Image.alpha_composite(img, aurora)

    out_p = os.path.join(PLATES_DIR, "plate_5.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

if __name__ == "__main__":
    create_plate_1()
    create_plate_2()
    create_plate_3()
    create_plate_4()
    create_plate_5()
    print("All 5 Dark HUD & Kinetic background plates generated successfully!")
