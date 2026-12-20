import asyncio
import json
import os
import re
import subprocess
import edge_tts

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

VOICE = "en-US-AndrewNeural"

LINES = [
    # Shot 1 (0 - ~14s): Stop + Stay + Authority + Pattern Break
    {"shot": "s01", "rate": "+7%", "pitch": "+0Hz", "pause_after": 0.28,
     "text": "Step outside in this rainstorm, and every drop falls in eerie slow motion."},
    {"shot": "s01", "rate": "+6%", "pitch": "+0Hz", "pause_after": 0.42,
     "text": "Welcome to Saturn's moon Titan—the only other world with real rivers, lakes, and rain."},
    # Shot 2 (~14 - ~31s): But / Therefore + Visualizable Physics + Real Huygens Comparison
    {"shot": "s02", "rate": "+5%", "pitch": "-1Hz", "pause_after": 0.26,
     "text": "But these clouds aren't pouring water. They rain freezing liquid methane at minus one hundred seventy-nine degrees."},
    {"shot": "s02", "rate": "+5%", "pitch": "-1Hz", "pause_after": 0.36,
     "text": "With one-seventh of Earth's gravity and thick hazy air, raindrops swell twice as wide and drift down slow as snow."},
    # Shot 3 (~31 - ~47s): Layer 3 Twist + Chekhov's Gun Payoff + High-Arousal Send
    {"shot": "s03", "rate": "+5%", "pitch": "-1Hz", "pause_after": 0.28,
     "text": "Even the boulders under your boots aren't rock—they're water ice frozen harder than granite."},
    {"shot": "s03", "rate": "+4%", "pitch": "-1Hz", "pause_after": 0.32,
     "text": "And here's the real trap: Titan's sky is pure fuel with zero oxygen—meaning one tiny suit leak turns you into the match."},
]


def norm_tok(s: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", s.lower())


def detect_lead_trim(wav_path: str) -> float:
    cmd = [
        "ffmpeg", "-y", "-i", wav_path,
        "-af", "silencedetect=noise=-42dB:d=0.02",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    for line in res.stderr.splitlines():
        if "silence_start: 0" in line:
            continue
        m = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m:
            val = float(m.group(1))
            if val < 0.35:
                return max(0.0, val - 0.02)
    return 0.04


async def synth_line(idx: int, spec: dict):
    mp3_path = os.path.join(AUDIO_DIR, f"line_{idx:02d}.mp3")
    wav_path = os.path.join(AUDIO_DIR, f"line_{idx:02d}.wav")
    comm = edge_tts.Communicate(spec["text"], VOICE, rate=spec["rate"], pitch=spec["pitch"], boundary="WordBoundary")
    words = []
    audio_bytes = bytearray()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio_bytes.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            t0 = chunk["offset"] / 10_000_000.0
            dur = chunk["duration"] / 10_000_000.0
            words.append({"word": chunk["text"], "start": round(t0, 3), "end": round(t0 + dur, 3)})

    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    lead = detect_lead_trim(mp3_path)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", mp3_path,
            "-af", f"atrim=start={lead:.4f},asetpts=PTS-STARTPTS",
            "-ar", "44100", "-ac", "1", wav_path,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
        text=True,
    ).strip())

    cal_words = [
        {
            "word": w["word"],
            "start": round(max(0.0, w["start"] - lead), 3),
            "end": round(min(dur, max(0.0, w["end"] - lead)), 3),
        }
        for w in words
    ]
    return wav_path, dur, cal_words


