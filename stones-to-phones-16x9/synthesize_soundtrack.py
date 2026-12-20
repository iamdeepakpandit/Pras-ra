import json
import math
import os
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, sosfilt

ROOT = os.path.dirname(os.path.abspath(__file__))
BEATS_PATH = os.path.join(ROOT, "beats.json")
VO_PATH = os.path.join(ROOT, "assets", "audio", "vo.wav")
OUT_WAV = os.path.join(ROOT, "cache", "soundtrack_raw.wav")
OUT_MP3 = os.path.join(ROOT, "assets", "audio", "soundtrack_master.mp3")

SR = 44100


def lowpass_sos(cutoff, order=3):
    return butter(order, cutoff / (SR * 0.5), btype="low", output="sos")


def bandpass_sos(low, high, order=2):
    return butter(order, [low / (SR * 0.5), high / (SR * 0.5)], btype="band", output="sos")


def envelope_follower(audio_mono, sr=SR, attack_s=0.025, release_s=0.35):
    abs_sig = np.abs(audio_mono)
    att = math.exp(-1.0 / (sr * attack_s))
    rel = math.exp(-1.0 / (sr * release_s))
    env = np.zeros_like(abs_sig)
    cur = 0.0
    for i in range(len(abs_sig)):
        x = abs_sig[i]
        if x > cur:
            cur = att * cur + (1.0 - att) * x
        else:
            cur = rel * cur + (1.0 - rel) * x
        env[i] = cur
    return env


