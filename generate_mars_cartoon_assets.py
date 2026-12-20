import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PLATES_DIR = "assets/mars/plates"
os.makedirs(PLATES_DIR, exist_ok=True)
WIDTH, HEIGHT = 1080, 1920

def create_plate_1_space():
    img = Image.new("RGBA", (WIDTH, HEIGHT), (6, 8, 20, 255))
    draw = ImageDraw.Draw(img)

    # 1. Starfield
    np.random.seed(42)
    for _ in range(350):
        x = np.random.randint(0, WIDTH)
        y = np.random.randint(0, HEIGHT)
        r = np.random.choice([1, 1, 2, 3])
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, np.random.randint(150, 255)))

    # 2. Cosmic Nebula
    nebula = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    n_draw = ImageDraw.Draw(nebula)
    for _ in range(8):
        nx = np.random.randint(150, WIDTH - 150)
        ny = np.random.randint(200, HEIGHT - 200)
        nr = np.random.randint(250, 500)
        col = random.choice([
            (160, 60, 40, 35),
            (110, 40, 80, 30),
            (60, 40, 110, 25)
        ])
        n_draw.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=col)
    nebula = nebula.filter(ImageFilter.GaussianBlur(60))
    img = Image.alpha_composite(img, nebula)

    # 3. Mars Body Setup
    cx, cy = WIDTH // 2, 850
    radius = 330

    # Atmospheric outer glow (subtle reddish-orange)
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow)
    for i in range(35, 0, -2):
        alpha = int(100 * (1.0 - i / 35.0))
        g_draw.ellipse(
            [cx - radius - i * 3, cy - radius - i * 3, cx + radius + i * 3, cy + radius + i * 3],
            fill=(239, 68, 68, alpha)
        )
    glow = glow.filter(ImageFilter.GaussianBlur(25))
    img = Image.alpha_composite(img, glow)

    # Mars Planet Disk (Full Rust-Red Sphere with Surface Features)
    p_img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(p_img)
    # Base red-orange sphere
    p_draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(220, 75, 45, 255))

    # Surface craters & dark basalt plains (Syrtis Major, Mare Erythraeum)
    features_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    f_draw = ImageDraw.Draw(features_layer)
    # Dark volcanic patches
    f_draw.ellipse([cx - 180, cy - 80, cx + 40, cy + 90], fill=(150, 45, 25, 180))
    f_draw.ellipse([cx + 20, cy - 160, cx + 220, cy - 10], fill=(140, 40, 20, 180))
    f_draw.ellipse([cx - 120, cy + 80, cx + 140, cy + 220], fill=(130, 38, 20, 180))

    # Valles Marineris canyon cut across center
    f_draw.line([(cx - 200, cy + 20), (cx + 180, cy + 50)], fill=(90, 25, 15, 220), width=18)

    # Olympus Mons volcano caldera on upper-left
    f_draw.ellipse([cx - 180, cy - 160, cx - 110, cy - 90], fill=(180, 60, 35, 220))
    f_draw.ellipse([cx - 155, cy - 135, cx - 135, cy - 115], fill=(80, 20, 10, 240))

    # Northern White Polar Ice Cap
    f_draw.ellipse([cx - 110, cy - radius, cx + 110, cy - radius + 70], fill=(245, 250, 255, 240))

    # Clip features to Mars circle
    f_data = np.array(features_layer)
    y_coords, x_coords = np.ogrid[:HEIGHT, :WIDTH]
    dist_sq = (x_coords - cx) ** 2 + (y_coords - cy) ** 2
    f_data[dist_sq > radius ** 2] = 0
    features_layer = Image.fromarray(f_data)

    p_img = Image.alpha_composite(p_img, features_layer)
    img = Image.alpha_composite(img, p_img)

    out_path = os.path.join(PLATES_DIR, "plate_1_space.png")
    img.save(out_path)
    print(f"Saved {out_path}")

def create_plate_2_sky():
    # Scene 2: Descending into pinkish-butterscotch Martian sky
    im = Image.new("RGBA", (WIDTH, HEIGHT), (180, 100, 70, 255))
    draw = ImageDraw.Draw(im)

    # Sky gradient from deep rust-orange top down to dusty salmon-pink horizon
    for y in range(HEIGHT):
        fac = y / HEIGHT
        r = int(170 + 60 * fac)
        g = int(85 + 55 * fac)
        b = int(55 + 50 * fac)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))

    # Thin wispy carbon dioxide ice clouds
    np.random.seed(88)
    for _ in range(12):
        cy = np.random.randint(150, 900)
        cx = np.random.randint(100, WIDTH - 100)
        cr = np.random.randint(150, 350)
        draw.ellipse([cx - cr, cy - 25, cx + cr, cy + 25], fill=(235, 180, 160, 75))

    out_path = os.path.join(PLATES_DIR, "plate_2_sky.png")
    im.save(out_path)
    print(f"Saved {out_path}")

