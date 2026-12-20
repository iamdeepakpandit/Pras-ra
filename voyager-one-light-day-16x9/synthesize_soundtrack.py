"""
Synthesize the full 16:9 Voyager One ("One Light-Day Away") documentary soundtrack.

Reads `beats.json` and `assets/audio/vo.wav`, builds scene-scored synthesis,
foley, and telemetry chimes synchronized to shot boundaries and `number_cues`,
applies dynamic sidechain ducking (`vo_norm`) and dynamic 900-4000 Hz vocal
pocket EQ carving (`* vo_norm`), writes `cache/soundtrack_raw.wav`, and runs
2-pass FFmpeg loudnorm (-14.0 LUFS / -1.65 dBTP pre-encode ceiling) to produce
`assets/audio/soundtrack_master.mp3`.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
BEATS_PATH = ROOT / "beats.json"
VO_PATH = ROOT / "assets" / "audio" / "vo.wav"
CACHE_DIR = ROOT / "cache"
RAW_WAV_PATH = CACHE_DIR / "soundtrack_raw.wav"
MASTER_MP3_PATH = ROOT / "assets" / "audio" / "soundtrack_master.mp3"

TARGET_LUFS = -14.0
TARGET_TP = -1.65
TARGET_LRA = 9.0


# ---------------------------------------------------------------------------
# DSP & Utility Helpers
# ---------------------------------------------------------------------------

def load_vo_mono(path: Path) -> Tuple[int, np.ndarray]:
    """Load voiceover WAV as float64 mono normalized to [-1.0, 1.0]."""
    sr, data = wavfile.read(str(path))
    if data.dtype == np.int16:
        arr = data.astype(np.float64) / 32768.0
    elif data.dtype == np.int32:
        arr = data.astype(np.float64) / 2147483648.0
    elif data.dtype == np.uint8:
        arr = (data.astype(np.float64) - 128.0) / 128.0
    else:
        arr = data.astype(np.float64)
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    return int(sr), arr


def pan_stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """Constant-power stereo panner: pan in [-1.0 (L), +1.0 (R)]."""
    p = float(np.clip(pan, -1.0, 1.0))
    angle = (p + 1.0) * (np.pi * 0.25)
    return np.column_stack((mono * np.cos(angle), mono * np.sin(angle)))


def envelope_fade(n: int, sr: int, fade_in_s: float = 0.01, fade_out_s: float = 0.01) -> np.ndarray:
    """Raised-cosine edge fades to guarantee click-free clips."""
    env = np.ones(n, dtype=np.float64)
    fi = min(n, max(0, int(round(fade_in_s * sr))))
    fo = min(n, max(0, int(round(fade_out_s * sr))))
    if fi > 0:
        env[:fi] *= 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, fi)))
    if fo > 0:
        env[-fo:] *= 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo)))
    return env


def add_stereo(bus: np.ndarray, sr: int, start_s: float, sig: np.ndarray, gain: float = 1.0) -> None:
    """Add stereo signal `sig` (or mono broadcast to stereo) onto `bus` at `start_s`."""
    if sig.ndim == 1:
        sig_lr = np.column_stack((sig, sig))
    else:
        sig_lr = sig
    n_bus = bus.shape[0]
    i0 = int(round(start_s * sr))
    i1 = i0 + sig_lr.shape[0]
    if i1 <= 0 or i0 >= n_bus:
        return
    src_start = max(0, -i0)
    dst_start = max(0, i0)
    dst_end = min(n_bus, i1)
    src_end = src_start + (dst_end - dst_start)
    if dst_end > dst_start:
        bus[dst_start:dst_end] += sig_lr[src_start:src_end] * gain


def fft_bandpass(
    sig: np.ndarray,
    sr: int,
    low_hz: Optional[float] = None,
    high_hz: Optional[float] = None,
    low_skirt: float = 0.28,
    high_skirt: float = 0.28,
) -> np.ndarray:
    """Zero-phase FFT frequency-domain filter with smooth cosine transition skirts."""
    n = sig.shape[0]
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    gain = np.ones_like(freqs, dtype=np.float64)

    if low_hz is not None and low_hz > 0.0:
        f_lo = max(1.0, low_hz * (1.0 - low_skirt))
        f_hi = low_hz
        mask_zero = freqs <= f_lo
        mask_trans = (freqs > f_lo) & (freqs < f_hi)
        gain[mask_zero] = 0.0
        if np.any(mask_trans):
            u = (freqs[mask_trans] - f_lo) / max(1e-6, (f_hi - f_lo))
            gain[mask_trans] *= 0.5 * (1.0 - np.cos(np.pi * u))

    if high_hz is not None and high_hz < sr * 0.49:
        f_lo = high_hz
        f_hi = min(sr * 0.499, high_hz * (1.0 + high_skirt))
        mask_zero = freqs >= f_hi
        mask_trans = (freqs > f_lo) & (freqs < f_hi)
        gain[mask_zero] = 0.0
        if np.any(mask_trans):
            u = (freqs[mask_trans] - f_lo) / max(1e-6, (f_hi - f_lo))
            gain[mask_trans] *= 0.5 * (1.0 + np.cos(np.pi * u))

    spec = np.fft.rfft(sig, axis=0)
    if sig.ndim == 2:
        spec *= gain[:, None]
    else:
        spec *= gain
    return np.fft.irfft(spec, n=n, axis=0)


def make_space_reverb_ir(sr: int, decay_s: float = 2.4, seed: int = 101) -> np.ndarray:
    """Synthesize a lush, decorrelated stereo space reverb impulse response."""
    rng = np.random.default_rng(seed)
    n = int(round(decay_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    noise_l = rng.standard_normal(n)
    noise_r = rng.standard_normal(n)

    env = np.exp(-t / (decay_s * 0.30))
    # Smooth onset (skip pre-delay harshness, build tail cleanly)
    onset = np.minimum(1.0, t / 0.035)
    ir = np.column_stack((noise_l * env * onset, noise_r * env * onset))

    # Early prime reflections for spacious depth
    taps = [(0.017, 0.28, -0.35), (0.029, 0.22, 0.40), (0.043, 0.17, -0.25), (0.067, 0.13, 0.30)]
    for t_tap, amp, p in taps:
        idx = int(round(t_tap * sr))
        if idx < n:
            ang = (p + 1.0) * (np.pi * 0.25)
            ir[idx, 0] += amp * np.cos(ang) * 18.0
            ir[idx, 1] += amp * np.sin(ang) * 18.0

    ir = fft_bandpass(ir, sr, low_hz=120.0, high_hz=4200.0)
    norm = np.sqrt(np.sum(ir ** 2, axis=0)).max()
    if norm > 0:
        ir /= norm
    return ir


def apply_reverb(sig_lr: np.ndarray, ir_lr: np.ndarray, wet: float = 0.32) -> np.ndarray:
    """Apply stereo FFT convolution reverb and mix wet/dry cleanly."""
    n_sig = sig_lr.shape[0]
    n_ir = ir_lr.shape[0]
    n_fft = 1 << int(np.ceil(np.log2(n_sig + n_ir)))
    wet_sig = np.fft.irfft(
        np.fft.rfft(sig_lr, n=n_fft, axis=0) * np.fft.rfft(ir_lr, n=n_fft, axis=0),
        n=n_fft,
        axis=0,
    )[:n_sig]
    return (1.0 - wet * 0.45) * sig_lr + wet * wet_sig


def compute_vo_norm(vo_mono: np.ndarray, sr: int) -> np.ndarray:
    """
    Compute a smooth [0.0, 1.0] sidechain control envelope `vo_norm` from `vo.wav`
    with 10ms lookahead, fast attack (20ms), and musical release (240ms).
    """
    hop = max(1, int(round(sr * 0.005)))  # 5ms control rate
    n = len(vo_mono)
    n_frames = int(np.ceil(n / hop))
    padded = np.zeros(n_frames * hop, dtype=np.float64)
    padded[:n] = vo_mono
    frames = padded.reshape(n_frames, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1))

    # 10ms (2-frame) lookahead so ducking & EQ pocket engage right before consonants
    if n_frames > 2:
        rms_la = np.concatenate((rms[2:], rms[-2:]))
        rms = np.maximum(rms, rms_la * 0.9)

    att = np.exp(-0.005 / 0.020)
    rel = np.exp(-0.005 / 0.240)
    env = np.zeros(n_frames, dtype=np.float64)
    cur = 0.0
    for i in range(n_frames):
        x = rms[i]
        coeff = att if x > cur else rel
        cur = coeff * cur + (1.0 - coeff) * x
        env[i] = cur

    # Soft noise-gate + musical saturation curve
    floor = 0.007
    span = 0.135
    norm_ctrl = np.clip((env - floor) / span, 0.0, 1.0) ** 0.72

    # 3-tap box smooth on control signal
    kernel = np.array([0.25, 0.5, 0.25])
    norm_ctrl = np.convolve(norm_ctrl, kernel, mode="same")

    t_frames = (np.arange(n_frames, dtype=np.float64) + 0.5) * hop
    t_samples = np.arange(n, dtype=np.float64)
    return np.clip(np.interp(t_samples, t_frames, norm_ctrl), 0.0, 1.0)


# ---------------------------------------------------------------------------
# Instrument & Foley Synthesizers
# ---------------------------------------------------------------------------

def add_ui_tick(
    bus: np.ndarray,
    sr: int,
    t_s: float,
    freq: float = 1920.0,
    db: float = -20.0,
    pan: float = 0.0,
) -> None:
    """
    Crystalline UI telemetry chime (1750-2200 Hz, -20 dB) aligned to `number_cues`.
    """
    f0 = float(np.clip(freq, 1750.0, 2200.0))
    dur = 0.22
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr

    # Clean fundamental + delicate 2x glass harmonic + tiny 1.5x fifth shimmer
    sig = (
        0.78 * np.sin(2.0 * np.pi * f0 * t)
        + 0.16 * np.sin(2.0 * np.pi * (f0 * 2.0) * t) * np.exp(-t / 0.045)
        + 0.08 * np.sin(2.0 * np.pi * (f0 * 1.5) * t) * np.exp(-t / 0.075)
    )
    env = np.minimum(1.0, t / 0.0025) * (0.72 * np.exp(-t / 0.028) + 0.28 * np.exp(-t / 0.085))
    sig *= env * envelope_fade(n, sr, fade_in_s=0.001, fade_out_s=0.025)

    peak = np.max(np.abs(sig))
    if peak > 0:
        sig = sig / peak * (10.0 ** (db / 20.0))
    add_stereo(bus, sr, t_s, pan_stereo(sig, pan), gain=1.0)


def synth_radar_ping(sr: int, freq: float = 1174.66, pan: float = -0.25) -> np.ndarray:
    """Subtle Deep Space Network radar/telemetry ping with faint stereo echo."""
    dur = 1.35
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr

    def one_ping(delay_s: float, amp: float) -> np.ndarray:
        dt = np.maximum(0.0, t - delay_s)
        active = (t >= delay_s).astype(np.float64)
        tone = (
            0.85 * np.sin(2.0 * np.pi * freq * dt)
            + 0.15 * np.sin(2.0 * np.pi * (freq * 2.0) * dt)
        )
        env = np.minimum(1.0, dt / 0.008) * np.exp(-dt / 0.18) * active
        return tone * env * amp

    left = one_ping(0.0, 1.0) + one_ping(0.28, 0.34) + one_ping(0.56, 0.12)
    right = one_ping(0.0, 0.85) + one_ping(0.32, 0.38) + one_ping(0.64, 0.14)
    if pan > 0:
        left, right = right, left
    out = np.column_stack((left, right)) * envelope_fade(n, sr, 0.004, 0.08)[:, None]
    return out


def synth_interstellar_drone(sr: int, dur_s: float, ir: np.ndarray) -> np.ndarray:
    """s01: Deep D1/A1 atmospheric interstellar drone with slow stereo space shimmer."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr

    # D1 (36.71), A1 (55.00), D2 (73.42), A2 (110.00), E3 (164.81), F3 (174.61)
    l_wave = (
        0.48 * np.sin(2.0 * np.pi * 36.71 * t)
        + 0.28 * np.sin(2.0 * np.pi * 55.00 * t + 0.4)
        + 0.22 * np.sin(2.0 * np.pi * 73.42 * t + 0.3 * np.sin(2.0 * np.pi * 0.11 * t))
        + 0.14 * np.sin(2.0 * np.pi * 110.25 * t)
        + 0.09 * np.sin(2.0 * np.pi * 164.81 * t) * (0.55 + 0.45 * np.sin(2.0 * np.pi * 0.09 * t))
        + 0.07 * np.sin(2.0 * np.pi * 293.66 * t) * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.14 * t))
    )
    r_wave = (
        0.48 * np.sin(2.0 * np.pi * 36.71 * t)
        + 0.28 * np.sin(2.0 * np.pi * 55.08 * t + 0.9)
        + 0.22 * np.sin(2.0 * np.pi * 73.28 * t + 0.3 * np.sin(2.0 * np.pi * 0.13 * t + 1.2))
        + 0.14 * np.sin(2.0 * np.pi * 109.75 * t)
        + 0.09 * np.sin(2.0 * np.pi * 174.61 * t) * (0.55 + 0.45 * np.sin(2.0 * np.pi * 0.08 * t + 1.5))
        + 0.07 * np.sin(2.0 * np.pi * 294.20 * t) * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.12 * t + 2.0))
    )
    drone = np.column_stack((l_wave, r_wave))

    # Slow airy space shimmer above 500 Hz
    rng = np.random.default_rng(11)
    shimmer = np.column_stack((rng.standard_normal(n), rng.standard_normal(n)))
    shimmer = fft_bandpass(shimmer, sr, low_hz=450.0, high_hz=2200.0)
    shimmer_lfo = 0.5 + 0.5 * np.sin(2.0 * np.pi * 0.15 * t - 0.5)
    drone += shimmer * shimmer_lfo[:, None] * 0.11

    drone = apply_reverb(drone, ir, wet=0.35)
    drone *= envelope_fade(n, sr, fade_in_s=1.2, fade_out_s=0.35)[:, None]
    return drone * 0.18


