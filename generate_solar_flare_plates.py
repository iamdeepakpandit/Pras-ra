import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PLATES_DIR = "assets/solar_flare/images"
os.makedirs(PLATES_DIR, exist_ok=True)
W, H = 1080, 1920

def create_plate_1():
    # Plate 1: Cinematic Sun & Plasma Eruption
    img = Image.new("RGBA", (W, H), (4, 4, 10, 255))
    draw = ImageDraw.Draw(img)

    # Distant starfield
    np.random.seed(42)
    for _ in range(350):
        sx = np.random.randint(0, W)
        sy = np.random.randint(0, H)
        sb = np.random.randint(140, 255)
        sr = np.random.randint(1, 3)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(sb, sb, int(sb * 0.9), sb))

    # Massive blazing solar limb in bottom-left/center
    # Radial glow gradients
    sun_cx, sun_cy = 300, 1500
    sun_r = 750

    # Solar Corona Outer Glows
    for r in range(sun_r + 400, sun_r, -15):
        alpha = int(45 * (1.0 - (r - sun_r) / 400))
        draw.ellipse([sun_cx - r, sun_cy - r, sun_cx + r, sun_cy + r], outline=(255, 140, 0, alpha), width=18)

    # Solar Photosphere Disk
    for r in range(sun_r, 0, -8):
        factor = r / sun_r
        cr = 255
        cg = int(220 * factor + 120 * (1 - factor))
        cb = int(60 * (1 - factor))
        draw.ellipse([sun_cx - r, sun_cy - r, sun_cx + r, sun_cy + r], fill=(cr, cg, cb, 255))

    # Prominence / Coronal Mass Ejection Loop
    loop_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    loop_draw = ImageDraw.Draw(loop_img)
    # Giant twisting magnetic plasma arc reaching upward to (750, 700)
    for w in [32, 20, 10]:
        c = (255, 180, 40, 200) if w == 32 else (255, 230, 120, 255)
        loop_draw.arc([150, 600, 950, 1500], start=200, end=350, fill=c, width=w)

    loop_blur = loop_img.filter(ImageFilter.GaussianBlur(8))
    img = Image.alpha_composite(img, loop_blur)
    img = Image.alpha_composite(img, loop_img)

    out_p = os.path.join(PLATES_DIR, "plate_1.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_2():
    # Plate 2: Vox-Style Archival Paper & Newspaper Collage
    img = Image.new("RGBA", (W, H), (235, 228, 214, 255))
    draw = ImageDraw.Draw(img)

    # Aged paper vignette & subtle texture
    for y in range(0, H, 12):
        for x in range(0, W, 12):
            val = np.random.randint(-10, 10)
            col = (235 + val, 228 + val, 214 + val, 255)
            draw.rectangle([x, y, x + 12, y + 12], fill=col)

    # Halftone newsprint dot grid on right half
    for y in range(100, H - 100, 28):
        for x in range(450, W - 60, 28):
            draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(160, 150, 135, 80))

    # Blueprint graph lines in background
    for x in range(80, W, 80):
        draw.line([x, 0, x, H], fill=(210, 200, 180, 120), width=1)
    for y in range(80, H, 80):
        draw.line([0, y, W, y], fill=(210, 200, 180, 120), width=1)

    # Archival Newspaper Clipping Card (1859 Carrington Event)
    card_x0, card_y0 = 80, 480
    card_x1, card_y1 = W - 80, 1280
    # Shadow
    draw.rectangle([card_x0 + 12, card_y0 + 12, card_x1 + 12, card_y1 + 12], fill=(40, 35, 30, 80))
    # Paper Body
    draw.rectangle([card_x0, card_y0, card_x1, card_y1], fill=(245, 240, 230, 255), outline=(120, 100, 80, 200), width=3)

    # Vintage newspaper headline
    draw.rectangle([card_x0 + 40, card_y0 + 40, card_x1 - 40, card_y0 + 120], fill=(20, 20, 24, 255))
    draw.text((card_x0 + 60, card_y0 + 55), "THE DAILY TELEGRAPH - SEPT 2, 1859", fill=(255, 255, 255, 255))
    draw.text((card_x0 + 60, card_y0 + 140), "AURORAL TEMPEST BURNS WIRES ACROSS GLOBE!", fill=(180, 30, 20, 255))
    
    # Fake newsprint columns
    for col_i in range(3):
        cx0 = card_x0 + 50 + col_i * 280
        for line_y in range(card_y0 + 200, card_y1 - 60, 18):
            w_line = np.random.randint(180, 250)
            draw.line([cx0, line_y, cx0 + w_line, line_y], fill=(90, 85, 75, 180), width=4)

    # Red "CLASSIFIED ARCHIVE" Stamp
    stamp_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    stamp_draw = ImageDraw.Draw(stamp_img)
    stamp_draw.rectangle([W - 440, 320, W - 100, 430], outline=(200, 30, 20, 220), width=6)
    stamp_draw.text((W - 410, 345), "DEPT OF DEFENSE\nHISTORIC RECORD", fill=(200, 30, 20, 220))
    stamp_rot = stamp_img.rotate(-12, resample=Image.Resampling.BICUBIC, center=(W - 270, 375))
    img = Image.alpha_composite(img, stamp_rot)

    out_p = os.path.join(PLATES_DIR, "plate_2.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_3():
    # Plate 3: 3D Exploded Teardown Neutral Studio & Blueprint Floor
    img = Image.new("RGBA", (W, H), (14, 18, 28, 255))
    draw = ImageDraw.Draw(img)

    # Isometric 2.5D floor grid
    ox, oy = W // 2, 1400
    for i in range(-15, 16):
        # 30 deg iso lines
        x1 = ox + i * 80 - 1200
        y1 = oy + (i * 80 * 0.5) - 600
        x2 = ox + i * 80 + 1200
        y2 = oy + (i * 80 * 0.5) + 600
        draw.line([x1, y1, x2, y2], fill=(30, 45, 70, 100), width=2)
        # opposite angle
        x3 = ox - i * 80 - 1200
        y3 = oy + (i * 80 * 0.5) + 600
        x4 = ox - i * 80 + 1200
        y4 = oy + (i * 80 * 0.5) - 600
        draw.line([x3, y3, x4, y4], fill=(30, 45, 70, 100), width=2)

    # Studio spot lighting Vignette
    spot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(spot)
    for r in range(800, 200, -25):
        alpha = int(35 * (1.0 - r / 800))
        s_draw.ellipse([ox - r, 800 - r * 0.6, ox + r, 800 + r * 0.6], fill=(45, 120, 220, alpha))
    img = Image.alpha_composite(img, spot)

    out_p = os.path.join(PLATES_DIR, "plate_3.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_4():
    # Plate 4: Dark HUD Telemetry Panel & Critical Failure Grid
    img = Image.new("RGBA", (W, H), (6, 8, 14, 255))
    draw = ImageDraw.Draw(img)

    # Cyber HUD Hex / Tech Grid
    for x in range(60, W, 60):
        draw.line([x, 0, x, H], fill=(20, 30, 48, 80), width=1)
    for y in range(60, H, 60):
        draw.line([0, y, W, y], fill=(20, 30, 48, 80), width=1)

    # Crosshair Reticles
    for cx, cy in [(120, 200), (W - 120, 200), (120, H - 200), (W - 120, H - 200)]:
        draw.line([cx - 20, cy, cx + 20, cy], fill=(56, 189, 248, 140), width=2)
        draw.line([cx, cy - 20, cx, cy + 20], fill=(56, 189, 248, 140), width=2)
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=(56, 189, 248, 140), width=1)

    # Red Alert Threat Zone Border glow
    alert = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a_draw = ImageDraw.Draw(alert)
    a_draw.rectangle([20, 20, W - 20, H - 20], outline=(239, 68, 68, 160), width=4)
    for i in range(12):
        alpha = int(40 * (1 - i / 12))
        a_draw.rectangle([20 + i * 2, 20 + i * 2, W - 20 - i * 2, H - 20 - i * 2], outline=(239, 68, 68, alpha), width=2)
    img = Image.alpha_composite(img, alert)

    out_p = os.path.join(PLATES_DIR, "plate_4.png")
    img.save(out_p, "PNG")
    print(f"Saved {out_p}")

def create_plate_5():
    # Plate 5: Blood-Red Aurora Earth & Cinematic Horizon
    img = Image.new("RGBA", (W, H), (2, 3, 8, 255))
    draw = ImageDraw.Draw(img)

    # Starfield
    np.random.seed(99)
    for _ in range(400):
        sx = np.random.randint(0, W)
        sy = np.random.randint(0, H)
        sb = np.random.randint(150, 255)
        sr = np.random.randint(1, 3)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(sb, sb, sb, sb))

    # Giant Earth limb at bottom
    earth_cx, earth_cy = W // 2, 2700
    earth_r = 1700
    # Atmosphere glow
    for r in range(earth_r + 140, earth_r, -10):
        alpha = int(60 * (1 - (r - earth_r) / 140))
        draw.ellipse([earth_cx - r, earth_cy - r, earth_cx + r, earth_cy + r], fill=(15, 60, 160, alpha))

    # Earth Body
    draw.ellipse([earth_cx - earth_r, earth_cy - earth_r, earth_cx + earth_r, earth_cy + earth_r], fill=(8, 16, 32, 255))

    # Blood-Red and Emerald Geomagnetic Auroral Curtains shimmering across the atmosphere
    aurora = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    aur_draw = ImageDraw.Draw(aurora)

    # Red upper curtain
    for r in range(earth_r + 90, earth_r + 20, -6):
        alpha = int(85 * (1 - (r - earth_r - 20) / 70))
        aur_draw.arc([earth_cx - r, earth_cy - r, earth_cx + r, earth_cy + r], start=210, end=330, fill=(239, 68, 68, alpha), width=14)

    # Emerald green lower fringe
    for r in range(earth_r + 25, earth_r, -4):
        alpha = int(120 * (1 - (r - earth_r) / 25))
        aur_draw.arc([earth_cx - r, earth_cy - r, earth_cx + r, earth_cy + r], start=215, end=325, fill=(34, 197, 94, alpha), width=8)

    aur_blur = aurora.filter(ImageFilter.GaussianBlur(16))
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
    print("All 5 background plates generated successfully!")
