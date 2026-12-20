import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PLATES_DIR = "assets/moon/plates"
os.makedirs(PLATES_DIR, exist_ok=True)
WIDTH, HEIGHT = 1080, 1920

def create_plate_1_approach():
    # Deep space with Moon showing distinct terminator line
    img = Image.new("RGBA", (WIDTH, HEIGHT), (4, 5, 12, 255))
    draw = ImageDraw.Draw(img)

    # Starfield
    np.random.seed(42)
    for _ in range(400):
        x = np.random.randint(0, WIDTH)
        y = np.random.randint(0, HEIGHT)
        r = np.random.choice([1, 1, 2])
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, np.random.randint(160, 255)))

    # Distant Earth in top right corner (glowing blue marble)
    ex, ey, er = 850, 320, 75
    draw.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(30, 144, 255, 255))
    # Green/brown continents & white cloud swirls
    draw.ellipse([ex - 40, ey - 30, ex + 10, ey + 20], fill=(34, 197, 94, 220))
    draw.ellipse([ex + 5, ey - 10, ex + 45, ey + 35], fill=(34, 197, 94, 220))
    # Cloud swirls
    draw.arc([ex - er + 5, ey - 20, ex + er - 5, ey + 30], 0, 180, fill=(255, 255, 255, 200), width=6)

    # Giant Moon Body
    cx, cy = WIDTH // 2, 850
    radius = 330

    # Base Moon sphere (Left half illuminated by harsh sun, right half pitch black!)
    # Illumination from the left:
    moon_img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    m_draw = ImageDraw.Draw(moon_img)
    # Bright gray lunar surface
    m_draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(210, 215, 225, 255))

    # Craters on illuminated side
    np.random.seed(99)
    for _ in range(45):
        kx = cx - np.random.randint(40, radius - 20)
        ky = cy + np.random.randint(-radius + 30, radius - 30)
        kr = np.random.randint(12, 45)
        m_draw.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], outline=(150, 155, 165, 255), width=4)
        m_draw.ellipse([kx - kr + 2, ky - kr + 2, kx + kr - 2, ky + kr - 2], fill=(185, 190, 200, 255))

    # Dark Maria basalt plains (Sea of Tranquility)
    m_draw.ellipse([cx - 240, cy - 80, cx - 40, cy + 90], fill=(145, 150, 160, 220))
    m_draw.ellipse([cx - 180, cy + 60, cx - 20, cy + 200], fill=(140, 145, 155, 220))

    # Harsh Terminator Shadow (Pitch black night side on the right)
    shadow_mask = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sm_draw = ImageDraw.Draw(shadow_mask)
    # Vertical curved shadow line
    sm_draw.rectangle([cx - 20, cy - radius, cx + radius, cy + radius], fill=(0, 0, 0, 255))
    # Soften terminator slightly
    shadow_mask = shadow_mask.filter(ImageFilter.GaussianBlur(8))
    moon_img = Image.alpha_composite(moon_img, shadow_mask)

    # Clip to circle
    m_data = np.array(moon_img)
    y_coords, x_coords = np.ogrid[:HEIGHT, :WIDTH]
    dist_sq = (x_coords - cx) ** 2 + (y_coords - cy) ** 2
    m_data[dist_sq > radius ** 2] = 0
    moon_img = Image.fromarray(m_data)

    img = Image.alpha_composite(img, moon_img)
    out_p = os.path.join(PLATES_DIR, "plate_1_approach.png")
    img.save(out_p)
    print(f"Saved {out_p}")

def create_plate_2_dust():
    # Microscopic close-up of jagged razor-sharp glass regolith
    im = Image.new("RGBA", (WIDTH, HEIGHT), (15, 16, 22, 255))
    draw = ImageDraw.Draw(im)

    # Gray regolith gradient
    for y in range(HEIGHT):
        fac = y / HEIGHT
        v = int(25 + 65 * fac)
        draw.line([(0, y), (WIDTH, y)], fill=(v, v + 2, v + 6, 255))

    # Sharp glass shards floating / clinging electrostatically
    np.random.seed(77)
    for _ in range(80):
        gx = np.random.randint(50, WIDTH - 50)
        gy = np.random.randint(150, HEIGHT - 150)
        gr = np.random.randint(20, 90)
        # Random sharp polygon shard
        pts = [
            (gx, gy - gr),
            (gx + gr * 0.8, gy - gr * 0.2),
            (gx + gr * 0.5, gy + gr * 0.7),
            (gx - gr * 0.4, gy + gr * 0.9),
            (gx - gr * 0.7, gy)
        ]
        draw.polygon(pts, fill=(180, 195, 215, 140), outline=(255, 255, 255, 240))
        # Internal razor reflection facet
        draw.line([(gx, gy - gr), (gx + gr * 0.5, gy + gr * 0.7)], fill=(255, 255, 255, 220), width=3)

    # Electrostatic spark discharges
    for _ in range(8):
        sx = np.random.randint(100, WIDTH - 100)
        sy = np.random.randint(300, 1500)
        draw.line([(sx - 30, sy), (sx + 30, sy)], fill=(147, 197, 253, 230), width=4)
        draw.line([(sx, sy - 30), (sx, sy + 30)], fill=(147, 197, 253, 230), width=4)

    out_p = os.path.join(PLATES_DIR, "plate_2_dust.png")
    im.save(out_p)
    print(f"Saved {out_p}")

