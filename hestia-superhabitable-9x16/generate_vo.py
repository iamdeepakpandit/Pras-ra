import asyncio
import json
import os
import subprocess
import numpy as np
from scipy.io import wavfile
import edge_tts

VOICE = "en-US-AndrewMultilingualNeural"

# (shot_id, spoken_text, caption_text, rate, pitch, trailing_gap_s)
SCRIPT_LINES = [
    # Scene 1: Tight Crash Hook + Hestia Reveal
    ("s01", "Earth looks like a cosmic paradise—until you realize most of it is frozen ice, scorching desert, or empty ocean.",
            "Earth looks like paradise—until you see how extreme it really is.", "+16%", "+0Hz", 0.16),
    ("s01", "So astrobiologists designed something far better: Hestia, a superhabitable world.",
            "So astrobiologists designed a better world: Hestia.", "+10%", "-1Hz", 0.22),

    # Scene 2: Orange K-Dwarf & Island Scale
    ("s02", "Instead of our sun, Hestia orbits an orange dwarf that shines steadily for seventy billion years.",
            "Hestia orbits an orange dwarf shining for 70 billion years.", "+14%", "+0Hz", 0.18),
    ("s02", "Seventy percent larger than Earth, it trades dry supercontinents for thousands of lush tropical islands.",
            "70% larger surface area—trading dry continents for tropical archipelagos.", "+14%", "+0Hz", 0.22),

    # Scene 3: +5C Forests, Giant Flyers & Sunlit Reefs
    ("s03", "Five degrees warmer, with thicker oxygen-rich air, evolution could build giant winged creatures gliding over endless rainforest.",
            "+5°C warmer with thick O2 air for giant flyers over endless rainforest.", "+12%", "+1Hz", 0.18),
    ("s03", "And shallow turquoise seas let sunlight pour straight to the coral seafloor.",
            "Shallow turquoise seas let sunlight reach straight to the coral seafloor.", "+8%", "-1Hz", 0.22),

    # Scene 4: 9M vs Hundreds of Millions Finale
    ("s04", "Earth supports around nine million species—while a world like Hestia could nurture hundreds of millions.",
            "Earth hosts 9 million species. Hestia could nurture hundreds of millions.", "+14%", "+0Hz", 0.24),
    ("s04", "And somewhere out there, a planet like this may make Earth look barely alive.",
            "Somewhere out there, a world like this may make Earth look barely alive.", "+4%", "-2Hz", 0.65),
]

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(ROOT, "cache", "vo_lines")
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)


def measure_leading_silence_s(raw_wav: str, thresh_db: float = -45.0) -> float:
    sr, data = wavfile.read(raw_wav)
    f = data.astype(np.float64) / 32768.0 if data.dtype == np.int16 else data.astype(np.float64)
    if f.ndim > 1:
        f = f.mean(axis=1)
    thr = 10.0 ** (thresh_db / 20.0)
    idx = np.where(np.abs(f) > thr)[0]
    if len(idx) == 0:
        return 0.0
    # Leave 0.03s cushion so attack isn't clipped
    return max(0.0, (idx[0] / sr) - 0.03)


async def synth_line(idx: int, spoken_text: str, rate: str, pitch: str):
    mp3_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.mp3")
    raw_wav = os.path.join(CACHE_DIR, f"line_{idx:02d}_raw.wav")
    wav_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.wav")

    words_raw = []
    audio_bytes = bytearray()
    for attempt in range(5):
        try:
            words_raw = []
            audio_bytes = bytearray()
            comm = edge_tts.Communicate(spoken_text, VOICE, rate=rate, pitch=pitch, boundary="WordBoundary")
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    audio_bytes.extend(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    words_raw.append({
                        "word": chunk["text"],
                        "offset_s": chunk["offset"] / 1e7,
                        "dur_s": chunk["duration"] / 1e7,
                    })
            if len(audio_bytes) > 400 and len(words_raw) > 0:
                break
        except Exception as e:
            print(f"Retry {attempt+1} line {idx}: {e}")
            await asyncio.sleep(0.8 + attempt * 0.6)

    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    # Decode to uncompressed WAV first so we measure exact leading silence accurately
    subprocess.run([
        "ffmpeg", "-y", "-i", mp3_path, "-ar", "44100", "-ac", "1", raw_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    lead_trim = measure_leading_silence_s(raw_wav, -45.0)

    # Trim leading silence accurately + polish close-mic documentary EQ + trailing silence trim
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", f"atrim=start={lead_trim:.4f},asetpts=PTS-STARTPTS,areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,areverse,highpass=f=75,equalizer=f=125:t=q:w=1.1:g=2.8,equalizer=f=290:t=q:w=1.2:g=-3.5,equalizer=f=2900:t=q:w=1.3:g=3.6,equalizer=f=7200:t=q:w=1.4:g=2.8,acompressor=threshold=-16dB:ratio=2.8:attack=4:release=60",
        "-ar", "44100", "-ac", "1", wav_path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", wav_path
    ], text=True).strip())

    # Shift word timestamps by lead_trim and clamp safely within [0, dur]
    calibrated_words = []
    for w in words_raw:
        ws = max(0.0, w["offset_s"] - lead_trim)
        we = min(dur, ws + max(0.06, w["dur_s"]))
        if ws < dur:
            calibrated_words.append({"word": w["word"], "start": ws, "end": max(ws + 0.05, we)})

    return wav_path, dur, calibrated_words