def synth_tension_riser(sr: int, dur_s: float, rng: np.random.Generator) -> np.ndarray:
    """s01 (11.7 -> 12.65s): Eerie high-tension riser leading into the contact-loss slam."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    u = t / max(1e-6, dur_s)

    # Exponential pitch sweep (110 Hz -> 1480 Hz)
    f_inst = 110.0 * (13.45 ** u)
    phase = 2.0 * np.pi * np.cumsum(f_inst) / sr
    tonal = 0.65 * np.sin(phase) + 0.35 * np.sin(1.505 * phase)

    # Widening air rush
    noise = np.column_stack((rng.standard_normal(n), rng.standard_normal(n)))
    noise_low = fft_bandpass(noise, sr, low_hz=240.0, high_hz=1200.0)
    noise_hi = fft_bandpass(noise, sr, low_hz=1200.0, high_hz=5800.0)
    rush = noise_low * (1.0 - u)[:, None] * 0.35 + noise_hi * (u ** 1.6)[:, None] * 0.65

    riser = pan_stereo(tonal, 0.0) * 0.32 + rush * 0.45
    swell = (u ** 2.1) * envelope_fade(n, sr, fade_in_s=0.05, fade_out_s=0.012)
    return riser * swell[:, None] * 0.42


def synth_slam_impact(sr: int, ir: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """s01 (12.65s): Epic sub-bass SLAM IMPACT on losing real-time contact."""
    dur = 2.4
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr

    # Pitch-dropping sub punch (125 Hz -> 29 Hz) + sustained D1 sub body
    f_drop = 29.0 + 96.0 * np.exp(-t / 0.075)
    phase = 2.0 * np.pi * np.cumsum(f_drop) / sr
    sub = np.sin(phase) * np.exp(-t / 0.68) * np.minimum(1.0, t / 0.0025)

    # Punchy mid-transient slam
    crack = rng.standard_normal(n)
    crack_bp = fft_bandpass(crack, sr, low_hz=140.0, high_hz=2600.0)
    crack_env = np.exp(-t / 0.048) * np.minimum(1.0, t / 0.0015)

    dark_tail = np.column_stack((rng.standard_normal(n), rng.standard_normal(n)))
    dark_tail = fft_bandpass(dark_tail, sr, low_hz=55.0, high_hz=480.0) * np.exp(-t / 0.52)[:, None]

    impact = (
        np.column_stack((sub, sub)) * 0.85
        + np.column_stack((crack_bp * crack_env, crack_bp * crack_env)) * 0.48
        + dark_tail * 0.25
    )
    impact = apply_reverb(impact, ir, wet=0.28)
    impact *= envelope_fade(n, sr, fade_in_s=0.001, fade_out_s=0.35)[:, None]
    return impact * 0.56


def synth_light_whoosh(sr: int, dur_s: float, pan_from: float, pan_to: float, rng: np.random.Generator) -> np.ndarray:
    """s02: Sweeping light-beam stereo whoosh."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    u = t / max(1e-6, dur_s)

    noise = rng.standard_normal(n)
    low = fft_bandpass(noise, sr, low_hz=260.0, high_hz=1100.0)
    mid = fft_bandpass(noise, sr, low_hz=900.0, high_hz=3200.0)
    hi = fft_bandpass(noise, sr, low_hz=2400.0, high_hz=6800.0)

    # Bell-shaped sweep across low -> mid -> hi -> mid
    w_peak = np.sin(np.pi * u) ** 1.4
    mono = (
        low * (1.0 - w_peak) * 0.55
        + mid * w_peak * 0.90
        + hi * (np.sin(np.pi * u) ** 3.2) * 0.65
    )
    # Subtle Doppler sine shimmer
    f_dopp = 380.0 + 920.0 * np.sin(np.pi * u) ** 1.8
    shimmer = np.sin(2.0 * np.pi * np.cumsum(f_dopp) / sr) * (np.sin(np.pi * u) ** 2.2) * 0.14
    mono = (mono + shimmer) * w_peak * envelope_fade(n, sr, 0.04, 0.08)

    pan_curve = pan_from + (pan_to - pan_from) * u
    angle = (np.clip(pan_curve, -1.0, 1.0) + 1.0) * (np.pi * 0.25)
    return np.column_stack((mono * np.cos(angle), mono * np.sin(angle))) * 0.28


