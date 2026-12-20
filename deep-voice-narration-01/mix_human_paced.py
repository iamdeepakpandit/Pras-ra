import re
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent
AUDIO_DIR = ROOT / "assets" / "audio"
SEGS_DIR = AUDIO_DIR / "segs"
SRC_VID = Path(r"C:\Users\c-deepak.sharma\.gemini\antigravity\brain\4112e092-8290-4573-b8b4-466ece4271f7\.user_uploaded\media_1797780770017_9d3d9804.mp4")
SLOW_BGM = AUDIO_DIR / "orig_bgm_slow.wav"
FINAL_MP4 = Path(r"c:\Users\c-deepak.sharma\Desktop\content\1.final content\deep_voice_nature_machine_master.mp4")

SR = 48000
orig_dur = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration",
     "-of", "default=noprint_wrappers=1:nokey=1", str(SRC_VID)],
    text=True,
).strip())
N = int(round(orig_dur * SR))

# 1. Load already-slowed warm BGM (0.92x, lowpass 3.8kHz)
_, bgm_i16 = wavfile.read(str(SLOW_BGM))
bgm = bgm_i16.astype(np.float32) / 32768.0
if bgm.ndim == 1:
    bgm = np.stack([bgm, bgm], axis=1)
bgm = bgm[:N] if bgm.shape[0] >= N else np.pad(bgm, ((0, N - bgm.shape[0]), (0, 0)))

# Cinema-grade deep baritone EQ chain (ZERO atempo speedup — pure natural human voice!)
cinema_eq = (
    "highpass=f=55,"
    "equalizer=f=95:t=q:w=0.95:g=3.2,"
    "equalizer=f=380:t=q:w=1.3:g=-2.2,"
    "equalizer=f=2900:t=q:w=1.25:g=2.6,"
    "equalizer=f=7200:t=q:w=0.9:g=1.2,"
    "acompressor=threshold=-20dB:ratio=2.8:attack=8:release=110:makeup=1.5dB,"
    "alimiter=limit=0.96"
)