def smoothstep(t, a, b):
    x = np.clip((t - a) / max(1e-6, b - a), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def add_bell(buf_l, buf_r, time_s, freq, dur_s=2.4, amp=0.06, pan=0.0):
    i0 = int(time_s * SR)
    n = int(dur_s * SR)
    if i0 >= len(buf_l) or i0 < 0:
        return
    n = min(n, len(buf_l) - i0)
    tt = np.arange(n) / SR
    env = np.exp(-tt * (3.6 / dur_s)) * (1.0 - np.exp(-tt * 90.0))
    sig = (
        0.65 * np.sin(2 * np.pi * freq * tt)
        + 0.25 * np.sin(2 * np.pi * freq * 2.0 * tt) * np.exp(-tt * 2.0)
        + 0.10 * np.sin(2 * np.pi * freq * 3.005 * tt) * np.exp(-tt * 4.0)
    ) * env * amp
    gl = math.sqrt(0.5 * (1.0 - pan))
    gr = math.sqrt(0.5 * (1.0 + pan))
    buf_l[i0:i0 + n] += sig * gl
    buf_r[i0:i0 + n] += sig * gr


def add_impact_whoosh(buf_l, buf_r, time_s, amp=0.14, bright=False):
    # Subtle cinematic riser into warm sub-boom at exact narrative transitions
    pre_s = 0.85
    post_s = 1.65
    i0 = int((time_s - pre_s) * SR)
    total_n = int((pre_s + post_s) * SR)
    if i0 < 0 or i0 + total_n >= len(buf_l):
        return
    tt = np.arange(total_n) / SR - pre_s
    rng = np.random.default_rng(int(time_s * 100) + 17)
    noise = rng.standard_normal(total_n)
    cutoff = 1100.0 if bright else 550.0
    whoosh_bed = sosfilt(lowpass_sos(cutoff, 2), noise)
    riser_env = np.where(tt < 0, np.exp(tt * 3.2), np.exp(-tt * 4.5))
    sub_boom = np.where(
        tt >= 0,
        np.sin(2 * np.pi * (58.0 * np.exp(-tt * 0.45) + 32.0) * tt) * np.exp(-tt * 2.8),
        0.0,
    )
    sig = (whoosh_bed * riser_env * 0.35 + sub_boom * 0.85) * amp
    buf_l[i0:i0 + total_n] += sig * 0.96
    buf_r[i0:i0 + total_n] += sig * 0.96


def add_spark_tick(buf_l, buf_r, time_s, amp=0.035, pan=0.0, freq=1800.0):
    i0 = int(time_s * SR)
    n = int(0.09 * SR)
    if i0 < 0 or i0 + n >= len(buf_l):
        return
    tt = np.arange(n) / SR
    rng = np.random.default_rng(int(time_s * 1000) + 5)
    sig = (np.sin(2 * np.pi * freq * tt) * 0.4 + rng.standard_normal(n) * 0.25) * np.exp(-tt * 75.0) * amp
    gl = math.sqrt(0.5 * (1.0 - pan))
    gr = math.sqrt(0.5 * (1.0 + pan))
    buf_l[i0:i0 + n] += sig * gl
    buf_r[i0:i0 + n] += sig * gr


def main():
    with open(BEATS_PATH, "r", encoding="utf-8") as f:
        beats = json.load(f)

    vo_sr, vo_raw = wavfile.read(VO_PATH)
    if vo_raw.dtype == np.int16:
        vo_f = vo_raw.astype(np.float64) / 32768.0
    else:
        vo_f = vo_raw.astype(np.float64)
    if vo_f.ndim > 1:
        vo_f = vo_f.mean(axis=1)

    total_s = beats["total_duration"]
    n_samples = len(vo_f)
    t = np.arange(n_samples) / SR

    shots = beats["shots"]
    s1 = shots["s01"]
    s2 = shots["s02"]
    s3 = shots["s03"]
    s4 = shots["s04"]
    s5 = shots["s05"]

    rng = np.random.default_rng(42)
    music_l = np.zeros(n_samples, dtype=np.float64)
    music_r = np.zeros(n_samples, dtype=np.float64)

    # 1. Dark Obsidian Sub-Bass & Bowed Industrial Cello Tension (D1/D2 -> Bb1 -> C#2/F -> A1 -> D2)
    root_freq = np.full(n_samples, 65.41)  # C2 / D2 dark thriller pedal (65.41 Hz C2)
    w2 = smoothstep(t, s2["start"] - 0.4, s2["start"] + 1.8) * (1.0 - smoothstep(t, s3["start"] - 0.4, s3["start"] + 1.0))
    w3 = smoothstep(t, s3["start"] - 0.4, s3["start"] + 1.2) * (1.0 - smoothstep(t, s4["start"] - 0.4, s4["start"] + 1.0))
    w4a = smoothstep(t, s4["start"] - 0.4, s4["start"] + 2.0) * (1.0 - smoothstep(t, s4["start"] + 22.0, s4["start"] + 26.0))
    w4b = smoothstep(t, s4["start"] + 22.0, s4["start"] + 26.0) * (1.0 - smoothstep(t, s5["start"] - 0.5, s5["start"] + 1.5))
    root_freq = root_freq * (1.0 - w2 * 0.056)  # C2 -> B1 dark chromatic drop for Fire/Metal
    root_freq = np.where(w3 > 0.05, 58.27, root_freq)  # Bb1 gritty industrial tension
    root_freq = np.where(w4a > 0.05, 55.0 + 6.7 * (1.0 - w4a), root_freq)  # A1 ominous vacuum chamber
    root_freq = np.where(w4b > 0.05, 49.0 + 6.0 * (1.0 - w4b), root_freq)  # G1 (49Hz) deep plasma dread

    phase = np.cumsum(2.0 * np.pi * root_freq / SR)
    phase_sub = np.cumsum(2.0 * np.pi * (root_freq * 0.5) / SR)
    lfo1 = 0.5 + 0.5 * np.sin(2.0 * np.pi * 0.11 * t)
    lfo2 = 0.5 + 0.5 * np.sin(2.0 * np.pi * 0.17 * t + 1.4)

    # Slight harmonic grit on the dark bowed cello drone
    drone_raw = (
        0.54 * np.sin(phase)
        + 0.34 * np.sin(phase_sub)
        + 0.18 * np.tanh(2.1 * np.sin(phase * 1.5 + 0.25 * np.sin(2 * np.pi * 0.28 * t)))
        + 0.10 * np.sin(phase * 2.0 + 0.4 * lfo1)
    )
    drone_filtered = sosfilt(lowpass_sos(275.0, 2), drone_raw) * (0.14 + 0.05 * lfo2)

    # Intensity curve (tense atmospheric open -> gritty industrial climb -> plasma climax -> haunting fade)
    intensity = (
        0.74
        + 0.16 * smoothstep(t, s2["start"], s2["start"] + 4.0)
        + 0.20 * smoothstep(t, s3["start"], s3["start"] + 5.0)
        + 0.34 * smoothstep(t, s4["start"] + 4.0, s4["start"] + 25.0)
        - 0.36 * smoothstep(t, s5["start"] + 7.0, total_s - 0.5)
    )
    fade_in = smoothstep(t, 0.0, 1.4)
    fade_out = 1.0 - smoothstep(t, max(0.0, total_s - 2.8), total_s)
    env_master = fade_in * fade_out * intensity

    music_l += drone_filtered * env_master * 1.03
    music_r += drone_filtered * env_master * 0.97

    # 2. Dark Phrygian/Minor Suspended Tension Pad (minor 2nd / minor 3rd edge, Major/Open 5th on Act 5 payoff)
    third_ratio = np.where(t < s4["start"], 1.1892, np.where(t < s5["start"], 1.0595, 1.4983))
    pad_l = (
        0.48 * np.sin(np.cumsum(2 * np.pi * (root_freq * 2.0 * 1.003) / SR))
        + 0.32 * np.sin(np.cumsum(2 * np.pi * (root_freq * 2.0 * third_ratio * 0.997) / SR))
        + 0.26 * np.sin(np.cumsum(2 * np.pi * (root_freq * 3.0 * 1.002) / SR))
    )
    pad_r = (
        0.48 * np.sin(np.cumsum(2 * np.pi * (root_freq * 2.0 * 0.997) / SR))
        + 0.32 * np.sin(np.cumsum(2 * np.pi * (root_freq * 2.0 * third_ratio * 1.003) / SR))
        + 0.26 * np.sin(np.cumsum(2 * np.pi * (root_freq * 3.0 * 0.998) / SR))
    )
    pad_l = sosfilt(lowpass_sos(520.0, 2), pad_l) * 0.072 * env_master
    pad_r = sosfilt(lowpass_sos(520.0, 2), pad_r) * 0.072 * env_master
    music_l += pad_l
    music_r += pad_r

    # 3. Edgy Thriller Heartbeat Pulse & Industrial Precision Ticks (116 BPM across Acts 1.5 -> 5)
    beat_dt = 60.0 / 116.0
    bt = 6.5
    idx_b = 0
    while bt < s5["start"] + 10.0:
        if bt < s3["start"]:
            # Subtle tense sub-thump every 2 beats + dark flint/metallic micro-tick
            if idx_b % 2 == 0:
                add_spark_tick(music_l, music_r, bt, amp=0.028, pan=0.0, freq=62.0)
            if idx_b % 4 == 2:
                add_spark_tick(music_l, music_r, bt, amp=0.014, pan=-0.22, freq=1780.0)
        elif bt < s4["start"]:
            # Act 3: crisp dark logic relay pulse
            pan = -0.26 if (idx_b % 2 == 0) else 0.26
            if idx_b % 2 == 0:
                add_spark_tick(music_l, music_r, bt, amp=0.036, pan=0.0, freq=68.0)
            add_spark_tick(music_l, music_r, bt, amp=0.018, pan=pan, freq=1520 if (idx_b % 4 == 0) else 940)
        elif bt < s5["start"]:
            # Act 4: intense EUV vacuum turbine pulse
            pan = -0.32 if (idx_b % 2 == 0) else 0.32
            add_spark_tick(music_l, music_r, bt, amp=0.044 if (idx_b % 2 == 0) else 0.022, pan=0.0, freq=56.0)
            add_spark_tick(music_l, music_r, bt, amp=0.024, pan=pan, freq=2240 if (idx_b % 4 == 0) else 1280)
        else:
            # Act 5 closing slow pulse
            if idx_b % 2 == 0:
                add_spark_tick(music_l, music_r, bt, amp=0.026, pan=0.0, freq=65.4)
        bt += beat_dt
        idx_b += 1

    # 4. Dark Metallic Sonar & Sparse Cinematic Chimes
    notes_dark = [261.63, 293.66, 311.13, 392.00, 466.16]  # C4, D4, Eb4, G4, Bb4
    notes_wake = [261.63, 329.63, 392.00, 493.88, 523.25]  # C4, E4, G4, B4, C5
    for i, line in enumerate(beats["lines"]):
        pan = -0.35 + 0.70 * ((i * 3) % 5) / 4.0
        if line["shot"] == "s05":
            freq = notes_wake[i % len(notes_wake)]
            add_bell(music_l, music_r, line["start"], freq, dur_s=3.4, amp=0.048, pan=pan)
            if i == len(beats["lines"]) - 1:
                add_bell(music_l, music_r, line["end"] - 0.15, 523.25, dur_s=4.5, amp=0.062, pan=-0.22)
                add_bell(music_l, music_r, line["end"] + 0.28, 392.00, dur_s=4.5, amp=0.052, pan=0.22)
        elif i % 2 == 1:
            freq = notes_dark[i % len(notes_dark)]
            add_bell(music_l, music_r, line["start"] + 0.04, freq, dur_s=2.6, amp=0.032, pan=pan)

    # 5. Act Transition Risers, Sub-Drops & Foley Punches
    add_impact_whoosh(music_l, music_r, 0.35, amp=0.14, bright=False)
    add_impact_whoosh(music_l, music_r, s2["start"], amp=0.16, bright=False)
    add_impact_whoosh(music_l, music_r, s3["start"], amp=0.17, bright=True)
    add_impact_whoosh(music_l, music_r, s4["start"], amp=0.20, bright=True)
    for line in beats["lines"]:
        if "blast falling droplets" in line["text"].lower():
            add_impact_whoosh(music_l, music_r, line["start"] + 1.8, amp=0.25, bright=True)
        if "cracked one stone" in line["text"].lower():
            add_spark_tick(music_l, music_r, line["start"] + 1.4, amp=0.08, pan=-0.15, freq=2600)
        if "glass vacuum tubes" in line["text"].lower():
            add_spark_tick(music_l, music_r, line["start"] + 1.6, amp=0.05, pan=0.2, freq=3200)
    add_impact_whoosh(music_l, music_r, s5["start"], amp=0.16, bright=False)

    # 6. Carve Wide Vocal Pocket (900 Hz - 4.2 kHz) so British Narration Cuts Through Effortlessly
    pocket = sosfilt(bandpass_sos(900.0, 4200.0, 2), 0.5 * (music_l + music_r))
    music_l -= pocket * 0.48
    music_r -= pocket * 0.48

    # 7. Tight Asymmetric Sidechain Ducking + LOWER Subtle Background Volume (0.42x bed)
    vo_env = envelope_follower(vo_f, SR, attack_s=0.020, release_s=0.34)
    vo_norm = np.clip(vo_env / 0.085, 0.0, 1.0)
    duck_gain = 1.0 - 0.64 * vo_norm

    # 8. Sum Crisp Centered Voice (1.08x) + Low-Level Edgy Thriller Score (0.42x)
    mix_l = vo_f * 1.08 + music_l * duck_gain * 0.42
    mix_r = vo_f * 1.08 + music_r * duck_gain * 0.42

    # Soft peak-safety before 2-pass loudnorm
    peak = max(1e-6, float(np.max(np.abs(np.stack([mix_l, mix_r])))))
    if peak > 0.92:
        mix_l *= 0.92 / peak
        mix_r *= 0.92 / peak

    stereo = np.column_stack([mix_l, mix_r])
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    wavfile.write(OUT_WAV, SR, pcm)

    # Two-pass EBU R128 normalization -> -14.0 LUFS / -1.5 dBTP
    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", OUT_WAV,
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=9:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True)
    m = p1.stderr[p1.stderr.rfind("{"):]
    stats = json.loads(m[:m.rfind("}") + 1])

    af2 = (
        f"loudnorm=I=-14.0:TP=-1.5:LRA=9:"
        f"measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", OUT_WAV, "-af", af2,
        "-c:a", "libmp3lame", "-b:a", "256k", OUT_MP3
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"Mastered {OUT_MP3} ({total_s:.2f}s) | Measured input_i={stats['input_i']} LUFS -> -14.0 LUFS", flush=True)


if __name__ == "__main__":
    main()
