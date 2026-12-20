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
            struct.pack_into("<hh", buf, i * 4, int(clamp(left[i]) * 32767), int(clamp(right[i]) * 32767))
        wf.writeframes(buf)


def add_bell(left, right, t0, freq, dur, amp, pan=0.0):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    lg, rg = math.sqrt(0.5 * (1.0 - pan)), math.sqrt(0.5 * (1.0 + pan))
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            env = min(1.0, dt / 0.008) * math.exp(-dt * (4.2 / max(0.2, dur)))
            sig = math.sin(2 * math.pi * freq * dt) * 0.72 + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.22 * math.exp(-dt * 6.0)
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
            env = min(1.0, dt / 0.004) * math.exp(-dt * 8.0)
            sig = math.sin(2 * math.pi * freq * dt) * 0.65 + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.25 * math.exp(-dt * 12.0)
            v = sig * env * amp
            left[idx] += v * lg
            right[idx] += v * rg


def add_sub_hit(left, right, t0, f_start=115.0, f_end=36.0, dur=0.7, amp=0.52):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            freq = f_end + (f_start - f_end) * math.exp(-dt * 9.0)
            phase += 2 * math.pi * freq / SR
            env = min(1.0, dt / 0.005) * math.exp(-dt * 5.0)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_drop_plink(left, right, t0, f0=680.0, f1=1450.0, dur=0.14, amp=0.28):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            freq = f0 + (f1 - f0) * p
            phase += 2 * math.pi * freq / SR
            env = math.sin(math.pi * p) * math.exp(-dt * 14.0)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_noise_fx(left, right, t0, dur=0.5, amp=0.22, kind="whoosh", seed=13):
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
            if kind == "tick":
                env = math.exp(-dt * 45.0)
                v = noise * env * amp
            elif kind == "pop":
                env = math.exp(-dt * 28.0)
                v = (noise * 0.4 + math.sin(2 * math.pi * 240 * dt * math.exp(-dt * 8)) * 0.6) * env * amp
            else:
                env = math.sin(math.pi * p) ** 1.6
                lp = lp * 0.84 + noise * 0.16
                v = lp * env * amp
            left[idx] += v * 0.95
            right[idx] += v * 0.95


def main():
    with open(BEATS_PATH, "r", encoding="utf-8") as f:
        beats = json.load(f)
    total_dur = beats["total_duration"]
    n_samples = int((total_dur + 0.5) * SR)
    bed_l = [0.0] * n_samples
    bed_r = [0.0] * n_samples
    sfx_l = [0.0] * n_samples
    sfx_r = [0.0] * n_samples

    # 118 BPM mysterious playful thriller groove (E minor -> C -> D -> Bm)
    beat_sec = 60.0 / 118.0
    chords = [
        (164.81, 246.94, 329.63, 392.00),  # Em
        (130.81, 261.63, 329.63, 392.00),  # C
        (146.83, 293.66, 369.99, 440.00),  # D
        (123.47, 246.94, 293.66, 369.99),  # Bm
    ]
    mel = [329.63, 392.00, 493.88, 440.00, 392.00, 369.99, 329.63, 293.66]

    t = 0.0
    step = 0
    while t < total_dur - 0.35:
        ch = chords[(step // 4) % len(chords)]
        in_wait = 45.95 <= t <= 47.65
        in_finale = t >= 62.74

        if not in_wait:
            if step % 2 == 0:
                add_pluck(bed_l, bed_r, t, ch[0], 0.42, 0.11 if not in_finale else 0.08, pan=-0.12)
            note = ch[1 + (step % 3)]
            if in_finale:
                add_bell(bed_l, bed_r, t, note * 1.5, 0.9, 0.075, pan=(0.3 if step % 2 else -0.3))
            else:
                add_pluck(bed_l, bed_r, t, note, 0.30, 0.06, pan=(0.24 if step % 2 else -0.24))
            if step % 4 == 0:
                add_bell(bed_l, bed_r, t, mel[(step // 4) % len(mel)], 0.8, 0.052, pan=0.1)
        else:
            # Midnight hourglass ticking suspense!
            if step % 2 == 0:
                add_noise_fx(sfx_l, sfx_r, t, dur=0.06, amp=0.20, kind="tick", seed=99 + step)
                add_sub_hit(bed_l, bed_r, t, f_start=72, f_end=38, dur=0.18, amp=0.09)

        step += 1
        t += beat_sec * 0.5

    # Surgical Foley synced to Declan Sage beats.json (72.254s)
    add_drop_plink(sfx_l, sfx_r, 1.35, 720, 1520, 0.16, 0.30)  # Poison drop splash!
    add_sub_hit(sfx_l, sfx_r, 1.50, 110, 36, 0.65, 0.45)
    add_noise_fx(sfx_l, sfx_r, 7.35, 0.45, 0.24, "whoosh", 19)  # Match-cut to palace crisis

    # Aria entrance chime & chalk ticks
    add_bell(sfx_l, sfx_r, 15.20, 659.25, 0.8, 0.11)
    for k in range(6):
        add_noise_fx(sfx_l, sfx_r, 30.0 + k * 0.25, 0.05, 0.16, "tick", 31 + k)

    # Liquid droplet plinks on Goblet #4 (37.8s) & Goblet #7 (40.1s)
    add_drop_plink(sfx_l, sfx_r, 37.8, 820, 1680, 0.14, 0.28)
    add_drop_plink(sfx_l, sfx_r, 40.1, 860, 1740, 0.14, 0.28)

    # Guards gulp (44.6s) & dawn bell (47.65s)
    add_sub_hit(sfx_l, sfx_r, 44.6, 130, 52, 0.25, 0.28)
    add_bell(sfx_l, sfx_r, 47.65, 880.0, 1.1, 0.13)

    # Comic dizzy shimmer on sick guards (49.9 - 52.1s)
    for k in range(5):
        add_bell(sfx_l, sfx_r, 49.9 + k * 0.45, 520 + (k % 2) * 140, 0.35, 0.09, pan=(k % 2 - 0.5) * 0.6)

    # Barrel 330 reveal & cork POP + emerald smoke whoosh!
    add_sub_hit(sfx_l, sfx_r, 55.1, 125, 38, 0.6, 0.42)
    add_noise_fx(sfx_l, sfx_r, 58.85, 0.18, 0.34, "pop", 71)
    add_noise_fx(sfx_l, sfx_r, 58.95, 0.65, 0.26, "whoosh", 77)
    add_sub_hit(sfx_l, sfx_r, 61.2, 95, 34, 0.55, 0.36)

    # Finale binary shimmer
    add_bell(sfx_l, sfx_r, 65.70, 659.25, 1.2, 0.10)
    add_bell(sfx_l, sfx_r, 70.05, 987.77, 1.4, 0.10)

    bed_wav = os.path.join(CACHE_DIR, "music_bed.wav")
    sfx_wav = os.path.join(CACHE_DIR, "sfx_layer.wav")
    write_stereo_wav(bed_wav, bed_l, bed_r)
    write_stereo_wav(sfx_wav, sfx_l, sfx_r)

    raw_mix = os.path.join(CACHE_DIR, "raw_mix.wav")
    fc = (
        "[0:a]highpass=f=85,acompressor=threshold=-18dB:ratio=3:attack=5:release=60,volume=1.18,asplit=2[vo][vo_sc];"
        "[1:a]volume=0.85[bed];"
        "[bed][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=260[bed_ducked];"
        "[2:a]highpass=f=120,volume=0.92[sfx];"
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
    print(f"Master soundtrack ready: {OUT_MP3}")


if __name__ == "__main__":
    main()
