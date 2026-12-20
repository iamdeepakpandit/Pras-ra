import numpy as np
import wave
import os

SR = 48000
DUR = 30.0
N = int(SR * DUR)
t = np.linspace(0, DUR, N, endpoint=False)

rng = np.random.default_rng(42)

# 1. Sophisticated ambient pad (D2, A2, F3, C4, E4)
freqs = [73.42, 110.0, 174.61, 261.63, 329.63]
pad = np.zeros(N)
for i, f in enumerate(freqs):
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * (0.07 + i * 0.02) * t + i)
    pad += np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.12 * t)) * mod * (0.18 / (1 + i * 0.3))

# Fade in/out
pad *= np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)

# 2. Low-frequency cinematic impacts at scene transitions
impacts = np.zeros(N)
for tc in [0.05, 4.0, 8.0, 12.0, 17.0, 21.0, 25.0]:
    idx = int(tc * SR)
    length = min(int(1.8 * SR), N - idx)
    lt = np.linspace(0, length / SR, length)
    f_sweep = 95 * np.exp(-lt * 4.5) + 32
    hit = np.sin(2 * np.pi * np.cumsum(f_sweep) / SR) * np.exp(-lt * 2.8) * 0.45
    impacts[idx:idx+length] += hit

# 3. Filtered noise textures (wind 4-8s, rain 8-12s, river 25-28.5s)
white = rng.normal(0, 1, N)
# Simple moving average lowpass
kernel = np.ones(40) / 40.0
wind_noise = np.convolve(white, kernel, mode='same')
wind_env = np.exp(-((t - 6.0) / 2.2) ** 2) * 0.35

rain_env = np.exp(-((t - 10.0) / 2.0) ** 2) * 0.25
rain_noise = np.convolve(white, np.ones(8)/8.0, mode='same')

river_env = np.exp(-((t - 26.8) / 1.6) ** 2) * 0.30
river_noise = np.convolve(white, np.ones(18)/18.0, mode='same')

mix_l = pad + impacts + wind_noise * wind_env + rain_noise * rain_env + river_noise * river_env
mix_r = pad * 0.96 + impacts + np.roll(wind_noise, 400) * wind_env + np.roll(rain_noise, 250) * rain_env + np.roll(river_noise, 300) * river_env

stereo = np.stack([mix_l, mix_r], axis=1)
peak = np.max(np.abs(stereo))
if peak > 0:
    stereo = stereo / peak * 0.85

pcm = (stereo * 32767).astype(np.int16)
os.makedirs("openfilm_ultimate_hybrid_30s", exist_ok=True)
out_wav = "openfilm_ultimate_hybrid_30s/soundtrack.wav"
with wave.open(out_wav, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())
print("Generated:", out_wav)
