import asyncio
import json
import os
import re
import subprocess
import numpy as np
from scipy.io import wavfile
import edge_tts

VOICE = "en-US-AndrewMultilingualNeural"

# (shot_id, spoken_text, rate, pitch, trailing_gap_s)
SCRIPT_LINES = [
    # s01: Cold Open (snappy comedic hook)
    (
        "s01",
        "Good news: you'll never have to pay off your student loans. Bad news: it's because Mars is about to hit us.",
        "+12%",
        "+0Hz",
        0.25,
    ),
    (
        "s01",
        "Buckle up. This is the worst day in human history, and we're going to watch every second of it.",
        "+12%",
        "+0Hz",
        0.70,
    ),

    # s02: Size Check (energetic crisp)
    (
        "s02",
        "Earth has been hit before. A ten-kilometer asteroid, about the size of Mount Everest, ended the dinosaurs. Everything with a Wi-Fi password would be next.",
        "+12%",
        "+0Hz",
        0.22,
    ),
    (
        "s02",
        "Mars isn't an asteroid. It's a planet: nearly six thousand eight hundred kilometers wide, over six hundred times wider than that dino-killer. That's like comparing a pebble to a mountain, and the mountain is angry.",
        "+12%",
        "+0Hz",
        0.35,
    ),

    # s03: The Approach (ominous rising pace)
    (
        "s03",
        "Normally Mars hangs out about two hundred twenty-five million kilometers away. Peaceful. Distant. Minding its own business.",
        "+10%",
        "-1Hz",
        0.28,
    ),
    (
        "s03",
        "Not today. Today it's at eight hundred thousand kilometers, only twice as far as the Moon. And here's the creepy part: from Earth it would look about as big as the full Moon. Except it's red, it's getting bigger every hour, and nobody is writing romantic poems about it.",
        "+10%",
        "-1Hz",
        0.24,
    ),
    (
        "s03",
        "Mars is also about nine times heavier than the Moon. That matters, because the Moon already controls our tides. Now imagine its much bigger, angrier cousin pulling on us.",
        "+10%",
        "-1Hz",
        0.35,
    ),

    # s04: The Last Day (intense urgency)
    (
        "s04",
        "As Mars closes in, the oceans bulge toward it. Giant tsunamis hit every coastline at once. Not 'move to higher ground' waves. 'Higher ground is also gone' waves.",
        "+14%",
        "+0Hz",
        0.22,
    ),
    (
        "s04",
        "Gravity gets the entire planet in a headlock. The crust stretches and cracks. Earthquakes hit everywhere. Volcanoes wake up that haven't erupted in millions of years, and they all say hi at the same time.",
        "+14%",
        "+0Hz",
        0.45,
    ),

    # s05: Impact (awe-struck slow cinema impact)
    (
        "s05",
        "Then comes the collision. Two planets slam together at tens of kilometers per second. The energy released is comparable to what holds Earth together.",
        "+3%",
        "-2Hz",
        0.35,
    ),
    (
        "s05",
        "The surface melts. Oceans boil away in seconds. The sky turns to rock vapor. The planet becomes a glowing ball of magma, and two worlds start to merge into one.",
        "+3%",
        "-2Hz",
        0.65,
    ),

    # s06: The Plot Twist (calm eerie wonder)
    (
        "s06",
        "And here's the wild part: this has happened before. About four point five billion years ago, a Mars-sized planet called Theia crashed into early Earth. The debris became the Moon. Yes, the thing you've been looking at your whole life is a leftover from a planetary car crash.",
        "+4%",
        "-2Hz",
        0.35,
    ),
    (
        "s06",
        "So could humans survive this one? Honestly, no. And where would we run to? The only other planet we've been planning to move to is the one hitting us.",
        "+4%",
        "-2Hz",
        0.45,
    ),

    # s07: Outro (warm breezy close)
    (
        "s07",
        "The good news: planets don't just wander into each other, and Mars is staying right where it is. So go enjoy your Tuesday. See you in the next 'What If'.",
        "+8%",
        "+0Hz",
        0.85,
    ),
]

