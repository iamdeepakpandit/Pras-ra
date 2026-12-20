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

# Keep vo.wav 100% untouched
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

# 1. Story-Arc Harmonic Score (70 BPM, chapter-specific progressions matching emotional tone)
BEAT_SEC = 60.0 / 70.0
BAR_SEC = BEAT_SEC * 4.0

# Act harmonic palettes:
# Opening Void / Fermi: lonely Dm9 -> Am7 -> Bbmaj7 -> Csus4
DARK_CHORDS = [
    (73.42, 146.83, 220.00, 329.63),  # Dm9
    (55.00, 110.00, 164.81, 261.63),  # Am7
    (58.27, 116.54, 174.61, 220.00),  # Bbmaj7
    (65.41, 130.81, 196.00, 293.66),  # Csus2
]
# Scientists Discovery Lift (s03): Fmaj7 -> Dm7 -> Bbmaj7 -> C
WONDER_CHORDS = [
    (87.31, 130.81, 174.61, 261.63),
    (73.42, 146.83, 220.00, 261.63),
    (58.27, 116.54, 174.61, 293.66),
    (65.41, 130.81, 196.00, 261.63),
]
# Tension & Dark Forest (s04-s06): brooding D pedal + minor second tension
TENSION_CHORDS = [
    (73.42, 110.00, 146.83, 233.08),  # Dm(b6)
    (69.30, 110.00, 146.83, 220.00),
    (65.41, 98.00,  146.83, 233.08),
    (58.27, 110.00, 146.83, 220.00),
]
# Twist & Finale Epiphany (s07-s08): luminous Dmaj9 -> Bm7 -> Gmaj9 -> A6
HOPE_CHORDS = [
    (73.42, 146.83, 220.00, 277.18),  # Dmaj7
    (61.74, 123.47, 185.00, 293.66),  # Bm7
    (49.00, 98.00,  146.83, 246.94),  # Gmaj7
    (55.00, 110.00, 164.81, 277.18),  # A6
]

music = np.zeros(N, dtype=np.float64)
bar_idx = (t / BAR_SEC).astype(int)
bar_pos = (t % BAR_SEC) / BAR_SEC
bar_env = np.sin(np.pi * np.clip(bar_pos, 0, 1)) ** 0.30

def render_act_pad(t_start, t_end, chords, gain=1.0):
    act_mask = (t >= t_start) & (t < t_end)
    if not np.any(act_mask):
        return
    # Crossfade edges gently (0.6s overlap taper)
    fade = np.minimum(
        np.clip((t[act_mask] - t_start) / 0.65, 0.0, 1.0),
        np.clip((t_end - t[act_mask]) / 0.65, 0.0, 1.0)
    )
    for ci, ch in enumerate(chords):
        cm = act_mask & ((bar_idx % len(chords)) == ci)
        if not np.any(cm):
            continue
        tm = t[cm]
        # Recompute subfade matching cm indices
        sub_fade = np.minimum(
            np.clip((tm - t_start) / 0.65, 0.0, 1.0),
            np.clip((t_end - tm) / 0.65, 0.0, 1.0)
        )
        layer = (
            0.50 * np.sin(2 * np.pi * ch[0] * tm)
            + 0.28 * np.sin(2 * np.pi * ch[1] * tm + 0.3)
            + 0.16 * np.sin(2 * np.pi * ch[2] * tm + 1.1)
            + 0.11 * np.sin(2 * np.pi * ch[3] * tm + 1.9)
            + 0.13 * np.sin(2 * np.pi * (ch[0] * 1.0025) * tm)
        )
        music[cm] += layer * bar_env[cm] * sub_fade * gain

render_act_pad(0.0, s03_s + 0.4, DARK_CHORDS, 1.0)
render_act_pad(s03_s - 0.3, s04_s + 0.3, WONDER_CHORDS, 1.05)
render_act_pad(s04_s - 0.3, s07_s + 0.3, TENSION_CHORDS, 1.08)
render_act_pad(s07_s - 0.3, TOTAL_DUR + 0.1, HOPE_CHORDS, 1.15)

music = lowpass(music, 540.0, order=2) * 0.25

