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
            env = min(1.0, dt / 0.005) * math.exp(-dt * (4.4 / max(0.16, dur)))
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


def add_boing(left, right, t0, f0=220.0, f1=720.0, dur=0.45, amp=0.34):
    # Elastic springy cartoon jump boing!
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            wob = math.sin(2 * math.pi * 16 * dt) * 45.0 * (1.0 - p)
            freq = f0 + (f1 - f0) * (p ** 0.75) + wob
            phase += 2 * math.pi * max(60.0, freq) / SR
            env = min(1.0, dt / 0.005) * math.exp(-dt * 5.2)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_sub_boom(left, right, t0, f0=140.0, f1=34.0, dur=0.75, amp=0.46):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            freq = f0 * ((f1 / f0) ** (p ** 0.55))
            phase += 2 * math.pi * freq / SR
            env = min(1.0, dt / 0.006) * math.exp(-dt * (4.5 / max(0.25, dur)))
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_sad_tink(left, right, t0, amp=0.28):
    # Tiny comedic downward "womp" blip for "one hundredth of an atom"
    add_bell(left, right, t0, 523.25, 0.14, amp * 0.6)
    add_bell(left, right, t0 + 0.14, 466.16, 0.24, amp * 0.65)


def add_noise_fx(left, right, t0, dur=0.55, amp=0.24, seed=41):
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

    # 122 BPM buoyant, playful Kurzgesagt synth-marimba groove
    beat_sec = 60.0 / 122.0
    chords = [
        (174.61, 261.63, 349.23, 440.00),  # Fmaj
        (196.00, 293.66, 392.00, 493.88),  # Gmaj
        (164.81, 246.94, 329.63, 392.00),  # Emin7
        (146.83, 220.00, 293.66, 349.23),  # Dmin7
    ]
    mel = [698.46, 783.99, 659.25, 587.33, 698.46, 783.99, 880.00, 783.99]

    t = 0.0
    step = 0
    while t < total_dur - 0.25:
        ch = chords[(step // 4) % len(chords)]
        if step % 2 == 0:
            add_pluck(bed_l, bed_r, t, ch[0], 0.34, 0.088, pan=-0.10)
        note = ch[1 + (step % 3)]
        add_pluck(bed_l, bed_r, t, note, 0.24, 0.056, pan=(0.25 if step % 2 else -0.25))
        if step % 4 == 0:
            add_bell(bed_l, bed_r, t, mel[(step // 4) % len(mel)], 0.45, 0.042, pan=0.08)
        step += 1
        t += beat_sec * 0.5

    # Hilarious Foley & comedic UI cues synced to exact beats.json (47.704s)
    # s01 (0.00 - 6.094)
    add_boing(sfx_l, sfx_r, 1.35, 220, 620, 0.32, 0.24)         # Crowd bounce
    add_bell(sfx_l, sfx_r, 3.32, 440.0, 0.30, 0.10)              # Deadpan "Earth does not care"
    add_bell(sfx_l, sfx_r, 4.95, 1174.66, 0.40, 0.11)            # Sunglasses slide

    # s02 (6.094 - 13.527)
    add_noise_fx(sfx_l, sfx_r, 6.25, 0.85, 0.20, 21)             # Crowd vacuum teleport into Rhode Island
    add_bell(sfx_l, sfx_r, 9.15, 987.77, 0.35, 0.11)             # Target lock ding
    add_boing(sfx_l, sfx_r, 11.40, 320, 560, 0.25, 0.20)         # Squished personal-space squeeze

    # s03 (13.527 - 20.157)
    add_bell(sfx_l, sfx_r, 14.08, 880.0, 0.22, 0.12)             # "Three"
    add_bell(sfx_l, sfx_r, 14.62, 880.0, 0.22, 0.12)             # "two"
    add_bell(sfx_l, sfx_r, 15.16, 1046.5, 0.24, 0.13)            # "one"
    add_boing(sfx_l, sfx_r, 15.65, 210, 860, 0.52, 0.34)         # "EVERYBODY JUMPS!"

    # s04 (20.157 - 26.023)
    add_bell(sfx_l, sfx_r, 20.22, 1318.51, 0.40, 0.10)           # Physics microscope scan
    add_sad_tink(sfx_l, sfx_r, 24.45, 0.28)                      # "Nice try!" tiny blip

    # s05 (26.023 - 33.899)
    add_sub_boom(sfx_l, sfx_r, 26.25, 150.0, 34.0, 0.85, 0.44)   # HUGE LANDING BOOM!
    add_noise_fx(sfx_l, sfx_r, 27.30, 1.35, 0.25, 55)            # 200+ jet engines roar
    add_bell(sfx_l, sfx_r, 31.80, 220.0, 0.50, 0.14)             # Power grid blackout zap

    # s06 (33.899 - 42.409)
    add_bell(sfx_l, sfx_r, 38.45, 659.25, 0.24, 0.10)            # Zero Wi-Fi / 1% battery blip
    add_bell(sfx_l, sfx_r, 38.70, 523.25, 0.30, 0.10)
    add_bell(sfx_l, sfx_r, 40.35, 783.99, 0.42, 0.11)            # Uber 47-year wait ding

    # s07 (42.409 - 47.704)
    add_bell(sfx_l, sfx_r, 42.50, 1046.5, 0.55, 0.11)            # Scoreboard chime
    add_bell(sfx_l, sfx_r, 45.20, 1567.98, 0.90, 0.12)           # Chill mug clink finale!

    bed_wav = os.path.join(CACHE_DIR, "music_bed.wav")
    sfx_wav = os.path.join(CACHE_DIR, "sfx_layer.wav")
    write_stereo_wav(bed_wav, bed_l, bed_r)
    write_stereo_wav(sfx_wav, sfx_l, sfx_r)

    raw_mix = os.path.join(CACHE_DIR, "raw_mix.wav")
    fc = (
        "[0:a]highpass=f=85,equalizer=f=2800:t=q:w=1.2:g=2.2,acompressor=threshold=-18dB:ratio=2.8:attack=5:release=60,volume=1.32,asplit=2[vo][vo_sc];"
        "[1:a]volume=0.70[bed];"
        "[bed][vo_sc]sidechaincompress=threshold=0.015:ratio=7:attack=15:release=260[bed_ducked];"
        "[2:a]highpass=f=85,volume=0.84[sfx];"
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
