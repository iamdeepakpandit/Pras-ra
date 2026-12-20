import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+13%"
PITCH = "-2Hz"

# High-retention Shorts hook + crystal-clear brisk ~45s documentary script
SCRIPT_LINES = [
    # Scene 1: Scroll-stopping instant hook
    ("s01", "This pitch-black trench is so impossibly deep, it swallows Mount Everest whole—and still leaves two kilometers of ocean above its peak.",
            "This pitch-black trench swallows Everest whole—with 2 km of ocean above its peak.", 0.22),

    # Scene 2: Darkness & Crushing Pressure
    ("s02", "At Challenger Deep, eleven thousand meters down, sunlight dies completely after one kilometer, leaving ten kilometers of freezing black void.",
            "11,000 m down, sunlight dies at 1 km—leaving 10 km of black void.", 0.20),
    ("s02", "Here, water pressure explodes to a thousand times sea level. Imagine five heavy cars stacked vertically, crushing one tiny postage stamp.",
            "Pressure hits 1,000x sea level: 5 heavy cars crushing 1 postage stamp.", 0.24),

    # Scene 3: Limit of Life & Matsya 6000
    ("s03", "Even deep-sea life taps out. Scientists say no fish can survive past eight thousand two hundred meters.",
            "No fish can survive deeper than 8,200 meters.", 0.20),
    ("s03", "Yet India's Matsya six-thousand submersible is gearing up right now to plunge six kilometers down in December 2027.",
            "India's Matsya 6000 is gearing up to dive 6 km deep in December 2027.", 0.24),

    # Scene 4: The Contrast & Payoff
    ("s04", "Over a thousand people summit Everest every single year, while fewer than thirty humans have ever touched this trench floor.",
            "1,000+ summit Everest every year—fewer than 30 have touched this floor.", 0.24),
    ("s04", "Turns out, touching the sky is easier than exploring our own ocean.",
            "Touching the sky is easier than exploring our own ocean.", 0.65),
]

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(ROOT, "cache", "vo_lines")
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)


async def synth_line(idx: int, spoken_text: str):
    mp3_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.mp3")
    wav_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.wav")

    for attempt in range(5):
        try:
            audio_bytes = bytearray()
            comm = edge_tts.Communicate(spoken_text, VOICE, rate=RATE, pitch=PITCH)
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    audio_bytes.extend(chunk["data"])
            if len(audio_bytes) > 400:
                break
        except Exception as e:
            print(f"Retry {attempt+1} line {idx}: {e}")
            await asyncio.sleep(0.8 + attempt * 0.6)

    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    # Clean broadcast studio EQ with zero harshness or consonant clipping
    subprocess.run([
        "ffmpeg", "-y", "-i", mp3_path,
        "-af", "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,areverse,highpass=f=75,equalizer=f=125:t=q:w=1.1:g=2.6,equalizer=f=290:t=q:w=1.2:g=-3.6,equalizer=f=2800:t=q:w=1.3:g=3.6,equalizer=f=6800:t=q:w=1.4:g=2.6,acompressor=threshold=-16dB:ratio=3.0:attack=4:release=55",
        "-ar", "44100", "-ac", "1", wav_path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", wav_path
    ], text=True).strip())
    return wav_path, dur


def make_captions(lines_meta):
    # Merge micro-paused sentence halves smoothly if contiguous, keep crisp short lines for 9:16 screen!
    caps = []
    for lm in lines_meta:
        text = lm["caption"]
        if len(text) <= 44:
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
    for old_f in os.listdir(CACHE_DIR):
        if old_f.startswith("line_") and (old_f.endswith(".wav") or old_f.endswith(".mp3")):
            os.remove(os.path.join(CACHE_DIR, old_f))

    lead_sil = os.path.join(CACHE_DIR, "lead_sil.wav")
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
        "-t", "0.20", lead_sil
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    cur_t = 0.20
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
            shot_bounds[shot_id] = {"start": round(0.0 if shot_id == "s01" else start_t - 0.12, 3)}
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
    beats_path = os.path.join(ROOT, "beats.json")
    with open(beats_path, "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"VO built cleanly: {total_dur:.3f}s ({len(lines_meta)} lines across {len(shot_bounds)} shots)")
    for sid, b in shot_bounds.items():
        print(f"  {sid}: {b['start']:.3f} -> {b['end']:.3f} (dur {b['end']-b['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