def build_kinetic_captions_and_words(lines_meta, all_words_abs):
    """Build 3-5 word phrase chunks aligned directly to actual WordBoundary timestamps."""
    chunks = []
    # Match words within each spoken line cleanly using line word slice
    for lm in lines_meta:
        wlist = [w for w in all_words_abs if w["line_idx"] == lm["idx"]]
        if not wlist:
            chunks.append({"start": lm["start"], "end": lm["end"], "text": lm["caption"], "words": []})
            continue
        # Group into crisp 4-5 word cards for effortless Shorts reading
        group_size = 4
        i = 0
        while i < len(wlist):
            take = group_size
            # Avoid leaving 1 orphan word at the end
            if len(wlist) - (i + take) == 1:
                take = 5
            elif len(wlist) - i <= 5:
                take = len(wlist) - i
            sub = wlist[i:i + take]
            c_start = sub[0]["start"] if i > 0 else lm["start"]
            c_end = sub[-1]["end"] + 0.04 if (i + take) < len(wlist) else lm["end"]
            chunks.append({
                "start": round(c_start, 3),
                "end": round(max(c_start + 0.15, c_end), 3),
                "text": " ".join(w["word"] for w in sub),
                "words": [{"word": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in sub]
            })
            i += take
    return chunks


async def main():
    for old_f in os.listdir(CACHE_DIR):
        if old_f.startswith("line_") and (old_f.endswith(".wav") or old_f.endswith(".mp3")):
            os.remove(os.path.join(CACHE_DIR, old_f))

    lead_sil = os.path.join(CACHE_DIR, "lead_sil.wav")
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
        "-t", "0.18", lead_sil
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    cur_t = 0.18
    concat_parts = [lead_sil]
    lines_meta = []
    all_words_abs = []
    shot_bounds = {}

    for idx, (shot_id, spoken, caption, rate, pitch, gap) in enumerate(SCRIPT_LINES):
        wav_path, dur, line_words = await synth_line(idx, spoken, rate, pitch)
        start_t = cur_t
        end_t = cur_t + dur
        lines_meta.append({
            "idx": idx,
            "shot": shot_id,
            "text": spoken,
            "caption": caption,
            "rate": rate,
            "pitch": pitch,
            "start": round(start_t, 3),
            "end": round(end_t, 3),
            "duration": round(dur, 3),
        })
        for w in line_words:
            all_words_abs.append({
                "line_idx": idx,
                "word": w["word"],
                "start": round(start_t + w["start"], 3),
                "end": round(start_t + w["end"], 3),
            })

        if shot_id not in shot_bounds:
            shot_bounds[shot_id] = {"start": round(0.0 if shot_id == "s01" else start_t - 0.14, 3)}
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

    captions = build_kinetic_captions_and_words(lines_meta, all_words_abs)

    beats = {
        "voice": VOICE,
        "total_duration": round(total_dur, 3),
        "shots": shot_bounds,
        "lines": lines_meta,
        "captions": captions,
        "words": all_words_abs,
    }
    beats_path = os.path.join(ROOT, "beats.json")
    with open(beats_path, "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"VO upgraded cleanly: {total_dur:.3f}s ({len(lines_meta)} lines, {len(all_words_abs)} words, {len(captions)} kinetic chunks)")
    for sid, b in shot_bounds.items():
        print(f"  {sid}: {b['start']:.3f} -> {b['end']:.3f} (dur {b['end']-b['start']:.3f}s)")


if __name__ == "__main__":
    asyncio.run(main())
