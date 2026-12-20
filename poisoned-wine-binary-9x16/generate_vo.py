import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "en-US-AndrewNeural"
RATE = "+6%"
PITCH = "-1Hz"

SCRIPT_LINES = [
    # Shot 1: Catchy Hook
    ("s01", "One drop knocks you out before sunrise.", 0.16),
    ("s01", "A king has one thousand barrels of wine—", 0.12),
    ("s01", "and only ten guards to find the poisoned one.", 0.36),

    # Shot 2: Crisis & Stakes
    ("s02", "Tomorrow is the royal banquet.", 0.18),
    ("s02", "Guess wrong, and the whole palace drinks poison.", 0.18),
    ("s02", "One barrel per guard? You'd need a thousand tasters!", 0.36),

    # Shot 3: Aria Enters
    ("s03", "Then Aria, a young alchemist, steps up with chalk.", 0.20),
    ("s03", "Give me ten guards and ten silver goblets.", 0.18),
    ("s03", "I'll pinpoint the exact barrel by dawn.", 0.36),

    # Shot 4: King Scoffs
    ("s04", "The king bursts out laughing.", 0.16),
    ("s04", "Ten guards for a thousand barrels? Impossible!", 0.22),
    ("s04", "Aria just smiles and opens the cellar door.", 0.36),

    # Shot 5: The Binary Code
    ("s05", "She writes a secret code on every barrel—", 0.14),
    ("s05", "built only from zeros and ones.", 0.22),
    ("s05", "Next, she lines up ten numbered goblets.", 0.20),
    ("s05", "If a barrel has a one in slot four, guard four gets a drop.", 0.18),
    ("s05", "Slot seven? Guard seven gets a drop.", 0.18),
    ("s05", "Every barrel gets its own unique mix.", 0.36),

    # Shot 6: Midnight Gulp & Dawn
    ("s06", "At midnight, all ten guards drink their cups.", 0.22),
    ("s06", "Now they wait.", 0.24),
    ("s06", "The sand runs down. Dawn breaks!", 0.38),

    # Shot 7: Morning Reveal -> Barrel 330
    ("s07", "Guards two, four, seven, and nine turn bright green and dizzy.", 0.20),
    ("s07", "The rest? Totally fine!", 0.22),
    ("s07", "Read them as ones and zeros—", 0.14),
    ("s07", "it spells Barrel three-hundred-thirty!", 0.38),

    # Shot 8: Catch & King Shock
    ("s08", "Aria pops Barrel three-hundred-thirty—", 0.12),
    ("s08", "and emerald smoke pours out!", 0.22),
    ("s08", "The king's jaw hits the floor.", 0.40),

    # Shot 9: Modern Payoff & Closer
    ("s09", "Ten yes-or-no clues can unlock a thousand secrets.", 0.22),
    ("s09", "That exact binary trick powers every phone on Earth today.", 0.24),
    ("s09", "Don't test everything—ask smarter questions.", 0.80),
]

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(OUT_DIR, "cache", "vo_lines")
os.makedirs(CACHE_DIR, exist_ok=True)
AUDIO_DIR = os.path.join(OUT_DIR, "assets", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


async def synth_line(idx: int, text: str):
    mp3_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.mp3")
    wav_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.wav")
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    words = []
    audio_bytes = bytearray()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio_bytes.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            start_s = chunk["offset"] / 10_000_000.0
            dur_s = chunk["duration"] / 10_000_000.0
            words.append({"word": chunk["text"], "start": start_s, "end": start_s + dur_s})
    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", mp3_path,
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03",
            "-ar", "44100", "-ac", "2", wav_path,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
            text=True,
        ).strip()
    )
    return wav_path, dur, words