def synth_s02_pulse(sr: int, start_s: float, end_s: float, ir: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """s02: Crisp 116 BPM kinetic documentary synth pulse + subtle rhythmic tick."""
    dur = end_s - start_s
    n = int(round(dur * sr))
    out = np.zeros((n, 2), dtype=np.float64)

    beat_s = 60.0 / 116.0  # ~0.51724s
    eighth_s = beat_s * 0.5
    sixteenth_s = beat_s * 0.25

    # Progression across s02 (D2, F2, G2, Bb2, C3, A2)
    roots = [73.42, 73.42, 87.31, 87.31, 98.00, 98.00, 116.54, 110.00]
    t_rel = 0.04
    step = 0
    while t_rel < dur - 0.12:
        bar_idx = (step // 8) % len(roots)
        f0 = roots[bar_idx]
        # Octave jump on off-beats for kinetic documentary drive
        freq = f0 * (2.0 if (step % 4 == 2) else 1.0)

        p_dur = min(0.24, dur - t_rel)
        pn = int(round(p_dur * sr))
        pt = np.arange(pn, dtype=np.float64) / sr
        pluck = (
            0.70 * np.sin(2.0 * np.pi * freq * pt)
            + 0.22 * np.sin(2.0 * np.pi * (freq * 2.0) * pt) * np.exp(-pt / 0.045)
            + 0.08 * np.sin(2.0 * np.pi * (freq * 3.0) * pt) * np.exp(-pt / 0.025)
        )
        accent = 1.0 if (step % 2 == 0) else 0.70
        env = np.minimum(1.0, pt / 0.004) * np.exp(-pt / 0.085) * accent
        pan = -0.14 if (step % 2 == 0) else 0.14
        add_stereo(out, sr, t_rel, pan_stereo(pluck * env, pan), gain=0.22)

        t_rel += eighth_s
        step += 1

    # Crisp 16th-note documentary clock/shaker micro-ticks
    t_tick = 0.04
    t_step = 0
    while t_tick < dur - 0.08:
        if t_step % 2 == 1:  # off-16ths for kinetic groove
            tn = int(round(0.028 * sr))
            tt = np.arange(tn, dtype=np.float64) / sr
            nz = fft_bandpass(rng.standard_normal(tn), sr, low_hz=4500.0, high_hz=9800.0)
            tenv = np.minimum(1.0, tt / 0.001) * np.exp(-tt / 0.007)
            pan = 0.35 if (t_step % 4 == 1) else -0.35
            add_stereo(out, sr, t_tick, pan_stereo(nz * tenv, pan), gain=0.055)
        t_tick += sixteenth_s
        t_step += 1

    # Subtle airy scale pad entering mid-scene (after 6.5s into s02)
    t = np.arange(n, dtype=np.float64) / sr
    pad_gate = np.clip((t - 6.5) / 3.0, 0.0, 1.0)
    pad_l = 0.55 * np.sin(2.0 * np.pi * 146.83 * t) + 0.45 * np.sin(2.0 * np.pi * 220.0 * t)
    pad_r = 0.55 * np.sin(2.0 * np.pi * 147.25 * t) + 0.45 * np.sin(2.0 * np.pi * 219.4 * t)
    out += np.column_stack((pad_l, pad_r)) * pad_gate[:, None] * 0.055

    out = apply_reverb(out, ir, wet=0.20)
    out *= envelope_fade(n, sr, fade_in_s=0.12, fade_out_s=0.35)[:, None]
    return out


def synth_rocket_rumble(sr: int, dur_s: float, rng: np.random.Generator) -> np.ndarray:
    """s03 (44.1 -> 50.0s): Low Titan rocket ignition rumble surging upward."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    u = t / max(1e-6, dur_s)

    noise_l = rng.standard_normal(n)
    noise_r = rng.standard_normal(n)
    sub_l = fft_bandpass(noise_l, sr, low_hz=28.0, high_hz=155.0)
    sub_r = fft_bandpass(noise_r, sr, low_hz=28.0, high_hz=155.0)
    crackle_l = fft_bandpass(noise_l, sr, low_hz=180.0, high_hz=850.0)
    crackle_r = fft_bandpass(noise_r, sr, low_hz=180.0, high_hz=850.0)

    # Low-frequency combustion flutter (7-12 Hz AM)
    flutter = 0.72 + 0.28 * np.sin(2.0 * np.pi * 9.5 * t + 1.8 * np.sin(2.0 * np.pi * 2.3 * t))
    thrust_env = (
        np.minimum(1.0, (t / 1.4) ** 1.2)
        * (1.0 - 0.85 * np.clip((u - 0.68) / 0.32, 0.0, 1.0) ** 1.4)
    )

    rumble = (
        np.column_stack((sub_l, sub_r)) * 1.15
        + np.column_stack((crackle_l, crackle_r)) * 0.42
    ) * (flutter * thrust_env)[:, None]

    # Add deep 48 Hz -> 62 Hz ignition resonance surge
    res = np.sin(2.0 * np.pi * np.cumsum(44.0 + 18.0 * u) / sr) * thrust_env * 0.25
    rumble += np.column_stack((res, res))
    rumble *= envelope_fade(n, sr, fade_in_s=0.18, fade_out_s=0.65)[:, None]
    return rumble * 0.34


def synth_slingshot_arp(sr: int, dur_s: float, ir: np.ndarray) -> np.ndarray:
    """s03 (49.4 -> 69.399s): Uplifting gravity-slingshot synth-string arpeggio."""
    n = int(round(dur_s * sr))
    out = np.zeros((n, 2), dtype=np.float64)
    t = np.arange(n, dtype=np.float64) / sr

    # Chord cycle (Dm -> Bb -> C -> Dm/F)
    chords = [
        [146.83, 220.00, 293.66, 349.23, 440.00],  # Dm
        [116.54, 174.61, 233.08, 293.66, 349.23],  # Bb
        [130.81, 196.00, 261.63, 329.63, 392.00],  # C
        [146.83, 220.00, 261.63, 349.23, 523.25],  # Dm7
    ]
    chord_dur = dur_s / len(chords)

    # Warm stereo synth-string pad
    for ci, freqs in enumerate(chords):
        c_start = ci * chord_dur
        c_n = int(round((chord_dur + 0.8) * sr))
        ct = np.arange(c_n, dtype=np.float64) / sr
        pad_l = np.zeros(c_n, dtype=np.float64)
        pad_r = np.zeros(c_n, dtype=np.float64)
        for fi, f in enumerate(freqs):
            det = 1.0 + 0.0032 * (1 if fi % 2 == 0 else -1)
            pad_l += np.sin(2.0 * np.pi * f * ct) + 0.25 * np.sin(2.0 * np.pi * f * 2.0 * ct)
            pad_r += np.sin(2.0 * np.pi * (f * det) * ct) + 0.25 * np.sin(2.0 * np.pi * (f * det * 2.0) * ct)
        c_env = envelope_fade(c_n, sr, fade_in_s=0.9, fade_out_s=1.1)
        add_stereo(out, sr, c_start, np.column_stack((pad_l, pad_r)) * c_env[:, None], gain=0.042)

    # Flowing crystalline arpeggio notes
    step_s = 0.22
    t_note = 0.15
    idx = 0
    while t_note < dur_s - 0.35:
        ci = min(len(chords) - 1, int(t_note / chord_dur))
        arp_freqs = chords[ci][1:]  # upper 4 voices
        f = arp_freqs[idx % len(arp_freqs)] * (2.0 if (idx % 8 == 6) else 1.0)
        ndur = min(0.55, dur_s - t_note)
        nn = int(round(ndur * sr))
        nt = np.arange(nn, dtype=np.float64) / sr
        tone = (
            0.75 * np.sin(2.0 * np.pi * f * nt)
            + 0.20 * np.sin(2.0 * np.pi * (f * 2.0) * nt) * np.exp(-nt / 0.09)
        )
        nenv = np.minimum(1.0, nt / 0.008) * np.exp(-nt / 0.22) * envelope_fade(nn, sr, 0.004, 0.06)
        pan = 0.32 * np.sin(idx * 0.85)
        # Surge gently in energy
        surge = 0.65 + 0.35 * np.clip(t_note / dur_s, 0.0, 1.0)
        add_stereo(out, sr, t_note, pan_stereo(tone * nenv, pan), gain=0.14 * surge)
        t_note += step_s
        idx += 1

    out = apply_reverb(out, ir, wet=0.38)
    out *= envelope_fade(n, sr, fade_in_s=1.2, fade_out_s=0.85)[:, None]
    return out


def synth_felt_piano_note(sr: int, freq: float, dur_s: float = 3.2, vel: float = 0.8) -> np.ndarray:
    """Warm, intimate felt-piano note (soft hammer thump + warm damped harmonics)."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr

    # Warm felt-damped partials (very gentle >3rd harmonic)
    tone = (
        1.00 * np.sin(2.0 * np.pi * freq * t) * np.exp(-t / 1.85)
        + 0.34 * np.sin(2.0 * np.pi * (freq * 2.0) * t) * np.exp(-t / 1.05)
        + 0.10 * np.sin(2.0 * np.pi * (freq * 3.0) * t) * np.exp(-t / 0.55)
        + 0.03 * np.sin(2.0 * np.pi * (freq * 4.0) * t) * np.exp(-t / 0.28)
    )
    # Soft mechanical felt hammer knock
    hammer = np.sin(2.0 * np.pi * 165.0 * t) * np.exp(-t / 0.016) * 0.11
    attack = np.minimum(1.0, t / 0.014)
    sig = (tone * attack + hammer) * envelope_fade(n, sr, 0.003, 0.25) * vel
    return sig


def synth_pale_blue_dot_bed(sr: int, dur_s: float, ir: np.ndarray) -> np.ndarray:
    """s04a (69.4 -> 80.0s): Emotional drop to sparse felt-piano & soft string halo."""
    n = int(round(dur_s * sr))
    out = np.zeros((n, 2), dtype=np.float64)
    t = np.arange(n, dtype=np.float64) / sr

    # Sparse Pale Blue Dot piano notes (D major / B minor reflection)
    notes = [
        (0.45, 293.66, 3.6, 0.85, -0.18),  # D4
        (2.10, 220.00, 3.4, 0.72, 0.15),   # A3
        (3.85, 369.99, 3.8, 0.80, 0.22),   # F#4
        (5.90, 329.63, 3.6, 0.76, -0.15),  # E4
        (7.70, 293.66, 3.5, 0.70, 0.05),   # D4
        (8.90, 246.94, 3.2, 0.65, -0.10),  # B3
    ]
    for onset, freq, ndur, vel, pan in notes:
        if onset < dur_s - 0.3:
            p_sig = synth_felt_piano_note(sr, freq, min(ndur, dur_s - onset + 0.6), vel)
            add_stereo(out, sr, onset, pan_stereo(p_sig, pan), gain=0.19)

    # Soft string halo (D3, A3, F#4)
    halo_l = (
        0.50 * np.sin(2.0 * np.pi * 146.83 * t)
        + 0.36 * np.sin(2.0 * np.pi * 220.00 * t)
        + 0.24 * np.sin(2.0 * np.pi * 369.99 * t)
    )
    halo_r = (
        0.50 * np.sin(2.0 * np.pi * 147.20 * t)
        + 0.36 * np.sin(2.0 * np.pi * 219.50 * t)
        + 0.24 * np.sin(2.0 * np.pi * 370.85 * t)
    )
    halo = np.column_stack((halo_l, halo_r)) * envelope_fade(n, sr, 1.4, 1.6)[:, None]
    out += halo * 0.055

    out = apply_reverb(out, ir, wet=0.45)
    out *= envelope_fade(n, sr, fade_in_s=0.35, fade_out_s=0.9)[:, None]
    return out


def synth_heliopause_wind(sr: int, dur_s: float, ir: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """s04b (79.8 -> 89.923s): Airy heliopause magnetic boundary crossing wind."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr

    nz_l = rng.standard_normal(n)
    nz_r = rng.standard_normal(n)
    band1 = np.column_stack((
        fft_bandpass(nz_l, sr, low_hz=180.0, high_hz=540.0),
        fft_bandpass(nz_r, sr, low_hz=180.0, high_hz=540.0),
    ))
    band2 = np.column_stack((
        fft_bandpass(nz_l, sr, low_hz=520.0, high_hz=1450.0),
        fft_bandpass(nz_r, sr, low_hz=520.0, high_hz=1450.0),
    ))

    swirl_l = 0.55 + 0.45 * np.sin(2.0 * np.pi * 0.22 * t)
    swirl_r = 0.55 + 0.45 * np.sin(2.0 * np.pi * 0.22 * t + 1.8)
    wind = band1 * 0.55 + band2 * np.column_stack((swirl_l, swirl_r)) * 0.45

    # Magnetic boundary shimmer tone right as Voyager crosses at start of s04b
    crossing = (
        np.sin(2.0 * np.pi * 293.66 * t) * 0.5
        + np.sin(2.0 * np.pi * 440.00 * t) * 0.35
    ) * np.exp(-t / 2.2) * np.minimum(1.0, t / 0.45)
    wind += np.column_stack((crossing, crossing)) * 0.14

    wind = apply_reverb(wind, ir, wet=0.36)
    wind *= envelope_fade(n, sr, fade_in_s=1.1, fade_out_s=1.0)[:, None]
    return wind * 0.17


def synth_s05_heartbeat(
    sr: int,
    start_s: float,
    dur_s: float,
    ir: np.ndarray,
    rng: np.random.Generator,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    s05 (89.923 -> 115.910s): Sparse, solemn nuclear-battery electronic heartbeat slowing
    gently across the scene + subtle power-down relay clicks (105-112s).
    Returns (music_bed, foley_clicks).
    """
    n = int(round(dur_s * sr))
    music = np.zeros((n, 2), dtype=np.float64)
    foley = np.zeros((n, 2), dtype=np.float64)
    t = np.arange(n, dtype=np.float64) / sr

    # Cold lonely icy pad (D2 + E3 minor/suspended darkness)
    icy_l = 0.55 * np.sin(2.0 * np.pi * 73.42 * t) + 0.25 * np.sin(2.0 * np.pi * 164.81 * t)
    icy_r = 0.55 * np.sin(2.0 * np.pi * 73.65 * t) + 0.25 * np.sin(2.0 * np.pi * 164.20 * t)
    music += np.column_stack((icy_l, icy_r)) * envelope_fade(n, sr, 1.0, 1.2)[:, None] * 0.055

    # Decelerating RTG heartbeat: IBI slows from 0.88s (~68 BPM) to 1.42s (~42 BPM)
    t_beat = 0.35
    while t_beat < dur_s - 0.55:
        u = np.clip(t_beat / dur_s, 0.0, 1.0)
        ibi = 0.88 + 0.54 * (u ** 1.15)
        power_fade = 1.0 - 0.32 * (u ** 1.5)

        for sub_offset, pitch_hi, amp_scale in [(0.0, 56.0, 1.0), (0.21 * (ibi / 0.9), 48.0, 0.68)]:
            bt = t_beat + sub_offset
            if bt >= dur_s - 0.15:
                continue
            bn = int(round(0.28 * sr))
            b_t = np.arange(bn, dtype=np.float64) / sr
            f_thump = 34.0 + (pitch_hi - 34.0) * np.exp(-b_t / 0.045)
            thump = np.sin(2.0 * np.pi * np.cumsum(f_thump) / sr) * np.exp(-b_t / 0.095) * np.minimum(1.0, b_t / 0.004)
            # Delicate electronic RTG pulse blip on the primary beat
            blip = 0.0
            if sub_offset == 0.0:
                blip = np.sin(2.0 * np.pi * 880.0 * b_t) * np.exp(-b_t / 0.022) * np.minimum(1.0, b_t / 0.002) * 0.08
            pulse = (thump + blip) * envelope_fade(bn, sr, 0.002, 0.04) * amp_scale * power_fade
            add_stereo(music, sr, bt, np.column_stack((pulse, pulse)), gain=0.22)

        t_beat += ibi

    # Subtle power-down relay clicks + short capacitor spindown (absolute 105-112s -> relative ~15.1 to 22.1s)
    relay_abs_times = [105.35, 107.10, 108.85, 110.60, 111.95]
    for idx, abs_t in enumerate(relay_abs_times):
        rel_t = abs_t - start_s
        if 0.0 < rel_t < dur_s - 0.5:
            rn = int(round(0.45 * sr))
            rt = np.arange(rn, dtype=np.float64) / sr
            click_nz = fft_bandpass(rng.standard_normal(rn), sr, low_hz=1400.0, high_hz=6200.0)
            click = click_nz * np.exp(-rt / 0.006) * np.minimum(1.0, rt / 0.0008) * 0.45
            # Tiny descending power-off hum
            f_down = 230.0 * np.exp(-rt / 0.16) + 55.0
            hum = np.sin(2.0 * np.pi * np.cumsum(f_down) / sr) * np.exp(-rt / 0.14) * np.minimum(1.0, rt / 0.005) * 0.18
            pan = -0.35 + 0.18 * idx
            sig = pan_stereo((click + hum) * envelope_fade(rn, sr, 0.001, 0.05), pan)
            add_stereo(foley, sr, rel_t, sig, gain=0.14)

    music = apply_reverb(music, ir, wet=0.28)
    music *= envelope_fade(n, sr, fade_in_s=0.8, fade_out_s=0.9)[:, None]
    return music, foley


def synth_golden_record_pad(sr: int, dur_s: float, ir: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """s06 (115.910 -> 143.385s): Luminous Dmaj9 harmonic pad + warm golden record acoustic shimmer."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr

    # Dmaj9 voicing: D2, A2, D3, F#3, A3, C#4, E4
    voicing = [
        (73.42, 0.28, 0.0018),
        (110.00, 0.24, -0.0020),
        (146.83, 0.22, 0.0024),
        (185.00, 0.18, -0.0026),
        (220.00, 0.16, 0.0022),
        (277.18, 0.13, -0.0030),
        (329.63, 0.11, 0.0028),
    ]
    pad_l = np.zeros(n, dtype=np.float64)
    pad_r = np.zeros(n, dtype=np.float64)
    for fi, (f, amp, det) in enumerate(voicing):
        lfo = 0.80 + 0.20 * np.sin(2.0 * np.pi * (0.08 + 0.015 * fi) * t + fi)
        pad_l += amp * lfo * (np.sin(2.0 * np.pi * f * t) + 0.12 * np.sin(2.0 * np.pi * f * 2.0 * t))
        pad_r += amp * lfo * (np.sin(2.0 * np.pi * (f * (1.0 + det)) * t + 0.7) + 0.12 * np.sin(2.0 * np.pi * f * 2.0 * (1.0 + det) * t))

    out = np.column_stack((pad_l, pad_r)) * 0.11

    # Delicate Golden Record acoustic harmonic glints (celesta/harp-like overtones)
    glints = [
        (1.6, 587.33, -0.25),   # D5
        (3.4, 440.00, 0.20),    # A4
        (5.5, 554.37, -0.15),   # C#5
        (9.2, 659.25, 0.25),    # E5
        (12.8, 369.99, -0.20),  # F#4
        (16.4, 554.37, 0.18),   # C#5
        (20.1, 440.00, -0.15),  # A4
        (23.5, 587.33, 0.12),   # D5
    ]
    for onset, freq, pan in glints:
        if onset < dur_s - 0.5:
            gn = int(round(min(2.6, dur_s - onset) * sr))
            gt = np.arange(gn, dtype=np.float64) / sr
            bell = (
                0.76 * np.sin(2.0 * np.pi * freq * gt) * np.exp(-gt / 0.95)
                + 0.20 * np.sin(2.0 * np.pi * (freq * 2.0) * gt) * np.exp(-gt / 0.40)
                + 0.04 * np.sin(2.0 * np.pi * (freq * 3.0) * gt) * np.exp(-gt / 0.20)
            ) * np.minimum(1.0, gt / 0.012) * envelope_fade(gn, sr, 0.005, 0.25)
            add_stereo(out, sr, onset, pan_stereo(bell, pan), gain=0.095)

    # Subtle warm ocean-wave / golden-record air breath around 10-14s into s06
    ocean_n = int(round(4.5 * sr))
    ot = np.arange(ocean_n, dtype=np.float64) / sr
    ocean_nz = np.column_stack((rng.standard_normal(ocean_n), rng.standard_normal(ocean_n)))
    ocean_nz = fft_bandpass(ocean_nz, sr, low_hz=220.0, high_hz=1100.0)
    ocean_env = (np.sin(np.pi * (ot / 4.5)) ** 1.8) * 0.055
    add_stereo(out, sr, 10.2, ocean_nz * ocean_env[:, None], gain=1.0)

    out = apply_reverb(out, ir, wet=0.44)
    out *= envelope_fade(n, sr, fade_in_s=1.2, fade_out_s=1.1)[:, None]
    return out


def synth_s07_swell(sr: int, dur_s: float, ir: np.ndarray) -> np.ndarray:
    """s07 (143.385 -> 161.651s): Sweeping awe-filled interstellar swell fading peacefully to silence."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr

    # Wide Dmaj9 / D5 interstellar string-choir swell peaking around ~11.5s into s07 (154.9s abs)
    swell_curve = np.sin(np.pi * np.clip(t / (dur_s - 0.5), 0.0, 1.0)) ** 1.15
    # Peacefully fade completely to zero before the end of s07 (161.651s)
    tail_fade = 1.0 - np.clip((t - (dur_s - 4.8)) / 4.5, 0.0, 1.0)
    tail_fade = 0.5 * (1.0 - np.cos(np.pi * tail_fade))
    env = (0.35 + 0.65 * swell_curve) * tail_fade

    freqs_l = [73.42, 110.00, 146.83, 220.00, 293.66, 369.99, 440.00, 587.33]
    amps = [0.30, 0.24, 0.24, 0.20, 0.16, 0.12, 0.11, 0.07]
    pad_l = np.zeros(n, dtype=np.float64)
    pad_r = np.zeros(n, dtype=np.float64)
    for fi, (f, a) in enumerate(zip(freqs_l, amps)):
        det = 1.0 + (0.0028 if fi % 2 == 0 else -0.0026)
        pad_l += a * (np.sin(2.0 * np.pi * f * t) + 0.14 * np.sin(2.0 * np.pi * f * 2.0 * t))
        pad_r += a * (np.sin(2.0 * np.pi * (f * det) * t + 0.8) + 0.14 * np.sin(2.0 * np.pi * (f * det * 2.0) * t))

    out = np.column_stack((pad_l, pad_r)) * env[:, None] * 0.13
    out = apply_reverb(out, ir, wet=0.45)
    # Enforce absolute silence over final 0.15s
    fade_end = np.ones(n, dtype=np.float64)
    end_zeros = int(round(0.15 * sr))
    fade_end[-end_zeros:] = 0.0
    ramp_len = int(round(0.45 * sr))
    if ramp_len + end_zeros < n:
        s_idx = n - end_zeros - ramp_len
        fade_end[s_idx:s_idx + ramp_len] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, ramp_len)))
    out *= envelope_fade(n, sr, fade_in_s=1.2, fade_out_s=0.1)[:, None] * fade_end[:, None]
    return out


def synth_final_harmonic_bell(sr: int, dur_s: float = 1.40) -> np.ndarray:
    """s07 (160.2s): Peaceful final crystalline Dmaj9 harmonic bell decaying cleanly to silence."""
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    # D5 (587.33), A5 (880.00), E6 (1318.51)
    bell_l = (
        0.65 * np.sin(2.0 * np.pi * 587.33 * t) * np.exp(-t / 0.42)
        + 0.25 * np.sin(2.0 * np.pi * 880.00 * t) * np.exp(-t / 0.36)
        + 0.12 * np.sin(2.0 * np.pi * 1318.51 * t) * np.exp(-t / 0.28)
    )
    bell_r = (
        0.65 * np.sin(2.0 * np.pi * 587.75 * t) * np.exp(-t / 0.42)
        + 0.25 * np.sin(2.0 * np.pi * 879.40 * t) * np.exp(-t / 0.36)
        + 0.12 * np.sin(2.0 * np.pi * 1319.30 * t) * np.exp(-t / 0.28)
    )
    out = np.column_stack((bell_l, bell_r)) * np.minimum(1.0, t / 0.008)[:, None]
    out *= envelope_fade(n, sr, fade_in_s=0.004, fade_out_s=0.22)[:, None]
    return out * 0.14


# ---------------------------------------------------------------------------
# FFmpeg 2-Pass Loudnorm & Verification
# ---------------------------------------------------------------------------

def extract_loudnorm_json(stderr_text: str) -> dict:
    """Extract the JSON stats block printed by FFmpeg loudnorm."""
    matches = re.findall(r"\{[^{}]*\}", stderr_text, flags=re.DOTALL)
    if not matches:
        raise RuntimeError(f"Could not parse FFmpeg loudnorm JSON output:\n{stderr_text}")
    return json.loads(matches[-1])


def master_with_ffmpeg(raw_wav: Path, master_mp3: Path, sr: int) -> dict:
    """Run 2-pass FFmpeg loudnorm to -14.0 LUFS / -1.65 dBTP pre-encode ceiling."""
    master_mp3.parent.mkdir(parents=True, exist_ok=True)

    pass1_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-i", str(raw_wav),
        "-af", f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json",
        "-f", "null", "-",
    ]
    p1 = subprocess.run(pass1_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    stats = extract_loudnorm_json(p1.stderr)

    ln_filter = (
        f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA={TARGET_LRA}"
        f":measured_I={stats['input_i']}"
        f":measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}"
        f":measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
        f":linear=true:print_format=json"
    )
    pass2_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-i", str(raw_wav),
        "-af", ln_filter,
        "-ar", str(sr), "-ac", "2", "-c:a", "libmp3lame", "-b:a", "320k",
        str(master_mp3),
    ]
    subprocess.run(pass2_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)

    # Verify final encoded MP3 duration & actual post-encode LUFS / dBTP
    dur_out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(master_mp3),
        ],
        text=True,
    ).strip()
    verify_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-i", str(master_mp3),
        "-af", f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA={TARGET_LRA}:print_format=json",
        "-f", "null", "-",
    ]
    pv = subprocess.run(verify_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    v_stats = extract_loudnorm_json(pv.stderr)
    return {
        "duration_s": float(dur_out),
        "integrated_lufs": float(v_stats["input_i"]),
        "true_peak_dbtp": float(v_stats["input_tp"]),
        "lra_lu": float(v_stats["input_lra"]),
    }


# ---------------------------------------------------------------------------
# Main Orchestration
# ---------------------------------------------------------------------------

def build_soundtrack(include_vo: bool = True) -> None:
    with open(BEATS_PATH, "r", encoding="utf-8") as f:
        beats = json.load(f)

    sr, vo_mono = load_vo_mono(VO_PATH)
    n = len(vo_mono)
    total_dur = n / sr
    shots = beats["shots"]
    number_cues = beats.get("number_cues", [])

    rng = np.random.default_rng(20261118)
    ir_space = make_space_reverb_ir(sr, decay_s=2.4, seed=101)
    vo_norm = compute_vo_norm(vo_mono, sr)

    music_bus = np.zeros((n, 2), dtype=np.float64)
    foley_bus = np.zeros((n, 2), dtype=np.float64)
    ui_bus = np.zeros((n, 2), dtype=np.float64)

    # ---- s01 (0.0 -> 13.465s): Drone + radar pings + riser + 12.65s SLAM IMPACT ----
    s01 = shots["s01"]
    # Drone yields briefly right at the 12.65s contact-loss slam
    add_stereo(music_bus, sr, 0.0, synth_interstellar_drone(sr, 12.68, ir_space), gain=1.0)
    for t_ping, f_ping, p_ping in [
        (1.75, 1174.66, -0.30),
        (4.65, 1318.51, 0.28),
        (7.90, 1174.66, -0.24),
        (10.35, 1479.98, 0.26),
    ]:
        add_stereo(foley_bus, sr, t_ping, synth_radar_ping(sr, f_ping, p_ping), gain=0.11)

    add_stereo(foley_bus, sr, 11.70, synth_tension_riser(sr, 0.95, rng), gain=1.0)
    add_stereo(ui_bus, sr, 12.65, synth_slam_impact(sr, ir_space, rng), gain=1.0)

    # ---- s02 (13.465 -> 44.011s): 116 BPM kinetic synth pulse + light whooshes ----
    s02 = shots["s02"]
    add_stereo(music_bus, sr, s02["start"], synth_s02_pulse(sr, s02["start"], s02["end"], ir_space, rng), gain=1.0)
    for t_w, w_dur, p0, p1 in [
        (13.85, 0.85, -0.75, 0.75),
        (20.20, 0.95, 0.75, -0.75),
        (24.40, 0.90, -0.70, 0.70),
        (35.30, 1.35, -0.85, 0.85),
    ]:
        add_stereo(foley_bus, sr, t_w, synth_light_whoosh(sr, w_dur, p0, p1, rng), gain=0.85)

    # ---- s03 (44.011 -> 69.399s): Rocket ignition (44.1-50.0s) + slingshot arpeggio ----
    s03 = shots["s03"]
    add_stereo(foley_bus, sr, 44.10, synth_rocket_rumble(sr, 5.90, rng), gain=1.0)
    arp_start = 49.40
    add_stereo(music_bus, sr, arp_start, synth_slingshot_arp(sr, s03["end"] - arp_start, ir_space), gain=1.0)
    # Jupiter & Saturn gravitational slingshot whooshes
    add_stereo(foley_bus, sr, 57.40, synth_light_whoosh(sr, 1.15, -0.75, 0.75, rng), gain=0.72)
    add_stereo(foley_bus, sr, 61.25, synth_light_whoosh(sr, 1.25, 0.80, -0.80, rng), gain=0.82)

    # ---- s04 (69.399 -> 89.923s): Pale Blue Dot felt piano + heliopause wind ----
    s04 = shots["s04"]
    add_stereo(music_bus, sr, 69.40, synth_pale_blue_dot_bed(sr, 80.10 - 69.40, ir_space), gain=1.0)
    add_stereo(foley_bus, sr, 79.80, synth_heliopause_wind(sr, s04["end"] - 79.80, ir_space, rng), gain=1.0)

    # ---- s05 (89.923 -> 115.910s): Decelerating RTG heartbeat + relay clicks ----
    s05 = shots["s05"]
    s05_music, s05_foley = synth_s05_heartbeat(sr, s05["start"], s05["end"] - s05["start"], ir_space, rng)
    add_stereo(music_bus, sr, s05["start"], s05_music, gain=1.0)
    add_stereo(foley_bus, sr, s05["start"], s05_foley, gain=1.0)

    # ---- s06 (115.910 -> 143.385s): Luminous Dmaj9 pad + Golden Record shimmer ----
    s06 = shots["s06"]
    add_stereo(music_bus, sr, s06["start"], synth_golden_record_pad(sr, s06["end"] - s06["start"], ir_space, rng), gain=1.0)

    # ---- s07 (143.385 -> 161.651s): Interstellar swell + final harmonic bell (160.2s) ----
    s07 = shots["s07"]
    add_stereo(music_bus, sr, s07["start"], synth_s07_swell(sr, s07["end"] - s07["start"], ir_space), gain=1.0)
    add_stereo(ui_bus, sr, 160.20, synth_final_harmonic_bell(sr, min(1.42, total_dur - 160.20)), gain=1.0)

    # ---- Telemetry chimes on EVERY `number_cues` timestamp (1750-2200 Hz, -20 dB) ----
    tick_palette = [1865.0, 1976.0, 2093.0, 1760.0, 2180.0]
    for idx, cue in enumerate(number_cues):
        freq = tick_palette[idx % len(tick_palette)]
        pan = -0.18 if (idx % 2 == 0) else 0.18
        add_ui_tick(ui_bus, sr, float(cue["start"]), freq=freq, db=-20.0, pan=pan)

    # ---- Dynamic Sidechain Ducking + Dynamic 900-4000 Hz Vocal Pocket EQ Carve ----
    music_duck_gain = (1.0 - 0.56 * vo_norm)[:, None]
    music_ducked = music_bus * music_duck_gain
    music_pocket = fft_bandpass(music_ducked, sr, low_hz=900.0, high_hz=4000.0)
    music_carved = music_ducked - (0.58 * vo_norm[:, None]) * music_pocket

    foley_duck_gain = (1.0 - 0.42 * vo_norm)[:, None]
    foley_ducked = foley_bus * foley_duck_gain
    foley_pocket = fft_bandpass(foley_ducked, sr, low_hz=900.0, high_hz=4000.0)
    foley_carved = foley_ducked - (0.35 * vo_norm[:, None]) * foley_pocket

    bed_stereo = music_carved + foley_carved + ui_bus

    if include_vo:
        vo_stereo = np.column_stack((vo_mono, vo_mono))
        raw_mix = vo_stereo + bed_stereo
    else:
        raw_mix = bed_stereo

    # Smooth safety saturation / peak ceiling before 16-bit WAV export
    peak = np.max(np.abs(raw_mix))
    if peak > 0.94:
        raw_mix = np.tanh(raw_mix * (0.92 / peak)) / np.tanh(0.92) * 0.94

    # Enforce peaceful absolute silence at exact end (161.651s)
    end_fade_n = min(n, int(round(0.06 * sr)))
    raw_mix[-end_fade_n:] *= np.linspace(1.0, 0.0, end_fade_n)[:, None]

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    pcm16 = np.clip(np.round(raw_mix * 32767.0), -32768, 32767).astype(np.int16)
    wavfile.write(str(RAW_WAV_PATH), sr, pcm16)

    metrics = master_with_ffmpeg(RAW_WAV_PATH, MASTER_MP3_PATH, sr)
    print(f"Wrote raw mix: {RAW_WAV_PATH} ({total_dur:.3f}s, {sr} Hz)")
    print(f"Wrote master:  {MASTER_MP3_PATH}")
    print(
        f"Verified MP3:  duration={metrics['duration_s']:.3f}s | "
        f"I={metrics['integrated_lufs']:.2f} LUFS | "
        f"TP={metrics['true_peak_dbtp']:.2f} dBTP | "
        f"LRA={metrics['lra_lu']:.2f} LU"
    )
    print(f"Number cues ticked: {len(number_cues)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize and master documentary soundtrack.")
    parser.add_argument(
        "--music-only",
        action="store_true",
        help="Export only the ducked/carved score & SFX bed without mixing vo.wav.",
    )
    args = parser.parse_args()
    build_soundtrack(include_vo=not args.music_only)


if __name__ == "__main__":
    main()
