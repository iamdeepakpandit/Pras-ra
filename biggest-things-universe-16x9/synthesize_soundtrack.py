import json
import os
import re
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
VO_PATH = os.path.join(AUDIO_DIR, "vo.wav")
BEATS_PATH = os.path.join(ROOT, "beats.json")
RAW_MIX_PATH = os.path.join(AUDIO_DIR, "raw_mix.wav")
MASTER_PATH = os.path.join(AUDIO_DIR, "soundtrack_master.mp3")

SR = 44100

with open(BEATS_PATH, "r", encoding="utf-8") as f:
    beats = json.load(f)

shots = beats["shots"]
lines = beats["lines"]
TOTAL_DUR = float(beats["total_duration"])

vo_sr, vo_data = wavfile.read(VO_PATH)
if vo_data.dtype == np.int16:
    vo_f = vo_data.astype(np.float64) / 32768.0
elif vo_data.dtype == np.int32:
    vo_f = vo_data.astype(np.float64) / 2147483648.0
else:
    vo_f = vo_data.astype(np.float64)

if vo_f.ndim > 1:
    vo_f = vo_f.mean(axis=1)

if vo_sr != SR:
    num_out = int(round(len(vo_f) * SR / vo_sr))
    x_old = np.linspace(0, 1, len(vo_f))
    x_new = np.linspace(0, 1, num_out)
    vo_f = np.interp(x_new, x_old, vo_f)

N = int(round(TOTAL_DUR * SR))
if len(vo_f) < N:
    vo_f = np.pad(vo_f, (0, N - len(vo_f)))
else:
    vo_f = vo_f[:N]

t = np.arange(N, dtype=np.float64) / SR


def bandpass(sig, low, high, order=2):
    b, a = butter(order, [low / (SR * 0.5), high / (SR * 0.5)], btype="band")
    return lfilter(b, a, sig)


def lowpass(sig, cutoff, order=2):
    b, a = butter(order, cutoff / (SR * 0.5), btype="low")
    return lfilter(b, a, sig)


s01_s, s02_s = shots["s01"]["start"], shots["s02"]["start"]
s03_s, s04_s = shots["s03"]["start"], shots["s04"]["start"]
s05_s, s06_s = shots["s05"]["start"], shots["s06"]["start"]
s07_s, s08_s = shots["s07"]["start"], shots["s08"]["start"]

# Dramatic silence gap right before Observable Universe reveal at s07_s (113.413s)
SILENCE_END = s07_s
SILENCE_START = max(lines[16]["end"] + 0.08, SILENCE_END - 1.38)
OBS_REVEAL_T = s07_s

# Slow monumental intensity arc rising gently from Earth -> Sun -> VY -> Milky Way -> IC 1101 -> Laniakea -> SILENCE -> Universe Bloom -> Tender Closing Dot
rise_prog = np.clip(t / SILENCE_START, 0.0, 1.0)
ambient_intensity = 0.34 + 0.72 * (rise_prog ** 1.28)

silence_mask = np.ones(N, dtype=np.float64)
fade_to_zero = np.clip((t - (SILENCE_START - 0.55)) / 0.55, 0.0, 1.0)
silence_mask *= np.where(
    t < SILENCE_START - 0.55, 1.0,
    np.where(t < SILENCE_END - 0.03, np.maximum(0.0, 1.0 - fade_to_zero), 1.0)
)

s07_crest = np.where(
    t >= OBS_REVEAL_T - 0.04,
    np.sin(np.pi * np.clip((t - OBS_REVEAL_T + 0.04) / 3.4, 0.0, 0.5)) ** 1.1
    * np.exp(-np.maximum(0.0, t - (OBS_REVEAL_T + 3.4)) * 0.20),
    0.0,
)
ambient_intensity = ambient_intensity * silence_mask + 1.05 * s07_crest

s08_taper = np.clip((t - (s08_s + 2.0)) / max(1.0, TOTAL_DUR - (s08_s + 2.0)), 0.0, 1.0)
ambient_intensity *= (1.0 - 0.52 * (s08_taper ** 1.15))

