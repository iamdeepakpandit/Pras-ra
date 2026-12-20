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
rng = np.random.default_rng(101)

s01_end = beats["shots"]["s01"]["end"]   # 7.243s
s02_end = beats["shots"]["s02"]["end"]   # 25.181s

# 1. Warm Cinematic Drone & Subtle Rhythmic Tension Bed (-22 dB below VO)
drone = (
    0.48 * np.sin(2 * np.pi * 36.71 * t)
    + 0.30 * np.sin(2 * np.pi * 55.00 * t)
    + 0.14 * np.sin(2 * np.pi * 110.00 * t + 0.3 * np.sin(2 * np.pi * 0.20 * t))
)
sos_warm = butter(3, 280.0, btype="low", fs=sr, output="sos")
drone = sosfilt(sos_warm, drone).astype(np.float32)
drone *= np.clip(t / 1.4, 0.0, 1.0) * np.clip((dur - t) / 1.0, 0.0, 1.0) * 0.12

bpm = 120.0
beat_sec = 60.0 / bpm
phase = (t % beat_sec) / beat_sec
pulse = np.exp(-phase * 16.0) * np.sin(2 * np.pi * (56.0 - 18.0 * phase) * t)
pulse *= np.clip((t - s01_end) / 1.0, 0.0, 1.0) * np.clip((dur - 0.7 - t) / 0.8, 0.0, 1.0) * 0.10

# 2. Scene-Synced Physical & Filtered SFX (Zero harsh raw sine/noise blasts)
sfx = np.zeros(N, dtype=np.float32)


def place(sig: np.ndarray, t_start: float):
    i0 = int(t_start * sr)
    if i0 >= N or i0 + len(sig) <= 0:
        return
    src0 = max(0, -i0)
    dst0 = max(0, i0)
    ln = min(len(sig) - src0, N - dst0)
    sfx[dst0 : dst0 + ln] += sig[src0 : src0 + ln]


def make_ice_fracture(amp=0.20):
    """5 staggered crystalline cracks (bandpassed 1.6-4.5 kHz) + tight 70 Hz thump."""
    ln = int(0.60 * sr)
    lt = np.linspace(0.0, 0.60, ln, endpoint=False, dtype=np.float32)
    out = np.zeros(ln, dtype=np.float32)
    sos_bp = butter(3, [1600.0, 4500.0], btype="band", fs=sr, output="sos")
    for delay_ms in (0, 22, 54, 95, 145):
        d = int((delay_ms / 1000.0) * sr)
        burst = rng.normal(0.0, 1.0, ln - d).astype(np.float32)
        burst = sosfilt(sos_bp, burst).astype(np.float32)
        env = np.exp(-lt[: ln - d] * 38.0) * np.clip(lt[: ln - d] / 0.003, 0.0, 1.0)
        out[d:] += burst * env * 0.65
    # Tight low-mid weight
    thump = np.sin(2 * np.pi * (78.0 * np.exp(-lt * 4.5)) * lt) * np.exp(-lt * 10.0) * np.clip(lt / 0.008, 0.0, 1.0)
    out += thump * 0.55
    pk = np.max(np.abs(out)) + 1e-6
    return (out / pk) * amp


def make_air_whoosh(dur_s=0.65, amp=0.14):
    """Smooth swept-lowpass vacuum transition whoosh."""
    ln = int(dur_s * sr)
    lt = np.linspace(0.0, dur_s, ln, endpoint=False, dtype=np.float32)
    raw = rng.normal(0.0, 1.0, ln).astype(np.float32)
    sos_lp = butter(3, 950.0, btype="low", fs=sr, output="sos")
    sos_hp = butter(2, 110.0, btype="high", fs=sr, output="sos")
    filt = sosfilt(sos_hp, sosfilt(sos_lp, raw)).astype(np.float32)
    env = np.sin(np.pi * (lt / dur_s)) ** 1.6
    out = filt * env
    pk = np.max(np.abs(out)) + 1e-6
    return (out / pk) * amp


