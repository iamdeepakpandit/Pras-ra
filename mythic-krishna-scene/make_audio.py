#!/usr/bin/env python3
"""Generate a continuous devotional-ambient + river/cosmic soundscape bed (10s, stereo 44.1kHz WAV)."""
import math, wave, struct, os

SR = 44100
DUR = 10.0
N = int(SR * DUR)
OUT = os.path.join(os.path.dirname(__file__), "assets", "cosmic_river_bed.wav")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# Simple deterministic PRNG for water/wind shimmer
seed = 42
def rand_f():
    global seed
    seed = (1664525 * seed + 1013904223) & 0xFFFFFFFF
    return (seed / 2147483648.0) - 1.0

# Pre-smooth noise for ocean/river bed
lp_l = 0.0
lp_r = 0.0

with wave.open(OUT, "w") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    frames = bytearray()
    for i in range(N):
        t = i / SR
        # Warm C# / D devotional tanpura-like drone (D2=73.42, A2=110, D3=146.83, F#3=185.0, A3=220)
        swell = 0.72 + 0.28 * math.sin(2 * math.pi * 0.12 * t - 0.6)
        d2 = 0.28 * math.sin(2 * math.pi * 73.42 * t)
        a2 = 0.22 * math.sin(2 * math.pi * 110.0 * t + 0.3)
        d3 = 0.16 * math.sin(2 * math.pi * 146.83 * t + 0.7) * (0.8 + 0.2 * math.sin(2 * math.pi * 0.35 * t))
        fs3 = 0.10 * math.sin(2 * math.pi * 185.0 * t) * max(0.0, math.sin(2 * math.pi * 0.08 * t))
        pad_l = (d2 + a2 * 0.9 + d3 + fs3 * 1.1) * swell
        pad_r = (d2 + a2 * 1.1 + d3 * 0.9 + fs3 * 0.9) * swell

        # Soft temple bell / singing bowl partials at t=1.2s and t=5.4s
        bell = 0.0
        for bt, freq in [(1.2, 587.33), (5.4, 440.0)]:
            if t >= bt:
                dt = t - bt
                env = math.exp(-dt * 1.4) * (1.0 - math.exp(-dt * 60.0))
                bell += 0.16 * env * (math.sin(2 * math.pi * freq * dt) + 0.45 * math.sin(2 * math.pi * freq * 2.005 * dt))

        # Subtle filtered water/cosmic breeze shimmer
        n_l = rand_f()
        n_r = rand_f()
        lp_l = 0.96 * lp_l + 0.04 * n_l
        lp_r = 0.96 * lp_r + 0.04 * n_r
        wave_mod = 0.55 + 0.45 * math.sin(2 * math.pi * 0.22 * t)
        water_l = lp_l * 0.32 * wave_mod
        water_r = lp_r * 0.32 * wave_mod

        # Gentle riser into t=2.0s impact drop
        riser = 0.0
        if 0.0 <= t <= 2.1:
            p = t / 2.1
            riser = 0.12 * (p ** 2) * math.sin(2 * math.pi * (90 + 240 * p) * t)
        impact = 0.0
        if t >= 2.0:
            dt = t - 2.0
            impact = 0.30 * math.exp(-dt * 2.8) * math.sin(2 * math.pi * (55.0 + 30 * math.exp(-dt * 6.0)) * dt)

        l = max(-0.95, min(0.95, pad_l + bell + water_l + riser + impact))
        r = max(-0.95, min(0.95, pad_r + bell + water_r + riser + impact))
        frames += struct.pack("<hh", int(l * 32767), int(r * 32767))
    wf.writeframes(frames)

print("Wrote audio bed:", OUT)
