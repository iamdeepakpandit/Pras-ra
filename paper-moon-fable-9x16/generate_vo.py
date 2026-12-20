import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "en-US-AndrewNeural"
RATE = "+4%"
PITCH = "-1Hz"

# Each entry: (shot_id, text, pause_after_sec, caption_chunks_override_or_None)
SCRIPT_LINES = [
    # Shot 1: Hook (King offers reward, sage holds single sheet of paper)
    ("s01", "A king tells him to name any treasure.", 0.18),
    ("s01", "And he asks for one sheet of paper.", 0.42),

    # Shot 2: Bored King in India
    ("s02", "It's an old tale about a bored king in India.", 0.22),
    ("s02", "Gold bores him.", 0.16),
    ("s02", "Jewels bore him.", 0.16),
    ("s02", "Even his court jesters put him to sleep.", 0.40),

    # Shot 3: Old sage enters with paper
    ("s03", "Then an old sage walks in with a promise.", 0.22),
    ("s03", "One thin sheet of handmade paper.", 0.22),
    ("s03", "Soft as silk. Light as a feather.", 0.22),
    ("s03", "Fold it in half, he says—just forty-two times.", 0.42),

    # Shot 4: King & court laugh
    ("s04", "The king laughs.", 0.14),
    ("s04", "The whole court laughs.", 0.22),
    ("s04", "Forty-two folds?", 0.16),
    ("s04", "A child could fold paper!", 0.26),
    ("s04", "Fold one, fold two, fold three.", 0.22),
    ("s04", "Touch the sky if you can, old man.", 0.40),

    # Shot 5: Escalation 7 -> 14 -> 20
    ("s05", "Fold seven:", 0.14),
    ("s05", "Thick as a heavy book.", 0.24),
    ("s05", "Fold fourteen:", 0.14),
    ("s05", "Taller than the royal throne.", 0.24),
    ("s05", "Fold twenty:", 0.14),
    ("s05", "It blasts straight through the palace roof!", 0.40),

    # Shot 6: Everest & King stops laughing
    ("s06", "Fold twenty-seven:", 0.14),
    ("s06", "Higher than Mount Everest.", 0.26),
    ("s06", "The king stops laughing.", 0.42),

    # Shot 7: Treasurer math + pale white + 4 trillion layers
    ("s07", "The treasurer does the math.", 0.22),
    ("s07", "He goes as white as the paper.", 0.42),
    ("s07", "Fold forty-two alone:", 0.16),
    ("s07", "Four trillion layers thick.", 0.40),

    # Shot 8: All the way to the Moon
    ("s08", "That single sheet doesn't stop at the clouds.", 0.20),
    ("s08", "It punches past the sky—", 0.14),
    ("s08", "all the way to the Moon.", 0.45),

    # Shot 9: Epilogue & moral
    ("s09", "In truth, paper refuses after seven or twelve folds.", 0.20),
    ("s09", "The fibers lock tight and fight back.", 0.22),
    ("s09", "Yet the math never lies.", 0.26),
    ("s09", "Tiny steps, doubled quietly,", 0.14),
    ("s09", "can cross the impossible.", 0.28),
    ("s09", "Never laugh at anything that doubles.", 0.80),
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
            # offset & duration are in 100-nanosecond ticks
            start_s = chunk["offset"] / 10_000_000.0
            dur_s = chunk["duration"] / 10_000_000.0
            words.append({
                "word": chunk["text"],
                "start": start_s,
                "end": start_s + dur_s,
            })
    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    # Convert to 44.1kHz stereo PCM wav and trim leading/trailing dead silence lightly
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", mp3_path,
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03",
            "-ar", "44100", "-ac", "2", wav_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # Probe actual wav duration
    probe = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
        text=True,
    ).strip()
    dur = float(probe)
    return wav_path, dur, words


