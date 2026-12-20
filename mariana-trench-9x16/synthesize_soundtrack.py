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


def add_sonar_ping(buf_l, buf_r, time_s, freq=1480.0, amp=0.05, pan=0.0, echoes=3):
    for e in range(echoes):
        t0 = time_s + e * 0.42
        i0 = int(t0 * SR)
        dur = 1.15
        n = int(dur * SR)
        if i0 < 0 or i0 >= len(buf_l):
            continue
        n = min(n, len(buf_l) - i0)
        tt = np.arange(n) / SR
        env = np.exp(-tt * 4.5) * (1.0 - np.exp(-tt * 140.0))
        sig = (np.sin(2 * np.pi * freq * tt) + 0.22 * np.sin(2 * np.pi * freq * 1.5 * tt)) * env * amp * (0.48 ** e)
        p_e = pan * (0.6 if e % 2 == 0 else -0.8)
        buf_l[i0:i0 + n] += sig * math.sqrt(0.5 * (1.0 - p_e))
        buf_r[i0:i0 + n] += sig * math.sqrt(0.5 * (1.0 + p_e))


def add_water_plunge(buf_l, buf_r, time_s, amp=0.14):
    pre_s, post_s = 0.7, 1.4
    i0 = int((time_s - pre_s) * SR)
    total_n = int((pre_s + post_s) * SR)
    if i0 < 0 or i0 + total_n >= len(buf_l):
        return
    tt = np.arange(total_n) / SR - pre_s
    rng = np.random.default_rng(int(time_s * 100) + 11)
    noise = sosfilt(lowpass_sos(420.0, 2), rng.standard_normal(total_n))
    env = np.where(tt < 0, np.exp(tt * 3.4), np.exp(-tt * 3.6))
    sub = np.where(tt >= 0, np.sin(2 * np.pi * (54.0 * np.exp(-tt * 0.5) + 30.0) * tt) * np.exp(-tt * 2.4), 0.0)
    sig = (noise * env * 0.42 + sub * 0.85) * amp
    buf_l[i0:i0 + total_n] += sig * 0.96
    buf_r[i0:i0 + total_n] += sig * 0.96


def add_metal_groan(buf_l, buf_r, time_s, amp=0.11):
    i0 = int(time_s * SR)
    n = int(1.8 * SR)
    if i0 < 0 or i0 + n >= len(buf_l):
        return
    tt = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(tt / 1.8, 0, 1)) ** 1.3
    fm = np.sin(2 * np.pi * (82.0 - 16.0 * tt) * tt + 2.4 * np.sin(2 * np.pi * 138.0 * tt))
    groan = sosfilt(bandpass_sos(65.0, 620.0, 2), fm) * env * amp
    # Crunch transient at center
    crunch_i = int((time_s + 0.35) * SR)
    cn = int(0.18 * SR)
    if crunch_i + cn < len(buf_l):
        rng = np.random.default_rng(77)
        ct = np.arange(cn) / SR
        c_sig = sosfilt(lowpass_sos(1400, 2), rng.standard_normal(cn)) * np.exp(-ct * 26.0) * (amp * 0.9)
        buf_l[crunch_i:crunch_i + cn] += c_sig
        buf_r[crunch_i:crunch_i + cn] += c_sig
    buf_l[i0:i0 + n] += groan * 0.95
    buf_r[i0:i0 + n] += groan * 0.95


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

    # 1. Descending Abyssal Sub-Bass Pedal (E1/E2 82.4Hz -> D2 73.4Hz -> C2 65.4Hz -> B1 61.7Hz)
    f_root = (
        82.41
        - 8.99 * smoothstep(t, shots["s02"]["start"], shots["s02"]["start"] + 2.5)
        - 8.00 * smoothstep(t, shots["s03"]["start"], shots["s03"]["start"] + 3.0)
        - 3.67 * smoothstep(t, shots["s04"]["start"], shots["s04"]["start"] + 2.5)
    )
    ph = np.cumsum(2.0 * np.pi * f_root / SR)
    sub = np.cumsum(2.0 * np.pi * (f_root * 0.5) / SR)
    lfo = 0.5 + 0.5 * np.sin(2.0 * np.pi * 0.14 * t)
    drone = 0.54 * np.sin(ph) + 0.34 * np.sin(sub) + 0.14 * np.tanh(1.8 * np.sin(ph * 1.5 + 0.2 * lfo))
    drone_lp = sosfilt(lowpass_sos(240.0, 2), drone) * 0.16

    env_master = smoothstep(t, 0.0, 0.8) * (1.0 - smoothstep(t, max(0.0, total_s - 1.6), total_s))
    music_l += drone_lp * env_master * 1.03
    music_r += drone_lp * env_master * 0.97

    # 2. Cold Hydrophone Pad (Eerie Minor Tension -> Wide Open 5th Payoff)
    third = np.where(t < shots["s04"]["start"], 1.1892, 1.4983)
    pad_l = sosfilt(lowpass_sos(520.0, 2), 0.45 * np.sin(ph * 2.0 * 1.003) + 0.35 * np.sin(ph * 2.0 * third * 0.997)) * 0.075 * env_master
    pad_r = sosfilt(lowpass_sos(520.0, 2), 0.45 * np.sin(ph * 2.0 * 0.997) + 0.35 * np.sin(ph * 2.0 * third * 1.003)) * 0.075 * env_master
    music_l += pad_l
    music_r += pad_r

    # 3. 118 BPM Deep-Sea Pulse Ticks & Underwater Water Swell
    bt = 2.0
    beat_dt = 60.0 / 118.0
    idx = 0
    while bt < total_s - 1.2:
        add_sonar_ping(music_l, music_r, bt, freq=88.0, amp=0.032 if idx % 2 == 0 else 0.018, pan=0.0, echoes=1)
        bt += beat_dt
        idx += 1

    # 4. Iconic Hydrophone Sonar Pings & Physical Scene Transitions
    add_water_plunge(music_l, music_r, 0.20, amp=0.15)
    add_water_plunge(music_l, music_r, shots["s02"]["start"], amp=0.17)
    for ln in beats["lines"]:
        if "cars" in ln["text"].lower():
            add_metal_groan(music_l, music_r, ln["start"] + (ln["duration"] * 0.55), amp=0.14)
        if "matsya" in ln["text"].lower():
            add_sonar_ping(music_l, music_r, ln["start"] + 0.2, freq=1180.0, amp=0.055, pan=0.25, echoes=2)
    add_sonar_ping(music_l, music_r, shots["s03"]["start"] + 0.3, freq=1420.0, amp=0.060, pan=-0.25, echoes=3)
    add_water_plunge(music_l, music_r, shots["s04"]["start"], amp=0.15)
    add_sonar_ping(music_l, music_r, beats["lines"][-1]["start"] + 0.1, freq=1568.0, amp=0.068, pan=0.0, echoes=3)

    # 5. Vocal Pocket Carve + Asymmetric Ducking
    pocket = sosfilt(bandpass_sos(900.0, 4100.0, 2), 0.5 * (music_l + music_r))
    music_l -= pocket * 0.45
    music_r -= pocket * 0.45

    vo_env = envelope_follower(vo_f, SR, attack_s=0.018, release_s=0.30)
    vo_norm = np.clip(vo_env / 0.085, 0.0, 1.0)
    duck = 1.0 - 0.62 * vo_norm

    mix_l = vo_f * 1.10 + music_l * duck * 0.48
    mix_r = vo_f * 1.10 + music_r * duck * 0.48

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
