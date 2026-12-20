import json
import math
import os
import struct
import subprocess
import wave

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BEATS_PATH = os.path.join(BASE_DIR, "beats.json")
VO_WAV = os.path.join(BASE_DIR, "assets", "audio", "vo.wav")
CACHE_DIR = os.path.join(BASE_DIR, "cache")
OUT_MP3 = os.path.join(BASE_DIR, "assets", "audio", "soundtrack_master.mp3")

SR = 44100


def clamp(v, lo=-1.0, hi=1.0):
    return lo if v < lo else (hi if v > hi else v)


def write_stereo_wav(path, left, right):
    n = len(left)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray(n * 4)
        for i in range(n):
            struct.pack_into(
                "<hh",
                buf,
                i * 4,
                int(clamp(left[i]) * 32767),
                int(clamp(right[i]) * 32767),
            )
        wf.writeframes(buf)


def add_bell(left, right, t0, freq, dur, amp, pan=0.0):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    lg, rg = math.sqrt(0.5 * (1.0 - pan)), math.sqrt(0.5 * (1.0 + pan))
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            env = min(1.0, dt / 0.006) * math.exp(-dt * (4.2 / max(0.18, dur)))
            sig = (
                math.sin(2 * math.pi * freq * dt) * 0.68
                + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.24 * math.exp(-dt * 5.5)
                + math.sin(2 * math.pi * freq * 3.0 * dt) * 0.08 * math.exp(-dt * 9.0)
            )
            v = sig * env * amp
            left[idx] += v * lg
            right[idx] += v * rg


def add_pluck(left, right, t0, freq, dur, amp, pan=0.0):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    lg, rg = math.sqrt(0.5 * (1.0 - pan)), math.sqrt(0.5 * (1.0 + pan))
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            env = min(1.0, dt / 0.004) * math.exp(-dt * 8.5)
            sig = (
                math.sin(2 * math.pi * freq * dt) * 0.66
                + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.24 * math.exp(-dt * 11.0)
            )
            v = sig * env * amp
            left[idx] += v * lg
            right[idx] += v * rg


def add_sub_hit(left, right, t0, f0=115.0, f1=42.0, dur=0.55, amp=0.38):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            freq = f0 * ((f1 / f0) ** (p ** 0.65))
            phase += 2 * math.pi * freq / SR
            env = min(1.0, dt / 0.008) * math.exp(-dt * (5.2 / max(0.2, dur)))
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_crystal_shimmer(left, right, t0, base_freq=1760.0, amp=0.14):
    # Trio of sparkling diamond glints panned L/C/R
    notes = [
        (0.00, base_freq, 0.35, -0.35),
        (0.06, base_freq * 1.25, 0.38, 0.0),
        (0.12, base_freq * 1.5, 0.45, 0.35),
    ]
    for dt, f, d, pan in notes:
        add_bell(left, right, t0 + dt, f, d, amp, pan=pan)


def add_pancake_squish(left, right, t0, amp=0.34):
    # Hydraulic clamp snap + downward metallic cartoon boing-pancake drop
    i0 = int(t0 * SR)
    dur = 0.42
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            freq = 480.0 * math.exp(-p * 3.1) + 90.0 * math.sin(2 * math.pi * 22 * dt) * math.exp(-dt * 7.0)
            phase += 2 * math.pi * max(40.0, freq) / SR
            env = min(1.0, dt / 0.004) * math.exp(-dt * 6.8)
            v = (math.sin(phase) * 0.72 + math.sin(phase * 2.1) * 0.28) * env * amp
            left[idx] += v
            right[idx] += v


def add_noise_fx(left, right, t0, dur=0.55, amp=0.22, seed=31):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    rng = seed
    lp = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            rng = (rng * 1664525 + 1013904223) & 0xFFFFFFFF
            noise = (rng / 2147483648.0) - 1.0
            dt = i / SR
            p = dt / dur
            env = math.sin(math.pi * p) ** 1.35
            lp = lp * 0.80 + noise * 0.20
            v = lp * env * amp
            left[idx] += v * 0.94
            right[idx] += v * 0.94