def extract_phrases(raw_wav: Path, noise_db=-34, min_gap=0.14):
    """Split a raw OmniVoice segment at natural zero-energy sentence/clause pauses."""
    eq_wav = raw_wav.with_name(raw_wav.stem.replace("_raw", "_hum_eq") + ".wav")
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_wav), "-af", cinema_eq, "-ar", str(SR), "-ac", "1", str(eq_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    _, y_i16 = wavfile.read(str(eq_wav))
    y = y_i16.astype(np.float32) / 32768.0
    dur = len(y) / SR

    r = subprocess.run(
        ["ffmpeg", "-i", str(raw_wav), "-af", f"silencedetect=noise={noise_db}dB:d={min_gap}", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    gaps = [(float(a), float(b)) for a, b in re.findall(r"silence_start:\s*([0-9.]+).*?silence_end:\s*([0-9.]+)", r.stderr, re.S)]

    # Build spoken phrase chunks outside silences (pad 35ms each side for soft consonant tails)
    phrases = []
    cur = 0.0
    for gs, ge in gaps:
        if gs - cur > 0.22:
            p0 = max(0, int((cur - 0.03) * SR))
            p1 = min(len(y), int((gs + 0.04) * SR))
            chunk = y[p0:p1].copy()
            # Gentle 18ms de-click fade in/out
            fn = min(int(0.018 * SR), len(chunk) // 4)
            if fn > 0:
                chunk[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)
                chunk[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
            phrases.append(chunk)
        cur = ge
    if dur - cur > 0.22:
        p0 = max(0, int((cur - 0.03) * SR))
        p1 = len(y)
        chunk = y[p0:p1].copy()
        fn = min(int(0.018 * SR), len(chunk) // 4)
        if fn > 0:
            chunk[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)
            chunk[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
        phrases.append(chunk)
    return phrases


# Human emotional phrasing plan:
# (segment_id, preferred_start_sec, intra_pauses_list, dynamic_gain_db_list)
# All speech plays at PURE NATURAL 1.0x speed — pauses breathe like a real documentary actor!
PLAN = [
    ("seg_01", 0.45, [0.36, 0.48, 0.34, 0.34, 0.48, 0.42], [0.0, 0.4, -1.6, -1.6, -0.4, -0.6, 0.2]),
    ("seg_02", 10.65, [0.38, 0.46, 0.38, 0.50], [0.2, 0.4, -0.6, 0.6, 0.0]),
    ("seg_03", 20.45, [0.42, 0.46, 0.40, 0.46, 0.46], [0.5, 0.8, -0.4, -0.4, -1.0, 0.3]),
    ("seg_04", 30.35, [0.44, 0.46, 0.52], [0.4, 0.2, -1.2, -0.4]),
    ("seg_05", 38.60, [0.40, 0.48, 0.38, 0.46, 0.58, 0.62], [0.2, 0.4, -0.6, -0.8, -1.0, -1.4, -2.0]),
    ("seg_06", 48.60, [0.44, 0.46, 0.44, 0.46, 0.48], [0.2, 0.0, -0.5, 0.3, -0.8, -0.6]),
    ("seg_07a", 59.50, [0.56], [0.3, -0.6]),
    ("seg_07b", 64.95, [0.62], [-1.8, -2.4]),
]

# First collect all raw phrases so we can auto-distribute surplus gap cleanly without ever clipping past 67.4s
blocks = []
total_speech_s = 0.0
for seg_id, pref_t, intra, gains in PLAN:
    phrases = extract_phrases(SEGS_DIR / f"{seg_id}_raw.wav")
    # Normalize block level consistently before per-phrase emotional shaping
    all_cat = np.concatenate(phrases)
    pk = float(np.max(np.abs(all_cat))) + 1e-6
    phrases = [(p / pk) * 0.88 for p in phrases]
    b_speech = sum(len(p) for p in phrases) / SR
    total_speech_s += b_speech
    blocks.append((seg_id, pref_t, phrases, intra, gains))
    print(f"{seg_id}: {len(phrases)} natural phrases, pure speech={b_speech:.2f}s")

print(f"Total natural speech across video: {total_speech_s:.2f}s / {orig_dur:.2f}s (breathing room: {orig_dur - total_speech_s:.2f}s!)")

vo_track = np.zeros(N, dtype=np.float32)
cursor = 0.0

for b_idx, (seg_id, pref_t, phrases, intra, gains) in enumerate(blocks):
    # Start at preferred visual morph cue unless prior block ended slightly later (keep >=0.55s breath!)
    t_cur = max(pref_t, cursor + 0.55) if b_idx > 0 else pref_t

    # Compute phrase gaps (use planned human pause, scaled gracefully only if tight before final cue)
    next_pref = blocks[b_idx + 1][1] if b_idx + 1 < len(blocks) else orig_dur - 0.85
    avail = next_pref - t_cur - (0.52 if b_idx + 1 < len(blocks) else 0.0)
    speech_dur = sum(len(p) for p in phrases) / SR
    raw_intra = [intra[i] if i < len(intra) else 0.42 for i in range(max(0, len(phrases) - 1))]
    sum_intra = sum(raw_intra)
    if sum_intra > 0 and speech_dur + sum_intra > avail:
        scale = max(0.28, (avail - speech_dur) / sum_intra)
        pauses = [max(0.20, p * scale) for p in raw_intra]
    else:
        pauses = raw_intra

    print(f"  -> Placing {seg_id} at {t_cur:5.2f}s (end {t_cur + speech_dur + sum(pauses):5.2f}s, pauses={[round(x,2) for x in pauses]})")
    for pi, ph in enumerate(phrases):
        g_db = gains[pi] if pi < len(gains) else 0.0
        ph_shaped = ph * (10.0 ** (g_db / 20.0))
        i0 = int(t_cur * SR)
        i1 = min(N, i0 + len(ph_shaped))
        if i1 > i0:
            vo_track[i0:i1] += ph_shaped[: i1 - i0]
        t_cur += len(ph_shaped) / SR
        if pi < len(pauses):
            t_cur += pauses[pi]
    cursor = t_cur

# Subtle intimate chamber stereo tail so pauses decay organically instead of cutting dead digital black
rev_l = np.zeros(N, dtype=np.float32)
rev_r = np.zeros(N, dtype=np.float32)
for d_ms, g in [(42, 0.085), (94, 0.056), (168, 0.032)]:
    d = int(d_ms * SR / 1000)
    if d < N:
        rev_l[d:] += vo_track[:-d] * g
        rev_r[d:] += vo_track[:-d] * (g * 0.86)
sos_rev = butter(2, [200.0, 2200.0], btype="band", fs=SR, output="sos")
rev_l = sosfilt(sos_rev, rev_l).astype(np.float32)
rev_r = sosfilt(sos_rev, rev_r).astype(np.float32)

# Gentle morph-aligned sub-blooms on key emotional beats
sub_fx = np.zeros(N, dtype=np.float32)
for t_hit, freq, amp in [(0.15, 45.0, 0.08), (38.45, 44.0, 0.08), (64.75, 42.0, 0.10)]:
    ln = int(1.8 * SR)
    lt = np.linspace(0.0, 1.8, ln, endpoint=False, dtype=np.float32)
    env = np.clip(lt / 0.14, 0.0, 1.0) * np.exp(-lt * 2.3)
    sig = np.sin(2 * np.pi * (freq * (1.0 - 0.10 * lt / 1.8)) * lt) * env * amp
    i0 = int(t_hit * SR)
    i1 = min(N, i0 + ln)
    if i0 >= 0 and i1 > i0:
        sub_fx[i0:i1] += sig[: i1 - i0]

# Smooth musical sidechain ducking — music breathes gently during every real human pause!
vo_env = np.convolve(np.abs(vo_track), np.ones(int(0.22 * SR), dtype=np.float32) / int(0.22 * SR), mode="same")
speak_amt = np.clip(vo_env * 9.5, 0.0, 1.0)
speak_amt = np.convolve(speak_amt, np.ones(int(0.26 * SR), dtype=np.float32) / int(0.26 * SR), mode="same")

# Music stays quietly behind voice (~18%) and blooms gently to ~46% inside breathing pauses
bgm_gain = (0.46 - 0.28 * speak_amt)[:, None]
sos_pocket = butter(2, [200.0, 3200.0], btype="band", fs=SR, output="sos")
bgm_mid = np.stack([sosfilt(sos_pocket, bgm[:, 0]), sosfilt(sos_pocket, bgm[:, 1])], axis=1).astype(np.float32)
bgm_carved = bgm - bgm_mid * (0.58 * speak_amt)[:, None]

vo_l = vo_track * 1.32 + rev_l * 0.90
vo_r = vo_track * 1.32 + rev_r * 0.90
mixed = np.stack([
    np.clip(vo_l + bgm_carved[:, 0] * bgm_gain[:, 0] + sub_fx, -0.98, 0.98),
    np.clip(vo_r + bgm_carved[:, 1] * bgm_gain[:, 0] + sub_fx, -0.98, 0.98),
], axis=1)

raw_mix = AUDIO_DIR / "master_mix_human_raw.wav"
master_mp3 = AUDIO_DIR / "master_mix_human_14lufs.mp3"
wavfile.write(str(raw_mix), SR, (mixed * 32767.0).astype(np.int16))

subprocess.run(
    ["ffmpeg", "-y", "-i", str(raw_mix),
     "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=6.0",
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
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
print("HUMAN-PACED FINAL MP4 READY:", FINAL_MP4)
