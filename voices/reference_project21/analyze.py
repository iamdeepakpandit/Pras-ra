import numpy as np
import soundfile as sf
import whisper
import json

wav_path = r"c:\Users\c-deepak.sharma\Desktop\content\voices\reference_project21\ref_16k.wav"
y, sr = sf.read(wav_path)
if y.ndim > 1:
    y = y.mean(axis=1)
dur = len(y) / sr

model = whisper.load_model("base")
res = model.transcribe(wav_path, word_timestamps=True)
print("=== TRANSCRIPT ===")
print(res["text"].strip())
print("=== LANGUAGE ===", res.get("language"))

words = []
for seg in res["segments"]:
    for w in seg.get("words", []):
        words.append((w["word"].strip(), round(w["start"], 3), round(w["end"], 3)))

print("=== WORDS ===")
for w, s, e in words:
    print(f"  {s:5.2f}s -> {e:5.2f}s  ({(e-s)*1000:5.0f}ms)  {w}")

if len(words) >= 2:
    span = words[-1][2] - words[0][1]
    print(f"Speaking rate: {len(words)/span*60:.1f} WPM over {span:.2f}s ({len(words)} words)")

gaps = [
    (words[i][0], words[i + 1][0], round(words[i + 1][1] - words[i][2], 3))
    for i in range(len(words) - 1)
    if words[i + 1][1] - words[i][2] > 0.06
]
print("=== PAUSES > 60ms ===")
for a, b, g in gaps:
    print(f'  after "{a}" -> before "{b}": {g*1000:.0f}ms')

# Pitch F0 autocorrelation tracker
hop = int(0.01 * sr)
win = int(0.04 * sr)
f0s = []
for i in range(0, len(y) - win, hop):
    frame = y[i : i + win]
    rms = np.sqrt(np.mean(frame ** 2))
    if rms < 0.025:
        continue
    frame = frame - np.mean(frame)
    ac = np.correlate(frame, frame, mode="full")[len(frame) - 1 :]
    min_lag = int(sr / 260)
    max_lag = int(sr / 65)
    seg = ac[min_lag:max_lag]
    if len(seg) == 0:
        continue
    peak = int(np.argmax(seg))
    if seg[peak] > 0.35 * ac[0]:
        f0s.append(sr / (min_lag + peak))

f0s = np.array(f0s)
if len(f0s) > 0:
    print("=== PITCH (F0) ===")
    print(
        f"  Median: {np.median(f0s):.1f} Hz | Mean: {np.mean(f0s):.1f} Hz | "
        f"P10-P90: {np.percentile(f0s,10):.1f}-{np.percentile(f0s,90):.1f} Hz | Std: {np.std(f0s):.1f} Hz"
    )

# Spectral energy ratios
spec = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2
freqs = np.fft.rfftfreq(len(y), 1 / sr)
bands = [
    ("Sub/Bass 60-180Hz", 60, 180),
    ("Low-Mid 180-500Hz", 180, 500),
    ("Mid 500-2kHz", 500, 2000),
    ("Presence 2k-5kHz", 2000, 5000),
    ("Air 5k-7.8kHz", 5000, 7800),
]
tot = np.sum(spec[(freqs >= 60) & (freqs <= 7800)]) + 1e-12
print("=== SPECTRAL BALANCE ===")
eq = {}
for name, lo, hi in bands:
    e = float(np.sum(spec[(freqs >= lo) & (freqs <= hi)]) / tot)
    eq[name] = round(10 * np.log10(e + 1e-12), 2)
    print(f"  {name:22s}: {eq[name]:6.2f} dB ({e*100:5.1f}%)")

# Dynamic range
hop_rms = [float(np.sqrt(np.mean(y[i : i + int(0.05 * sr)] ** 2))) for i in range(0, len(y) - int(0.05 * sr), int(0.025 * sr))]
hop_rms = np.array(hop_rms)
print(f"Duration: {dur:.3f}s | Peak: {np.max(np.abs(y)):.3f} | RMS: {np.sqrt(np.mean(y**2)):.4f} | P90/P50 RMS: {np.percentile(hop_rms,90)/(np.percentile(hop_rms,50)+1e-9):.2f}x")

profile = {
    "source": "Video_Project_21.mp4",
    "duration_s": round(dur, 3),
    "language": res.get("language"),
    "transcript": res["text"].strip(),
    "words": words,
    "wpm": round(len(words) / (words[-1][2] - words[0][1]) * 60, 1) if len(words) >= 2 else None,
    "pauses_ms": [{"after": a, "before": b, "ms": int(g * 1000)} for a, b, g in gaps],
    "f0_median_hz": round(float(np.median(f0s)), 1) if len(f0s) else None,
    "f0_p10_p90_hz": [round(float(np.percentile(f0s, 10)), 1), round(float(np.percentile(f0s, 90)), 1)] if len(f0s) else None,
    "spectral_db": eq,
}
with open(r"c:\Users\c-deepak.sharma\Desktop\content\voices\reference_project21\acoustic_profile.json", "w", encoding="utf-8") as f:
    json.dump(profile, f, indent=2)
