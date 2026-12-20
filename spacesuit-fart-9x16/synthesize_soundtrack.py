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
            env = min(1.0, dt / 0.006) * math.exp(-dt * (4.5 / max(0.18, dur)))
            sig = math.sin(2 * math.pi * freq * dt) * 0.72 + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.22 * math.exp(-dt * 7.0)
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
            env = min(1.0, dt / 0.004) * math.exp(-dt * 9.5)
            sig = math.sin(2 * math.pi * freq * dt) * 0.65 + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.25 * math.exp(-dt * 12.0)
            v = sig * env * amp
            left[idx] += v * lg
            right[idx] += v * rg


def add_comic_toot(left, right, t0, f_base=98.0, dur=0.44, amp=0.38):
    """Playful cartoon brassy-flutter bubble toot."""
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            flutter = 1.0 + 0.22 * math.sin(2 * math.pi * 29.0 * dt)
            freq = (f_base * (1.0 - 0.30 * p)) * flutter
            phase += 2 * math.pi * freq / SR
            env = math.sin(math.pi * p) ** 0.7
            # Softened saw/brass timbre with harmonic warmth
            sig = (
                0.55 * math.sin(phase)
                + 0.28 * math.sin(2 * phase)
                + 0.14 * math.sin(3 * phase)
                + 0.08 * math.sin(4 * phase)
            )
            v = sig * env * amp
            left[idx] += v
            right[idx] += v


def add_boing(left, right, t0, f0=220.0, f1=540.0, dur=0.28, amp=0.28):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            freq = f0 + (f1 - f0) * math.sin(math.pi * p * 0.6) + 35 * math.sin(2 * math.pi * 24 * dt)
            phase += 2 * math.pi * freq / SR
            env = min(1.0, dt / 0.008) * math.exp(-dt * 7.5)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_sub_hit(left, right, t0, f_start=118.0, f_end=38.0, dur=0.55, amp=0.45):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            freq = f_end + (f_start - f_end) * math.exp(-dt * 10.0)
            phase += 2 * math.pi * freq / SR
            env = min(1.0, dt / 0.005) * math.exp(-dt * 5.5)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_noise_fx(left, right, t0, dur=0.42, amp=0.24, kind="whoosh", seed=17):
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
                v = noise * math.exp(-dt * 45.0) * amp
            elif kind == "zap":
                v = (noise * 0.35 + math.sin(2 * math.pi * (1400 - 900 * p) * dt) * 0.65) * math.sin(math.pi * p) * amp
            else:
                env = math.sin(math.pi * p) ** 1.4
                lp = lp * 0.82 + noise * 0.18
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

    # 130 BPM quirky upbeat space-comedy groove (Am -> F -> G -> Em)
    beat_sec = 60.0 / 130.0
    chords = [
        (220.00, 261.63, 329.63, 392.00),  # Am7
        (174.61, 220.00, 261.63, 349.23),  # Fmaj7
        (196.00, 246.94, 293.66, 392.00),  # G
        (164.81, 246.94, 329.63, 392.00),  # Em
    ]
    mel = [523.25, 493.88, 440.00, 392.00, 440.00, 523.25, 587.33, 523.25]

    t = 0.0
    step = 0
    while t < total_dur - 0.25:
        ch = chords[(step // 4) % len(chords)]
        in_danger = 21.8 <= t <= 25.1
        in_finale = t >= 38.56

        if step % 2 == 0:
            add_pluck(bed_l, bed_r, t, ch[0], 0.34, 0.11 if not in_danger else 0.09, pan=-0.12)
        note = ch[1 + (step % 3)]
        if in_finale:
            add_bell(bed_l, bed_r, t, note * 1.5, 0.55, 0.075, pan=(0.3 if step % 2 else -0.3))
        else:
            add_pluck(bed_l, bed_r, t, note, 0.24, 0.068, pan=(0.25 if step % 2 else -0.25))
        if step % 4 == 0:
            add_bell(bed_l, bed_r, t, mel[(step // 4) % len(mel)], 0.55, 0.055, pan=0.1)

        if in_danger and step % 2 == 0:
            add_bell(sfx_l, sfx_r, t, 880.0 if (step // 2) % 2 == 0 else 660.0, 0.14, 0.07)

        step += 1
        t += beat_sec * 0.5

    # Surgical comedy foley synced to beats.json (44.498s)
    # Shot 1: Burrito rumble + comic space toot + hook impact!
    add_comic_toot(sfx_l, sfx_r, 2.55, f_base=108.0, dur=0.40, amp=0.40)
    add_sub_hit(sfx_l, sfx_r, 3.65, 130, 44, 0.40, 0.34)
    add_noise_fx(sfx_l, sfx_r, 5.95, 0.30, 0.22, "whoosh", 12)

    # Shot 2: Fan blast + nose boing!
    add_noise_fx(sfx_l, sfx_r, 8.50, 0.70, 0.26, "whoosh", 23)
    add_boing(sfx_l, sfx_r, 10.60, 260, 620, 0.26, 0.28)

    # Shot 3: Rocket myth vs sad wiggle!
    add_noise_fx(sfx_l, sfx_r, 12.60, 0.45, 0.24, "whoosh", 34)
    add_boing(sfx_l, sfx_r, 14.35, 420, 160, 0.25, 0.30)  # sad downward boing
    for k in range(3):
        add_boing(sfx_l, sfx_r, 17.30 + k * 0.36, 220 + k * 40, 290, 0.16, 0.18)

    # Shot 4: Flammable gas alarm & spark zap!
    add_bell(sfx_l, sfx_r, 22.35, 980.0, 0.24, 0.16)
    add_noise_fx(sfx_l, sfx_r, 23.60, 0.22, 0.26, "zap", 55)
    add_sub_hit(sfx_l, sfx_r, 24.05, 140, 40, 0.45, 0.38)

    # Shot 5: NASA hero save + charcoal suction whoosh + crisp blue clean chimes!
    add_bell(sfx_l, sfx_r, 25.40, 659.25, 0.75, 0.14)
    add_noise_fx(sfx_l, sfx_r, 29.85, 0.60, 0.25, "whoosh", 68)
    add_bell(sfx_l, sfx_r, 31.10, 1046.5, 0.65, 0.12)

    # Shot 6: Clank on "can't crack a window!" + low-bean chime
    add_sub_hit(sfx_l, sfx_r, 33.85, 210, 75, 0.25, 0.32)
    add_bell(sfx_l, sfx_r, 36.85, 783.99, 0.65, 0.11)

    # Shot 7: Playful micro-toot + burrito finale chime!
    add_comic_toot(sfx_l, sfx_r, 39.25, f_base=118.0, dur=0.30, amp=0.32)
    add_bell(sfx_l, sfx_r, 42.45, 880.0, 0.90, 0.12)
    add_boing(sfx_l, sfx_r, 43.30, 320, 720, 0.25, 0.22)

    bed_wav = os.path.join(CACHE_DIR, "music_bed.wav")
    sfx_wav = os.path.join(CACHE_DIR, "sfx_layer.wav")
    write_stereo_wav(bed_wav, bed_l, bed_r)
    write_stereo_wav(sfx_wav, sfx_l, sfx_r)

    raw_mix = os.path.join(CACHE_DIR, "raw_mix.wav")
    fc = (
        "[0:a]highpass=f=85,acompressor=threshold=-18dB:ratio=3:attack=5:release=60,volume=1.18,asplit=2[vo][vo_sc];"
        "[1:a]volume=0.85[bed];"
        "[bed][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=240[bed_ducked];"
        "[2:a]highpass=f=95,volume=0.94[sfx];"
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
