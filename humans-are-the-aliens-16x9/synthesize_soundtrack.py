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
s07_s = shots["s07"]["start"]
PEAK_T = lines[21]["start"] + 0.35  # "Are we the aliens?" peak

# Low, continuously rising intensity curve peaking sharply at "Are we the aliens?"
rise_prog = np.clip(t / PEAK_T, 0.0, 1.0)
ambient_intensity = 0.36 + 0.72 * (rise_prog ** 1.35)
# Emotional crest envelope right around PEAK_T (125.6s)
crest = np.exp(-((t - PEAK_T) ** 2) / (2 * 2.3 ** 2))
ambient_intensity += 0.52 * crest
# Gentle tail taper after the closing question
after_peak = np.clip((t - (PEAK_T + 1.8)) / max(1.0, TOTAL_DUR - PEAK_T - 1.8), 0.0, 1.0)
ambient_intensity *= (1.0 - 0.38 * (after_peak ** 1.2))

# 1. Warm Rising Ambient Harmonic Pad (68 BPM slow drift)
BEAT_SEC = 60.0 / 68.0
BAR_SEC = BEAT_SEC * 4.0
bar_idx = (t / BAR_SEC).astype(int)
bar_pos = (t % BAR_SEC) / BAR_SEC
bar_env = np.sin(np.pi * np.clip(bar_pos, 0, 1)) ** 0.25

# Key of C# minor -> E major resolution at the peak ("Are we the aliens?")
# Low ambient voicing with warm octave + fifths
VOID_CHORDS = [
    (69.30, 103.83, 138.59, 207.65),   # C#m (deep, sparse)
    (65.41, 98.00,  146.83, 196.00),   # C/G suspended chill
    (61.74, 92.50,  138.59, 185.00),   # Bsus4
    (55.00, 82.41,  123.47, 164.81),   # Amaj9
]
DISCOVERY_CHORDS = [
    (69.30, 138.59, 164.81, 207.65),   # C#m7
    (55.00, 110.00, 164.81, 246.94),   # Amaj9
    (82.41, 123.47, 164.81, 246.94),   # Esus2
    (61.74, 123.47, 185.00, 277.18),   # B6
]
EVIDENCE_CHORDS = [
    (69.30, 103.83, 164.81, 246.94),   # C#m9
    (55.00, 110.00, 138.59, 207.65),   # Amaj7
    (73.42, 110.00, 164.81, 220.00),   # Dmaj9/F# wonder
    (61.74, 123.47, 164.81, 246.94),   # E/B driving tension
]
CLIMAX_CHORDS = [
    (82.41, 164.81, 207.65, 329.63),   # E major wide cosmic bloom
    (55.00, 110.00, 164.81, 277.18),   # Amaj7 lift
    (69.30, 138.59, 207.65, 329.63),   # C#m7
    (82.41, 123.47, 164.81, 246.94),   # E resolving
]

pad = np.zeros(N, dtype=np.float64)

def add_pad(t_start, t_end, chords, gain=1.0, detune=1.0024):
    act_mask = (t >= t_start) & (t < t_end)
    if not np.any(act_mask):
        return
    for ci, ch in enumerate(chords):
        cm = act_mask & ((bar_idx % len(chords)) == ci)
        if not np.any(cm):
            continue
        tm = t[cm]
        sub_fade = np.minimum(
            np.clip((tm - t_start) / 0.85, 0.0, 1.0),
            np.clip((t_end - tm) / 0.85, 0.0, 1.0)
        )
        layer = (
            0.48 * np.sin(2 * np.pi * ch[0] * tm)
            + 0.28 * np.sin(2 * np.pi * ch[1] * tm + 0.4)
            + 0.16 * np.sin(2 * np.pi * ch[2] * tm + 1.1)
            + 0.10 * np.sin(2 * np.pi * ch[3] * tm + 1.8)
            + 0.14 * np.sin(2 * np.pi * (ch[0] * detune) * tm)
            + 0.09 * np.sin(2 * np.pi * (ch[2] * 0.998) * tm)
        )
        pad[cm] += layer * bar_env[cm] * sub_fade * gain

add_pad(0.0, s03_s + 0.5, VOID_CHORDS, 0.95)
add_pad(s03_s - 0.4, s04_s + 0.5, DISCOVERY_CHORDS, 1.0)
add_pad(s04_s - 0.4, s06_s + 0.5, EVIDENCE_CHORDS, 1.05)
add_pad(s06_s - 0.4, TOTAL_DUR + 0.1, CLIMAX_CHORDS, 1.25)

# Sub-bass drone pedal in C# (34.65 Hz) swelling smoothly up to the peak
sub_pedal = (
    0.55 * np.sin(2 * np.pi * 34.65 * t)
    + 0.35 * np.sin(2 * np.pi * 69.30 * t + 0.2)
) * np.clip(t / 3.0, 0.0, 1.0)

