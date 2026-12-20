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
            li = int(clamp(left[i]) * 32767)
            ri = int(clamp(right[i]) * 32767)
            struct.pack_into("<hh", buf, i * 4, li, ri)
        wf.writeframes(buf)


def add_bell(left, right, t0, freq, dur, amp, pan=0.0):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    lg = math.sqrt(0.5 * (1.0 - pan))
    rg = math.sqrt(0.5 * (1.0 + pan))
    for i in range(n):
        idx = i0 + i
        if idx < 0 or idx >= len(left):
            continue
        dt = i / SR
        env = min(1.0, dt / 0.008) * math.exp(-dt * (4.5 / max(0.2, dur)))
        sig = (
            math.sin(2 * math.pi * freq * dt) * 0.72
            + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.22 * math.exp(-dt * 6.0)
            + math.sin(2 * math.pi * freq * 3.0 * dt) * 0.06 * math.exp(-dt * 9.0)
        )
        v = sig * env * amp
        left[idx] += v * lg
        right[idx] += v * rg


def add_pluck(left, right, t0, freq, dur, amp, pan=0.0):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    lg = math.sqrt(0.5 * (1.0 - pan))
    rg = math.sqrt(0.5 * (1.0 + pan))
    for i in range(n):
        idx = i0 + i
        if idx < 0 or idx >= len(left):
            continue
        dt = i / SR
        env = min(1.0, dt / 0.004) * math.exp(-dt * 8.5)
        sig = (
            math.sin(2 * math.pi * freq * dt) * 0.65
            + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.25 * math.exp(-dt * 12.0)
            + math.sin(2 * math.pi * freq * 0.5 * dt) * 0.10
        )
        v = sig * env * amp
        left[idx] += v * lg
        right[idx] += v * rg


def add_sub_hit(left, right, t0, f_start=110.0, f_end=36.0, dur=0.75, amp=0.55):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    phase = 0.0
    for i in range(n):
        idx = i0 + i
        if idx < 0 or idx >= len(left):
            continue
        dt = i / SR
        p = dt / dur
        freq = f_end + (f_start - f_end) * math.exp(-dt * 9.0)
        phase += 2 * math.pi * freq / SR
        env = min(1.0, dt / 0.006) * math.exp(-dt * 4.8)
        v = math.sin(phase) * env * amp
        left[idx] += v
        right[idx] += v


