import json
import os
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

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
rng = np.random.default_rng(707)

s = beats["shots"]
s01_end = s["s01"]["end"]
s02_end = s["s02"]["end"]
s03_end = s["s03"]["end"]
s04_end = s["s04"]["end"]

# ---------------------------------------------------------------------------
# 1. Lush Low-Volume Cinematic Space Score (ZERO beeps, ZERO harsh kicks)
#    Slow evolving chord progression: Em -> C -> G -> D -> Em (builds naturally)
# ---------------------------------------------------------------------------
CHORDS = [
    # (bass, triad/fifth/extension Hz)
    (41.20, [164.81, 196.00, 246.94, 329.63]),  # Em (mysterious)
    (32.70, [130.81, 196.00, 246.94, 329.63]),  # Cmaj7 (vast wonder)
    (49.00, [146.83, 196.00, 246.94, 293.66]),  # G (revelation)
    (36.71, [146.83, 220.00, 293.66, 369.99]),  # D (paradox/scale)
]
chord_len = 14.0  # 14s lush slow-evolving harmonic changes
music_l = np.zeros(N, dtype=np.float32)
music_r = np.zeros(N, dtype=np.float32)

n_chords = int(np.ceil(dur / chord_len)) + 1
for ci in range(n_chords):
    t0 = ci * chord_len - 2.0
    t1 = (ci + 1) * chord_len + 2.0
    i0 = max(0, int(t0 * sr))
    i1 = min(N, int(t1 * sr))
    if i1 <= i0:
        continue
    lt = t[i0:i1] - t0
    span = t1 - t0
    # Very smooth cosine crossfade envelope so chords melt into each other
    env = np.sin(np.pi * np.clip(lt / span, 0.0, 1.0)) ** 1.4

    bass_f, notes = CHORDS[ci % len(CHORDS)]
    pad_l = np.zeros(i1 - i0, dtype=np.float32)
    pad_r = np.zeros(i1 - i0, dtype=np.float32)

    # Warm sub-bass bed
    sub = (
        0.55 * np.sin(2 * np.pi * bass_f * lt)
        + 0.25 * np.sin(2 * np.pi * bass_f * 2.0 * lt)
    )
    pad_l += sub * 0.40
    pad_r += sub * 0.40

    # Detuned orchestral string/synth ensemble voices spread gently left/right
    for ni, nf in enumerate(notes):
        det = 0.28 + ni * 0.09
        slow_mod = 0.04 * np.sin(2 * np.pi * (0.11 + ni * 0.03) * lt + ni)
        vl = np.sin(2 * np.pi * (nf - det) * lt + slow_mod)
        vr = np.sin(2 * np.pi * (nf + det) * lt - slow_mod)
        # Soft harmonic shimmer (2nd partial subtle)
        vl += 0.18 * np.sin(2 * np.pi * (nf * 2.0 - det * 0.5) * lt)
        vr += 0.18 * np.sin(2 * np.pi * (nf * 2.0 + det * 0.5) * lt)
        w = 0.15 if ni < 2 else 0.11
        pad_l += vl * w
        pad_r += vr * w

    music_l[i0:i1] += pad_l * env
    music_r[i0:i1] += pad_r * env

# Filter to silky warm orchestral spectrum (cut harsh highs > 1100 Hz)
sos_pad_lp = butter(3, 1050.0, btype="low", fs=sr, output="sos")
sos_pad_hp = butter(2, 34.0, btype="high", fs=sr, output="sos")
music_l = sosfilt(sos_pad_hp, sosfilt(sos_pad_lp, music_l)).astype(np.float32)
music_r = sosfilt(sos_pad_hp, sosfilt(sos_pad_lp, music_r)).astype(np.float32)

# Slow cinematic build curve: quiet & mysterious at start -> fuller in Shots 3-4 -> serene resolution
build_env = (
    0.55
    + 0.35 * np.clip((t - s01_end) / (s03_end - s01_end), 0.0, 1.0)
    + 0.20 * np.clip((t - s03_end) / 14.0, 0.0, 1.0)
)
master_fade = np.clip(t / 2.2, 0.0, 1.0) * np.clip((dur - t) / 2.4, 0.0, 1.0)
music_l *= build_env * master_fade * 0.19
music_r *= build_env * master_fade * 0.19