def split_clauses(line_obj, line_words):
    raw_words = line_obj["text"].replace("—", "— ").split()
    if not line_words:
        # Proportional syllable-weighted fallback if WordBoundary absent
        n = max(1, len(raw_words))
        dur = line_obj["end"] - line_obj["start"]
        line_words = [
            {
                "word": tok,
                "start": round(line_obj["start"] + dur * (i / n), 3),
                "end": round(line_obj["start"] + dur * ((i + 1) / n), 3),
            }
            for i, tok in enumerate(raw_words)
        ]
    aligned = []
    wi = 0
    for tok in raw_words:
        ntok = norm_tok(tok)
        if wi >= len(line_words):
            aligned.append({"disp": tok, "start": aligned[-1]["end"], "end": aligned[-1]["end"]})
            continue
        nw = norm_tok(line_words[wi]["word"])
        if ntok == nw or wi == len(line_words) - 1:
            aligned.append({"disp": tok, "start": line_words[wi]["start"], "end": line_words[wi]["end"]})
            wi += 1
        else:
            comb, j = nw, wi + 1
            while j < len(line_words) and len(comb) < len(ntok):
                comb += norm_tok(line_words[j]["word"])
                j += 1
            if comb == ntok:
                aligned.append({"disp": tok, "start": line_words[wi]["start"], "end": line_words[j - 1]["end"]})
                wi = j
            else:
                aligned.append({"disp": tok, "start": line_words[wi]["start"], "end": line_words[wi]["end"]})
                wi += 1

    # Clean 9:16 clauses: max ~36 chars (3-6 words) per single centered subtitle line
    clauses, cur = [], []
    for idx, item in enumerate(aligned):
        cur.append(item)
        joined = " ".join(x["disp"] for x in cur)
        is_last = idx == len(aligned) - 1
        ends_strong = bool(re.search(r"[.,:?!—]$", item["disp"]))
        next_len = len(joined) + (1 + len(aligned[idx + 1]["disp"]) if not is_last else 0)
        if is_last:
            clauses.append(cur)
            cur = []
        elif ends_strong and len(joined) >= 14:
            clauses.append(cur)
            cur = []
        elif next_len > 38:
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)

    merged = []
    for cl in clauses:
        if merged and len(cl) <= 2:
            comb = " ".join(x["disp"] for x in (merged[-1] + cl))
            if len(comb) <= 44:
                merged[-1].extend(cl)
                continue
        merged.append(cl)

    out = []
    for cl in merged:
        txt = re.sub(r"—\s*", ", ", " ".join(x["disp"] for x in cl))
        txt = re.sub(r"\s*,\s*$", "", txt).strip()
        txt = re.sub(r"\s{2,}", " ", txt)
        out.append({
            "shot": line_obj["shot"],
            "line_idx": line_obj["idx"],
            "start": cl[0]["start"],
            "end": cl[-1]["end"],
            "text": txt,
        })
    return out


async def main():
    cur_t = 0.22
    shot_bounds = {}
    lines_meta = []
    all_words = []
    concat_parts = []

    sil0 = os.path.join(AUDIO_DIR, "sil_0.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{cur_t:.3f}", sil0],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_parts.append(sil0)

    for idx, spec in enumerate(LINES):
        wav_path, dur, cwords = await synth_line(idx, spec)
        sid = spec["shot"]
        if sid not in shot_bounds:
            shot_bounds[sid] = {"start": round(max(0.0, cur_t - 0.12 if idx > 0 else 0.0), 3), "end": 0.0}
        l_start = round(cur_t, 3)
        l_end = round(cur_t + dur, 3)
        lines_meta.append({"idx": idx, "shot": sid, "text": spec["text"], "start": l_start, "end": l_end, "duration": round(dur, 3)})
        for w in cwords:
            all_words.append({"line_idx": idx, "shot": sid, "word": w["word"], "start": round(cur_t + w["start"], 3), "end": round(cur_t + w["end"], 3)})
        concat_parts.append(wav_path)
        cur_t += dur
        shot_bounds[sid]["end"] = round(cur_t + spec["pause_after"] * 0.5, 3)

        pause_wav = os.path.join(AUDIO_DIR, f"pause_{idx:02d}.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{spec['pause_after']:.3f}", pause_wav],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        concat_parts.append(pause_wav)
        cur_t += spec["pause_after"]

    # Extra 0.8s tail for clean outro fade
    tail_wav = os.path.join(AUDIO_DIR, "tail.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.80", tail_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_parts.append(tail_wav)

    list_txt = os.path.join(AUDIO_DIR, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for p in concat_parts:
            f.write(f"file '{p.replace(chr(92), '/')}'\n")

    vo_out = os.path.join(AUDIO_DIR, "vo.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt,
         "-af", "highpass=f=85,equalizer=f=3200:t=q:w=1.4:g=2.5,acompressor=threshold=-16dB:ratio=2.8:attack=6:release=80",
         "-ar", "44100", "-ac", "1", vo_out],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    total_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", vo_out],
        text=True,
    ).strip())

    # Seamless shot boundaries
    sids = list(shot_bounds.keys())
    shot_bounds[sids[0]]["start"] = 0.0
    for i in range(len(sids) - 1):
        mid = round((shot_bounds[sids[i]]["end"] + shot_bounds[sids[i + 1]]["start"]) * 0.5, 3)
        shot_bounds[sids[i]]["end"] = mid
        shot_bounds[sids[i + 1]]["start"] = mid
    shot_bounds[sids[-1]]["end"] = round(total_dur, 3)

    captions = []
    for lm in lines_meta:
        lw = [w for w in all_words if w["line_idx"] == lm["idx"]]
        captions.extend(split_clauses(lm, lw))

    beats = {"voice": VOICE, "total_duration": round(total_dur, 3), "shots": shot_bounds, "lines": lines_meta, "captions": captions, "words": all_words}
    with open(os.path.join(ROOT, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)
    print(f"VO ready: {total_dur:.3f}s ({len(captions)} clauses)")
    for sid, b in shot_bounds.items():
        print(f"  {sid}: {b['start']:.3f} -> {b['end']:.3f} (dur {b['end'] - b['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
