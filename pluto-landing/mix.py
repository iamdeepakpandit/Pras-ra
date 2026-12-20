import os
import sys
import numpy as np
import soundfile as sf

LEMO_ROOT = r"C:\Users\c-deepak.sharma\lemo-opuscar"
sys.path.insert(0, os.path.join(LEMO_ROOT, "core", "audio"))
import sfx

PROJ = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(PROJ, "vo")
OUT_DIR = os.path.join(PROJ, "out")
os.makedirs(OUT_DIR, exist_ok=True)

SR = 48000
DUR = 51.0
N = int(DUR * SR)

PLACEMENTS = [
    ("v1", 0.20),
    ("v2", 5.25),
    ("v3", 13.80),
    ("v4", 20.30),
    ("v5", 29.25),
    ("v6", 36.15),
    ("v7", 43.50),
]

vo_buf = np.zeros(N, dtype=np.float32)
speech_mask = np.zeros(N, dtype=np.float32)

for sid, start_s in PLACEMENTS:
    wav_path = os.path.join(VO_DIR, f"{sid}.wav")
    data, fs = sf.read(wav_path, dtype="float32")
    if data.ndim > 1:
        data = data.mean(axis=1)
    if fs != SR:
        idx = np.linspace(0, len(data) - 1, int(len(data) * SR / fs))
        data = np.interp(idx, np.arange(len(data)), data).astype(np.float32)
    at = int(start_s * SR)
    end = min(N, at + len(data))
    vo_buf[at:end] += data[: end - at] * 1.22
    speech_mask[at:end] = 1.0

win = int(0.14 * SR)
kernel = np.ones(win, dtype=np.float32) / win
smooth_speech = np.convolve(speech_mask, kernel, mode="same")
duck_env = 1.0 - 0.84 * np.clip(smooth_speech * 1.4, 0.0, 1.0)

t_arr = np.arange(N, dtype=np.float32) / SR
drone = (
    0.045 * np.sin(2 * np.pi * 55.0 * t_arr)
    + 0.028 * np.sin(2 * np.pi * 82.41 * t_arr + 0.4)
)
# Upbeat 124 BPM rhythmic pulse for snappier pace
beat_env = np.exp(-((t_arr % (60.0 / 124.0)) * 10.0))
pulse = 0.036 * beat_env * np.sin(2 * np.pi * 68.0 * t_arr)
bed = (drone + pulse).astype(np.float32)

fx = np.zeros((N, 2), dtype=np.float32)
sfx.add(fx, sfx.whoosh(d=0.65, v=0.8), 4.78, gain=0.60)
sfx.add(fx, sfx.click(pitch=0.95, v=0.7), 13.32, gain=0.55)
sfx.add(fx, sfx.whoosh(d=0.7, v=0.8), 19.82, gain=0.60)
sfx.add(fx, sfx.thump(f=52, v=0.85), 20.12, gain=0.75)
sfx.add(fx, sfx.ding(v=0.7), 28.80, gain=0.45)
sfx.add(fx, sfx.whoosh(d=0.6, v=0.75), 35.68, gain=0.55)
sfx.add(fx, sfx.ding(v=0.75), 43.05, gain=0.50)

mix_L = vo_buf + (bed + fx[:, 0]) * duck_env
mix_R = vo_buf + (bed + fx[:, 1]) * duck_env

mix_L = sfx.limit(sfx.compress(mix_L, thr=0.28, ratio=3.0), ceil=0.89)
mix_R = sfx.limit(sfx.compress(mix_R, thr=0.28, ratio=3.0), ceil=0.89)

stereo = np.stack([mix_L, mix_R], axis=1)
out_wav = os.path.join(OUT_DIR, "mix_v2.wav")
sf.write(out_wav, stereo, SR, subtype="PCM_16")
print("Wrote:", out_wav, "duration:", DUR)
