import json
import os
import sys
import numpy as np
import soundfile as sf

# Import lemo-opuscar sfx helpers
LEMO_ROOT = r"C:\Users\c-deepak.sharma\lemo-opuscar"
sys.path.insert(0, os.path.join(LEMO_ROOT, "core", "audio"))
import sfx

PROJ = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(PROJ, "vo")
OUT_DIR = os.path.join(PROJ, "out")
os.makedirs(OUT_DIR, exist_ok=True)

SR = 48000
DUR = 63.0
N = int(DUR * SR)

# Scene VO placements locked to exact Kokoro WAV durations
PLACEMENTS = [
    ("s01", 0.25),
    ("s02", 8.45),
    ("s03", 16.85),
    ("s04", 23.65),
    ("s05", 32.10),
    ("s06", 40.45),
    ("s07", 47.45),
    ("s08", 54.40),
]

vo_buf = np.zeros(N, dtype=np.float32)
speech_mask = np.zeros(N, dtype=np.float32)

for sid, start_s in PLACEMENTS:
    wav_path = os.path.join(VO_DIR, f"{sid}.wav")
    data, fs = sf.read(wav_path, dtype="float32")
    if data.ndim > 1:
        data = data.mean(axis=1)
    if fs != SR:
        # Linear resample if needed
        idx = np.linspace(0, len(data) - 1, int(len(data) * SR / fs))
        data = np.interp(idx, np.arange(len(data)), data).astype(np.float32)
    at = int(start_s * SR)
    end = min(N, at + len(data))
    vo_buf[at:end] += data[: end - at] * 1.18
    speech_mask[at:end] = 1.0

# Smooth speech ducking envelope (-16 dB during speech = 0.16x)
win = int(0.18 * SR)
kernel = np.ones(win, dtype=np.float32) / win
smooth_speech = np.convolve(speech_mask, kernel, mode="same")
duck_env = 1.0 - 0.84 * np.clip(smooth_speech * 1.4, 0.0, 1.0)

# Ambient deep-space drone + subtle 120 BPM pulse
t_arr = np.arange(N, dtype=np.float32) / SR
drone = (
    0.045 * np.sin(2 * np.pi * 55.0 * t_arr)
    + 0.028 * np.sin(2 * np.pi * 82.41 * t_arr + 0.4)
    + 0.018 * np.sin(2 * np.pi * 110.0 * t_arr + 1.1)
)
# Subtle 120 BPM pulse
beat_env = np.exp(-((t_arr % 0.5) * 9.0))
pulse = 0.032 * beat_env * np.sin(2 * np.pi * 65.0 * t_arr)
bed = (drone + pulse).astype(np.float32)

# Surgical SFX in silent bridge gaps & key visual beats
fx = np.zeros((N, 2), dtype=np.float32)

def place_sfx(x, at_s, gain=0.6, pan=0.0):
    sfx.add(fx, x, at_s, gain=gain, pan=pan)

# Jump off catwalk
place_sfx(sfx.thump(f=48, v=0.85), 3.85, gain=0.75)
place_sfx(sfx.whoosh(d=1.2, v=0.9), 7.62, gain=0.65)
# Dive & 1,800 km/h vortex entry
place_sfx(sfx.roar(d=1.5, v=0.65), 16.08, gain=0.55)
place_sfx(sfx.whoosh(d=0.9, v=0.8), 16.20, gain=0.60)
# Hexagon & Color shift
place_sfx(sfx.ding(v=0.65), 23.00, gain=0.45)
place_sfx(sfx.whoosh(d=0.85, v=0.75), 31.35, gain=0.55)
# Earth scale & Cassini
place_sfx(sfx.click(pitch=1.1, v=0.6), 40.00, gain=0.50)
place_sfx(sfx.ding(v=0.7), 46.75, gain=0.45)
# Final abyssal drop
place_sfx(sfx.thump(f=42, v=0.9), 53.65, gain=0.75)
place_sfx(sfx.roar(d=2.2, v=0.55), 59.80, gain=0.55)

# Apply speech ducking to bed & fx
mix_L = vo_buf + (bed + fx[:, 0]) * duck_env
mix_R = vo_buf + (bed + fx[:, 1]) * duck_env

# Compress & limit per channel
mix_L = sfx.limit(sfx.compress(mix_L, thr=0.28, ratio=3.0), ceil=0.89)
mix_R = sfx.limit(sfx.compress(mix_R, thr=0.28, ratio=3.0), ceil=0.89)

stereo = np.stack([mix_L, mix_R], axis=1)
out_wav = os.path.join(OUT_DIR, "mix.wav")
sf.write(out_wav, stereo, SR, subtype="PCM_16")
print("Wrote:", out_wav, "duration:", DUR)
