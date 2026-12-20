import json
import os
import subprocess
import numpy as np
from scipy.io import wavfile

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
VO_PATH = os.path.join(AUDIO_DIR, "vo.wav")
BEATS_PATH = os.path.join(ROOT, "beats.json")
OUT_MP3 = os.path.join(AUDIO_DIR, "soundtrack_master.mp3")

with open(BEATS_PATH, "r", encoding="utf-8") as f:
    beats = json.load(f)

sr, vo_mono = wavfile.read(VO_PATH)
vo = vo_mono.astype(np.float32) / 32768.0
N = len(vo)
dur = N / sr
t = np.linspace(0.0, dur, N, endpoint=False, dtype=np.float32)

rng = np.random.default_rng(42)

# 1. Atmospheric Deep Drone + Slow-Mo Titan Wind + Sub-Bass Tension
s01_end = beats["shots"]["s01"]["end"]
s02_end = beats["shots"]["s02"]["end"]

# Rain noise bed in Shot 1 (0 -> s01_end * 0.65)
noise = rng.normal(0.0, 1.0, N).astype(np.float32)
rain_lp = np.convolve(noise, np.ones(18, dtype=np.float32) / 18.0, mode="same")
rain_env = np.clip(1.0 - np.clip((t - 2.2) / 3.0, 0.0, 1.0), 0.0, 1.0)
rain_bed = rain_lp * rain_env * 0.08

# Deep cosmic sub-drone (D1=36.7Hz + A1=55Hz + eerie fifths)
drone = (
    0.45 * np.sin(2 * np.pi * 36.71 * t)
    + 0.30 * np.sin(2 * np.pi * 55.0 * t)
    + 0.16 * np.sin(2 * np.pi * 110.0 * t + 0.4 * np.sin(2 * np.pi * 0.18 * t))
)
drone_env = np.clip(t / 1.8, 0.0, 1.0) * np.clip((dur - t) / 1.2, 0.0, 1.0)
drone *= drone_env * 0.16

# Rhythmic 118 BPM subtle tension pulse starting at Shot 2
bpm = 118.0
beat_sec = 60.0 / bpm
phase = (t % beat_sec) / beat_sec
pulse_kick = np.exp(-phase * 14.0) * np.sin(2 * np.pi * (58.0 - 22.0 * phase) * t)
pulse_mask = np.clip((t - (s01_end - 0.5)) / 1.2, 0.0, 1.0) * np.clip((dur - 0.7 - t) / 0.8, 0.0, 1.0)
pulse = pulse_kick * pulse_mask * 0.18

# 2. Surgical Foley & Transition Impacts
fx = np.zeros(N, dtype=np.float32)

def add_impact(t_hit: float, amp=0.55, f0=95.0):
    i0 = int(t_hit * sr)
    ln = int(0.85 * sr)
    if i0 < 0 or i0 >= N:
        return
    i1 = min(N, i0 + ln)
    lt = np.linspace(0.0, (i1 - i0) / sr, i1 - i0, endpoint=False, dtype=np.float32)
    env = np.exp(-lt * 5.2)
    sig = env * (np.sin(2 * np.pi * (f0 * np.exp(-lt * 2.2)) * lt) + 0.25 * rng.normal(0, 1, len(lt)) * np.exp(-lt * 12))
    fx[i0:i1] += sig * amp

def add_chime(t_hit: float, freq=740.0, amp=0.18):
    i0 = int(t_hit * sr)
    ln = int(0.55 * sr)
    if i0 < 0 or i0 >= N:
        return
    i1 = min(N, i0 + ln)
    lt = np.linspace(0.0, (i1 - i0) / sr, i1 - i0, endpoint=False, dtype=np.float32)
    env = np.exp(-lt * 6.5) * np.clip(lt / 0.008, 0.0, 1.0)
    fx[i0:i1] += env * (np.sin(2 * np.pi * freq * lt) + 0.35 * np.sin(2 * np.pi * freq * 1.5 * lt)) * amp

add_impact(2.15, amp=0.42, f0=78.0)       # Pattern break: Titan methane reveal
add_impact(s01_end, amp=0.48, f0=86.0)    # Shot 2 entry
add_chime(s01_end + 4.8, freq=660.0)      # -179°C callout
add_impact(s02_end, amp=0.52, f0=82.0)    # Shot 3 entry (granite ice)
add_chime(dur - 4.8, freq=880.0, amp=0.22)# Final oxygen spark warning

# Sidechain duck music under VO
vo_abs = np.abs(vo)
win = int(0.18 * sr)
kernel = np.ones(win, dtype=np.float32) / win
vo_env = np.convolve(vo_abs, kernel, mode="same")
duck = np.clip(1.0 - np.clip(vo_env * 6.5, 0.0, 0.58), 0.38, 1.0)

bed = (rain_bed + drone + pulse) * duck + fx
# Stereo width on bed + centered VO presence
left = np.clip(vo * 1.18 + bed * 0.96, -0.98, 0.98)
right = np.clip(vo * 1.18 + np.roll(bed, int(0.004 * sr)) * 0.96, -0.98, 0.98)
stereo = np.stack([left, right], axis=1)

raw_wav = os.path.join(AUDIO_DIR, "mix_raw.wav")
wavfile.write(raw_wav, sr, (stereo * 32767.0).astype(np.int16))

subprocess.run(
    [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=4.0",
        "-c:a", "libmp3lame", "-b:a", "256k", OUT_MP3,
    ],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
print("Master soundtrack ready:", OUT_MP3)
