#!/usr/bin/env python3
"""Synthesize cinematic multi-layered soundtrack + foley + VO mix for Earth-Mars Collision (16:9).

Reads:
  - beats.json
  - assets/audio/vo.wav

Outputs:
  - assets/audio/soundtrack_master.mp3 (normalized to -14.0 LUFS, -1.5 dBTP via 2-pass FFmpeg loudnorm)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt

ROOT = Path(__file__).resolve().parent
BEATS_PATH = ROOT / "beats.json"
VO_PATH = ROOT / "assets" / "audio" / "vo.wav"
CACHE_DIR = ROOT / "cache"
PRE_WAV_PATH = CACHE_DIR / "soundtrack_pre.wav"
OUT_MP3_PATH = ROOT / "assets" / "audio" / "soundtrack_master.mp3"

SR = 44100
TARGET_LUFS = -14.0
TARGET_TP = -1.65
TARGET_LRA = 11.0


def db_to_lin(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def load_wav_mono(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width: {sw}")
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data, sr


def write_wav_stereo_float32(path: Path, stereo: np.ndarray, sr: int = SR) -> None:
    """Write 24-bit PCM stereo WAV (universal for FFmpeg loudnorm)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(stereo, -1.0, 1.0)
    # 24-bit integer PCM for clean headroom and zero quantization noise
    scaled = np.round(clipped * 8388607.0).astype(np.int32)
    b = scaled.tobytes()
    # Pack lower 3 bytes of little-endian int32 per sample
    arr_u8 = np.frombuffer(b, dtype=np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(3)
        wf.setframerate(sr)
        wf.writeframes(arr_u8)


def sos_filter(sig: np.ndarray, cutoff, btype: str, order: int = 4, zero_phase: bool = False) -> np.ndarray:
    nyq = 0.5 * SR
    if isinstance(cutoff, (tuple, list)):
        wn = [max(1e-4, min(0.999, c / nyq)) for c in cutoff]
    else:
        wn = max(1e-4, min(0.999, float(cutoff) / nyq))
    sos = butter(order, wn, btype=btype, output="sos")
    if zero_phase and sig.shape[0] > 32:
        return sosfiltfilt(sos, sig, axis=0)
    return sosfilt(sos, sig, axis=0)


def pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Deterministic Voss-McCartney-style filtered pink noise."""
    white = rng.standard_normal(n)
    # 1/f spectral shaping via cascaded IIR approximation
    b_sos = butter(1, 20.0 / (0.5 * SR), btype="high", output="sos")
    # Spectral FFT shaping for exact -3 dB/oct pink slope
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    scale = np.ones_like(freqs)
    nz = freqs > 15.0
    scale[nz] = 1.0 / np.sqrt(freqs[nz] / 100.0)
    scale[~nz] = 1.0 / np.sqrt(15.0 / 100.0)
    out = np.fft.irfft(spec * scale, n=n)
    out = sosfilt(b_sos, out)
    std = np.std(out) + 1e-9
    return out / std


def place(buf: np.ndarray, start_s: float, sig: np.ndarray, gain: float = 1.0, pan: float = 0.0) -> None:
    """Place mono or stereo signal onto stereo buffer at start_s with constant-power panning."""
    idx0 = int(round(start_s * SR))
    if sig.ndim == 1:
        theta = (np.clip(pan, -1.0, 1.0) + 1.0) * 0.25 * np.pi
        gl = np.cos(theta) * gain
        gr = np.sin(theta) * gain
        s_stereo = np.column_stack((sig * gl, sig * gr))
    else:
        s_stereo = sig * gain

    n = s_stereo.shape[0]
    src_start = 0
    if idx0 < 0:
        src_start = -idx0
        idx0 = 0
    if idx0 >= buf.shape[0] or src_start >= n:
        return
    copy_len = min(n - src_start, buf.shape[0] - idx0)
    if copy_len > 0:
        buf[idx0 : idx0 + copy_len] += s_stereo[src_start : src_start + copy_len]


def env_fade(n: int, fade_in_s: float = 0.05, fade_out_s: float = 0.05) -> np.ndarray:
    env = np.ones(n, dtype=np.float64)
    fi = min(n, int(round(fade_in_s * SR)))
    fo = min(n, int(round(fade_out_s * SR)))
    if fi > 0:
        env[:fi] *= 0.5 * (1.0 - np.cos(np.pi * np.arange(fi) / fi))
    if fo > 0:
        env[-fo:] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(fo) / fo))
    return env


def add_ui_tick(buf: np.ndarray, t_s: float, freq: float = 1920.0, db: float = -20.0, pan: float = 0.0) -> None:
    """Crisp crystalline UI telemetry chime (~1700-2200 Hz) for number_cues timestamps."""
    dur = 0.19
    n = int(round(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    att = np.minimum(1.0, t / 0.0022)
    # Dual crystalline partials + ultra-clean micro-click attack
    p1 = np.sin(2.0 * np.pi * freq * t) * np.exp(-t / 0.048)
    p2 = 0.35 * np.sin(2.0 * np.pi * (freq * 1.5) * t) * np.exp(-t / 0.032)
    p3 = 0.18 * np.sin(2.0 * np.pi * (freq * 2.0) * t) * np.exp(-t / 0.022)
    sig = att * (p1 + p2 + p3)
    sig /= np.max(np.abs(sig)) + 1e-9
    place(buf, t_s, sig, gain=db_to_lin(db), pan=pan)


def synth_sub_slam(
    rng: np.random.Generator,
    dur_s: float = 3.2,
    f_start: float = 105.0,
    f_end: float = 27.0,
    brass_chord: tuple[float, ...] = (36.71, 55.0, 73.42, 87.31),
    tail_s: float = 2.6,
) -> np.ndarray:
    """Massive stereo orchestral + sub-bass impact slam."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR

    # Exponential pitch-drop sub boom
    freq_inst = f_end + (f_start - f_end) * np.exp(-t / 0.095)
    phase = 2.0 * np.pi * np.cumsum(freq_inst) / SR
    sub = np.sin(phase) * np.exp(-t / (tail_s * 0.55))
    sub += 0.32 * np.sin(2.0 * phase) * np.exp(-t / 0.35)
    sub *= np.minimum(1.0, t / 0.004)

    # Low-mid punch transient + stereo shockwave crack
    noise = pink_noise(n, rng)
    crack_l = sos_filter(pink_noise(n, rng), (180.0, 4200.0), "band") * np.exp(-t / 0.075)
    crack_r = sos_filter(pink_noise(n, rng), (180.0, 4200.0), "band") * np.exp(-t / 0.078)
    boom_l = sos_filter(noise, 240.0, "low") * np.exp(-t / (tail_s * 0.65))
    boom_r = sos_filter(pink_noise(n, rng), 240.0, "low") * np.exp(-t / (tail_s * 0.65))

    # Dark orchestral brass/low-strings impact chord
    orch_l = np.zeros(n, dtype=np.float64)
    orch_r = np.zeros(n, dtype=np.float64)
    for idx, f in enumerate(brass_chord):
        det = 1.0 + (idx - 1.5) * 0.0022
        saw = (2.0 * ((t * f * det) % 1.0) - 1.0)
        saw_b = (2.0 * ((t * f * (2.0 - det)) % 1.0) - 1.0)
        orch_l += 0.25 * saw
        orch_r += 0.25 * saw_b
    orch_l = sos_filter(orch_l, 520.0, "low") * np.exp(-t / (tail_s * 0.72)) * np.minimum(1.0, t / 0.015)
    orch_r = sos_filter(orch_r, 520.0, "low") * np.exp(-t / (tail_s * 0.72)) * np.minimum(1.0, t / 0.015)

    left = 0.72 * sub + 0.36 * boom_l + 0.35 * crack_l + 0.34 * orch_l
    right = 0.72 * sub + 0.36 * boom_r + 0.35 * crack_r + 0.34 * orch_r
    out = np.column_stack((left, right)) * env_fade(n, 0.002, 0.25)[:, None]
    out /= np.max(np.abs(out)) + 1e-9
    return out


def synth_whoosh(rng: np.random.Generator, dur_s: float = 1.5, f_low: float = 180.0, f_high: float = 2800.0) -> np.ndarray:
    """Stereo sweeping atmospheric whoosh."""
    n = int(round(dur_s * SR))
    t = np.linspace(0.0, 1.0, n)
    env = np.sin(np.pi * t) ** 1.6
    wl = pink_noise(n, rng)
    wr = pink_noise(n, rng)
    # Sweep via crossfade between 3 frequency bands for smooth dynamic sweep
    lo_l, lo_r = sos_filter(wl, f_low * 1.5, "low"), sos_filter(wr, f_low * 1.5, "low")
    mid_l, mid_r = sos_filter(wl, (f_low, f_high * 0.5), "band"), sos_filter(wr, (f_low, f_high * 0.5), "band")
    hi_l, hi_r = sos_filter(wl, (f_high * 0.4, f_high), "band"), sos_filter(wr, (f_high * 0.4, f_high), "band")
    w_mid = np.sin(np.pi * t)
    w_hi = np.sin(np.pi * np.clip((t - 0.15) / 0.75, 0.0, 1.0)) ** 1.4
    w_lo = 1.0 - 0.5 * w_mid
    left = (w_lo * lo_l + 1.2 * w_mid * mid_l + 0.85 * w_hi * hi_l) * env
    right = (w_lo * lo_r + 1.2 * w_mid * mid_r + 0.85 * w_hi * hi_r) * env
    out = np.column_stack((left, right))
    out /= np.max(np.abs(out)) + 1e-9
    return out


def synth_riser(rng: np.random.Generator, dur_s: float = 5.0, f_start: float = 120.0, f_end: float = 960.0) -> np.ndarray:
    """Eerie high-tension pitch-rising synth + airy noise riser."""
    n = int(round(dur_s * SR))
    u = np.linspace(0.0, 1.0, n)
    freq = f_start * (f_end / f_start) ** (u ** 1.35)
    ph1 = 2.0 * np.pi * np.cumsum(freq * 0.997) / SR
    ph2 = 2.0 * np.pi * np.cumsum(freq * 1.003) / SR
    ph3 = 2.0 * np.pi * np.cumsum(freq * 1.498) / SR  # eerie fifth
    tone_l = 0.55 * np.sin(ph1) + 0.30 * np.sin(2.0 * ph1) + 0.25 * np.sin(ph3)
    tone_r = 0.55 * np.sin(ph2) + 0.30 * np.sin(2.0 * ph2) + 0.25 * np.sin(ph3)

    air_l = sos_filter(pink_noise(n, rng), (450.0, 5200.0), "band")
    air_r = sos_filter(pink_noise(n, rng), (450.0, 5200.0), "band")
    env = (u ** 2.1) * env_fade(n, 0.12, 0.025)
    left = (0.65 * tone_l + 0.45 * air_l) * env
    right = (0.65 * tone_r + 0.45 * air_r) * env
    out = np.column_stack((left, right))
    out /= np.max(np.abs(out)) + 1e-9
    return out


def synth_felt_piano(freq: float, dur_s: float = 3.4) -> np.ndarray:
    """Soft, intimate felt-piano note with warm low-passed hammer transient."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    att = np.minimum(1.0, t / 0.016)
    # Warm slightly detuned double-string fundamental + muted 2nd/3rd harmonics
    s1 = np.sin(2.0 * np.pi * freq * t) + 0.92 * np.sin(2.0 * np.pi * (freq * 1.0012) * t)
    s2 = 0.22 * np.sin(2.0 * np.pi * (2.0 * freq) * t) * np.exp(-t / 0.7)
    s3 = 0.05 * np.sin(2.0 * np.pi * (3.0 * freq) * t) * np.exp(-t / 0.3)
    decay = np.exp(-t / 1.35)
    sig = att * decay * (s1 + s2 + s3) * env_fade(n, 0.005, 0.25)
    sig = sos_filter(sig, 1800.0, "low")
    sig /= np.max(np.abs(sig)) + 1e-9
    return sig


def synth_pad_chord(
    freqs: list[float],
    dur_s: float,
    fade_in_s: float = 1.2,
    fade_out_s: float = 1.2,
    lpf_hz: float = 1100.0,
) -> np.ndarray:
    """Warm stereo detuned ensemble pad."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    for i, f in enumerate(freqs):
        # Smooth triangle/sine rich pad
        det = 0.0028 if i % 2 == 0 else -0.0024
        ph_l = 2.0 * np.pi * f * (1.0 - det) * t + 0.7 * i
        ph_r = 2.0 * np.pi * f * (1.0 + det) * t + 1.3 * i
        w_l = np.sin(ph_l) + 0.35 * np.sin(2.0 * ph_l) + 0.14 * np.sin(3.0 * ph_l)
        w_r = np.sin(ph_r) + 0.35 * np.sin(2.0 * ph_r) + 0.14 * np.sin(3.0 * ph_r)
        left += w_l
        right += w_r
    out = np.column_stack((left, right))
    out = sos_filter(out, lpf_hz, "low")
    out *= env_fade(n, fade_in_s, fade_out_s)[:, None]
    out /= np.max(np.abs(out)) + 1e-9
    return out


def compute_vo_envelope(vo: np.ndarray) -> np.ndarray:
    """Compute normalized [0..1] speech envelope with 12ms attack and 220ms release."""
    abs_vo = np.abs(vo)
    att_coeff = np.exp(-1.0 / (0.012 * SR))
    rel_coeff = np.exp(-1.0 / (0.220 * SR))
    env = np.zeros_like(abs_vo)
    cur = 0.0
    for i, x in enumerate(abs_vo):
        if x > cur:
            cur = att_coeff * cur + (1.0 - att_coeff) * x
        else:
            cur = rel_coeff * cur + (1.0 - rel_coeff) * x
        env[i] = cur
    ref = np.percentile(env, 99.5) + 1e-9
    return np.clip(env / ref, 0.0, 1.0)


def build_soundtrack(beats: dict, vo: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Build music_bus and sfx_bus matching all 7 scenes and number_cues."""
    n_total = len(vo)
    music = np.zeros((n_total, 2), dtype=np.float64)
    sfx = np.zeros((n_total, 2), dtype=np.float64)

    # ------------------------------------------------------------------
    # SCENE 1 (0.0 -> 11.844s): Cosmic space drone + ticking + 11.15s SLAM
    # ------------------------------------------------------------------
    s1_dur = 12.6
    n1 = int(round(s1_dur * SR))
    t1 = np.arange(n1, dtype=np.float64) / SR
    # D1 (36.71 Hz) + A1 (55.0 Hz) + D2 (73.42 Hz) eerie space drone
    drone_l = (
        0.55 * np.sin(2.0 * np.pi * 36.71 * t1)
        + 0.35 * np.sin(2.0 * np.pi * 54.92 * t1)
        + 0.25 * np.sin(2.0 * np.pi * 73.42 * t1)
        + 0.14 * np.sin(2.0 * np.pi * 110.0 * t1) * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.14 * t1))
    )
    drone_r = (
        0.55 * np.sin(2.0 * np.pi * 36.71 * t1 + 0.2)
        + 0.35 * np.sin(2.0 * np.pi * 55.08 * t1)
        + 0.25 * np.sin(2.0 * np.pi * 73.55 * t1)
        + 0.14 * np.sin(2.0 * np.pi * 110.2 * t1) * (0.5 + 0.5 * np.cos(2.0 * np.pi * 0.14 * t1))
    )
    space_air_l = sos_filter(pink_noise(n1, rng), (180.0, 950.0), "band")
    space_air_r = sos_filter(pink_noise(n1, rng), (180.0, 950.0), "band")
    s1_bed = np.column_stack((drone_l + 0.22 * space_air_l, drone_r + 0.22 * space_air_r))
    s1_bed *= env_fade(n1, 0.35, 1.4)[:, None]
    place(music, 0.0, s1_bed, gain=0.34)

    # Gentle ticking tension (0.5s -> 10.95s)
    tick_t = 0.5
    while tick_t <= 10.95:
        step = 0.5 if tick_t < 6.0 else 0.25
        tn = int(round(0.045 * SR))
        tt = np.arange(tn, dtype=np.float64) / SR
        tick_sig = (np.sin(2.0 * np.pi * 1180.0 * tt) + 0.4 * np.sin(2.0 * np.pi * 2460.0 * tt)) * np.exp(-tt / 0.008)
        tick_sig += 0.25 * sos_filter(pink_noise(tn, rng), 1800.0, "high") * np.exp(-tt / 0.004)
        lvl = 0.075 if tick_t < 6.0 else 0.095 + 0.03 * ((tick_t - 6.0) / 5.0)
        place(sfx, tick_t, tick_sig, gain=lvl, pan=0.15 if int(round(tick_t * 4)) % 2 else -0.15)
        tick_t += step

    # Pre-slam suction riser (10.15 -> 11.15s) + BIG SLAM BOOM at 11.15s
    place(sfx, 10.15, synth_riser(rng, dur_s=1.0, f_start=140.0, f_end=640.0), gain=0.28)
    s1_slam = synth_sub_slam(rng, dur_s=2.6, f_start=98.0, f_end=28.0, brass_chord=(36.71, 55.0, 73.42, 87.31), tail_s=1.8)
    place(sfx, 11.15, s1_slam, gain=0.92)

    # ------------------------------------------------------------------
    # SCENE 2 (11.844 -> 32.523s): Meteor whoosh, curiosity pulse, UI chimes
    # ------------------------------------------------------------------
    # Chicxulub meteor whoosh near 12.1s
    place(sfx, 11.95, synth_whoosh(rng, dur_s=1.55, f_low=150.0, f_high=3200.0), gain=0.46)
    place(sfx, 12.55, synth_sub_slam(rng, dur_s=1.6, f_start=72.0, f_end=30.0, brass_chord=(36.71, 55.0), tail_s=1.0), gain=0.38)

    # Kinetic curiosity synth pulse (120 BPM = 0.5s beat, 8th-note 0.25s groove, 13.0 -> 32.5s)
    arp_notes = [146.83, 220.0, 174.61, 261.63, 146.83, 220.0, 196.0, 164.81]  # D3 A3 F3 C4 D3 A3 G3 E3
    t_cur = 13.0
    step_idx = 0
    while t_cur < 32.4:
        freq = arp_notes[step_idx % len(arp_notes)]
        pn = int(round(0.24 * SR))
        pt = np.arange(pn, dtype=np.float64) / SR
        att = np.minimum(1.0, pt / 0.005)
        pluck = (np.sin(2.0 * np.pi * freq * pt) + 0.45 * np.sin(2.0 * np.pi * (2.0 * freq) * pt) * np.exp(-pt / 0.06))
        pluck *= att * np.exp(-pt / 0.11)
        # Subtle D2 sub anchor on downbeats
        if step_idx % 4 == 0:
            pluck += 0.55 * np.sin(2.0 * np.pi * 73.42 * pt) * att * np.exp(-pt / 0.18)
        pan = -0.22 if step_idx % 2 == 0 else 0.22
        fade_in_mult = min(1.0, (t_cur - 13.0) / 1.5)
        place(music, t_cur, pluck, gain=0.22 * fade_in_mult, pan=pan)
        t_cur += 0.25
        step_idx += 1

    # Soft harmonic curiosity pad under Scene 2
    s2_pad = synth_pad_chord([73.42, 146.83, 220.0, 261.63], dur_s=20.0, fade_in_s=1.8, fade_out_s=1.8, lpf_hz=850.0)
    place(music, 12.6, s2_pad, gain=0.18)

    # ------------------------------------------------------------------
    # SCENE 3 (32.523 -> 65.701s): Rising tension pad + 42.0s deep bass throb
    # ------------------------------------------------------------------
    # Progressive tension string/synth swells from 32.5 -> 65.7s
    s3_pad_a = synth_pad_chord([73.42, 110.0, 146.83, 174.61], dur_s=16.5, fade_in_s=1.6, fade_out_s=3.5, lpf_hz=720.0)
    place(music, 32.3, s3_pad_a, gain=0.24)
    # Rising dissonance & brightness in second half (45.0 -> 65.8s)
    s3_pad_b = synth_pad_chord([73.42, 116.54, 155.56, 207.65, 277.18], dur_s=22.0, fade_in_s=3.0, fade_out_s=1.5, lpf_hz=1350.0)
    place(music, 44.5, s3_pad_b, gain=0.28)
    # Slow tension riser across Scene 3 approach
    place(music, 48.0, synth_riser(rng, dur_s=17.8, f_start=95.0, f_end=420.0), gain=0.19)

    # Ominous deep bass throb starting around 42.0s -> 65.7s
    throb_t = 42.0
    while throb_t < 65.65:
        progress = (throb_t - 42.0) / (65.7 - 42.0)
        interval = 0.85 - 0.35 * progress  # accelerates from ~70 BPM to ~120 BPM
        th_dur = min(0.75, interval * 0.92)
        tn = int(round(th_dur * SR))
        tt = np.arange(tn, dtype=np.float64) / SR
        th_f = 42.0 - 10.0 * (1.0 - np.exp(-tt / 0.14))
        ph = 2.0 * np.pi * np.cumsum(th_f) / SR
        throb = (np.sin(ph) + 0.35 * np.sin(2.0 * ph)) * np.minimum(1.0, tt / 0.012) * np.exp(-tt / (th_dur * 0.55))
        place(music, throb_t, throb, gain=0.30 + 0.22 * progress)
        throb_t += interval

    # ------------------------------------------------------------------
    # SCENE 4 (65.701 -> 87.762s): Fast percussion + ocean surge + crust/lava
    # ------------------------------------------------------------------
    # Driving fast percussion pulse (136 BPM -> 0.441s beat, 8th-note sub-divisions)
    beat_s = 60.0 / 136.0
    p_t = 65.72
    p_idx = 0
    while p_t < 87.75:
        prog4 = (p_t - 65.7) / (87.76 - 65.7)
        if p_idx % 2 == 0:
            # Heavy trailer taiko kick
            kn = int(round(0.28 * SR))
            kt = np.arange(kn, dtype=np.float64) / SR
            kf = 34.0 + 78.0 * np.exp(-kt / 0.032)
            kph = 2.0 * np.pi * np.cumsum(kf) / SR
            kick = np.sin(kph) * np.exp(-kt / 0.11) + 0.30 * sos_filter(pink_noise(kn, rng), (120.0, 950.0), "band") * np.exp(-kt / 0.04)
            place(music, p_t, kick, gain=0.44 + 0.22 * prog4)
        else:
            # Driving percussive rim/tom hit
            hn = int(round(0.11 * SR))
            ht = np.arange(hn, dtype=np.float64) / SR
            hit = sos_filter(pink_noise(hn, rng), (900.0, 4200.0), "band") * np.exp(-ht / 0.025)
            hit += 0.4 * np.sin(2.0 * np.pi * 165.0 * ht) * np.exp(-ht / 0.035)
            place(music, p_t, hit, gain=0.18 + 0.14 * prog4, pan=0.25 if p_idx % 4 == 1 else -0.25)
        p_t += beat_s * 0.5
        p_idx += 1

    # Low-mid ocean storm surge swell (65.7 -> 76.2s)
    n_ocean = int(round(11.0 * SR))
    t_oc = np.arange(n_ocean, dtype=np.float64) / SR
    oc_l = sos_filter(pink_noise(n_ocean, rng), (70.0, 620.0), "band")
    oc_r = sos_filter(pink_noise(n_ocean, rng), (70.0, 620.0), "band")
    spray_l = sos_filter(pink_noise(n_ocean, rng), (900.0, 3800.0), "band")
    spray_r = sos_filter(pink_noise(n_ocean, rng), (900.0, 3800.0), "band")
    # Two rolling tsunami surge waves peaking near 69.5s and 73.5s
    surge_env = (
        0.45
        + 0.55 * np.exp(-((t_oc - 3.8) / 1.9) ** 2)
        + 0.70 * np.exp(-((t_oc - 7.8) / 2.1) ** 2)
    ) * env_fade(n_ocean, 0.35, 1.2)
    ocean_stereo = np.column_stack((oc_l + 0.28 * spray_l, oc_r + 0.28 * spray_r)) * surge_env[:, None]
    ocean_stereo /= np.max(np.abs(ocean_stereo)) + 1e-9
    place(sfx, 65.7, ocean_stereo, gain=0.45)

    # Earth crust rumble & volcanic lava crackle (76.2 -> 87.762s)
    n_crust = int(round(12.2 * SR))
    t_cr = np.arange(n_crust, dtype=np.float64) / SR
    rumble_l = sos_filter(pink_noise(n_crust, rng), (26.0, 95.0), "band")
    rumble_r = sos_filter(pink_noise(n_crust, rng), (26.0, 95.0), "band")
    lava_hiss_l = sos_filter(pink_noise(n_crust, rng), (1200.0, 5800.0), "band") * 0.22
    lava_hiss_r = sos_filter(pink_noise(n_crust, rng), (1200.0, 5800.0), "band") * 0.22
    # Deterministic stochastic crackle bursts for magma/crust fractures
    crackle_l = np.zeros(n_crust, dtype=np.float64)
    crackle_r = np.zeros(n_crust, dtype=np.float64)
    for _ in range(160):
        c_idx = int(rng.integers(0, n_crust - int(0.06 * SR)))
        c_len = int(rng.integers(int(0.008 * SR), int(0.045 * SR)))
        ct = np.arange(c_len, dtype=np.float64) / SR
        c_wave = sos_filter(rng.standard_normal(c_len), (1600.0, 6200.0), "band") * np.exp(-ct / 0.010)
        amp = float(rng.uniform(0.18, 0.55))
        if rng.random() > 0.5:
            crackle_l[c_idx : c_idx + c_len] += amp * c_wave
            crackle_r[c_idx : c_idx + c_len] += 0.35 * amp * c_wave
        else:
            crackle_r[c_idx : c_idx + c_len] += amp * c_wave
            crackle_l[c_idx : c_idx + c_len] += 0.35 * amp * c_wave
    crust_env = (0.6 + 0.4 * (t_cr / 12.2)) * env_fade(n_crust, 0.4, 0.4)
    crust_stereo = np.column_stack((rumble_l + lava_hiss_l + crackle_l, rumble_r + lava_hiss_r + crackle_r)) * crust_env[:, None]
    crust_stereo /= np.max(np.abs(crust_stereo)) + 1e-9
    place(sfx, 76.1, crust_stereo, gain=0.48)

    # Eerie high-tension riser building dramatically into 90.2s impact
    place(music, 82.0, synth_riser(rng, dur_s=8.18, f_start=110.0, f_end=1180.0), gain=0.45)

    # ------------------------------------------------------------------
    # SCENE 5 (87.762 -> 109.684s): 90.2s MASSIVE IMPACT + plasma sustain
    # ------------------------------------------------------------------
    # Short tension breath 87.8 -> 90.15s
    place(sfx, 89.25, synth_whoosh(rng, dur_s=0.95, f_low=200.0, f_high=4400.0), gain=0.50)

    # MASSIVE EPIC ORCHESTRAL + SUB-BASS IMPACT HIT right at 90.2s!
    s5_impact = synth_sub_slam(
        rng,
        dur_s=5.5,
        f_start=118.0,
        f_end=24.5,
        brass_chord=(36.71, 55.0, 73.42, 87.31, 110.0, 146.83),
        tail_s=3.8,
    )
    place(sfx, 90.20, s5_impact, gain=1.05)

    # Roaring incandescent plasma/firestorm sustain across 90.2 -> 109.684s
    # Hard emotional cutoff at 109.684s (80ms drop to near-silence!)
    s5_end = 109.684
    s5_roar_dur = s5_end - 90.20
    n_roar = int(round(s5_roar_dur * SR))
    t_r = np.arange(n_roar, dtype=np.float64) / SR
    roar_sub_l = sos_filter(pink_noise(n_roar, rng), (32.0, 220.0), "band")
    roar_sub_r = sos_filter(pink_noise(n_roar, rng), (32.0, 220.0), "band")
    roar_mid_l = sos_filter(pink_noise(n_roar, rng), (260.0, 1100.0), "band")
    roar_mid_r = sos_filter(pink_noise(n_roar, rng), (260.0, 1100.0), "band")
    plasma_hi_l = sos_filter(pink_noise(n_roar, rng), (1500.0, 5600.0), "band")
    plasma_hi_r = sos_filter(pink_noise(n_roar, rng), (1500.0, 5600.0), "band")
    # Slow turbulent swirl LFO
    swirl_l = 0.72 + 0.28 * np.sin(2.0 * np.pi * 0.37 * t_r)
    swirl_r = 0.72 + 0.28 * np.cos(2.0 * np.pi * 0.37 * t_r)
    roar_env = env_fade(n_roar, 0.18, 0.085)
    plasma_stereo = np.column_stack(
        (
            (0.65 * roar_sub_l + 0.45 * roar_mid_l * swirl_l + 0.26 * plasma_hi_l * swirl_l),
            (0.65 * roar_sub_r + 0.45 * roar_mid_r * swirl_r + 0.26 * plasma_hi_r * swirl_r),
        )
    ) * roar_env[:, None]
    plasma_stereo /= np.max(np.abs(plasma_stereo)) + 1e-9
    place(sfx, 90.20, plasma_stereo, gain=0.46)

    # Dark molten orchestral sustain under Scene 5 (ending cleanly at 109.684s)
    s5_pad = synth_pad_chord([36.71, 73.42, 110.0, 130.81, 174.61], dur_s=s5_roar_dur, fade_in_s=0.35, fade_out_s=0.09, lpf_hz=920.0)
    place(music, 90.20, s5_pad, gain=0.32)

    # ------------------------------------------------------------------
    # SCENE 6 (109.684 -> 135.480s): NEAR-SILENCE Moon twist + glass halo + felt piano
    # ------------------------------------------------------------------
    # Guarantee clean near-silence drop at 109.684s by fading out any residual tail cleanly
    drop_idx = int(round(109.684 * SR))
    drop_fade = int(round(0.08 * SR))
    if drop_idx + drop_fade < n_total:
        ramp = 0.5 * (1.0 + np.cos(np.pi * np.arange(drop_fade) / drop_fade))
        music[drop_idx : drop_idx + drop_fade] *= ramp[:, None]
        sfx[drop_idx : drop_idx + drop_fade] *= ramp[:, None]
        # Zero out tiny leftover reverb tail after drop so silence is genuinely pure
        music[drop_idx + drop_fade : drop_idx + int(0.45 * SR)] = 0.0
        sfx[drop_idx + drop_fade : drop_idx + int(0.45 * SR)] = 0.0

    # Whisper-soft shimmering silver glass halo (D5 587.33, F#5 739.99, A5 880.0, E6 1318.51)
    s6_dur = 135.480 - 110.15
    n6 = int(round(s6_dur * SR))
    t6 = np.arange(n6, dtype=np.float64) / SR
    shimmer_l = (
        0.45 * np.sin(2.0 * np.pi * 587.33 * t6) * (0.6 + 0.4 * np.sin(2.0 * np.pi * 0.11 * t6))
        + 0.35 * np.sin(2.0 * np.pi * 739.99 * t6 + 0.4) * (0.6 + 0.4 * np.sin(2.0 * np.pi * 0.17 * t6 + 1.0))
        + 0.30 * np.sin(2.0 * np.pi * 880.00 * t6 + 1.1)
        + 0.14 * np.sin(2.0 * np.pi * 1318.51 * t6) * (0.5 + 0.5 * np.cos(2.0 * np.pi * 0.09 * t6))
    )
    shimmer_r = (
        0.45 * np.sin(2.0 * np.pi * 587.80 * t6 + 0.5) * (0.6 + 0.4 * np.cos(2.0 * np.pi * 0.11 * t6))
        + 0.35 * np.sin(2.0 * np.pi * 740.50 * t6) * (0.6 + 0.4 * np.cos(2.0 * np.pi * 0.17 * t6 + 1.0))
        + 0.30 * np.sin(2.0 * np.pi * 880.60 * t6 + 0.3)
        + 0.14 * np.sin(2.0 * np.pi * 1319.10 * t6) * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.09 * t6))
    )
    halo = np.column_stack((shimmer_l, shimmer_r)) * env_fade(n6, 1.8, 1.4)[:, None]
    halo /= np.max(np.abs(halo)) + 1e-9
    place(music, 110.15, halo, gain=0.055)  # Whisper-soft near-silence halo

    # Gentle sparse felt-piano notes (D4=293.66, F#4=369.99, A4=440.0)
    moon_notes = [
        (110.35, 293.66, 0.14, -0.18),  # D4
        (114.60, 369.99, 0.13, 0.18),   # F#4
        (118.45, 440.00, 0.14, -0.12),  # A4
        (122.10, 369.99, 0.12, 0.14),   # F#4
        (125.65, 293.66, 0.15, -0.10),  # D4 (pause before Line 12)
        (129.60, 440.00, 0.12, 0.20),   # A4
        (133.15, 369.99, 0.13, -0.14),  # F#4
    ]
    for nt, nf, ng, npan in moon_notes:
        place(music, nt, synth_felt_piano(nf, dur_s=3.4), gain=ng, pan=npan)

    # ------------------------------------------------------------------
    # SCENE 7 (135.480 -> 144.639s): Warm uplifting resolution + final chime
    # ------------------------------------------------------------------
    s7_dur = (n_total / SR) - 135.40
    # Warm Dmaj9 resolution pad (D2, A2, D3, F#3, A3, E4)
    s7_pad = synth_pad_chord(
        [73.42, 110.0, 146.83, 185.0, 220.0, 329.63],
        dur_s=s7_dur,
        fade_in_s=1.4,
        fade_out_s=1.6,
        lpf_hz=1450.0,
    )
    place(music, 135.40, s7_pad, gain=0.25)

    # Uplifting gentle felt-piano resolution arpeggio
    outro_notes = [
        (135.55, 293.66, 0.17, -0.15),  # D4
        (137.40, 369.99, 0.16, 0.15),   # F#4
        (139.25, 440.00, 0.16, -0.10),  # A4
        (141.10, 587.33, 0.17, 0.12),   # D5
    ]
    for nt, nf, ng, npan in outro_notes:
        place(music, nt, synth_felt_piano(nf, dur_s=3.2), gain=ng, pan=npan)

    # Final resonant harmonic chime right as narration finishes (143.78s), fading out by 144.639s
    chime_dur = max(0.4, (n_total / SR) - 143.72)
    nc = int(round(chime_dur * SR))
    tc = np.arange(nc, dtype=np.float64) / SR
    chime_l = (
        0.55 * np.sin(2.0 * np.pi * 587.33 * tc)
        + 0.35 * np.sin(2.0 * np.pi * 880.00 * tc)
        + 0.25 * np.sin(2.0 * np.pi * 1174.66 * tc)
        + 0.15 * np.sin(2.0 * np.pi * 1479.98 * tc)
    ) * np.minimum(1.0, tc / 0.006) * np.exp(-tc / 0.38) * env_fade(nc, 0.005, 0.18)
    chime_r = (
        0.55 * np.sin(2.0 * np.pi * 587.70 * tc)
        + 0.35 * np.sin(2.0 * np.pi * 880.50 * tc)
        + 0.25 * np.sin(2.0 * np.pi * 1175.10 * tc)
        + 0.15 * np.sin(2.0 * np.pi * 1480.60 * tc)
    ) * np.minimum(1.0, tc / 0.006) * np.exp(-tc / 0.38) * env_fade(nc, 0.005, 0.18)
    place(music, 143.72, np.column_stack((chime_l, chime_r)), gain=0.16)

    # ------------------------------------------------------------------
    # ALL NUMBER_CUES -> Crisp crystalline UI telemetry chimes (~1700-2200 Hz, -20dB)
    # ------------------------------------------------------------------
    cues = beats.get("number_cues", [])
    cue_freqs = [1760.0, 1940.0, 2120.0, 1820.0, 1980.0, 2180.0, 1740.0]
    for idx, cue in enumerate(cues):
        t_cue = float(cue["start"])
        freq = cue_freqs[idx % len(cue_freqs)]
        # Softer delicate ping for Scene 6 Moon twist (4.5 billion at 112.759s)
        db = -23.0 if cue.get("shot") == "s06" else -20.0
        pan = 0.20 if idx % 2 == 0 else -0.20
        add_ui_tick(sfx, t_cue, freq=freq, db=db, pan=pan)

    return music, sfx


def mix_and_pocket_eq(vo: np.ndarray, music: np.ndarray, sfx: np.ndarray) -> np.ndarray:
    """Apply dynamic sidechain ducking + dynamic 900-4000 Hz vocal pocket EQ, then sum with centered VO."""
    vo_norm = compute_vo_envelope(vo)

    # Dynamic sidechain ducking: music ducks deeper (-6.5 dB), impact/foley ducks lightly (-2.5 dB)
    duck_music = (1.0 - 0.53 * vo_norm)[:, None]
    duck_sfx = (1.0 - 0.25 * vo_norm)[:, None]
    bed = music * duck_music + sfx * duck_sfx

    # Dynamic 900-4000 Hz vocal pocket EQ multiplied by vo_norm
    vocal_band = sos_filter(bed, (900.0, 4000.0), "band", order=3, zero_phase=True)
    bed_carved = bed - (0.48 * vo_norm[:, None]) * vocal_band

    # Clean centered VO (75 Hz subsonic rolloff)
    vo_clean = sos_filter(vo, 75.0, "high", order=2, zero_phase=True)
    vo_stereo = np.column_stack((vo_clean, vo_clean))

    # Balance bed relative to clean VO so narration stays effortless & cinematic
    mix = 0.88 * vo_stereo + 0.52 * bed_carved

    # Clean 200ms tail fade-out at the very end to avoid any boundary click
    n_tail = int(round(0.20 * SR))
    if mix.shape[0] > n_tail:
        tail_ramp = 0.5 * (1.0 + np.cos(np.pi * np.arange(n_tail) / n_tail))
        mix[-n_tail:] *= tail_ramp[:, None]

    # Soft peak safety before FFmpeg 2-pass loudnorm
    peak = float(np.max(np.abs(mix)))
    if peak > 0.96:
        mix = mix * (0.96 / peak)
    return mix


def run_loudnorm_two_pass(pre_wav: Path, out_mp3: Path) -> dict:
    """Run FFmpeg 2-pass loudnorm targeting -14.0 LUFS / -1.5 dBTP."""
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    filter_p1 = f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json"
    cmd1 = [
        "ffmpeg", "-y", "-hide_banner",
        "-i", str(pre_wav),
        "-af", filter_p1,
        "-f", "null", "-",
    ]
    res1 = subprocess.run(cmd1, capture_output=True, text=True, check=True)
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res1.stderr, re.DOTALL)
    if not match:
        raise RuntimeError(f"Could not parse loudnorm pass-1 JSON:\n{res1.stderr}")
    stats = json.loads(match.group(0))

    filter_p2 = (
        f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA={TARGET_LRA}"
        f":measured_I={stats['input_i']}"
        f":measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}"
        f":measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
        f":linear=true:print_format=json"
    )
    cmd2 = [
        "ffmpeg", "-y", "-hide_banner",
        "-i", str(pre_wav),
        "-af", filter_p2,
        "-c:a", "libmp3lame",
        "-b:a", "320k",
        "-ar", str(SR),
        "-ac", "2",
        str(out_mp3),
    ]
    res2 = subprocess.run(cmd2, capture_output=True, text=True, check=True)
    match2 = re.search(r"\{[^{}]*\"output_i\"[^{}]*\}", res2.stderr, re.DOTALL)
    return json.loads(match2.group(0)) if match2 else stats


def verify_master(out_mp3: Path) -> None:
    """Verify final MP3 duration, sample rate, and integrated LUFS / True Peak."""
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-show_entries", "stream=sample_rate,channels", "-of", "json", str(out_mp3)],
        capture_output=True,
        text=True,
        check=True,
    )
    probe_json = json.loads(probe.stdout)
    duration = float(probe_json["format"]["duration"])

    meas = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(out_mp3), "-af", f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", meas.stderr, re.DOTALL)
    lufs_info = json.loads(m.group(0)) if m else {}

    print(f"Verified output: {out_mp3}")
    print(f"  Duration : {duration:.3f} s")
    if lufs_info:
        print(f"  LUFS (I) : {lufs_info.get('input_i')} LUFS (target {TARGET_LUFS})")
        print(f"  True Peak: {lufs_info.get('input_tp')} dBTP (limit {TARGET_TP})")
        print(f"  LRA      : {lufs_info.get('input_lra')} LU")


def main() -> None:
    beats = json.loads(BEATS_PATH.read_text(encoding="utf-8"))
    vo, vo_sr = load_wav_mono(VO_PATH)
    if vo_sr != SR:
        raise ValueError(f"Expected {SR} Hz VO, got {vo_sr} Hz")

    # Ensure buffer matches beats.json total_duration (144.639s) or vo length
    target_samples = max(len(vo), int(round(float(beats["total_duration"]) * SR)))
    if len(vo) < target_samples:
        vo = np.pad(vo, (0, target_samples - len(vo)))

    rng = np.random.default_rng(42)
    print(f"Synthesizing soundtrack ({target_samples / SR:.3f}s, {len(beats.get('number_cues', []))} number_cues)...")
    music, sfx = build_soundtrack(beats, vo, rng)

    print("Applying dynamic sidechain ducking & 900-4000 Hz vocal pocket EQ...")
    mixed = mix_and_pocket_eq(vo, music, sfx)

    write_wav_stereo_float32(PRE_WAV_PATH, mixed, SR)
    print(f"Running 2-pass FFmpeg loudnorm (-14.0 LUFS / -1.5 dBTP) -> {OUT_MP3_PATH}")
    run_loudnorm_two_pass(PRE_WAV_PATH, OUT_MP3_PATH)

    verify_master(OUT_MP3_PATH)


if __name__ == "__main__":
    main()