# Story-synced musical drops: "Instead... dead silence." (end of s02) and Dark Forest predator silence
dead_silence_t = lines[4]["end"] - 1.1
forest_drop_t = shots["s06"]["end"] - 2.3
for mute_start, mute_end in [(dead_silence_t, s03_s), (forest_drop_t, s07_s)]:
    m_mask = (t >= mute_start) & (t <= mute_end)
    if np.any(m_mask):
        edge = np.sin(np.pi * np.clip((t[m_mask] - mute_start) / max(0.1, mute_end - mute_start), 0, 1))
        music[m_mask] *= (1.0 - 0.80 * edge)

# 2. Story-Synced Piano / Celestial Bell Arpeggios
rng = np.random.default_rng(42)
D_MINOR_SCALE = [293.66, 329.63, 349.23, 440.00, 523.25, 587.33]
D_MAJOR_SCALE = [293.66, 329.63, 369.99, 440.00, 493.88, 587.33, 659.25]

bell_track = np.zeros(N, dtype=np.float64)
step_sec = BEAT_SEC * 0.5  # eighth-note resolution for gentle flowing arpeggios
num_steps = int(TOTAL_DUR / step_sec)

for k in range(num_steps):
    ts = k * step_sec
    # Drop arpeggios cleanly into silence for dramatic stops
    if (dead_silence_t <= ts <= s03_s) or (s06_s + 2.2 <= ts <= s07_s - 0.3):
        continue
    # Dense hopeful shimmer during exoplanets (s02 line 3) and final twist (s07-s08); sparse elsewhere
    in_exo = (lines[3]["start"] <= ts <= lines[3]["end"])
    in_finale = (ts >= s07_s)
    if not in_exo and not in_finale and (k % 2 == 1):
        continue
    if k % 4 == 3 and not in_finale:
        continue

    scale = D_MAJOR_SCALE if in_finale else D_MINOR_SCALE
    freq = scale[(k * 3 + 1) % len(scale)]
    if ts >= s08_s + 5.0:
        freq = 293.66 if (k % 2 == 0) else 440.00

    i0 = int(ts * SR)
    dur = 2.6 if in_finale else 2.0
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        continue
    tt = np.arange(L) / SR
    env = np.exp(-tt * 2.1) * (1.0 - np.exp(-tt * 85.0))
    tone = (
        0.74 * np.sin(2 * np.pi * freq * tt)
        + 0.20 * np.sin(2 * np.pi * freq * 2.0 * tt) * np.exp(-tt * 4.2)
        + 0.06 * np.sin(2 * np.pi * freq * 3.0 * tt) * np.exp(-tt * 7.8)
    )
    amp = 0.14 if (in_finale or in_exo) else 0.11
    bell_track[i0 : i0 + L] += tone * env * amp

music += bell_track

# 3. Hypnotic Heartbeat Pulse Driving Investigative Momentum (Fermi -> Dark Forest)
pulse_track = np.zeros(N, dtype=np.float64)
for k in range(int(TOTAL_DUR / BEAT_SEC)):
    ts = k * BEAT_SEC
    # Quarter pulse during Fermi/Great Filter/Dark Forest tension; half-pulse in Scientists/Distance; off in Silence/Closing
    if ts < s02_s or ts >= s07_s:
        continue
    if dead_silence_t <= ts <= s03_s:
        continue
    if ts >= forest_drop_t:
        continue
    in_high_tension = (lines[9]["start"] <= ts <= s05_s) or (s06_s <= ts < forest_drop_t)
    if not in_high_tension and (k % 2 == 1):
        continue

    i0 = int(ts * SR)
    L = min(N - i0, int(0.32 * SR))
    if L <= 10:
        continue
    tt = np.arange(L) / SR
    f_sweep = 64.0 * np.exp(-tt * 8.0) + 33.0
    phase = 2 * np.pi * np.cumsum(f_sweep) / SR
    env = np.exp(-tt * 10.0) * (1.0 - np.exp(-tt * 120.0))
    pulse_track[i0 : i0 + L] += np.sin(phase) * env * (0.20 if in_high_tension else 0.15)

music += pulse_track

# 4. Precision Cinema Foley Anchored Directly to Story Events
sfx = np.zeros(N, dtype=np.float64)

