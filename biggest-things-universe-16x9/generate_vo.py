import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "-4%"
PITCH = "-1Hz"

# Paired spoken text + crisp editorial caption text
SCRIPT_LINES = [
    # s01: HOOK [0:00-0:15]
    ("s01", "Everything you've ever known, every person, every city, every ocean, lives on this one small dot.",
            "Everything you've ever known, every person, every city, every ocean, lives on this one small dot.", 0.35),
    ("s01", "Now watch how small it really is.",
            "Now watch how small it really is.", 0.85),

    # s02: EARTH TO SUN [0:15-0:35]
    ("s02", "Earth is about twelve thousand seven hundred kilometers wide. Big enough for us.",
            "Earth is about 12,700 kilometers wide. Big enough for us.", 0.35),
    ("s02", "But the Sun is one hundred nine times wider, and you could fit around one million Earths inside it.",
            "But the Sun is 109 times wider, and you could fit around 1 million Earths inside it.", 0.38),
    ("s02", "That Sun holds ninety-nine point eight percent of all the mass in our solar system.",
            "That Sun holds 99.8% of all the mass in our solar system.", 0.72),

    # s03: VY CANIS MAJORIS [0:35-1:05]
    ("s03", "But the Sun is just an average star. Meet V Y Canis Majoris, a red hypergiant about three thousand light-years away.",
            "But the Sun is just an average star. Meet VY Canis Majoris, a red hypergiant about 3,000 light-years away.", 0.35),
    ("s03", "Estimates vary, but it's roughly fourteen hundred times wider than our Sun.",
            "Estimates vary, but it's roughly 1,400 times wider than our Sun.", 0.32),
    ("s03", "If you put it at the center of our solar system, it would swallow everything out to the orbit of Saturn.",
            "If you put it at the center of our solar system, it would swallow everything out to the orbit of Saturn.", 0.38),
    ("s03", "Light, the fastest thing in the universe, circles our Sun in fifteen seconds.",
            "Light, the fastest thing in the universe, circles our Sun in 15 seconds.", 0.30),
    ("s03", "Around this star, it would take about six hours.",
            "Around this star, it would take about 6 hours.", 0.78),

    # s04: THE MILKY WAY [1:05-1:35]
    ("s04", "And that giant star? It's one speck in our galaxy, the Milky Way, which holds hundreds of billions of stars and stretches one hundred thousand light-years across.",
            "And that giant star? It's one speck in our galaxy, the Milky Way, which holds hundreds of billions of stars and stretches 100,000 light-years across.", 0.42),
    ("s04", "Even at the speed of light, crossing it would take you one hundred thousand years.",
            "Even at the speed of light, crossing it would take you 100,000 years.", 0.78),

    # s05: GIANT GALAXIES (IC 1101) [1:35-2:00]
    ("s05", "Yet our galaxy is tiny too.",
            "Yet our galaxy is tiny too.", 0.30),
    ("s05", "I C eleven oh one, a giant galaxy about a billion light-years away, may be around four million light-years wide... dozens of times wider than the Milky Way, and holds trillions of stars.",
            "IC 1101, a giant galaxy about a billion light-years away, may be around 4 million light-years wide—dozens of times wider than the Milky Way, and holds trillions of stars.", 0.78),

    # s06: SUPERCLUSTERS AND VOIDS [2:00-2:25]
    ("s06", "Galaxies gather into clusters, and clusters into superclusters.",
            "Galaxies gather into clusters, and clusters into superclusters.", 0.32),
    ("s06", "Our home, the Lah-nee-ah-kay-ah Supercluster, is over five hundred million light-years across and holds about one hundred thousand galaxies.",
            "Our home, the Laniakea Supercluster, is over 500 million light-years across and holds about 100,000 galaxies.", 0.42),
    ("s06", "Between these giant structures are cosmic voids, like the Boötes Void, a hole three hundred thirty million light-years wide with almost nothing in it.",
            "Between these giant structures are cosmic voids, like the Boötes Void, a hole 330 million light-years wide with almost nothing in it.", 1.55),

    # s07: THE OBSERVABLE UNIVERSE [2:25-2:40] (follows 1.55s dramatic silence drop!)
    ("s07", "And all of that sits inside the observable universe, about ninety-three billion light-years wide.",
            "And all of that sits inside the observable universe, about 93 billion light-years wide.", 0.35),
    ("s07", "Which is only the part we can see.",
            "Which is only the part we can see.", 0.85),

    # s08: CLOSING [2:40-2:50]
    ("s08", "Beyond it, the universe may go on far further, maybe forever.",
            "Beyond it, the universe may go on far further, maybe forever.", 0.35),
    ("s08", "So next time your problems feel huge, remember this dot.",
            "So next time your problems feel huge, remember this dot.", 0.48),
    ("s08", "What part of this blew your mind most? Tell me in the comments.",
            "What part of this blew your mind most? Tell me in the comments.", 1.15),
]

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(OUT_DIR, "cache", "vo_lines")
os.makedirs(CACHE_DIR, exist_ok=True)
AUDIO_DIR = os.path.join(OUT_DIR, "assets", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


async def synth_line(idx: int, spoken_text: str):
    mp3_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.mp3")
    wav_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.wav")
    if os.path.exists(wav_path) and os.path.getsize(wav_path) > 1000:
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
            text=True,
        ).strip())
        return wav_path, dur

    for attempt in range(5):
        try:
            audio_bytes = bytearray()
            comm = edge_tts.Communicate(spoken_text, VOICE, rate=RATE, pitch=PITCH)
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    audio_bytes.extend(chunk["data"])
            if len(audio_bytes) > 500:
                break
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.8 * (attempt + 1))
    else:
        raise RuntimeError(f"Edge-TTS failed on line {idx}: {last_err}")

    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    subprocess.run([
        "ffmpeg", "-y", "-i", mp3_path,
        "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse",
        "-ar", "44100", "-ac", "2", wav_path,
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
        text=True,
    ).strip())
    return wav_path, dur