# ---------------------------------------------------------------------------
# 2. Subtle Organic Deep-Space Atmosphere Transitions (ZERO beeps/bips/ticks)
# ---------------------------------------------------------------------------
sfx_l = np.zeros(N, dtype=np.float32)
sfx_r = np.zeros(N, dtype=np.float32)


def add_swell_whoosh(t_center: float, dur_s=1.2, amp=0.075):
    """Silky low-mid atmospheric swell centered seamlessly on visual cuts."""
    ln = int(dur_s * sr)
    lt = np.linspace(0.0, dur_s, ln, endpoint=False, dtype=np.float32)
    raw_l = rng.normal(0.0, 1.0, ln).astype(np.float32)
    raw_r = rng.normal(0.0, 1.0, ln).astype(np.float32)
    bp = butter(3, [90.0, 520.0], btype="band", fs=sr, output="sos")
    fl = sosfilt(bp, raw_l).astype(np.float32)
    fr = sosfilt(bp, raw_r).astype(np.float32)
    env = np.sin(np.pi * (lt / dur_s)) ** 2.0
    wl = (fl * env / (np.max(np.abs(fl * env)) + 1e-6)) * amp
    wr = (fr * env / (np.max(np.abs(fr * env)) + 1e-6)) * amp

    i0 = int((t_center - dur_s * 0.5) * sr)
    src0 = max(0, -i0)
    dst0 = max(0, i0)
    cp = min(ln - src0, N - dst0)
    if cp > 0:
        sfx_l[dst0 : dst0 + cp] += wl[src0 : src0 + cp]
        sfx_r[dst0 : dst0 + cp] += wr[src0 : src0 + cp]


def add_sub_bloom(t_hit: float, freq=48.0, amp=0.11):
    """Soft, rounded cinematic sub-bass bloom (zero sharp click)."""
    ln = int(1.6 * sr)
    lt = np.linspace(0.0, 1.6, ln, endpoint=False, dtype=np.float32)
    env = np.clip(lt / 0.14, 0.0, 1.0) * np.exp(-lt * 2.6)
    sig = np.sin(2 * np.pi * (freq * (1.0 - 0.12 * lt / 1.6)) * lt) * env * amp
    i0 = int(t_hit * sr)
    i1 = min(N, i0 + ln)
    if i0 >= 0 and i1 > i0:
        sfx_l[i0:i1] += sig[: i1 - i0]
        sfx_r[i0:i1] += sig[: i1 - i0]


# Soft, story-synced swells & sub-blooms at major act turns only
add_swell_whoosh(8.10, dur_s=1.4, amp=0.070)      # Deep field -> Little Red Dots reveal
add_sub_bloom(8.20, freq=46.0, amp=0.105)
add_swell_whoosh(s01_end, dur_s=1.2, amp=0.068)   # Act 2
add_swell_whoosh(s02_end, dur_s=1.3, amp=0.075)   # Act 3: Time breaks
add_sub_bloom(s02_end, freq=44.0, amp=0.115)
add_swell_whoosh(s03_end, dur_s=1.2, amp=0.068)   # Act 4: Direct collapse
add_swell_whoosh(s04_end, dur_s=1.5, amp=0.078)   # Act 5: Milky Way payoff
add_sub_bloom(s04_end + 0.15, freq=49.0, amp=0.100)

# ---------------------------------------------------------------------------
# 3. Gentle VO-First Sidechain Ducking & -14.0 LUFS Mastering
# ---------------------------------------------------------------------------
vo_env = np.convolve(np.abs(vo), np.ones(int(0.24 * sr), dtype=np.float32) / int(0.24 * sr), mode="same")
music_duck = np.clip(1.0 - np.clip(vo_env * 5.2, 0.0, 0.48), 0.48, 1.0)
sfx_duck = 0.72 + 0.28 * music_duck

left = np.clip(vo * 1.24 + music_l * music_duck + sfx_l * sfx_duck, -0.98, 0.98)
right = np.clip(vo * 1.24 + music_r * music_duck + sfx_r * sfx_duck, -0.98, 0.98)

raw_wav = os.path.join(AUDIO_DIR, "mix_raw.wav")
wavfile.write(raw_wav, sr, (np.stack([left, right], axis=1) * 32767.0).astype(np.int16))

subprocess.run(
    [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=4.5",
        "-c:a", "libmp3lame", "-b:a", "256k", OUT_MP3,
    ],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
print("Beep-free cinematic orchestral soundtrack ready:", OUT_MP3)