def add_noise_whoosh(left, right, t0, dur=0.55, amp=0.22, kind="whoosh", seed=17):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    rng = seed
    lp = 0.0
    hp_prev = 0.0
    for i in range(n):
        idx = i0 + i
        if idx < 0 or idx >= len(left):
            continue
        rng = (rng * 1664525 + 1013904223) & 0xFFFFFFFF
        noise = (rng / 2147483648.0) - 1.0
        dt = i / SR
        p = dt / dur
        if kind == "paper":
            env = math.sin(math.pi * p) ** 1.4 * math.exp(-dt * 5.0)
            lp = lp * 0.55 + noise * 0.45
            v = (noise - lp) * env * amp
        elif kind == "crack":
            env = math.exp(-dt * 14.0)
            v = noise * env * amp
        elif kind == "riser":
            env = (p ** 2.2) * (1.0 - max(0.0, (p - 0.92) / 0.08))
            cutoff = 0.04 + 0.35 * p
            lp = lp * (1.0 - cutoff) + noise * cutoff
            v = lp * env * amp
        else:  # whoosh
            env = math.sin(math.pi * p) ** 1.7
            lp = lp * 0.85 + noise * 0.15
            v = (lp - hp_prev * 0.4) * env * amp
            hp_prev = lp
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

    # 1. Musical Adventure Score (112 BPM = 0.5357s per beat)
    beat_sec = 60.0 / 112.0
    # D Dorian/Minor playful progression: Dm -> Bb -> C -> Am
    chords = [
        (146.83, 220.00, 293.66, 349.23),  # Dm
        (116.54, 233.08, 293.66, 349.23),  # Bb
        (130.81, 261.63, 329.63, 392.00),  # C
        (110.00, 220.00, 261.63, 329.63),  # Am
    ]
    melody_steps = [293.66, 349.23, 440.00, 392.00, 349.23, 329.63, 293.66, 261.63]

    t = 0.0
    step = 0
    while t < total_dur - 0.4:
        chord = chords[(step // 4) % len(chords)]
        # Silence dramatic stop right when King stops laughing (52.7 - 54.9s)
        in_dramatic_stop = 52.6 <= t <= 54.85
        in_cosmic = 59.0 <= t <= 69.5
        in_epilogue = t >= 69.5

        if not in_dramatic_stop:
            # Bass root pulse
            bass_amp = 0.11 if not in_epilogue else 0.07
            if step % 2 == 0:
                add_pluck(bed_l, bed_r, t, chord[0], 0.45, bass_amp, pan=-0.15)
            # Playful arpeggio / chime
            note = chord[1 + (step % 3)]
            arp_amp = 0.055 if not in_cosmic else 0.08
            if in_cosmic:
                add_bell(bed_l, bed_r, t, note * 2.0, 1.1, arp_amp, pan=(0.35 if step % 2 else -0.35))
            else:
                add_pluck(bed_l, bed_r, t, note, 0.32, arp_amp, pan=(0.25 if step % 2 else -0.25))
            # Subtle melodic bell on downbeats
            if step % 4 == 0:
                mel = melody_steps[(step // 4) % len(melody_steps)]
                add_bell(bed_l, bed_r, t, mel, 0.9, 0.05 if not in_epilogue else 0.065, pan=0.1)
            # Rising tension percussion during escalation (37.6 - 52.6s)
            if 37.6 <= t < 52.6 and step % 2 == 0:
                add_sub_hit(bed_l, bed_r, t, f_start=90, f_end=45, dur=0.22, amp=0.11)

        step += 1
        t += beat_sec * 0.5

    # Warm pad swell during cosmic Moon section (59.0 - 69.5) and finale
    for pad_t, f1, f2, dur in [(59.0, 146.83, 293.66, 5.0), (63.5, 174.61, 349.23, 5.5), (77.5, 146.83, 220.00, 6.5)]:
        add_bell(bed_l, bed_r, pad_t, f1, dur, 0.08, pan=-0.2)
        add_bell(bed_l, bed_r, pad_t, f2, dur, 0.07, pan=0.2)

    # 2. Surgical Foley & Transition SFX synced to beats.json
    # Paper crisp cue at hook
    add_noise_whoosh(sfx_l, sfx_r, 3.2, dur=0.28, amp=0.20, kind="paper", seed=11)
    # White match-cut transition at 4.55s
    add_noise_whoosh(sfx_l, sfx_r, 4.30, dur=0.45, amp=0.24, kind="whoosh", seed=19)
    add_sub_hit(sfx_l, sfx_r, 4.75, f_start=95, f_end=38, dur=0.55, amp=0.35)

    # Sage entrance chime & paper snap
    add_bell(sfx_l, sfx_r, 13.70, 587.33, 0.8, 0.10, pan=0.0)
    add_noise_whoosh(sfx_l, sfx_r, 16.40, dur=0.30, amp=0.22, kind="paper", seed=23)
    add_noise_whoosh(sfx_l, sfx_r, 19.20, dur=0.32, amp=0.16, kind="whoosh", seed=29)

    # Fold 1, 2, 3 snaps
    add_noise_whoosh(sfx_l, sfx_r, 32.10, dur=0.20, amp=0.22, kind="paper", seed=31)
    add_noise_whoosh(sfx_l, sfx_r, 32.95, dur=0.20, amp=0.24, kind="paper", seed=37)
    add_noise_whoosh(sfx_l, sfx_r, 33.85, dur=0.22, amp=0.26, kind="paper", seed=41)

    # Fold 7 book thud (39.4s), Fold 14 throne whoosh (43.0s), Fold 20 roof blast (46.7s)
    add_sub_hit(sfx_l, sfx_r, 39.40, f_start=120, f_end=48, dur=0.35, amp=0.30)
    add_noise_whoosh(sfx_l, sfx_r, 42.90, dur=0.45, amp=0.22, kind="whoosh", seed=47)
    add_noise_whoosh(sfx_l, sfx_r, 46.50, dur=0.35, amp=0.26, kind="riser", seed=53)
    add_sub_hit(sfx_l, sfx_r, 46.85, f_start=150, f_end=34, dur=0.75, amp=0.48)
    add_noise_whoosh(sfx_l, sfx_r, 46.85, dur=0.45, amp=0.32, kind="crack", seed=59)

    # Everest wind whoosh (50.9s) & dead-stop sting (52.8s)
    add_noise_whoosh(sfx_l, sfx_r, 50.85, dur=0.65, amp=0.20, kind="whoosh", seed=61)
    add_sub_hit(sfx_l, sfx_r, 52.85, f_start=80, f_end=32, dur=0.45, amp=0.28)

    # Treasurer panic -> White flash match-cut (58.3s) -> Rolling digital counter ticks (59.0-61.2s)
    add_noise_whoosh(sfx_l, sfx_r, 57.60, dur=0.85, amp=0.28, kind="riser", seed=67)
    add_sub_hit(sfx_l, sfx_r, 58.50, f_start=140, f_end=34, dur=0.90, amp=0.52)
    for k in range(14):
        add_bell(sfx_l, sfx_r, 59.0 + k * 0.14, 880 + k * 55, 0.12, 0.08, pan=0.0)

    # Moon launch whoosh & shimmer (65.4s, 67.5s)
    add_noise_whoosh(sfx_l, sfx_r, 65.40, dur=0.80, amp=0.26, kind="whoosh", seed=73)
    add_bell(sfx_l, sfx_r, 67.50, 1174.66, 1.5, 0.12, pan=0.0)

    # Epilogue warm paper turn (69.6s) & closing chord (82.1s)
    add_noise_whoosh(sfx_l, sfx_r, 69.60, dur=0.35, amp=0.18, kind="paper", seed=79)
    add_noise_whoosh(sfx_l, sfx_r, 82.15, dur=0.25, amp=0.16, kind="paper", seed=83)
    add_bell(sfx_l, sfx_r, 83.20, 587.33, 1.4, 0.10, pan=0.0)

    bed_wav = os.path.join(CACHE_DIR, "music_bed.wav")
    sfx_wav = os.path.join(CACHE_DIR, "sfx_layer.wav")
    write_stereo_wav(bed_wav, bed_l, bed_r)
    write_stereo_wav(sfx_wav, sfx_l, sfx_r)

    # Mix 3 layers with sidechain ducking on music under VO + 2-pass loudnorm to -14 LUFS
    raw_mix = os.path.join(CACHE_DIR, "raw_mix.wav")
    filter_complex = (
        "[0:a]highpass=f=85,acompressor=threshold=-18dB:ratio=3:attack=5:release=60,volume=1.18,asplit=2[vo][vo_sc];"
        "[1:a]volume=0.85[bed];"
        "[bed][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=260[bed_ducked];"
        "[2:a]highpass=f=120,volume=0.90[sfx];"
        "[vo][bed_ducked][sfx]amix=inputs=3:duration=first:dropout_transition=0:normalize=0,"
        f"atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS[mix]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", VO_WAV,
            "-i", bed_wav,
            "-i", sfx_wav,
            "-filter_complex", filter_complex,
            "-map", "[mix]",
            "-c:a", "pcm_s16le",
            raw_mix,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Two-pass loudnorm to -14 LUFS, -1.5 dBTP ceiling
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", raw_mix,
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            "-f", "null", "NUL" if os.name == "nt" else "/dev/null",
        ],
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
        [
            "ffmpeg", "-y", "-i", raw_mix,
            "-af", ln_filter,
            "-c:a", "libmp3lame", "-b:a", "192k",
            OUT_MP3,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Master soundtrack mixed and normalized: {OUT_MP3}")


if __name__ == "__main__":
    main()
