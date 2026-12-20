"""
Reusable Local Narrator Voice Cloner & Synthesizer
Clones and synthesizes speech matching the deep reference narrator voice
using the locally cached k2-fsa/OmniVoice engine inside VoiceStudio (100% free & offline).

Usage (from project root):
  python narrator_voice.py "Your script line here." -o out.wav
  python narrator_voice.py --file script.txt -o out.wav --speed 1.04
"""

import argparse
import os
import subprocess
import sys
import wave
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent
VOICE_DIR = WORKSPACE_ROOT / "voices" / "badass_voice"
DEFAULT_VOICE_NAME = "BadAss voice"
DEFAULT_REF_WAV = VOICE_DIR / "reference_5s.wav"
DEFAULT_REF_TXT = VOICE_DIR / "reference_5s.txt"

VOICESTUDIO_RES = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "VoiceStudio" / "resources"
VOICESTUDIO_PY = VOICESTUDIO_RES / ".venv" / "Scripts" / "python.exe"


def _run_in_voicestudio_venv(text: str, out_wav: Path, ref_wav: Path, ref_txt: str, speed: float, steps: int, seed: int):
    """Execute OmniVoice synthesis inside VoiceStudio's Python venv and save standard PCM WAV."""
    out_wav = out_wav.resolve()
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    inline_code = r"""
import sys, os, wave, numpy as np, torch
sys.path.insert(0, r"{backend_dir}")
from services.tts_backend import OmniVoiceBackend

backend = OmniVoiceBackend()
audio = backend.generate(
    {text_repr},
    ref_audio={ref_wav_repr},
    ref_text={ref_txt_repr},
    language="English",
    num_step={steps},
    guidance_scale=2.2,
    speed={speed},
    denoise=True,
    postprocess_output=True,
    seed={seed},
)
wav_np = audio.detach().cpu().float().numpy().squeeze()
peak = float(np.max(np.abs(wav_np))) if wav_np.size else 1.0
if peak > 1.0:
    wav_np = wav_np / peak
pcm16 = (np.clip(wav_np, -1.0, 1.0) * 32767.0).astype(np.int16)
with wave.open({out_wav_repr}, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(int(backend.sample_rate))
    wf.writeframes(pcm16.tobytes())
print("SAVED={{}} SR={{}} DUR={{:.2f}}s".format({out_wav_repr}, backend.sample_rate, len(pcm16)/backend.sample_rate))
""".format(
        backend_dir=str(VOICESTUDIO_RES / "backend"),
        text_repr=repr(text),
        ref_wav_repr=repr(str(ref_wav.resolve())),
        ref_txt_repr=repr(ref_txt),
        out_wav_repr=repr(str(out_wav)),
        steps=int(steps),
        speed=float(speed),
        seed=int(seed),
    )

    if not VOICESTUDIO_PY.exists():
        raise FileNotFoundError(f"VoiceStudio Python venv not found at {VOICESTUDIO_PY}")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(VOICESTUDIO_RES / "backend") + os.pathsep + str(VOICESTUDIO_RES)
    subprocess.run(
        [str(VOICESTUDIO_PY), "-c", inline_code],
        cwd=str(VOICESTUDIO_RES),
        env=env,
        check=True,
    )


def synthesize_narrator(
    text: str,
    out_path: str | Path,
    ref_wav: Path = DEFAULT_REF_WAV,
    ref_txt_path: Path = DEFAULT_REF_TXT,
    speed: float = 1.02,
    steps: int = 20,
    seed: int = 42,
    studio_master: bool = True,
) -> Path:
    """Synthesize speech in the cloned 'BadAss voice', with optional broadcast EQ."""
    out_path = Path(out_path)
    ref_txt = ref_txt_path.read_text(encoding="utf-8").strip()
    raw_wav = out_path.with_name(out_path.stem + "_raw.wav") if studio_master else out_path

    _run_in_voicestudio_venv(text, raw_wav, ref_wav, ref_txt, speed=speed, steps=steps, seed=seed)

    if studio_master:
        # Subtle broadcast voice presence + warm low-end polish (-16 LUFS)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_wav),
                "-af", "highpass=f=65,equalizer=f=120:t=q:w=1.1:g=2.5,equalizer=f=3200:t=q:w=1.4:g=1.8,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120,loudnorm=I=-16:TP=-1.5:LRA=9",
                "-ar", "48000", "-ac", "1", str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        raw_wav.unlink(missing_ok=True)

    return out_path


def main():
    parser = argparse.ArgumentParser(description="Synthesize voiceover with the cloned deep narrator voice.")
    parser.add_argument("text", nargs="?", help="Text to speak")
    parser.add_argument("-f", "--file", help="Path to text file to read")
    parser.add_argument("-o", "--out", default=str(VOICE_DIR / "output.wav"), help="Output WAV path")
    parser.add_argument("--speed", type=float, default=1.02, help="Speech speed multiplier (default 1.02)")
    parser.add_argument("--steps", type=int, default=20, help="Diffusion steps (default 20)")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic random seed")
    parser.add_argument("--no-master", action="store_true", help="Skip broadcast EQ/loudnorm pass")
    args = parser.parse_args()

    if args.file:
        text = Path(args.file).read_text(encoding="utf-8").strip()
    elif args.text:
        text = args.text.strip()
    else:
        parser.error("Provide text or --file")

    out = synthesize_narrator(
        text=text,
        out_path=args.out,
        speed=args.speed,
        steps=args.steps,
        seed=args.seed,
        studio_master=not args.no_master,
    )
    print(f"Ready: {out}")


if __name__ == "__main__":
    main()