# Spoken number specs for exact SFX/telemetry cue extraction:
# (line_idx, token_sequence, display_label, numeric_value)
NUMBER_TARGETS = [
    (2, ["ten"], "10 km", 10),
    (3, ["six", "thousand", "eight", "hundred"], "6,800 km", 6800),
    (3, ["six", "hundred"], "600x", 600),
    (4, ["two", "hundred", "twenty", "five", "million"], "225M km", 225_000_000),
    (5, ["eight", "hundred", "thousand"], "800,000 km", 800_000),
    (6, ["nine"], "9x", 9),
    (11, ["four", "point", "five", "billion"], "4.5 billion", 4_500_000_000),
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
    # Leave 0.03s cushion so initial consonant attack is preserved cleanly
    return max(0.0, (idx[0] / sr) - 0.03)


async def synth_line(idx: int, spoken_text: str, rate: str, pitch: str):
    mp3_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.mp3")
    raw_wav = os.path.join(CACHE_DIR, f"line_{idx:02d}_raw.wav")
    wav_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.wav")
    meta_path = os.path.join(CACHE_DIR, f"line_{idx:02d}.meta.json")

    if os.path.exists(wav_path) and os.path.exists(meta_path) and os.path.getsize(wav_path) > 1000:
        with open(meta_path, "r", encoding="utf-8") as f:
            cached = json.load(f)
        if (
            cached.get("text") == spoken_text
            and cached.get("rate") == rate
            and cached.get("pitch") == pitch
            and cached.get("voice") == VOICE
        ):
            dur = float(
                subprocess.check_output(
                    [
                        "ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=noprint_wrappers=1:nokey=1", wav_path,
                    ],
                    text=True,
                ).strip()
            )
            return wav_path, dur, cached["words"], cached["lead_trim_s"]

    words_raw = []
    audio_bytes = bytearray()
    last_err = None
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
            last_err = e
            print(f"Retry {attempt + 1} line {idx}: {e}")
            await asyncio.sleep(0.8 + attempt * 0.6)
    else:
        raise RuntimeError(f"Edge-TTS failed on line {idx}: {last_err}")

    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    # Decode raw MP3 to 44.1kHz mono WAV first so we measure exact leading silence
    subprocess.run(
        ["ffmpeg", "-y", "-i", mp3_path, "-ar", "44100", "-ac", "1", raw_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    lead_trim = measure_leading_silence_s(raw_wav, -45.0)

    # Trim leading & trailing silence + highpass=75 + close-mic documentary EQ + acompressor -> 44100Hz mono wav
    af_chain = (
        f"atrim=start={lead_trim:.4f},asetpts=PTS-STARTPTS,"
        "areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,areverse,"
        "highpass=f=75,"
        "equalizer=f=125:t=q:w=1.1:g=2.8,"
        "equalizer=f=290:t=q:w=1.2:g=-3.5,"
        "equalizer=f=2900:t=q:w=1.3:g=3.6,"
        "equalizer=f=7200:t=q:w=1.4:g=2.8,"
        "acompressor=threshold=-16dB:ratio=2.8:attack=4:release=60"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", raw_wav, "-af", af_chain, "-ar", "44100", "-ac", "1", wav_path],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    dur = float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", wav_path,
            ],
            text=True,
        ).strip()
    )

    calibrated_words = []
    for w in words_raw:
        ws = max(0.0, w["offset_s"] - lead_trim)
        we = min(dur, ws + max(0.06, w["dur_s"]))
        if ws < dur:
            calibrated_words.append({
                "word": w["word"],
                "start": ws,
                "end": max(ws + 0.05, we),
            })

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "voice": VOICE,
                "text": spoken_text,
                "rate": rate,
                "pitch": pitch,
                "lead_trim_s": lead_trim,
                "words": calibrated_words,
            },
            f,
        )

    return wav_path, dur, calibrated_words, lead_trim


def build_kinetic_captions(lines_meta, all_words_abs):
    """Build 4-5 word kinetic caption chunks aligned directly to WordBoundary timestamps."""
    chunks = []
    for lm in lines_meta:
        wlist = [w for w in all_words_abs if w["line_idx"] == lm["idx"]]
        if not wlist:
            chunks.append({
                "shot": lm["shot"],
                "line_idx": lm["idx"],
                "start": lm["start"],
                "end": lm["end"],
                "text": lm["text"],
                "words": [],
            })
            continue

        group_size = 4
        i = 0
        while i < len(wlist):
            rem = len(wlist) - i
            if rem <= 5:
                take = rem
            elif rem - group_size == 1:
                take = 5
            elif rem == 6:
                take = 3
            else:
                take = group_size

            sub = wlist[i:i + take]
            c_start = sub[0]["start"] if i > 0 else lm["start"]
            c_end = min(lm["end"], sub[-1]["end"] + 0.04) if (i + take) < len(wlist) else lm["end"]
            chunks.append({
                "shot": lm["shot"],
                "line_idx": lm["idx"],
                "start": round(c_start, 3),
                "end": round(max(c_start + 0.15, c_end), 3),
                "text": " ".join(w["word"] for w in sub),
                "words": [
                    {"word": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3)}
                    for w in sub
                ],
            })
            i += take

    # Ensure strictly non-overlapping kinetic caption intervals
    for idx in range(len(chunks) - 1):
        if chunks[idx]["end"] > chunks[idx + 1]["start"]:
            chunks[idx]["end"] = round(max(chunks[idx]["start"] + 0.05, chunks[idx + 1]["start"]), 3)

    return chunks


