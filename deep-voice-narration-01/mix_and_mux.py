import json
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent
AUDIO_DIR = ROOT / "assets" / "audio"
SEGS_DIR = AUDIO_DIR / "segs"
SRC_VID = Path(r"C:\Users\c-deepak.sharma\.gemini\antigravity\brain\4112e092-8290-4573-b8b4-466ece4271f7\.user_uploaded\media_1797780770017_9d3d9804.mp4")
ORIG_BGM = AUDIO_DIR / "orig_bgm.wav"
SLOW_BGM = AUDIO_DIR / "orig_bgm_slow.wav"
FINAL_MP4 = Path(r"c:\Users\c-deepak.sharma\Desktop\content\1.final content\deep_voice_nature_machine_master.mp4")
FINAL_MP4.parent.mkdir(parents=True, exist_ok=True)

segments = json.loads((ROOT / "segments.json").read_text(encoding="utf-8"))
SR = 48000

# 1. Slow down original background music gently (0.92x tempo) + silky warm low-pass
#    and exact duration match to original video (68.034s)
orig_dur = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration",
     "-of", "default=noprint_wrappers=1:nokey=1", str(ORIG_BGM)],
    text=True,
).strip())

subprocess.run(
    [
        "ffmpeg", "-y", "-i", str(ORIG_BGM),
        "-af", f"atempo=0.92,lowpass=f=3800,highpass=f=35,atrim=0:{orig_dur:.4f},afade=t=out:st={orig_dur-2.2:.3f}:d=2.2",
        "-ar", str(SR), "-ac", "2", str(SLOW_BGM),
    ],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

sr_b, bgm_i16 = wavfile.read(str(SLOW_BGM))
bgm = bgm_i16.astype(np.float32) / 32768.0
if bgm.ndim == 1:
    bgm = np.stack([bgm, bgm], axis=1)
N = int(round(orig_dur * SR))
if bgm.shape[0] < N:
    bgm = np.pad(bgm, ((0, N - bgm.shape[0]), (0, 0)))
else:
    bgm = bgm[:N]

# 2. Build Impactful, Chest-Resonant Deep Voice Track
vo_track = np.zeros(N, dtype=np.float32)
cinema_eq = (
    "highpass=f=55,"
    "equalizer=f=95:t=q:w=0.95:g=3.4,"
    "equalizer=f=380:t=q:w=1.3:g=-2.0,"
    "equalizer=f=2900:t=q:w=1.25:g=2.8,"
    "equalizer=f=7500:t=q:w=0.9:g=1.4,"
    "acompressor=threshold=-20dB:ratio=3.2:attack=6:release=95:makeup=2dB,"
    "alimiter=limit=0.96"
)

for s in segments:
    raw_wav = SEGS_DIR / f"{s['id']}_raw.wav"
    fit_wav = SEGS_DIR / f"{s['id']}_impact.wav"
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(raw_wav)],
        text=True,
    ).strip())

    win_dur = s["end"] - s["start"]
    if dur > win_dur + 0.05:
        tempo = min(1.30, dur / max(0.5, win_dur - 0.10))
        af = f"atempo={tempo:.4f},{cinema_eq}"
    else:
        af = cinema_eq

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_wav), "-af", af, "-ar", str(SR), "-ac", "1", str(fit_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    _, seg_i16 = wavfile.read(str(fit_wav))
    seg = seg_i16.astype(np.float32) / 32768.0

    # Normalize louder & punchier; keep final closing drop intimate yet bold (-0.8 dB)
    pk = float(np.max(np.abs(seg))) + 1e-6
    gain_db = -0.8 if s["id"] == "seg_07b" else 0.0
    seg = (seg / pk) * 0.88 * (10.0 ** (gain_db / 20.0))

    fade_n = min(int(0.014 * SR), len(seg) // 4)
    if fade_n > 0:
        seg[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        seg[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

    i0 = int(s["start"] * SR)
    i1 = min(N, i0 + len(seg))
    if i1 > i0:
        vo_track[i0:i1] += seg[: i1 - i0]

# Subtle cinematic studio-chamber micro-tail (stereo width, super clean)
rev_l = np.zeros(N, dtype=np.float32)
rev_r = np.zeros(N, dtype=np.float32)
for d_ms, g in [(38, 0.075), (79, 0.052), (131, 0.032)]:
    d = int(d_ms * SR / 1000)
    if d < N:
        rev_l[d:] += vo_track[:-d] * g
        rev_r[d:] += vo_track[:-d] * (g * 0.88)
sos_rev = butter(2, [220.0, 2400.0], btype="band", fs=SR, output="sos")
rev_l = sosfilt(sos_rev, rev_l).astype(np.float32)
rev_r = sosfilt(sos_rev, rev_r).astype(np.float32)

# Subtle morph-aligned sub-bass blooms (quiet, warm, zero beeps)
sub_fx = np.zeros(N, dtype=np.float32)
for t_hit, freq, amp in [(0.15, 45.0, 0.09), (37.75, 44.0, 0.09), (64.75, 42.0, 0.11)]:
    ln = int(1.6 * SR)
    lt = np.linspace(0.0, 1.6, ln, endpoint=False, dtype=np.float32)
    env = np.clip(lt / 0.12, 0.0, 1.0) * np.exp(-lt * 2.5)
    sig = np.sin(2 * np.pi * (freq * (1.0 - 0.10 * lt / 1.6)) * lt) * env * amp
    i0 = int(t_hit * SR)
    i1 = min(N, i0 + ln)
    if i0 >= 0 and i1 > i0:
        sub_fx[i0:i1] += sig[: i1 - i0]

# 3. Deeper Sidechain Ducking + Wider Mid-Band Vocal Pocket on Slower BGM
vo_env = np.convolve(np.abs(vo_track), np.ones(int(0.24 * SR), dtype=np.float32) / int(0.24 * SR), mode="same")
speak_amt = np.clip(vo_env * 9.5, 0.0, 1.0)
speak_amt = np.convolve(speak_amt, np.ones(int(0.28 * SR), dtype=np.float32) / int(0.28 * SR), mode="same")

# Music sits ~20% under active narration, breathes up gently to ~48% in pauses!
bgm_gain = (0.48 - 0.28 * speak_amt)[:, None]

sos_pocket = butter(2, [200.0, 3200.0], btype="band", fs=SR, output="sos")
bgm_mid = np.stack([sosfilt(sos_pocket, bgm[:, 0]), sosfilt(sos_pocket, bgm[:, 1])], axis=1).astype(np.float32)
bgm_carved = bgm - bgm_mid * (0.58 * speak_amt)[:, None]

vo_l = vo_track * 1.28 + rev_l * 0.90
vo_r = vo_track * 1.28 + rev_r * 0.90

mixed_l = np.clip(vo_l + bgm_carved[:, 0] * bgm_gain[:, 0] + sub_fx, -0.98, 0.98)
mixed_r = np.clip(vo_r + bgm_carved[:, 1] * bgm_gain[:, 0] + sub_fx, -0.98, 0.98)

raw_mix = AUDIO_DIR / "master_mix_v2_raw.wav"
master_mp3 = AUDIO_DIR / "master_mix_v2_14lufs.mp3"
wavfile.write(str(raw_mix), SR, (np.stack([mixed_l, mixed_r], axis=1) * 32767.0).astype(np.int16))

subprocess.run(
    ["ffmpeg", "-y", "-i", str(raw_mix),
     "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=5.0",
     "-c:a", "libmp3lame", "-b:a", "256k", str(master_mp3)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

subprocess.run(
    [
        "ffmpeg", "-y", "-i", str(SRC_VID), "-i", str(master_mp3),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
        "-shortest", "-movflags", "+faststart", str(FINAL_MP4),
    ],
    check=True,
)
print("REMASTERED FINAL MP4 READY:", FINAL_MP4)
