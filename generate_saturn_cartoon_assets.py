import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PLATES_DIR = "assets/saturn/plates"
os.makedirs(PLATES_DIR, exist_ok=True)
WIDTH, HEIGHT = 1080, 1920

def create_plate_1_space():
    img = Image.new("RGBA", (WIDTH, HEIGHT), (6, 8, 22, 255))
    draw = ImageDraw.Draw(img)

    # 1. Starfield
    np.random.seed(42)
    for _ in range(350):
        x = np.random.randint(0, WIDTH)
        y = np.random.randint(0, HEIGHT)
        r = np.random.choice([1, 1, 2, 3])
        brightness = np.random.randint(180, 255)
        color = (brightness, brightness, np.random.randint(220, 255), 255)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)

    # 2. Cosmic Nebula
    nebula = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    n_draw = ImageDraw.Draw(nebula)
    for _ in range(8):
        nx = np.random.randint(150, WIDTH - 150)
        ny = np.random.randint(200, HEIGHT - 200)
        nr = np.random.randint(250, 500)
        col = random.choice([
            (90, 40, 140, 40),
            (40, 80, 160, 35),
            (160, 120, 40, 30)
        ])
        n_draw.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=col)
    nebula = nebula.filter(ImageFilter.GaussianBlur(radius=60))
    img = Image.alpha_composite(img, nebula)

    # 3. Saturn Body & Rings Setup
    cx, cy = WIDTH // 2, 850
    radius = 320
    ring_rx, ring_ry = 540, 140

    # 4. Back half of the rings (y <= cy + 5)
    back_ring = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    br_draw = ImageDraw.Draw(back_ring)

    ring_stripes = [
        (65, (230, 205, 150, 200)),
        (50, (215, 185, 125, 230)),
        (35, (195, 165, 105, 220)),
        (20, (245, 220, 165, 245)),
        (5,  (225, 195, 135, 230)),
        (-15, (80, 60, 40, 160)),    # Cassini division
        (-30, (210, 180, 120, 220)),
        (-45, (190, 160, 105, 190)),
        (-60, (160, 130, 85, 160))
    ]

    for r_off, r_col in ring_stripes:
        br_draw.ellipse([
            cx - (ring_rx + r_off), cy - (ring_ry + r_off * 0.26),
            cx + (ring_rx + r_off), cy + (ring_ry + r_off * 0.26)
        ], outline=r_col, width=14)

    # Clip back ring so only upper half shows
    br_data = np.array(back_ring)
    br_data[cy + 5:, :, :] = 0
    back_ring = Image.fromarray(br_data)
    img = Image.alpha_composite(img, back_ring)

    # 5. Saturn Atmospheric Glow
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow)
    for i in range(35, 0, -2):
        alpha = int(100 * (1.0 - i / 35.0))
        g_draw.ellipse(
            [cx - radius - i * 3, cy - radius - i * 3, cx + radius + i * 3, cy + radius + i * 3],
            fill=(251, 191, 36, alpha)
        )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=25))
    img = Image.alpha_composite(img, glow)

    # 6. Vibrant Saturn Planet Disk (Full Golden Sphere with Atmospheric Bands)
    p_img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(p_img)
    p_draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(234, 179, 8, 255))

    # Swirling golden/amber cloud bands
    band_colors = [
        (250, 204, 21),
        (217, 119, 6),
        (253, 224, 71),
        (180, 83, 9),
        (254, 240, 138),
        (202, 138, 4),
        (252, 211, 77),
        (161, 98, 7),
        (250, 204, 21)
    ]
    # Draw horizontal bands clipped to planet circle
    band_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    bl_draw = ImageDraw.Draw(band_layer)
    for b_idx, col in enumerate(band_colors):
        by1 = cy - radius + int(b_idx * (radius * 2 / len(band_colors)))
        by2 = cy - radius + int((b_idx + 1) * (radius * 2 / len(band_colors)))
        bl_draw.rectangle([cx - radius, by1, cx + radius, by2], fill=(col[0], col[1], col[2], 180))

    # Clip bands to circle
    b_data = np.array(band_layer)
    y_coords, x_coords = np.ogrid[:HEIGHT, :WIDTH]
    dist_sq = (x_coords - cx) ** 2 + (y_coords - cy) ** 2
    b_data[dist_sq > radius ** 2] = 0
    band_layer = Image.fromarray(b_data)

    p_img = Image.alpha_composite(p_img, band_layer)
    img = Image.alpha_composite(img, p_img)

    # 7. Front half of the rings (y >= cy - 5)
    front_ring = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    fr_draw = ImageDraw.Draw(front_ring)
    for r_off, r_col in ring_stripes:
        fr_draw.ellipse([
            cx - (ring_rx + r_off), cy - (ring_ry + r_off * 0.26),
            cx + (ring_rx + r_off), cy + (ring_ry + r_off * 0.26)
        ], outline=r_col, width=14)

    fr_data = np.array(front_ring)
    fr_data[:cy - 5, :, :] = 0
    front_ring = Image.fromarray(fr_data)
    img = Image.alpha_composite(img, front_ring)

    out_path = os.path.join(PLATES_DIR, "plate_1_space.png")
    img.save(out_path)
    print(f"Saved {out_path}")