def normalize_subtokens(word_str: str):
    """Split hyphenated/punctuated WordBoundary text into lowercase alpha tokens."""
    return [t for t in re.split(r"[^a-z0-9]+", word_str.lower()) if t]


def extract_number_cues(lines_meta, all_words_abs):
    """Find exact start/end timestamps of spoken numbers for SFX + telemetry sync."""
    cues = []
    line_shot = {lm["idx"]: lm["shot"] for lm in lines_meta}

    for line_idx, target_seq, label, value in NUMBER_TARGETS:
        wlist = [w for w in all_words_abs if w["line_idx"] == line_idx]
        # Flatten into (subtoken, word_entry_index) so hyphenated tokens like "ten-kilometer" or "twenty-five" match cleanly
        flat = []
        for wi, w in enumerate(wlist):
            for tok in normalize_subtokens(w["word"]):
                flat.append((tok, wi))

        n = len(target_seq)
        matched_span = None
        for i in range(len(flat) - n + 1):
            if [flat[i + k][0] for k in range(n)] == target_seq:
                w_start_idx = flat[i][1]
                w_end_idx = flat[i + n - 1][1]
                matched_span = (wlist[w_start_idx], wlist[w_end_idx], wlist[w_start_idx:w_end_idx + 1])
                break

        if matched_span is None:
            raise RuntimeError(
                f"Could not match number target {target_seq} in line {line_idx}: "
                f"{[w['word'] for w in wlist]}"
            )

        w_first, w_last, span_words = matched_span
        cues.append({
            "shot": line_shot[line_idx],
            "line_idx": line_idx,
            "label": label,
            "value": value,
            "spoken": " ".join(w["word"] for w in span_words),
            "start": round(w_first["start"], 3),
            "end": round(w_last["end"], 3),
        })

    return cues


async def main():
    for old_f in os.listdir(CACHE_DIR):
        if old_f.startswith("gap_") and old_f.endswith(".wav"):
            os.remove(os.path.join(CACHE_DIR, old_f))

    lead_sil_s = 0.18
    lead_sil = os.path.join(CACHE_DIR, "lead_sil.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{lead_sil_s:.3f}", lead_sil],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    cur_t = lead_sil_s
    concat_parts = [lead_sil]
    lines_meta = []
    all_words_abs = []
    shot_bounds = {}

    for idx, (shot_id, spoken, rate, pitch, gap) in enumerate(SCRIPT_LINES):
        wav_path, dur, line_words, lead_trim = await synth_line(idx, spoken, rate, pitch)
        start_t = cur_t
        end_t = cur_t + dur
        lines_meta.append({
            "idx": idx,
            "shot": shot_id,
            "text": spoken,
            "rate": rate,
            "pitch": pitch,
            "lead_trim_s": round(lead_trim, 4),
            "start": round(start_t, 3),
            "end": round(end_t, 3),
            "duration": round(dur, 3),
        })

        for w in line_words:
            all_words_abs.append({
                "line_idx": idx,
                "shot": shot_id,
                "word": w["word"],
                "start": round(start_t + w["start"], 3),
                "end": round(start_t + w["end"], 3),
            })

        if shot_id not in shot_bounds:
            shot_bounds[shot_id] = {"start": round(0.0 if shot_id == "s01" else start_t - 0.14, 3)}
        concat_parts.append(wav_path)

        gap_wav = os.path.join(CACHE_DIR, f"gap_{idx:02d}.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{gap:.3f}", gap_wav],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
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
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
            "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", vo_out,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    total_dur = float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", vo_out,
            ],
            text=True,
        ).strip()
    )
    shot_bounds[shot_ids[-1]]["end"] = round(total_dur, 3)

    captions = build_kinetic_captions(lines_meta, all_words_abs)
    number_cues = extract_number_cues(lines_meta, all_words_abs)

    beats = {
        "voice": VOICE,
        "total_duration": round(total_dur, 3),
        "shots": shot_bounds,
        "lines": lines_meta,
        "captions": captions,
        "words": all_words_abs,
        "number_cues": number_cues,
    }
    beats_path = os.path.join(ROOT, "beats.json")
    with open(beats_path, "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(
        f"VO ready: {total_dur:.3f}s ({len(lines_meta)} lines, {len(all_words_abs)} words, "
        f"{len(captions)} kinetic chunks, {len(number_cues)} number cues)"
    )
    print("\nShots:")
    for sid, b in shot_bounds.items():
        print(f"  {sid}: {b['start']:.3f} -> {b['end']:.3f} (dur {b['end'] - b['start']:.3f}s)")
    print("\nNumber cues:")
    for nc in number_cues:
        print(
            f"  [{nc['shot']}] {nc['label']:<12} ({nc['spoken']}) -> "
            f"{nc['start']:.3f}s - {nc['end']:.3f}s"
        )


if __name__ == "__main__":
    asyncio.run(main())