def group_captions(words, line_text, abs_offset, line_dur):
    if not words:
        tokens = line_text.split()
        step = line_dur / max(1, len(tokens))
        words = [{"word": w, "start": i * step, "end": (i + 1) * step} for i, w in enumerate(tokens)]

    raw_tokens = line_text.replace("—", "— ").split()
    chunks = []
    cur = []
    for tok in raw_tokens:
        cur.append(tok)
        joined = " ".join(cur)
        if len(cur) >= 4 or (len(cur) >= 2 and joined.endswith((".", ",", "!", "?", ":", "—"))):
            chunks.append(joined)
            cur = []
    if cur:
        if chunks and len(cur) == 1 and len(chunks[-1].split()) <= 3:
            chunks[-1] = chunks[-1] + " " + cur[0]
        else:
            chunks.append(" ".join(cur))

    out = []
    wi = 0
    total_w = len(words)
    for ci, ch in enumerate(chunks):
        n_words = max(1, len(ch.replace("—", " ").split()))
        start_idx = min(wi, total_w - 1)
        end_idx = min(wi + n_words - 1, total_w - 1)
        if ci == len(chunks) - 1:
            end_idx = total_w - 1
        s_t = abs_offset + words[start_idx]["start"]
        e_t = abs_offset + words[end_idx]["end"] + 0.06
        out.append({"text": ch, "start": round(s_t, 3), "end": round(e_t, 3)})
        wi = end_idx + 1
    return out


async def main():
    concat_list = []
    cursor = 0.18
    silence_lead = os.path.join(CACHE_DIR, "lead.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{cursor:.3f}", silence_lead],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_list.append(silence_lead)

    lines_meta = []
    all_captions = []
    shots = {}

    for idx, (shot_id, text, pause_after) in enumerate(SCRIPT_LINES):
        wav_path, dur, words = await synth_line(idx, text)
        if words and words[0]["start"] > 0.05:
            shift = words[0]["start"] - 0.02
            for w in words:
                w["start"] = max(0.0, w["start"] - shift)
                w["end"] = max(w["start"] + 0.05, w["end"] - shift)

        line_start = cursor
        line_end = cursor + dur
        all_captions.extend(group_captions(words, text, line_start, dur))
        lines_meta.append({
            "idx": idx, "shot": shot_id, "text": text,
            "start": round(line_start, 3), "end": round(line_end, 3), "duration": round(dur, 3),
        })

        if shot_id not in shots:
            shots[shot_id] = {"start": round(line_start, 3), "end": round(line_end + pause_after, 3)}
        else:
            shots[shot_id]["end"] = round(line_end + pause_after, 3)

        concat_list.append(wav_path)
        sil_path = os.path.join(CACHE_DIR, f"sil_{idx:02d}.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{pause_after:.3f}", sil_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        concat_list.append(sil_path)
        cursor += dur + pause_after

    shots["s01"]["start"] = 0.0
    shot_ids = list(shots.keys())
    for i in range(len(shot_ids) - 1):
        shots[shot_ids[i]]["end"] = shots[shot_ids[i + 1]]["start"]
    total_duration = round(cursor, 3)
    shots[shot_ids[-1]]["end"] = total_duration

    for i in range(len(all_captions) - 1):
        if all_captions[i + 1]["start"] - all_captions[i]["end"] < 0.12:
            all_captions[i]["end"] = all_captions[i + 1]["start"]
        elif all_captions[i]["end"] > all_captions[i + 1]["start"]:
            all_captions[i]["end"] = all_captions[i + 1]["start"]

    list_txt = os.path.join(CACHE_DIR, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{p.replace(chr(92), '/')}'\n")

    vo_wav = os.path.join(AUDIO_DIR, "vo.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", vo_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    beats = {
        "voice": VOICE, "rate": RATE, "pitch": PITCH,
        "total_duration": total_duration,
        "shots": shots, "lines": lines_meta, "captions": all_captions,
    }
    with open(os.path.join(OUT_DIR, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"VO generated: {total_duration:.2f}s, {len(lines_meta)} lines, {len(all_captions)} captions")
    for sid, sinfo in shots.items():
        print(f"  {sid}: {sinfo['start']:.3f}s -> {sinfo['end']:.3f}s (dur {sinfo['end'] - sinfo['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
