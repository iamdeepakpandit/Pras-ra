import json
import math
import os
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.abspath(__file__))
BEATS_PATH = os.path.join(ROOT, "beats.json")
VO_PATH = os.path.join(ROOT, "assets", "audio", "vo.wav")
OUT_WAV = os.path.join(ROOT, "cache", "soundtrack_raw.wav")
OUT_MP3 = os.path.join(ROOT, "assets", "audio", "soundtrack_master.mp3")

SR = 44100


def lowpass_sos(cutoff, order=2):
    return butter(order, cutoff / (SR * 0.5), btype="low", output="sos")


def bandpass_sos(low, high, order=2):
    return butter(order, [low / (SR * 0.5), high / (SR * 0.5)], btype="band", output="sos")


def envelope_follower(sig, sr=SR, attack_s=0.02, release_s=0.32):
    abs_sig = np.abs(sig)
    att = math.exp(-1.0 / (sr * attack_s))
    rel = math.exp(-1.0 / (sr * release_s))
    env = np.zeros_like(abs_sig)
    cur = 0.0
    for i in range(len(abs_sig)):
        x = abs_sig[i]
        cur = att * cur + (1.0 - att) * x if x > cur else rel * cur + (1.0 - rel) * x
        env[i] = cur
    return env


def smoothstep(t, a, b):
    x = np.clip((t - a) / max(1e-6, b - a), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def add_cosmic_chime(buf_l, buf_r, time_s, freq, dur_s=2.8, amp=0.045, pan=0.0):
    i0 = int(time_s * SR)
    n = int(dur_s * SR)
    if i0 < 0 or i0 >= len(buf_l):
        return
    n = min(n, len(buf_l) - i0)
    tt = np.arange(n) / SR
    env = np.exp(-tt * (3.2 / dur_s)) * (1.0 - np.exp(-tt * 75.0))
    sig = (0.68 * np.sin(2 * np.pi * freq * tt) + 0.24 * np.sin(2 * np.pi * freq * 2.0 * tt) * np.exp(-tt * 2.2)) * env * amp
    buf_l[i0:i0 + n] += sig * math.sqrt(0.5 * (1.0 - pan))
    buf_r[i0:i0 + n] += sig * math.sqrt(0.5 * (1.0 + pan))


def add_ui_tick(buf_l, buf_r, time_s, freq=1850.0, amp=0.045, pan=0.0):
    """Crisp crystalline UI telemetry ping / counter tick."""
    i0 = int(time_s * SR)
    n = int(0.08 * SR)
    if i0 < 0 or i0 + n >= len(buf_l):
        return
    tt = np.arange(n) / SR
    env = np.exp(-tt * 55.0) * (1.0 - np.exp(-tt * 600.0))
    sig = (np.sin(2 * np.pi * freq * tt) + 0.35 * np.sin(2 * np.pi * freq * 1.5 * tt)) * env * amp
    buf_l[i0:i0 + n] += sig * math.sqrt(0.5 * (1.0 - pan))
    buf_r[i0:i0 + n] += sig * math.sqrt(0.5 * (1.0 + pan))


def add_portal_whoosh(buf_l, buf_r, time_s, amp=0.14, bright=True):
    pre_s, post_s = 0.75, 1.45
    i0 = int((time_s - pre_s) * SR)
    total_n = int((pre_s + post_s) * SR)
    if i0 < 0 or i0 + total_n >= len(buf_l):
        return
    tt = np.arange(total_n) / SR - pre_s
    rng = np.random.default_rng(int(time_s * 100) + 19)
    cutoff = 980.0 if bright else 480.0
    noise = sosfilt(lowpass_sos(cutoff, 2), rng.standard_normal(total_n))
    env = np.where(tt < 0, np.exp(tt * 3.1), np.exp(-tt * 3.5))
    sub = np.where(tt >= 0, np.sin(2 * np.pi * (64.0 * np.exp(-tt * 0.45) + 34.0) * tt) * np.exp(-tt * 2.6), 0.0)
    sig = (noise * env * 0.38 + sub * 0.82) * amp
    buf_l[i0:i0 + total_n] += sig * 0.96
    buf_r[i0:i0 + total_n] += sig * 0.96


def add_sky_and_reef_foley(buf_l, buf_r, s03_start, s03_end):
    """Add rushing stratospheric wind + rhythmic wing swells over islands, plunging into submerged bubbles."""
    plunge_t = s03_start + 7.95
    i0 = int(s03_start * SR)
    i1 = min(len(buf_l), int(s03_end * SR))
    if i1 <= i0:
        return
    n = i1 - i0
    tt = np.arange(n) / SR
    rng = np.random.default_rng(7703)

    # Airy canyon/island wind with wing-beat low-mid flutter (~2.4 Hz cadence)
    raw_wind_l = rng.standard_normal(n)
    raw_wind_r = rng.standard_normal(n)
    wind_l = sosfilt(bandpass_sos(240.0, 1450.0, 2), raw_wind_l)
    wind_r = sosfilt(bandpass_sos(260.0, 1520.0, 2), raw_wind_r)
    wing_mod = 0.72 + 0.28 * np.sin(2.0 * np.pi * 0.42 * tt)
    air_mask = smoothstep(tt, 0.2, 1.2) * (1.0 - smoothstep(tt, 7.6, 8.2))
    buf_l[i0:i1] += wind_l * wing_mod * air_mask * 0.036
    buf_r[i0:i1] += wind_r * wing_mod * air_mask * 0.036

    # Splash & muffled underwater current from plunge_t -> s03_end
    ip = int(plunge_t * SR)
    np_len = i1 - ip
    if np_len > 200:
        tp = np.arange(np_len) / SR
        splash = sosfilt(lowpass_sos(1350.0, 2), rng.standard_normal(np_len)) * np.exp(-tp * 2.4) * 0.14
        deep_bed = sosfilt(lowpass_sos(310.0, 2), rng.standard_normal(np_len)) * smoothstep(tp, 0.1, 0.7) * 0.065
        out_fade = 1.0 - smoothstep(tp, max(0.0, tp[-1] - 0.8), tp[-1])
        buf_l[ip:i1] += (splash + deep_bed) * out_fade
        buf_r[ip:i1] += (splash * 0.94 + deep_bed * 1.04) * out_fade

        # Crisp aquatic bubble bloops (upward FM droplets)
        for k in range(7):
            bt = plunge_t + 0.35 + k * 0.58
            ib = int(bt * SR)
            bl = int(0.16 * SR)
            if ib + bl < i1:
                tb = np.arange(bl) / SR
                f0 = 360.0 + (k % 3) * 140.0
                b_sig = np.sin(2 * np.pi * (f0 + 480.0 * tb) * tb) * np.exp(-tb * 24.0) * 0.034
                pan = -0.35 + 0.7 * ((k % 4) / 3.0)
                buf_l[ib:ib + bl] += b_sig * math.sqrt(0.5 * (1.0 - pan))
                buf_r[ib:ib + bl] += b_sig * math.sqrt(0.5 * (1.0 + pan))


def main():
    with open(BEATS_PATH, "r", encoding="utf-8") as f:
        beats = json.load(f)

    sr, vo_raw = wavfile.read(VO_PATH)
    vo_f = vo_raw.astype(np.float64) / 32768.0 if vo_raw.dtype == np.int16 else vo_raw.astype(np.float64)
    if vo_f.ndim > 1:
        vo_f = vo_f.mean(axis=1)

    n_samples = len(vo_f)
    total_s = n_samples / SR
    t = np.arange(n_samples) / SR
    shots = beats["shots"]

    music_l = np.zeros(n_samples, dtype=np.float64)
    music_r = np.zeros(n_samples, dtype=np.float64)

    # 1. Warm Orbital Sub-Bass (D2 73.4Hz -> F2 87.3Hz -> G2 98.0Hz -> D2 73.4Hz)
    w2 = smoothstep(t, shots["s02"]["start"], shots["s02"]["start"] + 2.0) * (1.0 - smoothstep(t, shots["s03"]["start"], shots["s03"]["start"] + 1.5))
    w3 = smoothstep(t, shots["s03"]["start"], shots["s03"]["start"] + 2.0) * (1.0 - smoothstep(t, shots["s04"]["start"], shots["s04"]["start"] + 1.8))
    f_root = 73.42 + 13.89 * w2 + 24.58 * w3

    ph = np.cumsum(2.0 * np.pi * f_root / SR)
    sub = np.cumsum(2.0 * np.pi * (f_root * 0.5) / SR)
    lfo = 0.5 + 0.5 * np.sin(2.0 * np.pi * 0.16 * t)
    bass = (0.55 * np.sin(ph) + 0.30 * np.sin(sub) + 0.12 * np.sin(ph * 1.5) * lfo)
    bass_lp = sosfilt(lowpass_sos(280.0, 2), bass) * 0.14

    env_master = smoothstep(t, 0.0, 0.85) * (1.0 - smoothstep(t, max(0.0, total_s - 1.8), total_s))
    music_l += bass_lp * env_master * 1.02
    music_r += bass_lp * env_master * 0.98

    # 2. Luminous Celestial Stereo Pad (Pensive Minor Hook -> Radiant Major Paradise in Acts 2-4)
    third = np.where(t < shots["s02"]["start"] - 1.0, 1.1892, 1.2599)
    pad_l = sosfilt(lowpass_sos(760.0, 2), 0.45 * np.sin(ph * 2.0 * 1.003) + 0.35 * np.sin(ph * 2.0 * third * 0.997) + 0.25 * np.sin(ph * 3.0 * 1.002)) * 0.084 * env_master
    pad_r = sosfilt(lowpass_sos(760.0, 2), 0.45 * np.sin(ph * 2.0 * 0.997) + 0.35 * np.sin(ph * 2.0 * third * 1.003) + 0.25 * np.sin(ph * 3.0 * 0.998)) * 0.084 * env_master
    music_l += pad_l
    music_r += pad_r

    # 3. Shimmering Felt-Piano / Glass Arpeggio Notes synced to Beat Phrases (D Lydian)
    notes = [293.66, 369.99, 440.00, 554.37, 659.25, 440.00, 587.33]
    bt = 0.35
    idx = 0
    while bt < total_s - 1.5:
        freq = notes[idx % len(notes)]
        pan = -0.35 + 0.70 * ((idx % 4) / 3.0)
        add_cosmic_chime(music_l, music_r, bt, freq, dur_s=2.4, amp=0.044, pan=pan)
        bt += 60.0 / 108.0 * 2.0
        idx += 1

    # 4. Crash-Zoom Drop, Portal Whooshes, Underwater Plunge & UI Telemetry Micro-Ticks
    add_portal_whoosh(music_l, music_r, 2.05, amp=0.14, bright=False)                     # Hook snap into Earth extremes
    add_portal_whoosh(music_l, music_r, shots["s01"]["start"] + 6.95, amp=0.11, bright=True) # Hestia hologram reveal
    add_portal_whoosh(music_l, music_r, shots["s02"]["start"], amp=0.15, bright=True)       # Dive into Orange K-Dwarf
    add_portal_whoosh(music_l, music_r, shots["s03"]["start"], amp=0.15, bright=True)       # Dive into Archipelago Canopy
    add_portal_whoosh(music_l, music_r, shots["s04"]["start"], amp=0.14, bright=False)      # Pull back to Skybridge

    # Telemetry clicks timed directly to animated HUD widgets & species counters
    for tc, fr, pn in [
        (2.45, 1650.0, -0.25), (2.75, 1900.0, 0.0), (3.05, 2200.0, 0.25),
        (shots["s02"]["start"] + 0.65, 1780.0, -0.2), (shots["s02"]["start"] + 6.50, 2050.0, 0.2),
        (shots["s03"]["start"] + 0.60, 1880.0, 0.0),
    ]:
        add_ui_tick(music_l, music_r, tc, freq=fr, amp=0.040, pan=pn)

    for k in range(7):
        add_ui_tick(music_l, music_r, shots["s04"]["start"] + 0.55 + k * 0.28, freq=1500.0 + k * 140.0, amp=0.032, pan=-0.3 + k * 0.1)

    add_sky_and_reef_foley(music_l, music_r, shots["s03"]["start"], shots["s03"]["end"])

    # Finale resonant chime
    add_cosmic_chime(music_l, music_r, beats["lines"][-1]["end"] - 0.15, 587.33, dur_s=3.4, amp=0.070, pan=-0.22)
    add_cosmic_chime(music_l, music_r, beats["lines"][-1]["end"] + 0.20, 440.00, dur_s=3.4, amp=0.060, pan=0.22)

    # 5. Dynamic Sidechain Ducking + Dynamic Vocal EQ Pocket (lets score swell naturally in pauses!)
    vo_env = envelope_follower(vo_f, SR, attack_s=0.018, release_s=0.30)
    vo_norm = np.clip(vo_env / 0.082, 0.0, 1.0)
    duck = 1.0 - 0.56 * vo_norm

    pocket_l = sosfilt(bandpass_sos(900.0, 4000.0, 2), music_l)
    pocket_r = sosfilt(bandpass_sos(900.0, 4000.0, 2), music_r)
    music_l -= pocket_l * (0.48 * vo_norm)
    music_r -= pocket_r * (0.48 * vo_norm)

    mix_l = vo_f * 1.12 + music_l * duck * 0.56
    mix_r = vo_f * 1.12 + music_r * duck * 0.56

    peak = max(1e-6, float(np.max(np.abs(np.stack([mix_l, mix_r])))))
    if peak > 0.92:
        mix_l *= 0.92 / peak
        mix_r *= 0.92 / peak

    pcm = np.clip(np.column_stack([mix_l, mix_r]) * 32767.0, -32768, 32767).astype(np.int16)
    wavfile.write(OUT_WAV, SR, pcm)

    p1 = subprocess.run(["ffmpeg", "-y", "-i", OUT_WAV, "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=8:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = p1.stderr[p1.stderr.rfind("{"):]
    st = json.loads(m[:m.rfind("}") + 1])
    af2 = f"loudnorm=I=-14.0:TP=-1.5:LRA=8:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true"
    subprocess.run(["ffmpeg", "-y", "-i", OUT_WAV, "-af", af2, "-ar", "44100", "-ac", "2", "-b:a", "192k", OUT_MP3], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Mastered {OUT_MP3} ({total_s:.2f}s) | Measured input_i={st['input_i']} LUFS -> -14.0 LUFS")


if __name__ == "__main__":
    main()