def main():
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(BEATS_PATH, "r", encoding="utf-8") as f:
        beats = json.load(f)
    total_dur = beats["total_duration"]
    n_samples = int((total_dur + 0.5) * SR)
    bed_l = [0.0] * n_samples
    bed_r = [0.0] * n_samples
    sfx_l = [0.0] * n_samples
    sfx_r = [0.0] * n_samples

    # 116 BPM cosmic Kurzgesagt wonder + electronic pulse
    beat_sec = 60.0 / 116.0
    # E minor -> Cmaj7 -> D6 -> Bmin7 cosmic progression
    chords = [
        (164.81, 246.94, 329.63, 392.00),
        (130.81, 261.63, 329.63, 493.88),
        (146.83, 293.66, 369.99, 440.00),
        (123.47, 246.94, 329.63, 369.99),
    ]
    mel = [659.25, 783.99, 659.25, 587.33, 659.25, 783.99, 987.77, 783.99]

    t = 0.0
    step = 0
    while t < total_dur - 0.25:
        ch = chords[(step // 4) % len(chords)]
        if step % 2 == 0:
            add_pluck(bed_l, bed_r, t, ch[0], 0.42, 0.088, pan=-0.10)
        if step % 8 == 0:
            add_sub_hit(bed_l, bed_r, t, ch[0] * 0.55, ch[0] * 0.48, 0.45, 0.12)
        note = ch[1 + (step % 3)]
        add_pluck(bed_l, bed_r, t, note, 0.28, 0.056, pan=(0.26 if step % 2 else -0.26))
        if step % 4 == 0:
            add_bell(bed_l, bed_r, t, mel[(step // 4) % len(mel)], 0.58, 0.044, pan=0.08)
        step += 1
        t += beat_sec * 0.5

    # Synced Foley & cosmic accents matching exact beats.json (46.268s)
    # Shot 1 (0.00 - 5.002): Hook crystal hailstorm
    add_sub_hit(sfx_l, sfx_r, 0.12, 130.0, 48.0, 0.50, 0.30)
    add_crystal_shimmer(sfx_l, sfx_r, 1.35, 1760.0, 0.11)
    add_crystal_shimmer(sfx_l, sfx_r, 3.15, 2093.0, 0.12)

    # Shot 2 (5.002 - 12.467): Slice open Uranus cutaway + 4 concentric layers
    add_noise_fx(sfx_l, sfx_r, 5.02, 0.55, 0.22, 19)
    add_sub_hit(sfx_l, sfx_r, 5.30, 120.0, 44.0, 0.55, 0.34)
    add_bell(sfx_l, sfx_r, 8.98, 987.77, 0.45, 0.11, pan=-0.2)
    add_bell(sfx_l, sfx_r, 10.60, 1174.66, 0.45, 0.11, pan=0.2)

    # Shot 3 (12.467 - 20.980): Gauge sweeps 2M ATM -> Methane hexagons crushed into diamonds
    add_noise_fx(sfx_l, sfx_r, 12.50, 0.65, 0.18, 27)
    add_bell(sfx_l, sfx_r, 14.95, 880.0, 0.35, 0.10)              # Gauge hits redline
    add_sub_hit(sfx_l, sfx_r, 16.68, 145.0, 40.0, 0.65, 0.38)      # Hydraulic crush!
    add_crystal_shimmer(sfx_l, sfx_r, 18.85, 1975.53, 0.14)        # Solid diamond snap!

    # Shot 4 (20.980 - 27.420): Plunging through glowing 5,000 C superionic oceans
    add_noise_fx(sfx_l, sfx_r, 21.02, 0.85, 0.22, 43)
    add_crystal_shimmer(sfx_l, sfx_r, 23.00, 1760.0, 0.11)
    add_sub_hit(sfx_l, sfx_r, 24.75, 130.0, 45.0, 0.55, 0.34)

    # Shot 5 (27.420 - 33.388): Diamond piles vs Earth skyline scale reveal
    add_sub_hit(sfx_l, sfx_r, 27.46, 110.0, 42.0, 0.60, 0.34)
    add_crystal_shimmer(sfx_l, sfx_r, 29.30, 1567.98, 0.12)
    add_bell(sfx_l, sfx_r, 30.92, 1318.51, 0.70, 0.13)             # Skyline compare ping

    # Shot 6 (33.388 - 40.123): Mining ship enters -> titanium PANCAKED!
    add_bell(sfx_l, sfx_r, 33.44, 987.77, 0.42, 0.11)              # Mining drone card
    add_noise_fx(sfx_l, sfx_r, 35.65, 0.48, 0.20, 61)              # Pressure surge
    add_pancake_squish(sfx_l, sfx_r, 36.75, 0.36)                  # TITANIUM -> PANCAKE!
    add_sub_hit(sfx_l, sfx_r, 36.82, 115.0, 38.0, 0.55, 0.34)

    # Shot 7 (40.123 - 46.268): Uranus + Neptune twin storm finale
    add_noise_fx(sfx_l, sfx_r, 40.15, 0.65, 0.18, 79)
    add_crystal_shimmer(sfx_l, sfx_r, 41.20, 1760.0, 0.13)
    add_bell(sfx_l, sfx_r, 43.55, 1318.51, 1.15, 0.14)             # Wonder finale chime
    add_sub_hit(sfx_l, sfx_r, 43.55, 125.0, 42.0, 0.75, 0.30)

    bed_wav = os.path.join(CACHE_DIR, "music_bed.wav")
    sfx_wav = os.path.join(CACHE_DIR, "sfx_layer.wav")
    write_stereo_wav(bed_wav, bed_l, bed_r)
    write_stereo_wav(sfx_wav, sfx_l, sfx_r)

    raw_mix = os.path.join(CACHE_DIR, "raw_mix.wav")
    fc = (
        "[0:a]highpass=f=85,equalizer=f=2800:t=q:w=1.2:g=2.2,acompressor=threshold=-18dB:ratio=2.8:attack=5:release=60,volume=1.32,asplit=2[vo][vo_sc];"
        "[1:a]volume=0.70[bed];"
        "[bed][vo_sc]sidechaincompress=threshold=0.015:ratio=7:attack=15:release=260[bed_ducked];"
        "[2:a]highpass=f=90,volume=0.84[sfx];"
        "[vo][bed_ducked][sfx]amix=inputs=3:duration=first:dropout_transition=0:normalize=0,"
        f"atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", VO_WAV, "-i", bed_wav, "-i", sfx_wav, "-filter_complex", fc, "-map", "[mix]", "-c:a", "pcm_s16le", raw_mix],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    p1 = subprocess.run(
        ["ffmpeg", "-y", "-i", raw_mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "NUL" if os.name == "nt" else "/dev/null"],
        capture_output=True, text=True, check=True,
    )
    js_txt = p1.stderr[p1.stderr.rfind("{"):p1.stderr.rfind("}") + 1]
    stats = json.loads(js_txt)
    ln_filter = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", raw_mix, "-af", ln_filter, "-c:a", "libmp3lame", "-b:a", "192k", OUT_MP3],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    print(f"Master soundtrack ready: {OUT_MP3} (input_i={stats['input_i']}, target=-14 LUFS)")


if __name__ == "__main__":
    main()