# 1. Slow Shot-Locked Harmonic Pad (ONE chord per shot with silky 2.2s crossfades — ZERO fast chord cycling!)
SHOT_CHORDS = [
    (s01_s, s02_s, (73.42, 110.00, 146.83, 220.00)),  # s01 Earth: Dm warm fifths (pure, spacious)
    (s02_s, s03_s, (65.41, 98.00,  146.83, 196.00)),  # s02 Sun: Csus2 golden warmth
    (s03_s, s04_s, (58.27, 87.31,  146.83, 220.00)),  # s03 VY Canis Majoris: Bbmaj7 vast tension
    (s04_s, s05_s, (65.41, 98.00,  146.83, 220.00)),  # s04 Milky Way: Am7/C wide wonder
    (s05_s, s06_s, (55.00, 82.41,  130.81, 196.00)),  # s05 IC 1101: Am9 colossal scale
    (s06_s, s07_s, (51.91, 77.78,  130.81, 196.00)),  # s06 Laniakea / Boötes Void: Abmaj7 eerie expanse
    (s07_s, s08_s, (73.42, 146.83, 220.00, 369.99)),  # s07 Observable Universe: radiant D major bloom
    (s08_s, TOTAL_DUR + 1.0, (73.42, 110.00, 146.83, 293.66)),  # s08 Pale Blue Dot: serene D open octaves
]

rng = np.random.default_rng(77)
pad_sig = np.zeros(N, dtype=np.float64)
XFADE = 2.2
for t_start, t_end, freq_set in SHOT_CHORDS:
    # Smooth raised-cosine envelope across each shot with slow 2.2s crossfade
    in_w = np.clip((t - (t_start - XFADE * 0.5)) / XFADE, 0.0, 1.0)
    out_w = np.clip(((t_end + XFADE * 0.5) - t) / XFADE, 0.0, 1.0)
    env = np.sin(0.5 * np.pi * in_w) ** 2 * np.sin(0.5 * np.pi * out_w) ** 2
    if t_start == 0.0:
        env = np.where(t < XFADE * 0.5, np.clip(t / 0.8, 0.0, 1.0), env)

    chord = np.zeros(N, dtype=np.float64)
    for fi, f0 in enumerate(freq_set):
        # Ultra-slow chorus shimmer (no beating flutter)
        det = 1.0018 if fi % 2 == 0 else 0.9982
        chord += (0.34 / (fi + 1)) * (
            np.sin(2 * np.pi * f0 * t)
            + 0.42 * np.sin(2 * np.pi * f0 * det * t)
            + 0.08 * np.sin(2 * np.pi * (f0 * 2.0) * t)
        )
    pad_sig += chord * env

# Slow breathing motion (~10s breath wave, zero frantic rhythm)
slow_breath = 0.86 + 0.14 * np.sin(2 * np.pi * 0.095 * t)

# Dark warm lowpass that stays out of narration's vocal clarity zone (250Hz..2.5kHz)
pad_warm = lowpass(pad_sig, 380.0, order=2)
pad_wide = lowpass(pad_sig, 1150.0, order=2)
open_mix = np.clip((rise_prog ** 1.6) * 0.55 + s07_crest * 0.85, 0.0, 1.0)
pad_filtered = (1.0 - open_mix) * pad_warm + open_mix * pad_wide
music = pad_filtered * slow_breath * ambient_intensity * 0.46

# 2. Ultra-Deep Sub-Bass Drone Foundation (warm 36-43 Hz bed beneath speech frequencies)
pedal_freq = np.where(t < s04_s, 36.71, np.where(t < OBS_REVEAL_T, 41.20, 36.71))
pedal_phase = 2 * np.pi * np.cumsum(pedal_freq) / SR
sub_swell = 0.07 + 0.09 * rise_prog + 0.14 * s07_crest
music += np.sin(pedal_phase) * sub_swell * silence_mask

