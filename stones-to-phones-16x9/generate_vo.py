import asyncio
import json
import os
import re
import subprocess
import edge_tts

VOICE = "en-US-EmmaMultilingualNeural"
RATE = "+11%"
PITCH = "+1Hz"

# Gen-Z conversational, snappy creator cadence (~130s high-retention documentary pacing)
SCRIPT_LINES = [
    # Act 1: The Hook
    ("s01", "Pick up your phone, and you're literally holding three million years of stubborn human curiosity.",
            "Pick up your phone, and you're literally holding 3 million years of stubborn curiosity.", 0.22),
    ("s01", "Strip away the glass, the aluminum, and the battery, and the brain in your pocket is built from the exact same stuff our ancestors kicked across the dirt: stone, metal, and plain beach sand.",
            "The brain in your pocket is built from stone, metal, and plain beach sand.", 0.24),
    ("s01", "How we actually taught rocks to think isn't random—it's one continuous chain reaction.",
            "How we taught rocks to think isn't random—it's one continuous chain reaction.", 0.32),

    # Act 2: Fire, Metal, and Glass
    ("s02", "It kicked off when we slammed one rock into another for a sharp edge, and figured out fire to survive the dark.",
            "It kicked off when we slammed rock into rock and figured out fire to survive the dark.", 0.18),
    ("s02", "Fire unlocked farming, villages blew up into cities, and writing meant knowledge could finally outlive one lifetime.",
            "Fire unlocked farming, cities, and writing—letting knowledge outlive one lifetime.", 0.18),
    ("s02", "Once furnaces burned hot enough, we started melting solid rock into copper, bronze, and iron.",
            "Furnaces burned hot enough to melt solid rock into copper, bronze, and iron.", 0.24),
    ("s02", "Then came a total plot twist: melting sand into clear glass.",
            "Then came a total plot twist: melting sand into clear glass.", 0.18),
    ("s02", "Grind that glass into curved lenses, and suddenly we've got telescopes mapping stars and microscopes revealing invisible worlds.",
            "Curved lenses gave us telescopes for stars and microscopes for invisible worlds.", 0.18),
    ("s02", "Without even realizing it, humans had just built the exact optics needed for modern computers centuries later.",
            "We had just built the exact optics needed for computers centuries later.", 0.34),

    # Act 3: Taming Lightning & The Logic Breakthrough
    ("s03", "Fast forward past the printing press and steam engines—we finally trapped electricity, bottling it in batteries, firing signals across continents, and lighting up the whole planet.",
            "We trapped electricity—in batteries, across continents, lighting up the whole planet.", 0.20),
    ("s03", "Then engineers had a wild idea: use glass vacuum tubes as tiny on-off switches for electricity, turning currents into ones and zeros.",
            "Glass vacuum tubes became on-off switches turning electricity into ones and zeros.", 0.24),
    ("s03", "Stack enough switches together, and a machine does math. The catch? Early computers took up entire rooms and kept burning out.",
            "Stack enough switches and a machine does math—but early rooms kept burning out.", 0.20),
    ("s03", "Everything changed with the transistor—a tiny solid-state switch carved out of ultra-pure sand called silicon.",
            "Everything changed with the transistor—carved out of ultra-pure sand called silicon.", 0.34),

    # Act 4: Printing With Star-Hot Plasma
    ("s04", "To cram way more switches onto silicon, engineers flipped those old microscope lenses backward—shrinking light down instead of zooming in.",
            "Engineers flipped microscope lenses backward—shrinking light down instead of zooming in.", 0.18),
    ("s04", "With photolithography, they literally started printing circuits onto silicon using beams of light.",
            "Photolithography printed intricate circuits onto silicon with beams of light.", 0.18),
    ("s04", "Until one day, transistors got smaller than a beam of light itself.",
            "Until transistors got smaller than a wavelength of light itself.", 0.24),
    ("s04", "To break that wall, engineers built one of the wildest machines ever made: an extreme ultraviolet lithography system.",
            "To break that wall, engineers built an extreme ultraviolet (EUV) lithography machine.", 0.20),
    ("s04", "Inside a vacuum chamber, lasers blast falling droplets of tin twice—turning them into plasma forty times hotter than the sun.",
            "Lasers blast tin droplets into plasma 40x hotter than the surface of the sun.", 0.20),
    ("s04", "That light bounces off mirrors so flat that if scaled to the size of Germany, the tallest bump would be under a millimeter—etching switches smaller than a virus.",
            "Ultra-flat mirrors focus plasma light to etch silicon switches smaller than a virus.", 0.36),

    # Act 5: The Payoff
    ("s05", "Right now, a single chip smaller than your fingernail holds tens of billions of switches, flipping billions of times every second to stream video, translate languages, and keep you connected worldwide.",
            "Right now, one fingernail-sized chip flips tens of billions of switches every second.", 0.26),
    ("s05", "From smashing flint in a cave to blasting tin with lasers—we never stopped reshaping the earth.",
            "From smashing flint in a cave to blasting tin with lasers—we never stopped.", 0.20),
    ("s05", "We literally just kept refining sand... until it woke up.",
            "We literally just kept refining sand... until it woke up.", 1.15),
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
            print(f"Retry {attempt+1} line {idx}: {e}")
            await asyncio.sleep(1.0 + attempt * 0.8)

    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    # Modern bright Gen-Z creator SM7B studio EQ (crisp presence + tight punchy compression)
    subprocess.run([
        "ffmpeg", "-y", "-i", mp3_path,
        "-af", "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.03,areverse,highpass=f=80,equalizer=f=115:t=q:w=1.1:g=2.0,equalizer=f=340:t=q:w=1.2:g=-3.4,equalizer=f=3600:t=q:w=1.3:g=3.6,equalizer=f=8500:t=q:w=1.4:g=2.8,acompressor=threshold=-15dB:ratio=4.0:attack=3:release=45",
        "-ar", "44100", "-ac", "1", wav_path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
        text=True,
    ).strip())
    return wav_path, dur


def make_captions(lines_meta):
    caps = []
    for lm in lines_meta:
        text = lm["caption"]
        # Split long lines into 2 crisp screen-friendly chunks cleanly timed by character length
        if len(text) <= 84:
            caps.append({"start": lm["start"], "end": lm["end"], "text": text})
        else:
            words = text.split()
            mid = len(text) * 0.5
            best_i = len(words) // 2
            cur_len = 0
            best_diff = 9999
            for wi, w in enumerate(words[:-1]):
                cur_len += len(w) + 1
                diff = abs(cur_len - mid)
                if diff < best_diff:
                    best_diff = diff
                    best_i = wi + 1
            p1 = " ".join(words[:best_i])
            p2 = " ".join(words[best_i:])
            dur = lm["end"] - lm["start"]
            split_t = lm["start"] + dur * (len(p1) / max(1, len(p1) + len(p2)))
            caps.append({"start": round(lm["start"], 3), "end": round(split_t, 3), "text": p1})
            caps.append({"start": round(split_t, 3), "end": round(lm["end"], 3), "text": p2})
    return caps


async def main():
    # Always flush stale line cache when regenerating VO
    for old_f in os.listdir(CACHE_DIR):
        if old_f.startswith("line_") and (old_f.endswith(".wav") or old_f.endswith(".mp3")):
            os.remove(os.path.join(CACHE_DIR, old_f))

    lead_sil = os.path.join(CACHE_DIR, "lead_sil.wav")
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
        "-t", "0.22", lead_sil
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    cur_t = 0.22
    concat_parts = [lead_sil]
    lines_meta = []
    shot_bounds = {}

    for idx, (shot_id, spoken, caption, gap) in enumerate(SCRIPT_LINES):
        wav_path, dur = await synth_line(idx, spoken)
        start_t = cur_t
        end_t = cur_t + dur
        lines_meta.append({
            "idx": idx,
            "shot": shot_id,
            "text": spoken,
            "caption": caption,
            "start": round(start_t, 3),
            "end": round(end_t, 3),
            "duration": round(dur, 3),
        })
        if shot_id not in shot_bounds:
            shot_bounds[shot_id] = {"start": round(0.0 if shot_id == "s01" else start_t - 0.15, 3)}
        concat_parts.append(wav_path)

        gap_wav = os.path.join(CACHE_DIR, f"gap_{idx:02d}.wav")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
            "-t", f"{gap:.3f}", gap_wav
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        concat_parts.append(gap_wav)
        cur_t = end_t + gap

    shot_ids = list(shot_bounds.keys())
    for i, sid in enumerate(shot_ids):
        if i + 1 < len(shot_ids):
            shot_bounds[sid]["end"] = shot_bounds[shot_ids[i + 1]]["start"]
        else:
            shot_bounds[sid]["end"] = round(cur_t, 3)

    concat_list = os.path.join(CACHE_DIR, "concat.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in concat_parts:
            f.write(f"file '{p.replace(chr(92), '/')}'\n")

    vo_out = os.path.join(AUDIO_DIR, "vo.wav")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
        "-c:a", "pcm_s16le", vo_out
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    total_dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", vo_out
    ], text=True).strip())

    beats = {
        "voice": VOICE,
        "total_duration": round(total_dur, 3),
        "shots": shot_bounds,
        "lines": lines_meta,
        "captions": make_captions(lines_meta),
    }
    beats_path = os.path.join(OUT_DIR, "beats.json")
    with open(beats_path, "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"VO built cleanly: {total_dur:.3f}s ({len(lines_meta)} lines across {len(shot_bounds)} shots)")
    for sid, b in shot_bounds.items():
        print(f"  {sid}: {b['start']:.3f} -> {b['end']:.3f} (dur {b['end']-b['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
