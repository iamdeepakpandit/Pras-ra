import json
import re
import subprocess
from pathlib import Path
import whisper

ROOT = Path(__file__).resolve().parent
SRC_9X16 = Path(r"c:\Users\c-deepak.sharma\Desktop\content\1.final content\deep_voice_nature_machine_9x16.mp4")
AUD_16K = ROOT / "assets" / "audio" / "final_check_16k.wav"
ASS_OUT = ROOT / "captions_9x16.ass"
OUT_MP4 = Path(r"c:\Users\c-deepak.sharma\Desktop\content\1.final content\deep_voice_nature_machine_9x16_cap.mp4")

subprocess.run(
    ["ffmpeg", "-y", "-i", str(SRC_9X16), "-vn", "-ar", "16000", "-ac", "1", str(AUD_16K)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

print("Transcribing exact final narration timestamps with Whisper...")
model = whisper.load_model("base")
res = model.transcribe(str(AUD_16K), word_timestamps=True, language="en")

# Build clean short cinematic clauses synced strictly to Whisper word timestamps
words = []
for seg in res.get("segments", []):
    for w in seg.get("words", []):
        txt = w["word"].strip()
        if txt:
            words.append((txt, float(w["start"]), float(w["end"])))

clauses = []
cur = []
for idx, (wt, ws, we) in enumerate(words):
    cur.append((wt, ws, we))
    joined = " ".join(x[0] for x in cur)
    is_last = idx == len(words) - 1
    ends_punc = bool(re.search(r"[.?!…:,;—]$", wt))
    next_gap = (words[idx + 1][1] - we) if not is_last else 1.0
    next_len = len(joined) + (1 + len(words[idx + 1][0]) if not is_last else 0)

    if is_last or next_gap >= 0.35 or (ends_punc and len(joined) >= 12) or next_len > 36:
        clauses.append((cur[0][1], cur[-1][2], joined))
        cur = []

if cur:
    clauses.append((cur[0][1], cur[-1][2], " ".join(x[0] for x in cur)))


def fmt_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


# ASS header: 1080x1920, crisp white semibold text inside slim dark obsidian box at y~1420 (MarginV=470)
header = """[Script Info]
Title: Deep Voice 9x16 Cinematic Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: DocCap,Segoe UI,40,&H00FCFAF8,&H00FCFAF8,&HCE03070E,&HCE03070E,0,0,0,0,100,100,0.4,0,3,14,0,2,80,80,470,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

lines = [header]
for i, (st, en, txt) in enumerate(clauses):
    nxt = clauses[i + 1][0] if i + 1 < len(clauses) else en + 0.35
    end_clamp = min(en + 0.14, nxt - 0.02)
    if end_clamp <= st + 0.08:
        end_clamp = st + 0.15
    clean = txt.replace("{", "").replace("}", "").strip()
    lines.append(f"Dialogue: 0,{fmt_ts(st)},{fmt_ts(end_clamp)},DocCap,,0,0,0,,{{\\fad(60,60)}}{clean}\n")

ASS_OUT.write_text("".join(lines), encoding="utf-8")
print(f"Wrote {len(clauses)} synced clauses -> {ASS_OUT}")
for st, en, txt in clauses:
    print(f"  [{st:5.2f} -> {en:5.2f}] {txt}")

ass_esc = str(ASS_OUT).replace("\\", "/").replace(":", "\\:")
subprocess.run(
    [
        "ffmpeg", "-y", "-i", str(SRC_9X16),
        "-vf", f"ass='{ass_esc}'",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", str(OUT_MP4),
    ],
    check=True,
)
OUT_MP4.replace(SRC_9X16)
subprocess.run(
    ["ffmpeg", "-y", "-ss", "12.0", "-i", str(SRC_9X16), "-frames:v", "1", "-update", "1", str(ROOT / "cache" / "verify_9x16_cap.jpg")],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
print("BURNED CAPTIONS READY:", SRC_9X16)
