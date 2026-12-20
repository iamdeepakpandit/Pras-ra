#!/usr/bin/env python3
"""Render a 10s 1080x1920 30fps multi-beat cinematic mythic scene from hero_keyframe.png."""
import os, math, subprocess
import numpy as np
import cv2

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_PATH = os.path.join(BASE_DIR, "assets", "hero_keyframe.png")
AUDIO_PATH = os.path.join(BASE_DIR, "assets", "cosmic_river_bed.wav")
RAW_VID = os.path.join(BASE_DIR, "assets", "scene_raw.mp4")
FINAL_DIR = r"c:\Users\c-deepak.sharma\Desktop\content\1.final content"
os.makedirs(FINAL_DIR, exist_ok=True)
FINAL_OUT = os.path.join(FINAL_DIR, "krishna_cosmic_river_scene.mp4")

W, H = 1080, 1920
FPS = 30
DUR = 10.0
TOTAL_FRAMES = int(FPS * DUR)

# Load & upscale hero keyframe cleanly with Lanczos
src_bgr = cv2.imread(IMG_PATH, cv2.IMREAD_COLOR)
src_h, src_w = src_bgr.shape[:2]
# Upscale to 1440x2560 high-res canvas so zooms stay razor-sharp
CAN_W, CAN_H = 1440, 2560
canvas = cv2.resize(src_bgr, (CAN_W, CAN_H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)

# Precompute coordinate grids for water ripple & halo
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
x_norm = xx / W
y_norm = yy / H

# Deterministic particles (floating golden stardust & pink lotus petals)
rng = np.random.default_rng(108)
N_MOTES = 70
mote_x = rng.uniform(0, W, N_MOTES)
mote_y = rng.uniform(0, H, N_MOTES)
mote_vx = rng.uniform(-18, 18, N_MOTES)
mote_vy = rng.uniform(-45, -12, N_MOTES)
mote_r = rng.uniform(1.8, 4.8, N_MOTES)
mote_phase = rng.uniform(0, 2 * math.pi, N_MOTES)
mote_is_petal = rng.random(N_MOTES) < 0.28

def render_crop(cx, cy, zoom, rot_deg=0.0):
    """Extract a 1080x1920 camera frame from the 1440x2560 canvas."""
    M = cv2.getRotationMatrix2D((cx * CAN_W, cy * CAN_H), rot_deg, zoom * (W / CAN_W))
    # Shift target center to (W/2, H/2)
    M[0, 2] += (W / 2.0) - cx * CAN_W
    M[1, 2] += (H / 2.0) - cy * CAN_H
    return cv2.warpAffine(canvas, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)

def add_shallow_dof(img, focus_y, focus_radius=0.22, blur_strength=7.0):
    """Simulate 50mm f/1.8 shallow depth of field falloff away from focus band (fast half-res blur)."""
    small = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    blurred = cv2.resize(cv2.GaussianBlur(small, (0, 0), blur_strength * 0.5), (W, H), interpolation=cv2.INTER_LINEAR)
    dist = np.clip((np.abs(y_norm - focus_y) - focus_radius) / 0.35, 0.0, 1.0)
    mask = (dist ** 1.4)[..., None]
    return img * (1.0 - mask * 0.65) + blurred * (mask * 0.65)

def add_water_ripples(img, t, water_start_y=0.66):
    """Subtle sinusoidal water displacement + moonlit specular shimmer in lower water region."""
    water_mask = np.clip((y_norm - water_start_y) / 0.10, 0.0, 1.0)
    if water_mask.max() <= 0.0:
        return img
    # Perspective-scaled horizontal wave
    depth = np.clip((y_norm - water_start_y) / (1.0 - water_start_y), 0.05, 1.0)
    dx = (np.sin(y_norm * 95.0 - t * 4.2) * 2.8 + np.sin(x_norm * 28.0 + t * 2.5) * 1.4) * depth * water_mask
    dy = np.cos(y_norm * 70.0 - t * 3.5) * 1.4 * depth * water_mask
    map_x = np.clip(xx + dx, 0, W - 1)
    map_y = np.clip(yy + dy, 0, H - 1)
    rippled = cv2.remap(img, map_x, map_y, interpolation=cv2.INTER_LINEAR)
    # Subtle water sparkle highlights
    sparkle = np.maximum(0.0, np.sin(x_norm * 65.0 + t * 2.2) * np.sin(y_norm * 130.0 - t * 5.1))
    sparkle = (sparkle ** 8) * water_mask * 34.0
    rippled[..., 0] += sparkle * 0.85
    rippled[..., 1] += sparkle * 0.95
    rippled[..., 2] += sparkle * 1.05
    return rippled

def add_chakra_rays(img, cx, cy, t, radius=240.0, strength=0.35):
    """Rotating subtle golden Sudarshana chakra halo rays behind the crown."""
    dx = xx - cx * W
    dy = yy - cy * H
    r = np.sqrt(dx * dx + dy * dy)
    theta = np.arctan2(dy, dx) + t * 0.55
    rays = 0.5 + 0.5 * np.cos(theta * 12.0)
    ring = np.exp(-((r - radius * 0.62) ** 2) / (2 * (radius * 0.16) ** 2))
    core = np.exp(-(r ** 2) / (2 * (radius * 0.55) ** 2))
    glow = (core * 0.55 + ring * (0.4 + 0.6 * rays)) * strength * (0.88 + 0.12 * math.sin(t * 2.8))
    # Warm 3200K gold BGR
    out = img.copy()
    out[..., 0] += glow * 28.0
    out[..., 1] += glow * 110.0
    out[..., 2] += glow * 165.0
    return out

def add_particles_and_grain(img, t, frame_idx):
    """Additive golden stardust motes, translucent pink lotus petals, soft bloom, and 35mm grain."""
    out = img.copy()
    glow_layer = np.zeros_like(out)
    petal_layer = np.zeros_like(out)
    petal_mask = np.zeros((H, W), dtype=np.float32)
    for i in range(N_MOTES):
        px = (mote_x[i] + mote_vx[i] * t + 14.0 * math.sin(t * 1.6 + mote_phase[i])) % W
        py = (mote_y[i] + mote_vy[i] * t) % H
        alpha = max(0.08, 0.45 + 0.40 * math.sin(t * 3.0 + mote_phase[i]))
        if mote_is_petal[i]:
            py_fall = (mote_y[i] + 38.0 * t) % H
            ang = int((t * 45 + i * 25) % 180)
            cv2.ellipse(petal_layer, (int(px), int(py_fall)), (int(mote_r[i] * 1.7), int(mote_r[i] * 0.85)),
                        ang, 0, 360, (195.0, 155.0, 240.0), -1, cv2.LINE_AA)
            cv2.ellipse(petal_mask, (int(px), int(py_fall)), (int(mote_r[i] * 1.7), int(mote_r[i] * 0.85)),
                        ang, 0, 360, 0.72 * alpha, -1, cv2.LINE_AA)
        else:
            cv2.circle(glow_layer, (int(px), int(py)), max(1, int(mote_r[i])),
                       (120.0 * alpha, 195.0 * alpha, 255.0 * alpha), -1, cv2.LINE_AA)

    pm = petal_mask[..., None]
    out = out * (1.0 - pm) + petal_layer * pm + glow_layer

    # Subtle cinema bloom (half-res for speed) + deterministic 35mm grain
    small_b = cv2.resize(out, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    bloom = cv2.resize(cv2.GaussianBlur(small_b, (0, 0), 8.0), (W, H), interpolation=cv2.INTER_LINEAR)
    out = out * 0.90 + bloom * 0.14
    g_rng = np.random.default_rng(1000 + frame_idx)
    grain = g_rng.normal(0.0, 2.2, (H // 2, W // 2, 1)).astype(np.float32)
    grain = cv2.resize(grain, (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return np.clip(out + grain, 0, 255).astype(np.uint8)

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
vw = cv2.VideoWriter(RAW_VID, fourcc, FPS, (W, H))

for f in range(TOTAL_FRAMES):
    t = f / FPS
    if t < 2.2:
        # Beat 1 (0.0-2.2s): Low-Angle River & Serpent Rise — tilts up from lotus river & cobra hoods
        p = t / 2.2
        ease = 0.5 - 0.5 * math.cos(math.pi * p)
        frame = render_crop(cx=0.50, cy=0.62 - 0.12 * ease, zoom=1.30 - 0.08 * ease, rot_deg=-0.4 + 0.4 * ease)
        frame = add_water_ripples(frame, t, water_start_y=0.56 + 0.08 * ease)
        frame = add_chakra_rays(frame, cx=0.50, cy=0.14 + 0.10 * ease, t=t, radius=240.0, strength=0.30)
        frame = add_shallow_dof(frame, focus_y=0.55 - 0.10 * ease, focus_radius=0.26, blur_strength=6.0)
    elif t < 5.8:
        # Beat 2 (2.2-5.8s): Serene Divine Close-Up — Krishna/Vishnu face, tilak, crown & rotating halo
        p = (t - 2.2) / 3.6
        ease = 0.5 - 0.5 * math.cos(math.pi * p)
        frame = render_crop(cx=0.503, cy=0.265 - 0.01 * ease, zoom=1.88 + 0.14 * ease, rot_deg=0.25 - 0.5 * ease)
        frame = add_chakra_rays(frame, cx=0.50, cy=0.42, t=t, radius=390.0, strength=0.38)
        frame = add_shallow_dof(frame, focus_y=0.48, focus_radius=0.20, blur_strength=9.5)
    else:
        # Beat 3 (5.8-10.0s): Full Cosmic Moonlit Wide Reveal — longest held majestic take
        p = (t - 5.8) / 4.2
        ease = 0.5 - 0.5 * math.cos(math.pi * p)
        frame = render_crop(cx=0.50, cy=0.51 - 0.015 * ease, zoom=1.08 - 0.06 * ease, rot_deg=0.3 * (1.0 - ease))
        frame = add_water_ripples(frame, t, water_start_y=0.64)
        frame = add_chakra_rays(frame, cx=0.50, cy=0.22 + 0.015 * ease, t=t, radius=250.0, strength=0.34)
        frame = add_shallow_dof(frame, focus_y=0.46, focus_radius=0.26, blur_strength=6.0)

    frame = add_particles_and_grain(frame, t, f)
    vw.write(frame)

vw.release()
print("Rendered raw video:", RAW_VID)

# Apply Hybrid A+B cinema color grade, fades, and -16 LUFS mastered devotional audio via ffmpeg
grade = (
    "eq=contrast=1.08:saturation=1.12:brightness=0.01:gamma=0.98,"
    "curves=all='0/0.02 0.25/0.22 0.75/0.80 1/0.98',"
    "colorbalance=rs=-0.02:gs=0.01:bs=0.05:rh=0.05:gh=0.01:bh=-0.03,"
    "vignette=PI/6,fade=t=in:st=0:d=0.4,fade=t=out:st=9.2:d=0.8"
)
afilt = "atrim=0:10.0,asetpts=PTS-STARTPTS,afade=t=in:d=1.2,afade=t=out:st=8.0:d=2.0,loudnorm=I=-16:TP=-1.0:LRA=7"
cmd = [
    "ffmpeg", "-y", "-i", RAW_VID, "-i", AUDIO_PATH,
    "-filter_complex", f"[0:v]{grade}[vout];[1:a]{afilt}[aout]",
    "-map", "[vout]", "-map", "[aout]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", FINAL_OUT
]
subprocess.run(cmd, check=True)
print("Saved final mastered scene:", FINAL_OUT)
