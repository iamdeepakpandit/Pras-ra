import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from narrator_voice import synthesize_narrator

vdir = Path(__file__).resolve().parent
ref_wav = vdir / "reference_5s.wav"
ref_txt = vdir / "reference_5s.txt"
out_wav = vdir / "test_clone_sample.wav"

text = "This is the sound of deep space. That's how a single silent pulse rewrites everything we know."
print("Synthesizing clone sample via OmniVoice...")
res = synthesize_narrator(
    text=text,
    out_path=out_wav,
    ref_wav=ref_wav,
    ref_txt_path=ref_txt,
    speed=0.98,
    steps=24,
    seed=42,
    studio_master=True,
)
print("CLONED SAMPLE READY:", res)
