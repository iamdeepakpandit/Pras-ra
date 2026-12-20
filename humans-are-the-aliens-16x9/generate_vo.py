import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "-5%"
PITCH = "-2Hz"

SCRIPT_LINES = [
    # Shot 1: HOOK [0:00-0:15]
    ("s01", "We've spent decades searching the universe for aliens.", 0.35),
    ("s01", "But what if the aliens we've been looking for... are us?", 0.85),

    # Shot 2: THE IDEA [0:15-0:40]
    ("s02", "It's called panspermia... the idea that life didn't start on Earth.", 0.35),
    ("s02", "It may have been born somewhere else, hitched a ride aboard asteroids and comets, and landed here billions of years ago.", 0.38),
    ("s02", "It sounds like science fiction, but serious scientists have taken it seriously for over a century.", 0.72),

    # Shot 3: THE SCIENTISTS [0:40-1:05]
    ("s03", "Swedish chemist Svante Arrhenius proposed it in nineteen oh three.", 0.36),
    ("s03", "Astronomer Fred Hoyle and his colleague Chandra Wickramasinghe championed it later.", 0.36),
    ("s03", "Even Francis Crick, who co-discovered the structure of DNA, suggested life might have been seeded on purpose.", 0.34),
    ("s03", "Most scientists remain skeptical... but the evidence keeps getting stranger.", 0.72),

    # Shot 4: THE EVIDENCE [1:05-1:50] (Murchison -> Bennu -> Ryugu)
    ("s04", "In nineteen sixty-nine, a meteorite crashed in Murchison, Australia.", 0.30),
    ("s04", "Inside were more than seventy amino acids, the building blocks of proteins, and most of them don't even exist in earthly life.", 0.42),
    ("s04", "Then NASA's OSIRIS-REx mission brought back dust from asteroid Bennu.", 0.32),
    ("s04", "It contained amino acids and all five nucleobases, the letters of our genetic code.", 0.40),
    ("s04", "Japan's Hayabusa two found similar ingredients on asteroid Ryugu, including uracil, a key piece of RNA.", 0.38),
    ("s04", "The ingredients of life are floating around space... and they've been raining down on Earth for billions of years.", 0.75),

    # Shot 5: THE SURVIVORS [1:50-2:15] (Tardigrades)
    ("s05", "And life is tougher than we thought.", 0.30),
    ("s05", "In two thousand seven, tardigrades, tiny microscopic animals, were exposed to the vacuum of open space, and many survived.", 0.42),
    ("s05", "So the question isn't whether life could survive a cosmic journey. It's whether it already did.", 0.75),

    # Shot 6: THE CATCH [2:15-2:30]
    ("s06", "To be clear, nobody has found living organisms in a meteorite, and panspermia is still unproven.", 0.35),
    ("s06", "But finding the ingredients of life out there means we can no longer say we know where it all began.", 0.72),

    # Shot 7: CLOSING [2:30-2:40]
    ("s07", "So maybe we aren't waiting for visitors from another world. Maybe we're their descendants.", 0.42),
    ("s07", "Are we the aliens? Do you think life began here, or out there? Tell me in the comments.", 1.15),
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
    for attempt in range(5):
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
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse",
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


async def main():
    concat_list = []
    cursor = 0.45
    lead_wav = os.path.join(CACHE_DIR, "lead.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{cursor:.3f}", lead_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_list.append(lead_wav)

    lines_meta = []
    shots = {}

    for idx, (shot_id, text, pause_after) in enumerate(SCRIPT_LINES):
        wav_path, dur, _words = await synth_line(idx, text)
        line_start = cursor
        line_end = cursor + dur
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

    list_txt = os.path.join(CACHE_DIR, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{p.replace(chr(92), '/')}'\n")

    vo_raw = os.path.join(AUDIO_DIR, "vo_raw.wav")
    vo_wav = os.path.join(AUDIO_DIR, "vo.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", vo_raw],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", vo_raw,
            "-af", "highpass=f=68,equalizer=f=160:width_type=o:width=1.2:g=2.6,equalizer=f=4800:width_type=o:width=1.4:g=2.0,acompressor=threshold=-20dB:ratio=2.4:attack=15:release=180",
            "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", vo_wav,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    beats = {
        "voice": VOICE,
        "total_duration": total_duration,
        "shots": shots,
        "lines": lines_meta,
    }
    with open(os.path.join(OUT_DIR, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"Documentary VO ready: {total_duration:.3f}s")
    for sid, sinfo in shots.items():
        print(f"  {sid}: {sinfo['start']:.3f} -> {sinfo['end']:.3f} (dur {sinfo['end']-sinfo['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