# 3. Delicate High Celestial Glass Overtones (only high 880/1174 Hz — completely clear of 120-700 Hz voice!)
shimmer_env = np.clip((t - s04_s) / 26.0, 0.0, 1.0) * silence_mask + s07_crest * 0.90
shimmer = (
    0.45 * np.sin(2 * np.pi * 587.33 * t)
    + 0.32 * np.sin(2 * np.pi * 880.00 * t)
    + 0.18 * np.sin(2 * np.pi * 1174.66 * t)
)
s08_glass = np.where(t >= s08_s, 0.52 * np.exp(-(t - s08_s) * 0.16), 0.0)
music += lowpass(shimmer, 2000.0, order=2) * (shimmer_env * 0.040 + s08_glass * 0.042)

# 4. Monumental Sustained D-Major Awe Chord Bloom at Observable Universe Reveal (1:53.4)
p0 = max(0, int((OBS_REVEAL_T - 0.03) * SR))
p_dur = min(N - p0, int(9.2 * SR))
if p_dur > 100:
    ttp = np.arange(p_dur) / SR
    swell = np.sin(np.pi * np.clip(ttp / 1.5, 0.0, 0.5)) ** 0.75 * np.exp(-np.maximum(0.0, ttp - 1.5) * 0.24)
    d_maj = (
        0.42 * np.sin(2 * np.pi * 73.42 * ttp)
        + 0.34 * np.sin(2 * np.pi * 146.83 * ttp)
        + 0.25 * np.sin(2 * np.pi * 220.00 * ttp)
        + 0.20 * np.sin(2 * np.pi * 293.66 * ttp)
        + 0.17 * np.sin(2 * np.pi * 369.99 * ttp)
        + 0.12 * np.sin(2 * np.pi * 440.00 * ttp)
    )
    music[p0 : p0 + p_dur] += lowpass(d_maj, 1550.0, order=2) * swell * 0.25

# 5. Sparse Transition Foley Locked Strictly to Scale Handoffs (never overlapping dialogue rapidly!)
sfx = np.zeros(N, dtype=np.float64)


def add_boom(ts, f0=78.0, f1=27.0, dur=2.6, amp=0.34):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 3.6)
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-tt * 1.65) * (1.0 - np.exp(-tt * 65.0))
    sfx[i0 : i0 + L] += np.sin(phase) * env * amp


def add_whoosh(ts, dur=1.45, amp=0.11):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    env = np.sin(np.pi * (tt / dur)) ** 1.8
    w = bandpass(rng.normal(0, 1, L), 140, 1100, order=2) * env
    sfx[i0 : i0 + L] += w * amp


def add_chime(ts, freq=1046.5, dur=1.35, amp=0.075):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    env = np.exp(-tt * 3.4) * (1.0 - np.exp(-tt * 200.0))
    sfx[i0 : i0 + L] += np.sin(2 * np.pi * freq * tt) * env * amp


# Strictly synced to exact visual reveals & shot boundaries
add_boom(0.06, 68, 25, 2.5, 0.24)
add_whoosh(s02_s - 0.55, 1.2, 0.10)
add_boom(s02_s + 0.05, 80, 27, 2.3, 0.30)  # Sun 109x reveal
add_whoosh(s03_s - 0.65, 1.3, 0.11)
add_boom(s03_s + 0.05, 74, 25, 2.6, 0.32)  # VY Canis Majoris 1,400x
add_chime(lines[8]["start"] + 0.15, 1318.5, 1.0, 0.065)
add_chime(lines[9]["start"] + 0.15, 987.77, 1.15, 0.065)
add_whoosh(s04_s - 0.65, 1.3, 0.11)
add_boom(s04_s + 0.05, 74, 25, 2.5, 0.32)  # Milky Way 100,000 ly
add_whoosh(s05_s - 0.65, 1.3, 0.12)
add_boom(s05_s + 0.05, 72, 24, 2.6, 0.34)  # IC 1101 4M ly
add_whoosh(s06_s - 0.65, 1.3, 0.12)
add_boom(s06_s + 0.05, 70, 24, 2.5, 0.32)  # Laniakea + Cosmic Web
add_chime(lines[16]["start"] + 0.35, 329.63, 1.8, 0.055)