# Lowpass sweeps slightly wider as intensity rises so the music progressively "opens up"
pad_low = lowpass(pad, 430.0, order=2) * 0.22
pad_mid = lowpass(pad, 1050.0, order=2) * 0.16 * (rise_prog ** 1.6 + 0.9 * crest)
music = (pad_low + pad_mid + sub_pedal * 0.095) * ambient_intensity

# 2. Gentle Rising Celestial Piano / Glass Harmonic Notes
rng = np.random.default_rng(77)
C_SHARP_MIN = [277.18, 311.13, 329.63, 415.30, 493.88, 554.37]
E_MAJ_PEAK  = [329.63, 415.30, 493.88, 554.37, 659.25, 830.61]

bell_track = np.zeros(N, dtype=np.float64)
step_sec = BEAT_SEC * 0.5
for k in range(int(TOTAL_DUR / step_sec)):
    ts = k * step_sec
    # Very sparse in s01 black void, steady in s02-s05, dense radiant peak in s06-s07
    if ts < s02_s and k % 4 != 0:
        continue
    if s02_s <= ts < s06_s and k % 2 == 1:
        continue
    in_peak = (ts >= s06_s)
    scale = E_MAJ_PEAK if ts >= s07_s - 2.0 else C_SHARP_MIN
    freq = scale[(k * 5 + 1) % len(scale)]
    if ts >= PEAK_T:
        freq = [329.63, 415.30, 493.88, 659.25][k % 4]

    i0 = int(ts * SR)
    dur = 2.8 if in_peak else 1.9
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        continue
    tt = np.arange(L) / SR
    env = np.exp(-tt * (1.7 if in_peak else 2.4)) * (1.0 - np.exp(-tt * 70.0))
    tone = (
        0.78 * np.sin(2 * np.pi * freq * tt)
        + 0.16 * np.sin(2 * np.pi * freq * 2.0 * tt) * np.exp(-tt * 4.5)
        + 0.06 * np.sin(2 * np.pi * freq * 3.0 * tt) * np.exp(-tt * 7.5)
    )
    local_int = 0.055 + 0.085 * np.clip(ts / PEAK_T, 0.0, 1.0)
    if abs(ts - PEAK_T) < 3.0:
        local_int *= 1.35
    bell_track[i0 : i0 + L] += tone * env * local_int

music += bell_track

# 3. Subtle Organic Pulse (enters gently at s02, builds slowly toward peak, drops after peak)
pulse_track = np.zeros(N, dtype=np.float64)
for k in range(int(TOTAL_DUR / BEAT_SEC)):
    ts = k * BEAT_SEC
    if ts < s02_s or ts > PEAK_T + 1.0:
        continue
    # Half notes early, quarter notes from Evidence onward
    if ts < s04_s and (k % 2 == 1):
        continue
    i0 = int(ts * SR)
    L = min(N - i0, int(0.30 * SR))
    if L <= 10:
        continue
    tt = np.arange(L) / SR
    f_sweep = 62.0 * np.exp(-tt * 9.0) + 34.0
    phase = 2 * np.pi * np.cumsum(f_sweep) / SR
    env = np.exp(-tt * 10.5) * (1.0 - np.exp(-tt * 120.0))
    gain = 0.08 + 0.12 * np.clip((ts - s02_s) / (PEAK_T - s02_s), 0.0, 1.0)
    pulse_track[i0 : i0 + L] += np.sin(phase) * env * gain

music += pulse_track

# 4. Sustained Peak Chord Bloom right at "Are we the aliens?" (PEAK_T)
peak_chord_t = max(0.0, PEAK_T - 0.65)
p0 = int(peak_chord_t * SR)
p_dur = min(N - p0, int(6.5 * SR))
if p_dur > 100:
    ttp = np.arange(p_dur) / SR
    # Smooth theatrical swell peaking at ~0.8s into this chord (aligned cleanly to "Are we the aliens?")
    swell = np.sin(np.pi * np.clip(ttp / 2.2, 0.0, 0.5)) ** 1.4 * np.exp(-np.maximum(0.0, ttp - 1.2) * 0.48)
    e_maj = (
        0.40 * np.sin(2 * np.pi * 82.41 * ttp)
        + 0.30 * np.sin(2 * np.pi * 164.81 * ttp)
        + 0.24 * np.sin(2 * np.pi * 207.65 * ttp)
        + 0.20 * np.sin(2 * np.pi * 246.94 * ttp)
        + 0.16 * np.sin(2 * np.pi * 329.63 * ttp)
        + 0.12 * np.sin(2 * np.pi * 415.30 * ttp)
        + 0.09 * np.sin(2 * np.pi * 165.40 * ttp)  # lush stereo-pad chorus shimmer
    )
    music[p0 : p0 + p_dur] += lowpass(e_maj, 1400.0, order=2) * swell * 0.24

# 5. Precision Story Foley Anchored to Script Cues
sfx = np.zeros(N, dtype=np.float64)