def split_chunks(text, max_chars=54):
    words = text.split()
    chunks, cur = [], []
    for w in words:
        cand = " ".join(cur + [w])
        if cur and (len(cand) > max_chars or (len(" ".join(cur)) > 26 and cur[-1][-1] in ",;.?!—")):
            chunks.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        if len(cur) <= 2 and chunks:
            chunks[-1] = chunks[-1] + " " + " ".join(cur)
        else:
            chunks.append(" ".join(cur))
    return chunks


async def main():
    concat_list = []
    cursor = 0.45
    lead_wav = os.path.join(CACHE_DIR, "lead.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{cursor:.3f}", lead_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_list.append(lead_wav)

    lines_meta, captions, shots = [], [], {}

    for idx, (shot_id, spoken_text, disp_text, pause_after) in enumerate(SCRIPT_LINES):
        wav_path, dur = await synth_line(idx, spoken_text)
        line_start = cursor
        line_end = cursor + dur
        lines_meta.append({
            "idx": idx, "shot": shot_id, "text": disp_text,
            "start": round(line_start, 3), "end": round(line_end, 3), "duration": round(dur, 3),
        })

        chunks = split_chunks(disp_text, max_chars=54)
        total_chars = sum(len(c) for c in chunks)
        c_cur = line_start
        for ci, chunk in enumerate(chunks):
            frac = len(chunk) / max(1, total_chars)
            c_end = line_end if ci == len(chunks) - 1 else c_cur + dur * frac
            captions.append({
                "line": idx, "shot": shot_id,
                "start": round(c_cur, 3), "end": round(c_end, 3), "text": chunk
            })
            c_cur = c_end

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
    # Broadcast vocal clarity EQ immediately
    af_clear = (
        "highpass=f=90,"
        "equalizer=f=220:width_type=o:width=1.0:g=-2.8,"
        "equalizer=f=2600:width_type=o:width=1.2:g=3.6,"
        "equalizer=f=5800:width_type=o:width=1.2:g=2.4,"
        "acompressor=threshold=-22dB:ratio=3.0:attack=8:release=140:makeup=2.5dB"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", vo_raw, "-af", af_clear, "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", vo_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    beats = {
        "voice": VOICE,
        "total_duration": total_duration,
        "shots": shots,
        "lines": lines_meta,
        "captions": captions,
    }
    with open(os.path.join(OUT_DIR, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"Scale Universe VO ready: {total_duration:.3f}s")
    for sid, sinfo in shots.items():
        print(f"  {sid}: {sinfo['start']:.3f} -> {sinfo['end']:.3f} (dur {sinfo['end']-sinfo['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