# Dramatic Silence -> Morph Shockwave Reveal at 1:53.4 (s07_s)
add_whoosh(OBS_REVEAL_T - 0.15, 1.5, 0.09)
add_boom(OBS_REVEAL_T, 92, 24, 3.4, 0.44)
add_chime(OBS_REVEAL_T + 0.08, 1174.66, 2.4, 0.11)

# Reverent Closing Earth Dot Pullback
add_whoosh(s08_s - 0.25, 1.5, 0.09)
add_chime(lines[20]["start"] + 1.8, 880.0, 2.0, 0.07)

sfx *= silence_mask

ether = bandpass(rng.normal(0, 1, N), 160, 1100, order=1) * 0.0020 * silence_mask
music_total = music + sfx + ether

fade_in = np.minimum(1.0, t / 0.8)
fade_out = np.minimum(1.0, np.maximum(0.0, (TOTAL_DUR - t) / 2.2))
music_total *= fade_in * fade_out

# 6. Smooth Asymmetric Sidechain Envelope Follower (Attack 40ms, Slow Release 550ms)
# Prevents music from jumping loudly between spoken words or overlapping narration!
vo_rect = np.abs(vo_f)
atk = np.exp(-1.0 / (0.040 * SR))
rel = np.exp(-1.0 / (0.550 * SR))
env_fol = np.zeros(N, dtype=np.float64)
cur = 0.0
for i in range(N):
    x = vo_rect[i]
    c = atk if x > cur else rel
    cur = c * cur + (1.0 - c) * x
    env_fol[i] = cur

# Look-ahead shift by ~70ms so music ducks gently right BEFORE each syllable starts
shift_n = int(0.070 * SR)
env_lookahead = np.concatenate([env_fol[shift_n:], env_fol[-shift_n:]])
speech_gate = np.clip(env_lookahead * 5.2, 0.0, 1.0)

# Dynamic vocal-pocket EQ carve on music: warm sub (<180Hz) stays rich while mid frequencies step cleanly out of the narrator's way!
music_sub = lowpass(music_total, 175.0, order=2)
music_high = music_total - music_sub
duck_gain = 1.0 - 0.78 * speech_gate       # drops music mids down to 0.22x (-13 dB) cleanly behind voice
sub_duck  = 1.0 - 0.50 * speech_gate       # retains deep warm cosmic weight underneath without overlapping voice

music_sculpted = music_sub * sub_duck + music_high * duck_gain

final_mix = vo_f * 1.48 + music_sculpted * 0.68
peak_val = np.max(np.abs(final_mix))
if peak_val > 0.92:
    final_mix = final_mix * (0.92 / peak_val)

wavfile.write(RAW_MIX_PATH, SR, np.clip(final_mix * 32767.0, -32768, 32767).astype(np.int16))

cmd1 = [
    "ffmpeg", "-y", "-i", RAW_MIX_PATH,
    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
    "-f", "null", "NUL"
]
res1 = subprocess.run(cmd1, capture_output=True, text=True, check=True)
stderr = res1.stderr
m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.DOTALL)
stats = json.loads(m.group(0))

af2 = (
    f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
    f"measured_I={stats['input_i']}:"
    f"measured_TP={stats['input_tp']}:"
    f"measured_LRA={stats['input_lra']}:"
    f"measured_thresh={stats['input_thresh']}:"
    f"offset={stats['target_offset']}"
)
cmd2 = [
    "ffmpeg", "-y", "-i", RAW_MIX_PATH,
    "-af", af2, "-ar", "44100", "-ac", "2", "-b:a", "192k", MASTER_PATH
]
subprocess.run(cmd2, capture_output=True, text=True, check=True)
print("Slow synced cosmic soundtrack generated:", MASTER_PATH)
print(f"Pre-reveal silence: {SILENCE_START:.3f}s -> {SILENCE_END:.3f}s | Measured input_i:", stats["input_i"])
