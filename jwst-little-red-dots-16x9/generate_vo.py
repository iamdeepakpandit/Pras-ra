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

# 5-Act Addictive Storytelling Script (~455 words, ~188s = 3m 08s, clear & visualizable)
LINES = [
    # Shot 1 (s01): STOP + STAY (0 - ~25s) — Familiar Deep Field -> Pattern Break + 13.2B ly Authority
    {"shot": "s01", "rate": "+3%", "pitch": "-1Hz", "pause_after": 0.35,
     "text": "When NASA aimed the James Webb Space Telescope at the darkest patch of sky, astronomers expected to see faint baby galaxies just starting to form."},
    {"shot": "s01", "rate": "+2%", "pitch": "-1Hz", "pause_after": 0.45,
     "text": "Instead, scattered across the image were hundreds of tiny, glowing red dots—objects that shouldn't exist yet."},

    # Shot 2 (s02): FEEL — Setup & The Problem (But / Therefore, ~25 - ~65s)
    {"shot": "s02", "rate": "+3%", "pitch": "-1Hz", "pause_after": 0.32,
     "text": "At first, scientists assumed these little red dots were ordinary galaxies packed with old red stars, just blurred by thirteen billion light-years of distance."},
    {"shot": "s02", "rate": "+2%", "pitch": "-1Hz", "pause_after": 0.38,
     "text": "But when Webb split their light into a rainbow spectrum, the numbers didn't make sense. Gas inside those tiny dots was whipping around at thousands of kilometers per second."},
    {"shot": "s02", "rate": "+2%", "pitch": "-1Hz", "pause_after": 0.42,
     "text": "Only one engine in the universe has enough gravity to whip gas that fast: a supermassive black hole."},

    # Shot 3 (s03): FEEL — The Time Paradox + Layer 3 (~65 - ~112s)
    {"shot": "s03", "rate": "+3%", "pitch": "-1Hz", "pause_after": 0.32,
     "text": "And here is where time breaks. Under everything we know about physics, a black hole starts small when a giant star collapses—then slowly feeds on gas for billions of years to become a monster."},
    {"shot": "s03", "rate": "+2%", "pitch": "-1Hz", "pause_after": 0.38,
     "text": "Therefore, finding giant black holes just five hundred million years after the Big Bang is like walking into a delivery room and finding a fully grown adult."},
    {"shot": "s03", "rate": "+2%", "pitch": "-1Hz", "pause_after": 0.42,
     "text": "Worse still, these black holes weigh nearly as much as the entire galaxy around them—hundreds of times heavier than they should be."},

    # Shot 4 (s04): FEEL — The Two Competing Answers + Vanishing Twist (~112 - ~155s)
    {"shot": "s04", "rate": "+3%", "pitch": "-1Hz", "pause_after": 0.34,
     "text": "So how did they grow so fast? One theory says the early universe skipped stars completely—collapsing vast clouds of pure gas straight into giant black hole seeds."},
    {"shot": "s04", "rate": "+2%", "pitch": "-1Hz", "pause_after": 0.38,
     "text": "Another clue comes from their weird missing X-rays: each black hole may be wrapped in a dense, suffocating cocoon of gas that traps light and lets it gorge nonstop."},
    {"shot": "s04", "rate": "+2%", "pitch": "-1Hz", "pause_after": 0.42,
     "text": "Yet the strangest mystery of all is what happens next. Once the universe reaches two billion years old, every single little red dot vanishes completely."},

    # Shot 5 (s05): FINISH + SEND — Chekhov's Gun Payoff + Layer 3 Awe (~155 - ~188s)
    {"shot": "s05", "rate": "+1%", "pitch": "-1Hz", "pause_after": 0.35,
     "text": "They may be the hidden violent childhood of the giant black holes sitting inside every galaxy today—including the one at the center of our own Milky Way."},
    {"shot": "s05", "rate": "+0%", "pitch": "-2Hz", "pause_after": 0.40,
     "text": "One tiny red pixel on Webb's camera just proved the early universe grew up far faster, and far weirder, than humanity ever imagined."},
]


