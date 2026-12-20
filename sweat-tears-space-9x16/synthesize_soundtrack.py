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
            env = min(1.0, dt / 0.004) * math.exp(-dt * 9.5)
            sig = math.sin(2 * math.pi * freq * dt) * 0.65 + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.25 * math.exp(-dt * 12.0)
            v = sig * env * amp
            left[idx] += v * lg
            right[idx] += v * rg


def add_water_bloop(left, right, t0, f0=360.0, f1=940.0, dur=0.18, amp=0.30):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            p = dt / dur
            freq = f0 + (f1 - f0) * (p ** 1.3)
            phase += 2 * math.pi * freq / SR
            env = math.sin(math.pi * p) * math.exp(-dt * 6.0)
            v = math.sin(phase) * env * amp
            left[idx] += v
            right[idx] += v


def add_click(left, right, t0, amp=0.32):
    i0 = int(t0 * SR)
    n = int(0.05 * SR)
    for i in range(n):
        idx = i0 + i
        if 0 <= idx < len(left):
            dt = i / SR
            env = math.exp(-dt * 110.0)
            v = (math.sin(2 * math.pi * 1650 * dt) * 0.6 + math.sin(2 * math.pi * 780 * dt) * 0.4) * env * amp
            left[idx] += v
            right[idx] += v


def add_noise_fx(left, right, t0, dur=0.45, amp=0.24, seed=29):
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

    # 114 BPM clean relaxed UI comedy electronic groove (~0.1 slower tempo, softer bed for crystal-clear VO)
    beat_sec = 60.0 / 114.0
    chords = [
        (164.81, 246.94, 329.63, 392.00),
        (130.81, 261.63, 329.63, 392.00),
        (146.83, 293.66, 369.99, 440.00),
        (123.47, 246.94, 293.66, 369.99),
    ]
    mel = [659.25, 587.33, 493.88, 440.00, 493.88, 587.33, 659.25, 783.99]

    t = 0.0
    step = 0
    while t < total_dur - 0.25:
        ch = chords[(step // 4) % len(chords)]
        if step % 2 == 0:
            add_pluck(bed_l, bed_r, t, ch[0], 0.36, 0.088, pan=-0.12)
        note = ch[1 + (step % 3)]
        add_pluck(bed_l, bed_r, t, note, 0.26, 0.054, pan=(0.24 if step % 2 else -0.24))
        if step % 4 == 0:
            add_bell(bed_l, bed_r, t, mel[(step // 4) % len(mel)], 0.50, 0.042, pan=0.1)
        step += 1
        t += beat_sec * 0.5

    # UI dings, liquid bloops, fan blasts, and cursor click synced to clearer beats.json (38.547s)
    add_bell(sfx_l, sfx_r, 0.30, 1046.5, 0.45, 0.12)         # Top UI toast ding
    add_water_bloop(sfx_l, sfx_r, 3.25, 340, 960, 0.24, 0.28) # Tear dome grows over eyeball
    add_bell(sfx_l, sfx_r, 7.35, 880.0, 0.45, 0.11)          # Surface tension card
    add_water_bloop(sfx_l, sfx_r, 11.20, 420, 880, 0.20, 0.26) # "Warm, spicy eye jelly" toast
    add_bell(sfx_l, sfx_r, 15.35, 987.77, 0.45, 0.11)        # Treadmill UI card
    add_water_bloop(sfx_l, sfx_r, 18.40, 300, 760, 0.22, 0.26) # Space sponge
    add_noise_fx(sfx_l, sfx_r, 23.55, 0.65, 0.20, 41)        # Zero-G towel wring whoosh
    add_water_bloop(sfx_l, sfx_r, 25.10, 460, 1080, 0.22, 0.24)
    add_noise_fx(sfx_l, sfx_r, 27.60, 0.80, 0.22, 55)        # Cabin fan blast!
    add_water_bloop(sfx_l, sfx_r, 31.10, 380, 920, 0.20, 0.28) # Airborne sweat splat!
    add_bell(sfx_l, sfx_r, 33.65, 880.0, 0.55, 0.11)         # Final modal pops in
    add_click(sfx_l, sfx_r, 36.15, 0.30)                     # Cursor clicks CTA button!
    add_bell(sfx_l, sfx_r, 36.25, 1318.5, 0.85, 0.13)        # Bright confirm chime

    bed_wav = os.path.join(CACHE_DIR, "music_bed.wav")
    sfx_wav = os.path.join(CACHE_DIR, "sfx_layer.wav")
    write_stereo_wav(bed_wav, bed_l, bed_r)
    write_stereo_wav(sfx_wav, sfx_l, sfx_r)

    raw_mix = os.path.join(CACHE_DIR, "raw_mix.wav")
    fc = (
        "[0:a]highpass=f=85,equalizer=f=2800:t=q:w=1.2:g=2.2,acompressor=threshold=-18dB:ratio=2.8:attack=5:release=60,volume=1.32,asplit=2[vo][vo_sc];"
        "[1:a]volume=0.68[bed];"
        "[bed][vo_sc]sidechaincompress=threshold=0.015:ratio=7:attack=15:release=260[bed_ducked];"
        "[2:a]highpass=f=95,volume=0.78[sfx];"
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