def create_plate_3_storm():
    # Scene 3: Howling red dust storm engulfing dunes
    im = Image.new("RGBA", (WIDTH, HEIGHT), (160, 60, 30, 255))
    draw = ImageDraw.Draw(im)

    for y in range(HEIGHT):
        fac = y / HEIGHT
        r = int(140 + 75 * fac)
        g = int(50 + 40 * fac)
        b = int(25 + 25 * fac)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))

    # Swirling storm wind lines
    np.random.seed(55)
    for _ in range(90):
        lx = np.random.randint(0, WIDTH)
        ly = np.random.randint(0, HEIGHT)
        length = np.random.randint(140, 380)
        draw.line([(lx, ly), (lx + length, ly + np.random.randint(-30, 30))], fill=(240, 150, 90, np.random.randint(70, 160)), width=np.random.randint(2, 6))

    # Dunes in background
    draw.ellipse([-200, 1200, 700, 1850], fill=(175, 60, 30, 255))
    draw.ellipse([300, 1300, 1300, 1950], fill=(155, 50, 25, 255))
    draw.rectangle([0, 1600, WIDTH, HEIGHT], fill=(140, 45, 20, 255))

    out_path = os.path.join(PLATES_DIR, "plate_3_storm.png")
    im.save(out_path)
    print(f"Saved {out_path}")

def create_plate_4_surface():
    # Scene 4: Martian surface crater plain with cosmic radiation
    im = Image.new("RGBA", (WIDTH, HEIGHT), (180, 105, 80, 255))
    draw = ImageDraw.Draw(im)

    # Butterscotch sky
    for y in range(1100):
        fac = y / 1100
        r = int(185 + 35 * fac)
        g = int(110 + 25 * fac)
        b = int(80 + 20 * fac)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))

    # Distant reddish mountains
    draw.polygon([(0, 1100), (240, 920), (500, 1100)], fill=(160, 65, 40, 255))
    draw.polygon([(400, 1100), (750, 880), (1080, 1100)], fill=(145, 55, 35, 255))

    # Rolling rocky terrain
    draw.ellipse([-150, 1050, 850, 1750], fill=(195, 80, 45, 255))
    draw.ellipse([250, 1150, 1350, 1850], fill=(175, 70, 40, 255))
    draw.rectangle([0, 1450, WIDTH, HEIGHT], fill=(160, 60, 35, 255))

    # Rocks & boulders scattered
    np.random.seed(33)
    for _ in range(35):
        rx = np.random.randint(50, WIDTH - 50)
        ry = np.random.randint(1420, HEIGHT - 50)
        rw = np.random.randint(15, 60)
        rh = int(rw * 0.6)
        draw.ellipse([rx, ry, rx + rw, ry + rh], fill=(110, 40, 25, 255))

    out_path = os.path.join(PLATES_DIR, "plate_4_surface.png")
    im.save(out_path)
    print(f"Saved {out_path}")

def create_plate_5_dome():
    # Scene 5: Future Mars Base Dome alongside Earth Vacation
    im = Image.new("RGBA", (WIDTH, HEIGHT), (120, 180, 245, 255))
    draw = ImageDraw.Draw(im)

    # Split background: Left half Earth sunny blue, Right half Mars pink sky
    for y in range(1200):
        draw.line([(0, y), (WIDTH, y)], fill=(135, 206, 250, 255))

    # Sun
    draw.ellipse([820, 120, 960, 260], fill=(255, 225, 80, 255))
    # Clouds
    for cx, cy in [(200, 260), (620, 380)]:
        draw.ellipse([cx - 70, cy - 25, cx + 70, cy + 25], fill=(255, 255, 255, 230))

    # Green hills
    draw.ellipse([-150, 1050, 750, 1750], fill=(70, 170, 60, 255))
    # Red Mars ground on right
    draw.ellipse([350, 1150, 1350, 1850], fill=(185, 75, 40, 255))
    draw.rectangle([0, 1450, WIDTH, HEIGHT], fill=(50, 140, 50, 255))
    draw.rectangle([540, 1450, WIDTH, HEIGHT], fill=(170, 65, 35, 255))

    out_path = os.path.join(PLATES_DIR, "plate_5_dome.png")
    im.save(out_path)
    print(f"Saved {out_path}")

if __name__ == "__main__":
    create_plate_1_space()
    create_plate_2_sky()
    create_plate_3_storm()
    create_plate_4_surface()
    create_plate_5_dome()