def add_boom(ts, f0=82.0, f1=29.0, dur=1.9, amp=0.38):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 4.5)
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-tt * 2.1) * (1.0 - np.exp(-tt * 75.0))
    sfx[i0 : i0 + L] += np.sin(phase) * env * amp

def add_sonar(ts, freq=1046.5, dur=0.85, amp=0.13):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    env = np.exp(-tt * 5.2) * (1.0 - np.exp(-tt * 240.0))
    sfx[i0 : i0 + L] += np.sin(2 * np.pi * freq * tt) * env * amp

def add_archival_tick(ts, amp=0.15):
    i0 = int(ts * SR)
    L = min(N - i0, int(0.045 * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    noise = rng.normal(0, 1, L)
    click = bandpass(noise, 1300, 4600, order=2) * np.exp(-tt * 95.0)
    sfx[i0 : i0 + L] += click * amp

def add_radio_static(ts, dur=2.2, amp=0.08):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    noise = rng.normal(0, 1, L)
    band = bandpass(noise, 850, 3200, order=2)
    env = np.sin(np.pi * tt / dur) ** 0.85
    sfx[i0 : i0 + L] += band * env * amp

def add_riser(ts, dur=2.2, amp=0.16):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    prog = tt / dur
    noise = rng.normal(0, 1, L)
    sweep = bandpass(noise, 320, 2600, order=2) * (prog ** 2.1) * np.exp(-np.where(prog > 0.96, 40.0, 0.0))
    sfx[i0 : i0 + L] += sweep * amp

add_boom(0.05, 88, 30, 2.2, 0.34)
add_boom(s02_s, 76, 32, 1.5, 0.28)
for off in [0.22, 0.56, 0.88]:
    add_archival_tick(s02_s + off, 0.16)

l3_s, l3_d = lines[3]["start"], lines[3]["duration"]
for frac in [0.18, 0.42, 0.66, 0.88]:
    add_sonar(l3_s + l3_d * frac, 987.77, 0.72, 0.10)

for li in [5, 6, 7]:
    add_archival_tick(lines[li]["start"] + 0.08, 0.16)
add_radio_static(lines[7]["start"] + 0.5, 2.4, 0.08)

add_archival_tick(s04_s + 0.1, 0.15)
add_riser(lines[9]["start"] - 1.6, 1.6, 0.14)
add_boom(lines[9]["start"] + 0.25, 86, 27, 1.9, 0.38)

add_sonar(s05_s + 0.5, 783.99, 0.95, 0.11)
add_sonar(lines[12]["start"] + 0.4, 659.25, 0.95, 0.10)

add_boom(s06_s, 74, 25, 2.3, 0.40)
add_sonar(lines[14]["start"] + 1.0, 1174.66, 0.50, 0.12)
add_boom(forest_drop_t + 0.15, 110, 28, 1.1, 0.35) # Silence kill impact

add_riser(s07_s - 1.2, 1.2, 0.13)
add_radio_static(s07_s + 0.15, 2.6, 0.10)
add_boom(s08_s, 70, 31, 2.6, 0.28)

ether = bandpass(rng.normal(0, 1, N), 240, 1750, order=1) * 0.0038
music_total = music + sfx + ether

fade_in = np.minimum(1.0, t / 0.75)
fade_out = np.minimum(1.0, np.maximum(0.0, (TOTAL_DUR - t) / 1.8))
music_total *= fade_in * fade_out

# Clean dynamic vocal ducking preserving exact vo.wav clarity
vo_abs = np.abs(vo_f)
win = int(0.22 * SR)
kernel = np.ones(win) / win
vo_env = np.convolve(vo_abs, kernel, mode="same")
duck = 1.0 - np.clip(vo_env * 2.5, 0.0, 0.48)

final_mix = vo_f * 1.22 + music_total * duck * 0.86
peak = np.max(np.abs(final_mix))
if peak > 0.92:
    final_mix = final_mix * (0.92 / peak)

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
print("Story-synced master audio generated:", MASTER_PATH, "Duration:", TOTAL_DUR)
print("Measured input_i:", stats["input_i"], "target offset:", stats["target_offset"])