def create_plate_3_nightfall():
    # Long menacing shadows crawling across craters as sun sets
    im = Image.new("RGBA", (WIDTH, HEIGHT), (6, 6, 14, 255))
    draw = ImageDraw.Draw(im)

    # Pitch black lunar sky
    draw.rectangle([0, 0, WIDTH, 1100], fill=(2, 2, 6, 255))

    # Stars piercing through zero atmosphere
    np.random.seed(33)
    for _ in range(250):
        sx = np.random.randint(0, WIDTH)
        sy = np.random.randint(0, 1050)
        draw.point((sx, sy), fill=(255, 255, 255, 230))

    # Cold desolate gray crater landscape
    draw.ellipse([-200, 1050, 750, 1750], fill=(90, 95, 105, 255))
    draw.ellipse([300, 1150, 1300, 1850], fill=(70, 75, 85, 255))
    draw.rectangle([0, 1450, WIDTH, HEIGHT], fill=(45, 50, 60, 255))

    # Huge long creeping black shadow across foreground
    draw.polygon([(0, 1350), (WIDTH, 1200), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(0, 0, 0, 240))

    out_p = os.path.join(PLATES_DIR, "plate_3_nightfall.png")
    im.save(out_p)
    print(f"Saved {out_p}")

def create_plate_4_cockpit():
    # Inside lunar module cockpit, emergency red alert and frosted windows
    im = Image.new("RGBA", (WIDTH, HEIGHT), (20, 8, 10, 255))
    draw = ImageDraw.Draw(im)

    # Red emergency glow gradient
    for y in range(HEIGHT):
        fac = y / HEIGHT
        r = int(45 + 55 * fac)
        draw.line([(0, y), (WIDTH, y)], fill=(r, 10, 15, 255))

    # Cockpit triangular windows (frosted with ice patterns)
    draw.polygon([(150, 300), (480, 300), (480, 800), (150, 700)], fill=(5, 5, 10, 255), outline=(180, 190, 205, 255), width=8)
    draw.polygon([(600, 300), (930, 300), (930, 700), (600, 800)], fill=(5, 5, 10, 255), outline=(180, 190, 205, 255), width=8)

    # Ice frost creeping over glass
    for wx, wy in [(250, 450), (750, 450), (400, 650), (680, 650)]:
        for dx, dy in [(-30, -30), (30, -20), (-20, 40), (40, 30)]:
            draw.line([(wx, wy), (wx + dx, wy + dy)], fill=(224, 242, 254, 180), width=3)

    out_p = os.path.join(PLATES_DIR, "plate_4_cockpit.png")
    im.save(out_p)
    print(f"Saved {out_p}")

def create_plate_5_earthrise():
    # Desolate dark Moon in foreground, with glowing vibrant Earth shining in the black sky
    im = Image.new("RGBA", (WIDTH, HEIGHT), (2, 3, 8, 255))
    draw = ImageDraw.Draw(im)

    # Starfield
    np.random.seed(11)
    for _ in range(350):
        sx = np.random.randint(0, WIDTH)
        sy = np.random.randint(0, 1200)
        draw.point((sx, sy), fill=(255, 255, 255, 240))

    # Large glowing Earth hanging in upper center
    ecx, ecy, er = WIDTH // 2, 500, 180

    # Atmospheric blue halo
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow)
    for i in range(30, 0, -2):
        g_draw.ellipse([ecx - er - i * 3, ecy - er - i * 3, ecx + er + i * 3, ecy + er + i * 3], fill=(56, 189, 248, int(120 * (1 - i/30))))
    glow = glow.filter(ImageFilter.GaussianBlur(20))
    im = Image.alpha_composite(im, glow)

    # Earth disk
    draw = ImageDraw.Draw(im)
    draw.ellipse([ecx - er, ecy - er, ecx + er, ecy + er], fill=(37, 99, 235, 255))
    # Continents
    draw.ellipse([ecx - 90, ecy - 60, ecx + 20, ecy + 40], fill=(34, 197, 94, 220))
    draw.ellipse([ecx + 20, ecy - 20, ecx + 110, ecy + 80], fill=(34, 197, 94, 220))
    # Clouds
    draw.arc([ecx - 140, ecy - 70, ecx + 140, ecy + 30], 20, 160, fill=(255, 255, 255, 220), width=14)

    # Desolate lunar surface horizon in lower third
    draw.ellipse([-200, 1250, 1300, 2050], fill=(50, 55, 65, 255))
    draw.rectangle([0, 1550, WIDTH, HEIGHT], fill=(30, 35, 45, 255))

    out_p = os.path.join(PLATES_DIR, "plate_5_earthrise.png")
    im.save(out_p)
    print(f"Saved {out_p}")

if __name__ == "__main__":
    create_plate_1_approach()
    create_plate_2_dust()
    create_plate_3_nightfall()
    create_plate_4_cockpit()
    create_plate_5_earthrise()