def make_bubble_pop(f_start=320.0, f_end=640.0, dur_s=0.055, amp=0.07):
    """Natural resonant liquid bubble bloop."""
    ln = int(dur_s * sr)
    lt = np.linspace(0.0, dur_s, ln, endpoint=False, dtype=np.float32)
    freq = f_start + (f_end - f_start) * (lt / dur_s)
    phase_b = 2.0 * np.pi * np.cumsum(freq) / sr
    env = np.exp(-lt * 48.0) * np.clip(lt / 0.004, 0.0, 1.0)
    return (np.sin(phase_b) * env).astype(np.float32) * amp


def make_relay_tick(amp=0.11):
    """Crisp mechanical archive relay tick."""
    ln = int(0.035 * sr)
    lt = np.linspace(0.0, 0.035, ln, endpoint=False, dtype=np.float32)
    sos_bp = butter(2, [1400.0, 3200.0], btype="band", fs=sr, output="sos")
    click = sosfilt(sos_bp, rng.normal(0.0, 1.0, ln).astype(np.float32))
    env = np.exp(-lt * 110.0) * np.clip(lt / 0.0015, 0.0, 1.0)
    out = click * env
    pk = np.max(np.abs(out)) + 1e-6
    return (out / pk) * amp


def make_warm_chime(freq=660.0, amp=0.09):
    """Soft glassy harmonic cue."""
    ln = int(0.55 * sr)
    lt = np.linspace(0.0, 0.55, ln, endpoint=False, dtype=np.float32)
    env = np.exp(-lt * 6.5) * np.clip(lt / 0.012, 0.0, 1.0)
    out = (0.75 * np.sin(2 * np.pi * freq * lt) + 0.25 * np.sin(2 * np.pi * freq * 1.5 * lt)) * env
    return out.astype(np.float32) * amp


# Exact Visual-Frame Cue Placement
place(make_air_whoosh(0.80, amp=0.08), 0.02)            # Cold vacuum opening breath
place(make_ice_fracture(amp=0.21), 4.75)                # Shot 1: HOLLYWOOD LIE ice shatter
place(make_air_whoosh(0.65, amp=0.13), s01_end - 0.15)  # Shot 2: ISS spacewalk cut
place(make_air_whoosh(0.55, amp=0.11), s01_end + 7.70)  # Shot 2: Pressure drop cutaway

# Shot 2: Boiling saliva bubbles synced to animation (s01_end + 8.2s -> s02_end - 0.2s)
bt = s01_end + 8.2
while bt < s02_end - 0.25:
    f0 = float(rng.uniform(270.0, 440.0))
    place(make_bubble_pop(f0, f0 * rng.uniform(1.6, 2.1), dur_s=0.055, amp=0.068), bt)
    bt += float(rng.uniform(0.14, 0.34))

place(make_relay_tick(amp=0.11), s02_end)               # Shot 3: 1965 NASA archive cut
place(make_air_whoosh(0.60, amp=0.11), s02_end + 0.02)
place(make_air_whoosh(0.65, amp=0.12), s02_end + 8.70)  # Shot 3: Chekhov's Gun boiling helmet
place(make_warm_chime(660.0, amp=0.09), s02_end + 8.80)

# 3. Speech-Aware Ducking (VO stays crystal clear, SFX never mask consonants)
vo_env = np.convolve(np.abs(vo), np.ones(int(0.16 * sr), dtype=np.float32) / int(0.16 * sr), mode="same")
duck = np.clip(1.0 - np.clip(vo_env * 6.8, 0.0, 0.62), 0.34, 1.0)
sfx_duck = 0.66 + 0.34 * duck

bed = (drone + pulse) * duck + sfx * sfx_duck

left = np.clip(vo * 1.22 + bed * 0.94, -0.98, 0.98)
right = np.clip(vo * 1.22 + np.roll(bed, int(0.004 * sr)) * 0.94, -0.98, 0.98)
raw_wav = os.path.join(AUDIO_DIR, "mix_raw.wav")
wavfile.write(raw_wav, sr, (np.stack([left, right], axis=1) * 32767.0).astype(np.int16))

subprocess.run(
    ["ffmpeg", "-y", "-i", raw_wav, "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=4.0", "-c:a", "libmp3lame", "-b:a", "256k", OUT_MP3],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
print("Clean scene-synced master audio ready:", OUT_MP3)
