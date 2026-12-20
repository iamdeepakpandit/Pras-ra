import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
AUDIO_DIR = ROOT / "assets" / "audio"
SEGS_DIR = AUDIO_DIR / "segs"
SEGS_DIR.mkdir(parents=True, exist_ok=True)

VDIR = WORKSPACE / "voices" / "hollywood_belly_voice"
REF_WAV = str((VDIR / "reference_5s.wav").resolve())
REF_TXT = (VDIR / "reference_5s.txt").read_text(encoding="utf-8").strip()

VOICESTUDIO_RES = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "VoiceStudio" / "resources"
VOICESTUDIO_PY = VOICESTUDIO_RES / ".venv" / "Scripts" / "python.exe"

SEGMENTS = [
    {"id": "seg_01", "start": 0.25, "end": 9.45, "speed": 1.00, "gain_db": 0.0,
     "text": "Beneath the silence... we built steel to mimic life. Drift. Glide. Cut the dark. What looks like a machine... was always a creature."},
    {"id": "seg_02", "start": 9.95, "end": 18.00, "speed": 1.02, "gain_db": 0.0,
     "text": "From the antlers of the forest... to the branches of the earth. One pattern splits. Spreads. Scales. Until roots become roads... and nature becomes a map."},
    {"id": "seg_03", "start": 18.45, "end": 29.00, "speed": 1.00, "gain_db": 0.0,
     "text": "We drew the grid. We claimed the sky. Wing to turbine. Instinct to signal. Searching the dark... locking onto the unknown."},
    {"id": "seg_04", "start": 29.55, "end": 37.30, "speed": 1.00, "gain_db": 0.0,
     "text": "Stone and iron built our towers. Simple tools shaped a complex world. And still... life finds a way to live inside it."},
    {"id": "seg_05", "start": 37.80, "end": 47.25, "speed": 1.00, "gain_db": 0.0,
     "text": "We turned touch into code... bone into alloy. Yet beneath the data, the stone, and the shadow... one mark stays the same. We are watching."},
    {"id": "seg_06", "start": 47.80, "end": 59.05, "speed": 0.99, "gain_db": 0.0,
     "text": "Time winds tighter. Gears turn to dust. Ancient symbols shatter into light... trapped in a grid, waiting to be decoded."},
    {"id": "seg_07a", "start": 59.65, "end": 64.10, "speed": 0.98, "gain_db": 0.0,
     "text": "At the edge of the tide, the engine wakes. Blade to horizon."},
    {"id": "seg_07b", "start": 64.95, "end": 67.65, "speed": 0.92, "gain_db": -2.2,
     "text": "Lock the bearing. Begin."},
]

(ROOT / "segments.json").write_text(json.dumps(SEGMENTS, indent=2), encoding="utf-8")

inline = f"""
import sys, json, wave, numpy as np
sys.path.insert(0, {repr(str(VOICESTUDIO_RES / 'backend'))})
from services.tts_backend import OmniVoiceBackend

segs = json.loads({repr(json.dumps(SEGMENTS))})
backend = OmniVoiceBackend()
sr = int(backend.sample_rate)

for s in segs:
    out_p = {repr(str(SEGS_DIR))} + "/" + s["id"] + "_raw.wav"
    print("Generating", s["id"], "...")
    audio = backend.generate(
        s["text"],
        ref_audio={repr(REF_WAV)},
        ref_text={repr(REF_TXT)},
        language="English",
        num_step=20,
        guidance_scale=2.2,
        speed=float(s["speed"]),
        denoise=True,
        postprocess_output=True,
        seed=42,
    )
    wav_np = audio.detach().cpu().float().numpy().squeeze()
    pk = float(np.max(np.abs(wav_np))) if wav_np.size else 1.0
    if pk > 1.0:
        wav_np = wav_np / pk
    pcm16 = (np.clip(wav_np, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(out_p, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())
    print(f"SAVED {{s['id']}} DUR={{len(pcm16)/sr:.2f}}s")
"""

env = os.environ.copy()
env["PYTHONPATH"] = str(VOICESTUDIO_RES / "backend") + os.pathsep + str(VOICESTUDIO_RES)
subprocess.run([str(VOICESTUDIO_PY), "-c", inline], cwd=str(VOICESTUDIO_RES), env=env, check=True)
print("All 8 Deep Voice segments generated successfully.")
