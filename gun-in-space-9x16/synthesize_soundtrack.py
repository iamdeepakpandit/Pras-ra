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
            env = min(1.0, dt / 0.006) * math.exp(-dt * (4.2 / max(0.18, dur)))
            sig = math.sin(2 * math.pi * freq * dt) * 0.72 + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.22 * math.exp(-dt * 6.5)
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
            env = min(1.0, dt / 0.004) * math.exp(-dt * 9.0)
            sig = math.sin(2 * math.pi * freq * dt) * 0.65 + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.25 * math.exp(-dt * 12.0)
            v = sig * env * amp
            left[idx] += v * lg
            right[idx] += v * rg


def add_sub_hit(left, right, t0, f_start=140.0, f_end=36.0, dur=0.55, amp=0.45):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            freq = f_end + (f_start - f_end) * math.exp(-dt * 10.0)
            phase += 2 * math.pi * freq / SR
            env = min(1.0, dt / 0.004) * math.exp(-dt * 5.5)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_zap(left, right, t0, f0=1250.0, f1=220.0, dur=0.26, amp=0.32):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            freq = f0 + (f1 - f0) * (p ** 0.7)
            phase += 2 * math.pi * freq / SR
            env = min(1.0, dt / 0.004) * math.exp(-dt * 10.0)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_noise_fx(left, right, t0, dur=0.42, amp=0.24, kind="whoosh", seed=21):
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
            if kind == "pop":
                v = (noise * 0.45 + math.sin(2 * math.pi * 240 * dt) * 0.55) * math.exp(-dt * 26.0) * amp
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

    # 128 BPM Kurzgesagt-inspired cosmic synth-arp groove (Dm -> Bb -> C -> Am)
    beat_sec = 60.0 / 128.0
    chords = [
        (146.83, 220.00, 261.63, 349.23),  # Dm7
        (116.54, 174.61, 220.00, 293.66),  # Bbmaj7
        (130.81, 196.00, 261.63, 329.63),  # C
        (110.00, 164.81, 220.00, 261.63),  # Am7
    ]
    mel = [587.33, 523.25, 440.00, 392.00, 440.00, 523.25, 659.25, 587.33]

    t = 0.0
    step = 0
    while t < total_dur - 0.25:
        ch = chords[(step // 4) % len(chords)]
        in_silence = 38.40 <= t <= 43.10
        in_finale = t >= 43.38

        if not in_silence:
            if step % 2 == 0:
                add_pluck(bed_l, bed_r, t, ch[0], 0.34, 0.11 if not in_finale else 0.09, pan=-0.12)
            note = ch[1 + (step % 3)]
            if in_finale:
                add_bell(bed_l, bed_r, t, note * 1.5, 0.55, 0.075, pan=(0.3 if step % 2 else -0.3))
            else:
                add_pluck(bed_l, bed_r, t, note, 0.24, 0.068, pan=(0.24 if step % 2 else -0.24))
            if step % 4 == 0:
                add_bell(bed_l, bed_r, t, mel[(step // 4) % len(mel)], 0.55, 0.054, pan=0.1)
        else:
            if step % 4 == 0:
                add_bell(bed_l, bed_r, t, ch[2] * 1.5, 0.85, 0.045, pan=0.0)

        step += 1
        t += beat_sec * 0.5

    # Surgical sci-fi foley synced to beats.json (48.630s)
    # Shot 1: Muzzle zap-blast + spin whoosh!
    add_zap(sfx_l, sfx_r, 0.85, 1380, 180, 0.28, 0.34)
    add_sub_hit(sfx_l, sfx_r, 0.88, 165, 38, 0.45, 0.42)
    add_noise_fx(sfx_l, sfx_r, 3.45, 0.45, 0.24, "whoosh", 15)

    # Shot 2: Oxidizer crystal ignition & boom!
    add_bell(sfx_l, sfx_r, 9.05, 880.0, 0.45, 0.13)
    add_sub_hit(sfx_l, sfx_r, 13.45, 150, 36, 0.55, 0.44)

    # Shot 3: Action-reaction & human fidget spin whooshes!
    add_zap(sfx_l, sfx_r, 17.40, 740, 310, 0.22, 0.24)
    for k in range(3):
        add_noise_fx(sfx_l, sfx_r, 19.30 + k * 0.52, 0.32, 0.19, "whoosh", 30 + k)

    # Shot 4: Supersonic bullet flyby & cosmic expansion shimmer
    add_noise_fx(sfx_l, sfx_r, 22.25, 0.55, 0.25, "whoosh", 44)
    add_bell(sfx_l, sfx_r, 25.40, 659.25, 0.70, 0.12)

    # Shot 5: Orbit shot -> Doppler arc -> comedic backpack bonk!
    add_zap(sfx_l, sfx_r, 33.45, 1100, 260, 0.22, 0.26)
    add_noise_fx(sfx_l, sfx_r, 35.10, 0.75, 0.22, "whoosh", 61)
    add_noise_fx(sfx_l, sfx_r, 37.35, 0.18, 0.34, "pop", 67)
    add_bell(sfx_l, sfx_r, 37.40, 987.77, 0.50, 0.14)

    # Shot 6: Pure silence drift shimmer
    add_bell(sfx_l, sfx_r, 40.75, 1046.5, 1.10, 0.08)

    # Shot 7: Closer chimes
    add_bell(sfx_l, sfx_r, 46.25, 880.0, 0.90, 0.12)
    add_bell(sfx_l, sfx_r, 47.20, 1174.66, 1.10, 0.10)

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