def create_plate_2_rings():
    im = Image.new("RGBA", (WIDTH, HEIGHT), (35, 30, 25, 255))
    draw = ImageDraw.Draw(im)

    for y in range(HEIGHT):
        fac = y / HEIGHT
        r = int(45 + 140 * fac)
        g = int(38 + 115 * fac)
        b = int(30 + 70 * fac)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))

    np.random.seed(101)
    for _ in range(80):
        lx = np.random.randint(0, WIDTH)
        ly = np.random.randint(0, HEIGHT)
        length = np.random.randint(120, 350)
        thickness = np.random.randint(2, 6)
        alpha = np.random.randint(70, 160)
        draw.line([(lx, ly), (lx + np.random.randint(-40, 40), ly + length)], fill=(255, 240, 200, alpha), width=thickness)

    for _ in range(25):
        bx = np.random.randint(50, WIDTH - 50)
        by = np.random.randint(100, HEIGHT - 100)
        br = np.random.randint(20, 70)
        draw.ellipse([bx - br, by - br, bx + br, by + br], fill=(210, 225, 245, 220), outline=(255, 255, 255, 255), width=3)
        draw.polygon([
            (bx - br*0.4, by - br*0.3),
            (bx + br*0.2, by - br*0.6),
            (bx + br*0.5, by + br*0.1),
            (bx, by + br*0.4)
        ], fill=(240, 250, 255, 180))

    out_path = os.path.join(PLATES_DIR, "plate_2_rings.png")
    im.save(out_path)
    print(f"Saved {out_path}")

def create_plate_3_falling():
    im = Image.new("RGBA", (WIDTH, HEIGHT), (190, 150, 95, 255))
    draw = ImageDraw.Draw(im)

    for y in range(HEIGHT):
        fac = y / HEIGHT
        r = int(210 * (1.0 - 0.45 * fac))
        g = int(170 * (1.0 - 0.55 * fac))
        b = int(110 * (1.0 - 0.75 * fac))
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))

    for y_band in range(200, HEIGHT, 180):
        wave_pts = []
        for x in range(0, WIDTH + 50, 40):
            y_w = y_band + int(35 * np.sin(x * 0.015 + y_band * 0.02))
            wave_pts.append((x, y_w))
        draw.line(wave_pts, fill=(160, 110, 60, 120), width=30)

    out_path = os.path.join(PLATES_DIR, "plate_3_falling.png")
    im.save(out_path)
    print(f"Saved {out_path}")

def create_plate_4_ocean():
    im = Image.new("RGBA", (WIDTH, HEIGHT), (20, 15, 35, 255))
    draw = ImageDraw.Draw(im)

    for y in range(HEIGHT):
        fac = y / HEIGHT
        if fac < 0.6:
            r = int(30 + 50 * fac)
            g = int(20 + 30 * fac)
            b = int(45 + 90 * fac)
        else:
            r = int(50 + 130 * (fac - 0.6))
            g = int(70 + 150 * (fac - 0.6))
            b = int(120 + 135 * (fac - 0.6))
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))

    ocean_y = 1250
    for oy in range(ocean_y, HEIGHT, 25):
        w_pts = []
        for x in range(0, WIDTH + 50, 30):
            yw = oy + int(12 * np.sin(x * 0.03 + oy * 0.1))
            w_pts.append((x, yw))
        alpha = int(140 + 100 * ((oy - ocean_y) / (HEIGHT - ocean_y)))
        draw.line(w_pts, fill=(160, 210, 255, alpha), width=14)

    for _ in range(3):
        lx = np.random.randint(150, WIDTH - 150)
        ly = np.random.randint(400, 1100)
        cur_x, cur_y = lx, ly - 300
        bolt_pts = [(cur_x, cur_y)]
        while cur_y < ly:
            cur_x += np.random.randint(-35, 35)
            cur_y += np.random.randint(25, 60)
            bolt_pts.append((cur_x, cur_y))
        draw.line(bolt_pts, fill=(210, 245, 255, 230), width=6)
        draw.line(bolt_pts, fill=(255, 255, 255, 255), width=2)

    out_path = os.path.join(PLATES_DIR, "plate_4_ocean.png")
    im.save(out_path)
    print(f"Saved {out_path}")

def create_plate_5_earth():
    im = Image.new("RGBA", (WIDTH, HEIGHT), (135, 206, 250, 255))
    draw = ImageDraw.Draw(im)

    for y in range(1200):
        fac = y / 1200
        r = int(100 + 130 * fac)
        g = int(180 + 60 * fac)
        b = int(255)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))

    draw.ellipse([800, 120, 960, 280], fill=(255, 225, 80, 255))
    for cx, cy in [(200, 280), (600, 420), (150, 680)]:
        for dx, dy, cr in [(-60, 0, 70), (0, -25, 90), (65, 5, 75), (0, 20, 80)]:
            draw.ellipse([cx + dx - cr, cy + dy - cr, cx + dx + cr, cy + dy + cr], fill=(255, 255, 255, 230))

    draw.ellipse([-200, 980, 800, 1750], fill=(70, 170, 60, 255))
    draw.ellipse([250, 1100, 1300, 1850], fill=(50, 140, 45, 255))
    draw.rectangle([0, 1450, WIDTH, HEIGHT], fill=(45, 125, 40, 255))

    out_path = os.path.join(PLATES_DIR, "plate_5_earth.png")
    im.save(out_path)
    print(f"Saved {out_path}")

if __name__ == "__main__":
    create_plate_1_space()
    create_plate_2_rings()
    create_plate_3_falling()
    create_plate_4_ocean()
    create_plate_5_earth()
