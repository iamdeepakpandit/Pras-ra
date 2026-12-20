import json
import numpy as np
import soundfile as sf
from pathlib import Path

vdir = Path(__file__).resolve().parent
clone_wav = vdir / "test_clone_sample.wav"
y, sr = sf.read(str(clone_wav))
if y.ndim > 1:
    y = y.mean(axis=1)

# Measure F0
hop = int(0.01 * sr)
win = int(0.04 * sr)
f0s = []
for i in range(0, len(y) - win, hop):
    frame = y[i : i + win]
    if np.sqrt(np.mean(frame ** 2)) < 0.025:
        continue
    frame = frame - np.mean(frame)
    ac = np.correlate(frame, frame, mode="full")[len(frame) - 1 :]
    lo, hi = int(sr / 260), int(sr / 65)
    seg = ac[lo:hi]
    if len(seg) == 0:
        continue
    p = int(np.argmax(seg))
    if seg[p] > 0.35 * ac[0]:
        f0s.append(sr / (lo + p))

clone_f0 = round(float(np.median(f0s)), 1) if f0s else None
print(f"Cloned sample median F0: {clone_f0} Hz | Duration: {len(y)/sr:.2f}s | SR: {sr} Hz")

profile = {
    "id": "hollywood_belly_voice",
    "name": "Hollywood Belly Voice",
    "engine": "omnivoice",
    "model": "k2-fsa/OmniVoice",
    "source_video": "Video_Project_21.mp4",
    "reference_wav": "voices/hollywood_belly_voice/reference_5s.wav",
    "reference_text_file": "voices/hollywood_belly_voice/reference_5s.txt",
    "full_reference_wav": "voices/hollywood_belly_voice/reference.wav",
    "sample_output_wav": "voices/hollywood_belly_voice/test_clone_sample.wav",
    "measured_reference_f0_hz": 93.6,
    "measured_reference_f0_p10_p90_hz": [72.4, 114.3],
    "measured_reference_wpm": 144.3,
    "signature_punchline_pause_ms": 500,
    "measured_clone_f0_hz": clone_f0,
    "default_speed": 0.98,
    "default_steps": 24,
    "spectral_balance_db": {
        "Sub/Bass 60-180Hz": -0.95,
        "Low-Mid 180-500Hz": -8.37,
        "Mid 500-2kHz": -15.41,
        "Presence 2k-5kHz": -18.67,
        "Air 5k-7.8kHz": -20.31,
    },
    "script": "narrator_voice.py",
}
(vdir / "voice_profile.json").write_text(json.dumps(profile, indent=2), encoding="utf-8")
print("Saved:", vdir / "voice_profile.json")
