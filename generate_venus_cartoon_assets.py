import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import os

os.makedirs("assets/venus/plates", exist_ok=True)
W, H = 1080, 1920

def create_plate_1_space():
    img = Image.new("RGB", (W, H), (4, 6, 18))
    draw = ImageDraw.Draw(img)
    
    # 1. Starfield
    np.random.seed(42)
    for _ in range(350):
        x = np.random.randint(0, W)
        y = np.random.randint(0, H)
        r = np.random.choice([1, 1, 2, 3])
        brightness = np.random.randint(180, 255)
        # Blue or yellow white stars
        color = (brightness, brightness, np.random.randint(220, 255))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)
        
    # 2. Cosmic Nebula clouds
    nebula = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    n_draw = ImageDraw.Draw(nebula)
    for _ in range(8):
        nx = np.random.randint(200, W - 200)
        ny = np.random.randint(200, H - 200)
        nr = np.random.randint(300, 600)
        n_draw.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=(120, 40, 180, 35))
    nebula = nebula.filter(ImageFilter.GaussianBlur(radius=80))
    img.paste(nebula, (0, 0), nebula)
    
    # 3. Giant Glowing Golden-Yellow Venus Planet
    # Centered in the middle-right
    planet_cx, planet_cy = 680, 850
    planet_r = 380
    
    # Atmospheric outer glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow)
    for i in range(40, 0, -2):
        alpha = int(120 * (1.0 - i / 40.0))
        g_draw.ellipse(
            [planet_cx - planet_r - i * 4, planet_cy - planet_r - i * 4,
             planet_cx + planet_r + i * 4, planet_cy + planet_r + i * 4],
            fill=(251, 191, 36, alpha)
        )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=30))
    img.paste(glow, (0, 0), glow)
    
    # Planet disk with atmospheric swirl bands
    p_img = Image.new("RGBA", (planet_r * 2, planet_r * 2), (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(p_img)
    p_draw.ellipse([0, 0, planet_r * 2, planet_r * 2], fill=(245, 158, 11, 255))
    
    # Swirl bands
    for b in range(12):
        by = int(b * (planet_r * 2 / 12.0))
        bw = int(planet_r * 0.25)
        color = (252, 211, 77, 180) if b % 2 == 0 else (217, 119, 6, 180)
        p_draw.chord([0, by - bw, planet_r * 2, by + bw], 0, 180, fill=color)
        
    p_img = p_img.filter(ImageFilter.GaussianBlur(radius=15))
    # Clip to circle
    p_mask = Image.new("L", (planet_r * 2, planet_r * 2), 0)
    m_draw = ImageDraw.Draw(p_mask)
    m_draw.ellipse([0, 0, planet_r * 2, planet_r * 2], fill=255)
    
    img.paste(p_img, (planet_cx - planet_r, planet_cy - planet_r), p_mask)
    
    out_p = "assets/venus/plates/plate_1_space.png"
    img.save(out_p, quality=95)
    print(f"Generated {out_p}")

def create_plate_2_clouds():
    # Dense toxic swirling sulfuric acid clouds
    img = Image.new("RGB", (W, H), (163, 163, 20))
    draw = ImageDraw.Draw(img)
    
    # Atmospheric vertical gradient
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        t = y / float(H)
        # From toxic lime yellow to deep sulfur amber
        r = int(234 * (1 - t) + 161 * t)
        g = int(210 * (1 - t) + 120 * t)
        b = int(40 * (1 - t) + 20 * t)
        arr[y, :, :] = (r, g, b)
    img = Image.fromarray(arr)
    
    # Cloud billows
    clouds = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(clouds)
    np.random.seed(101)
    for _ in range(25):
        cx = np.random.randint(-100, W + 100)
        cy = np.random.randint(-100, H + 100)
        cr = np.random.randint(180, 420)
        color = (254, 240, 138, 90) if np.random.rand() > 0.5 else (132, 204, 22, 80)
        c_draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=color)
        
    clouds = clouds.filter(ImageFilter.GaussianBlur(radius=65))
    img.paste(clouds, (0, 0), clouds)
    
    out_p = "assets/venus/plates/plate_2_clouds.png"
    img.save(out_p, quality=95)
    print(f"Generated {out_p}")

def create_plate_3_pressure():
    # Deep, claustrophobic murky orange-brown ocean of CO2
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        t = y / float(H)
        # From murky amber-brown to dense deep dark chocolate pressure zone
        r = int(146 * (1 - t) + 45 * t)
        g = int(64 * (1 - t) + 15 * t)
        b = int(14 * (1 - t) + 5 * t)
        arr[y, :, :] = (r, g, b)
    img = Image.fromarray(arr)
    
    # Depth density waves
    waves = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w_draw = ImageDraw.Draw(waves)
    for i in range(15):
        wy = int(i * (H / 15.0))
        w_draw.line([(0, wy), (W, wy)], fill=(217, 119, 6, 40), width=35)
    waves = waves.filter(ImageFilter.GaussianBlur(radius=40))
    img.paste(waves, (0, 0), waves)
    
    out_p = "assets/venus/plates/plate_3_pressure.png"
    img.save(out_p, quality=95)
    print(f"Generated {out_p}")

def create_plate_4_surface():
    # 465°C / 900°F Volcanic rock, basalt cracks, glowing lava fissures
    img = Image.new("RGB", (W, H), (20, 5, 5))
    
    # Sky: Heavy dark orange sulfur smog
    sky_arr = np.zeros((int(H * 0.65), W, 3), dtype=np.uint8)
    for y in range(int(H * 0.65)):
        t = y / float(H * 0.65)
        sky_arr[y, :, :] = (
            int(60 * (1 - t) + 180 * t),
            int(15 * (1 - t) + 60 * t),
            int(5 * (1 - t) + 10 * t)
        )
    img.paste(Image.fromarray(sky_arr), (0, 0))
    
    # Jagged Volcanic Mountains on Horizon
    draw = ImageDraw.Draw(img)
    horizon_y = int(H * 0.58)
    # Background volcanic peaks
    draw.polygon([(0, horizon_y), (220, horizon_y - 120), (450, horizon_y), (700, horizon_y - 160), (1080, horizon_y), (1080, H), (0, H)], fill=(45, 18, 12))
    # Midground rock plateau
    draw.polygon([(0, horizon_y + 80), (350, horizon_y - 30), (780, horizon_y + 50), (1080, horizon_y + 20), (1080, H), (0, H)], fill=(28, 12, 10))
    # Foreground basalt crags
    draw.rectangle([(0, horizon_y + 120), (W, H)], fill=(18, 8, 8))
    
    # Glowing Lava Fissures across the ground
    lava = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    l_draw = ImageDraw.Draw(lava)
    # River 1
    l_draw.line([(80, H), (240, horizon_y + 350), (480, horizon_y + 240), (720, horizon_y + 150)], fill=(249, 115, 22, 220), width=18)
    # River 2
    l_draw.line([(950, H), (820, horizon_y + 400), (640, horizon_y + 280), (480, horizon_y + 240)], fill=(239, 68, 68, 200), width=14)
    # Fissure glow
    lava_glow = lava.filter(ImageFilter.GaussianBlur(radius=25))
    img.paste(lava_glow, (0, 0), lava_glow)
    img.paste(lava, (0, 0), lava)
    
    out_p = "assets/venus/plates/plate_4_surface.png"
    img.save(out_p, quality=95)
    print(f"Generated {out_p}")

def create_plate_5_earth():
    # Sunny, peaceful paradise Earth
    img = Image.new("RGB", (W, H), (56, 189, 248))
    
    # Sky gradient (Sky blue to aqua horizon)
    sky_arr = np.zeros((int(H * 0.70), W, 3), dtype=np.uint8)
    for y in range(int(H * 0.70)):
        t = y / float(H * 0.70)
        sky_arr[y, :, :] = (
            int(30 * (1 - t) + 125 * t),
            int(144 * (1 - t) + 211 * t),
            int(255 * (1 - t) + 252 * t)
        )
    img.paste(Image.fromarray(sky_arr), (0, 0))
    
    # Fluffy cartoon white clouds
    clouds = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(clouds)
    for (cx, cy, cr) in [(180, 240, 80), (250, 220, 110), (340, 240, 85), (780, 360, 95), (880, 340, 120), (960, 360, 80)]:
        c_draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(255, 255, 255, 240))
    clouds = clouds.filter(ImageFilter.GaussianBlur(radius=8))
    img.paste(clouds, (0, 0), clouds)
    
    # Bright golden sun in upper left
    draw = ImageDraw.Draw(img)
    draw.ellipse([80, 80, 220, 220], fill=(254, 240, 138))
    
    # Green rolling hills
    hills_y = int(H * 0.62)
    draw.chord([-200, hills_y - 80, 800, hills_y + 600], 180, 360, fill=(34, 197, 94))
    draw.chord([400, hills_y - 120, W + 400, hills_y + 600], 180, 360, fill=(22, 163, 74))
    draw.rectangle([(0, hills_y + 150), (W, H)], fill=(21, 128, 61))
    
    out_p = "assets/venus/plates/plate_5_earth.png"
    img.save(out_p, quality=95)
    print(f"Generated {out_p}")

if __name__ == "__main__":
    create_plate_1_space()
    create_plate_2_clouds()
    create_plate_3_pressure()
    create_plate_4_surface()
    create_plate_5_earth()