def norm_tok(s: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", s.lower())


def detect_lead_trim(wav_path: str) -> float:
    res = subprocess.run(
        ["ffmpeg", "-y", "-i", wav_path, "-af", "silencedetect=noise=-42dB:d=0.02", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    for line in res.stderr.splitlines():
        if "silence_start: 0" in line:
            continue
        m = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m and float(m.group(1)) < 0.35:
            return max(0.0, float(m.group(1)) - 0.02)
    return 0.04


async def synth_line(idx: int, spec: dict):
    mp3_path = os.path.join(AUDIO_DIR, f"line_{idx:02d}.mp3")
    wav_path = os.path.join(AUDIO_DIR, f"line_{idx:02d}.wav")
    comm = edge_tts.Communicate(spec["text"], VOICE, rate=spec["rate"], pitch=spec["pitch"], boundary="WordBoundary")
    words, audio_bytes = [], bytearray()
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
        ["ffmpeg", "-y", "-i", mp3_path, "-af", f"atrim=start={lead:.4f},asetpts=PTS-STARTPTS", "-ar", "44100", "-ac", "1", wav_path],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
        text=True,
    ).strip())

    cal_words = [
        {"word": w["word"], "start": round(max(0.0, w["start"] - lead), 3), "end": round(min(dur, max(0.0, w["end"] - lead)), 3)}
        for w in words
    ]
    return wav_path, dur, cal_words


def split_clauses(line_obj, line_words):
    raw_words = line_obj["text"].replace("—", "— ").split()
    if not line_words:
        n = max(1, len(raw_words))
        dur = line_obj["end"] - line_obj["start"]
        line_words = [{"word": tok, "start": round(line_obj["start"] + dur * (i / n), 3), "end": round(line_obj["start"] + dur * ((i + 1) / n), 3)} for i, tok in enumerate(raw_words)]

    aligned, wi = [], 0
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

    # 16:9 Documentary Clauses (24-76 chars at natural punctuation/phrase boundaries)
    clauses, cur = [], []
    HARD_MAX = 74
    for idx, item in enumerate(aligned):
        cur.append(item)
        joined = " ".join(x["disp"] for x in cur)
        rem_items = aligned[idx + 1 :]
        rem_len = len(" ".join(x["disp"] for x in rem_items))
        is_last = len(rem_items) == 0
        ends_strong = bool(re.search(r"[.:?!—]$", item["disp"]))
        ends_comma = item["disp"].endswith(",")

        if is_last:
            clauses.append(cur); cur = []
        elif ends_strong and len(joined) >= 22 and rem_len >= 14:
            clauses.append(cur); cur = []
        elif ends_comma and len(joined) >= 28 and (rem_len >= 20 or len(joined) >= 42):
            clauses.append(cur); cur = []
        elif not ends_strong and not ends_comma:
            next_len = len(joined) + 1 + len(aligned[idx + 1]["disp"])
            if next_len > HARD_MAX:
                split_at = None
                for back in range(len(cur) - 1, max(2, len(cur) - 6), -1):
                    if cur[back]["disp"].lower() in {"and", "but", "or", "while", "where", "when", "that", "which", "to", "for", "from", "into", "of", "at", "by", "as", "in"} and len(" ".join(x["disp"] for x in cur[:back])) >= 22:
                        split_at = back
                        break
                if split_at:
                    clauses.append(cur[:split_at]); cur = cur[split_at:]
                elif len(joined) >= 48:
                    clauses.append(cur); cur = []
    if cur:
        clauses.append(cur)

    merged = []
    for cl in clauses:
        if merged and len(cl) <= 3:
            comb = " ".join(x["disp"] for x in (merged[-1] + cl))
            if len(comb) <= 80:
                merged[-1].extend(cl)
                continue
        merged.append(cl)

    out = []
    for cl in merged:
        txt = re.sub(r"—\s*", ", ", " ".join(x["disp"] for x in cl))
        txt = re.sub(r"\s*,\s*$", "", txt).strip()
        txt = re.sub(r"\s{2,}", " ", txt)
        out.append({"shot": line_obj["shot"], "line_idx": line_obj["idx"], "start": cl[0]["start"], "end": cl[-1]["end"], "text": txt})
    return out


async def main():
    cur_t = 0.25
    shot_bounds, lines_meta, all_words, concat_parts = {}, [], [], []

    sil0 = os.path.join(AUDIO_DIR, "sil_0.wav")
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{cur_t:.3f}", sil0], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    concat_parts.append(sil0)

    for idx, spec in enumerate(LINES):
        wav_path, dur, cwords = await synth_line(idx, spec)
        sid = spec["shot"]
        if sid not in shot_bounds:
            shot_bounds[sid] = {"start": round(max(0.0, cur_t - 0.14 if idx > 0 else 0.0), 3), "end": 0.0}
        lines_meta.append({"idx": idx, "shot": sid, "text": spec["text"], "start": round(cur_t, 3), "end": round(cur_t + dur, 3), "duration": round(dur, 3)})
        for w in cwords:
            all_words.append({"line_idx": idx, "shot": sid, "word": w["word"], "start": round(cur_t + w["start"], 3), "end": round(cur_t + w["end"], 3)})
        concat_parts.append(wav_path)
        cur_t += dur
        shot_bounds[sid]["end"] = round(cur_t + spec["pause_after"] * 0.5, 3)

        pw = os.path.join(AUDIO_DIR, f"pause_{idx:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{spec['pause_after']:.3f}", pw], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        concat_parts.append(pw)
        cur_t += spec["pause_after"]

    tail_wav = os.path.join(AUDIO_DIR, "tail.wav")
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.95", tail_wav], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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

    total_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", vo_out], text=True).strip())
    sids = list(shot_bounds.keys())
    shot_bounds[sids[0]]["start"] = 0.0
    for i in range(len(sids) - 1):
        mid = round((shot_bounds[sids[i]]["end"] + shot_bounds[sids[i + 1]]["start"]) * 0.5, 3)
        shot_bounds[sids[i]]["end"] = mid
        shot_bounds[sids[i + 1]]["start"] = mid
    shot_bounds[sids[-1]]["end"] = round(total_dur, 3)

    captions = []
    for lm in lines_meta:
        captions.extend(split_clauses(lm, [w for w in all_words if w["line_idx"] == lm["idx"]]))

    beats = {"voice": VOICE, "total_duration": round(total_dur, 3), "shots": shot_bounds, "lines": lines_meta, "captions": captions, "words": all_words}
    with open(os.path.join(ROOT, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)
    print(f"VO ready: {total_dur:.3f}s ({len(captions)} clauses)")
    for sid, b in shot_bounds.items():
        print(f"  {sid}: {b['start']:.3f} -> {b['end']:.3f} (dur {b['end'] - b['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