def group_captions(words, line_text, abs_offset, line_dur):
    """Build crisp 2-5 word caption phrases matching spoken timing."""
    # Fallback evenly if WordBoundary ever returns empty
    if not words:
        tokens = line_text.split()
        step = line_dur / max(1, len(tokens))
        words = [{"word": w, "start": i * step, "end": (i + 1) * step} for i, w in enumerate(tokens)]

    # Re-align punctuation from line_text onto words when matching
    raw_tokens = line_text.replace("—", "— ").split()
    cues = []
    buf = []
    for i, w in enumerate(words):
        buf.append(w)
        txt = " ".join(x["word"] for x in buf)
        # Split on ~4 words or sentence punctuation
        is_end = (i == len(words) - 1)
        has_punct = txt.endswith((".", ",", "!", "?", ":", "—"))
        if len(buf) >= 4 or (len(buf) >= 2 and has_punct) or is_end:
            cues.append({
                "text": txt,
                "start": round(abs_offset + buf[0]["start"], 3),
                "end": round(abs_offset + buf[-1]["end"] + 0.08, 3),
            })
            buf = []

    # Fix overlaps & preserve original punctuation from line_text cleanly
    # Actually let's split line_text into ~3-4 word chunks proportional to character count for crisp punctuation!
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

    # Map chunks to word timestamps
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
        out.append({
            "text": ch,
            "start": round(s_t, 3),
            "end": round(e_t, 3),
        })
        wi = end_idx + 1
    return out


async def main():
    concat_list = []
    cursor = 0.25  # brief 0.25s breath at start
    silence_lead = os.path.join(CACHE_DIR, "lead.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{cursor:.3f}", silence_lead],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    concat_list.append(silence_lead)

    lines_meta = []
    all_captions = []
    shots = {}

    for idx, (shot_id, text, pause_after) in enumerate(SCRIPT_LINES):
        wav_path, dur, words = await synth_line(idx, text)
        # Re-scale word timestamps slightly if silenceremove trimmed start
        if words and words[0]["start"] > 0.05:
            shift = words[0]["start"] - 0.02
            for w in words:
                w["start"] = max(0.0, w["start"] - shift)
                w["end"] = max(w["start"] + 0.05, w["end"] - shift)

        line_start = cursor
        line_end = cursor + dur
        caps = group_captions(words, text, line_start, dur)
        all_captions.extend(caps)

        lines_meta.append({
            "idx": idx,
            "shot": shot_id,
            "text": text,
            "start": round(line_start, 3),
            "end": round(line_end, 3),
            "duration": round(dur, 3),
        })

        if shot_id not in shots:
            shots[shot_id] = {"start": round(line_start, 3), "end": round(line_end + pause_after, 3)}
        else:
            shots[shot_id]["end"] = round(line_end + pause_after, 3)

        concat_list.append(wav_path)
        sil_path = os.path.join(CACHE_DIR, f"sil_{idx:02d}.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{pause_after:.3f}", sil_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        concat_list.append(sil_path)
        cursor += dur + pause_after

    # Ensure s01 starts at 0.0
    shots["s01"]["start"] = 0.0
    # Make shots contiguous with zero gaps
    shot_ids = list(shots.keys())
    for i in range(len(shot_ids) - 1):
        shots[shot_ids[i]]["end"] = shots[shot_ids[i + 1]]["start"]
    total_duration = round(cursor, 3)
    shots[shot_ids[-1]]["end"] = total_duration

    # Make captions contiguous within lines / avoid gaps < 0.12s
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
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )

    beats = {
        "voice": VOICE,
        "rate": RATE,
        "pitch": PITCH,
        "total_duration": total_duration,
        "shots": shots,
        "lines": lines_meta,
        "captions": all_captions,
    }
    with open(os.path.join(OUT_DIR, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"VO generated: {total_duration:.2f}s, {len(lines_meta)} lines, {len(all_captions)} caption cues")
    for sid, sinfo in shots.items():
        print(f"  {sid}: {sinfo['start']:.3f}s -> {sinfo['end']:.3f}s (dur {sinfo['end'] - sinfo['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
