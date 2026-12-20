import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "en-US-AndrewNeural"
RATE = "+4%"
PITCH = "-1Hz"

SCRIPT_LINES = [
    # Shot 1: Awe Hook
    ("s01", "Right now, millions of carat-sized diamonds", 0.12),
    ("s01", "are falling like hailstorms inside Uranus!", 0.28),

    # Shot 2: Tilted Ice Giant & Layered Cutaway
    ("s02", "Slice open this sideways ice giant, and you will not find rock on top.", 0.16),
    ("s02", "Just frozen ammonia, water, and swirling methane gas.", 0.26),

    # Shot 3: Methane Compression -> Crystal Diamonds
    ("s03", "Seven thousand kilometers down, extreme pressure hits two million atmospheres.", 0.18),
    ("s03", "It tears methane molecules apart and crushes pure carbon into solid diamonds.", 0.28),

    # Shot 4: Hypersonic Plunge
    ("s04", "Heavy crystal hailstones plunge straight through glowing superionic oceans,", 0.16),
    ("s04", "chasing temperatures over five thousand degrees!", 0.26),

    # Shot 5: Core Diamond Bed vs Earth Skyline Scale
    ("s05", "At the rocky core, trillions of diamonds pile into buried layers", 0.14),
    ("s05", "taller than entire city skylines on Earth.", 0.28),

    # Shot 6: Can We Mine It? Comic Reality Check
    ("s06", "Thinking about sending a mining ship to get rich?", 0.18),
    ("s06", "That crushing pressure turns titanium into a flat pancake in milliseconds.", 0.28),

    # Shot 7: Wonder Closer
    ("s07", "Both Uranus and Neptune rain treasures no human will ever touch—", 0.16),
    ("s07", "the universe's richest, deadliest storm.", 0.65),
]

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(OUT_DIR, "cache", "vo_lines")
os.makedirs(CACHE_DIR, exist_ok=True)
AUDIO_DIR = os.path.join(OUT_DIR, "assets", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


async def synth_line(idx: int, text: str):
    mp3_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.mp3")
    wav_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.wav")
    words_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.words.json")
    if os.path.exists(wav_path) and os.path.exists(words_path) and os.path.getsize(wav_path) > 1000:
        with open(words_path, "r", encoding="utf-8") as f:
            words = json.load(f)
        dur = float(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
                text=True,
            ).strip()
        )
        return wav_path, dur, words

    last_err = None
    words = []
    audio_bytes = bytearray()
    for attempt in range(4):
        try:
            words = []
            audio_bytes = bytearray()
            comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    audio_bytes.extend(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    start_s = chunk["offset"] / 10_000_000.0
                    dur_s = chunk["duration"] / 10_000_000.0
                    words.append({"word": chunk["text"], "start": start_s, "end": start_s + dur_s})
            if len(audio_bytes) > 500:
                break
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.8 * (attempt + 1))
    else:
        raise RuntimeError(f"Edge-TTS failed on line {idx} ({text!r}): {last_err}")

    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)
    with open(words_path, "w", encoding="utf-8") as f:
        json.dump(words, f)

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", mp3_path,
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.025,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.025,areverse",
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
        return [{"text": line_text, "start": round(abs_offset, 3), "end": round(abs_offset + line_dur, 3)}]

    raw_tokens = line_text.split()
    chunks = []
    cur = []
    for tok in raw_tokens:
        cur.append(tok)
        joined = " ".join(cur)
        if len(cur) >= 4 or (len(cur) >= 2 and joined.endswith((".", ",", "!", "?", ":"))):
            chunks.append(joined)
            cur = []
    if cur:
        if chunks and len(cur) == 1 and len(chunks[-1].split()) <= 3:
            chunks[-1] = chunks[-1] + " " + cur[0]
        else:
            chunks.append(" ".join(cur))

    first_w_start = max(0.0, words[0]["start"] - 0.025)
    last_w_end = max(first_w_start + 0.1, words[-1]["end"])
    scale = min(1.05, line_dur / max(0.1, last_w_end - first_w_start))

    out = []
    wi = 0
    total_w = len(words)
    for ci, ch in enumerate(chunks):
        n_w = max(1, len(ch.replace("—", " ").split()))
        s_i = min(wi, total_w - 1)
        e_i = min(wi + n_w - 1, total_w - 1)
        if ci == len(chunks) - 1:
            e_i = total_w - 1
        s_t = abs_offset + max(0.0, (words[s_i]["start"] - first_w_start) * scale)
        e_t = abs_offset + max(0.08, (words[e_i]["end"] - first_w_start) * scale + 0.05)
        out.append({"text": ch, "start": round(s_t, 3), "end": round(e_t, 3)})
        wi = e_i + 1
    return out


async def main():
    concat_list = []
    cursor = 0.15
    lead_wav = os.path.join(CACHE_DIR, "lead.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{cursor:.3f}", lead_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_list.append(lead_wav)

    lines_meta = []
    all_captions = []
    shots = {}

    for idx, (shot_id, text, pause_after) in enumerate(SCRIPT_LINES):
        wav_path, dur, words = await synth_line(idx, text)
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
        sil_wav = os.path.join(CACHE_DIR, f"sil_{idx:02d}.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{pause_after:.3f}", sil_wav],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        concat_list.append(sil_wav)
        cursor += dur + pause_after

    shots["s01"]["start"] = 0.0
    shot_ids = list(shots.keys())
    for i in range(len(shot_ids) - 1):
        shots[shot_ids[i]]["end"] = shots[shot_ids[i + 1]]["start"]
    total_duration = round(cursor, 3)
    shots[shot_ids[-1]]["end"] = total_duration

    for i in range(len(all_captions) - 1):
        if all_captions[i + 1]["start"] - all_captions[i]["end"] < 0.10:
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
        "voice": VOICE,
        "total_duration": total_duration,
        "shots": shots,
        "lines": lines_meta,
        "captions": all_captions,
    }
    with open(os.path.join(OUT_DIR, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"VO ready: {total_duration:.3f}s")
    for sid, sinfo in shots.items():
        print(f"  {sid}: {sinfo['start']:.3f} -> {sinfo['end']:.3f} (dur {sinfo['end']-sinfo['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
