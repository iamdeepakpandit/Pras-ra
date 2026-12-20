import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "en-US-AndrewNeural"
RATE = "+11%"
PITCH = "-1Hz"

SCRIPT_LINES = [
    # Shot 1: Engaging Catchy Hook
    ("s01", "Imagine floating outside the space station—", 0.08),
    ("s01", "and your lunch burrito fights back.", 0.12),
    ("s01", "If you fart inside a spacesuit, where does it go?", 0.22),

    # Shot 2: Trapped Bubble & Smell
    ("s02", "Nowhere. Your suit is a sealed balloon!", 0.12),
    ("s02", "The cooling fan blasts it straight up your back—", 0.08),
    ("s02", "right across your own nose.", 0.22),

    # Shot 3: Rocket Thrust Myth Bust
    ("s03", "Wait—does a space fart boost you like a thruster?", 0.14),
    ("s03", "Nope! Zero-G momentum cancels right out.", 0.12),
    ("s03", "You just wiggle sadly in the exact same spot.", 0.22),

    # Shot 4: Flammable Gas Warning
    ("s04", "Worse? Farts pack flammable methane and hydrogen.", 0.14),
    ("s04", "Trap that beside pure oxygen? Instant spark risk!", 0.22),

    # Shot 5: Charcoal Filter Save
    ("s05", "Luckily, NASA engineers planned for taco night.", 0.12),
    ("s05", "Your backpack hides an activated charcoal filter—", 0.10),
    ("s05", "sucking out sulfur stink before you pass out.", 0.22),

    # Shot 6: Low-Fiber Spacewalk Rule
    ("s06", "And inside a spacesuit, you can’t crack a window!", 0.12),
    ("s06", "So astronauts eat strict low-fiber meals—", 0.10),
    ("s06", "just to keep that visor fog-free.", 0.22),

    # Shot 7: Funny Closer
    ("s07", "So yes, you can fart in orbit...", 0.12),
    ("s07", "just pray that charcoal cartridge has backup.", 0.14),
    ("s07", "No bean burritos before launch!", 0.55),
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
        if len(cur) >= 3 or (len(cur) >= 2 and joined.endswith((".", ",", "!", "?", "—", ":"))):
            chunks.append(joined)
            cur = []
    if cur:
        if chunks and len(cur) == 1 and len(chunks[-1].split()) <= 2:
            chunks[-1] = chunks[-1] + " " + cur[0]
        else:
            chunks.append(" ".join(cur))

    # Trim WordBoundary offsets slightly for silenceremove lead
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