def add_boom(ts, f0=86.0, f1=30.0, dur=2.0, amp=0.34):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 4.5)
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-tt * 2.1) * (1.0 - np.exp(-tt * 75.0))
    sfx[i0 : i0 + L] += np.sin(phase) * env * amp

def add_sonar(ts, freq=987.77, dur=0.95, amp=0.11):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    env = np.exp(-tt * 4.5) * (1.0 - np.exp(-tt * 220.0))
    sfx[i0 : i0 + L] += np.sin(2 * np.pi * freq * tt) * env * amp

def add_tick(ts, amp=0.14):
    i0 = int(ts * SR)
    L = min(N - i0, int(0.045 * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    click = bandpass(rng.normal(0, 1, L), 1300, 4600, order=2) * np.exp(-tt * 95.0)
    sfx[i0 : i0 + L] += click * amp

def add_riser(ts, dur=2.0, amp=0.16):
    i0 = int(ts * SR)
    L = min(N - i0, int(dur * SR))
    if L <= 10:
        return
    tt = np.arange(L) / SR
    prog = tt / dur
    sweep = bandpass(rng.normal(0, 1, L), 280, 2600, order=2) * (prog ** 2.2) * np.exp(-np.where(prog > 0.96, 40.0, 0.0))
    sfx[i0 : i0 + L] += sweep * amp

# s01: drifting glowing rock sub-impact on start + reveal on "...are us?"
add_boom(0.08, 74, 28, 2.4, 0.30)
add_sonar(lines[1]["end"] - 0.5, 659.25, 1.2, 0.11)

# s02: accretion rumble + meteor impact mid-line 3 + cellular chime on line 4
add_boom(s02_s, 78, 32, 1.8, 0.25)
meteor_hit_t = lines[3]["start"] + 4.3  # "...and landed here billions of years ago"
add_riser(meteor_hit_t - 1.4, 1.4, 0.14)
add_boom(meteor_hit_t, 95, 27, 2.2, 0.40)
add_sonar(lines[4]["start"] + 0.4, 830.61, 1.2, 0.11)

# s03: archival portrait clicks for Arrhenius, Hoyle+Wickramasinghe, Francis Crick
for li in [5, 6, 7]:
    add_tick(lines[li]["start"] + 0.06, 0.15)
add_tick(lines[6]["start"] + 2.1, 0.13)

# s04: Murchison meteor (line 9), OSIRIS-REx Bennu (line 11), Hayabusa2 Ryugu (line 13), raining down (line 14)
add_boom(lines[9]["start"] + 1.8, 92, 28, 2.0, 0.36)
add_sonar(lines[11]["start"] + 0.4, 1046.5, 0.85, 0.11)
add_tick(lines[11]["start"] + 0.08, 0.14)
add_sonar(lines[13]["start"] + 0.4, 1174.66, 0.85, 0.11)
add_tick(lines[13]["start"] + 0.08, 0.14)
add_sonar(lines[14]["start"] + 1.2, 830.61, 1.3, 0.10)

# s05: Tardigrades vacuum exposure
add_riser(s05_s, 1.5, 0.11)
add_boom(lines[16]["start"] + 3.2, 72, 29, 1.8, 0.28)
add_sonar(lines[17]["end"] - 0.8, 987.77, 1.0, 0.10)

# s06 -> s07: long rising breath leading directly into "Are we the aliens?" peak
add_boom(s06_s, 70, 30, 1.8, 0.26)
add_riser(PEAK_T - 2.4, 2.4, 0.21)
add_boom(PEAK_T - 0.05, 88, 28, 2.8, 0.42)
add_sonar(PEAK_T + 0.05, 1318.51, 2.2, 0.15)  # E6 shimmer harmonic on peak

ether = bandpass(rng.normal(0, 1, N), 220, 1650, order=1) * 0.0032
music_total = music + sfx + ether

fade_in = np.minimum(1.0, t / 0.65)
fade_out = np.minimum(1.0, np.maximum(0.0, (TOTAL_DUR - t) / 1.9))
music_total *= fade_in * fade_out

# Clean vocal ducking preserving crystal-clear voiceover narration
vo_abs = np.abs(vo_f)
win = int(0.16 * SR)
vo_env = np.convolve(vo_abs, np.ones(win) / win, mode="same")
# Lighter ducking during the closing peak breath, deeper clarity ducking while words are spoken
peak_duck_relief = 1.0 - 0.30 * crest
duck = 1.0 - np.clip(vo_env * 3.1, 0.0, 0.56) * peak_duck_relief

final_mix = vo_f * 1.42 + music_total * duck * 0.72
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
print("Rising panspermia master audio generated:", MASTER_PATH, "Duration:", TOTAL_DUR)
print("Peak timestamp:", PEAK_T, "| Measured input_i:", stats["input_i"], "target offset:", stats["target_offset"])
