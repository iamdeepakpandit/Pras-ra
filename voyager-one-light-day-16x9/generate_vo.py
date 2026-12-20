import asyncio
import json
import os
import re
import subprocess
import numpy as np
from scipy.io import wavfile
import edge_tts

VOICE = "en-US-AndrewMultilingualNeural"

# 7-scene factual documentary script:
# (shot_id, spoken_text, rate, pitch, trailing_gap_s)
SCRIPT_LINES = [
    # s01: Cold Open (~14-16s)
    (
        "s01",
        "On November eighteenth, twenty twenty-six, humanity crossed a barrier we have never broken before.",
        "+8%",
        "+0Hz",
        0.28,
    ),
    (
        "s01",
        "Our farthest spacecraft just reached one full light-day away—and we officially lost real-time contact.",
        "+8%",
        "+0Hz",
        0.80,
    ),

    # s02: Speed of Light Trap (~32-36s)
    (
        "s02",
        "Even at three hundred thousand kilometers per second, light is shockingly slow on cosmic scales.",
        "+6%",
        "+0Hz",
        0.28,
    ),
    (
        "s02",
        "A radio beam reaches the Moon in just one point three seconds, and Mars in a few minutes. But Voyager One is now twenty-five point nine billion kilometers away—one hundred seventy-three times farther from Earth than the Sun.",
        "+6%",
        "+0Hz",
        0.35,
    ),
    (
        "s02",
        "When NASA sends a single command today, it travels at light speed for twenty-four straight hours just to arrive—meaning engineers wait forty-eight hours simply to hear back.",
        "+6%",
        "+0Hz",
        0.45,
    ),

    # s03: 1977 Launch & Gravity Slingshot (~30-34s)
    (
        "s03",
        "It launched on September fifth, nineteen seventy-seven, carrying less memory than a modern car key fob.",
        "+7%",
        "+0Hz",
        0.28,
    ),
    (
        "s03",
        "Engineers aimed it at a rare planetary alignment that happens only once every hundred seventy-six years—using Jupiter and Saturn as giant gravitational slingshots.",
        "+7%",
        "+0Hz",
        0.30,
    ),
    (
        "s03",
        "Stolen planetary momentum hurled Voyager outward at sixty-one thousand kilometers per hour, and it has never slowed down since.",
        "+7%",
        "+0Hz",
        0.45,
    ),

    # s04: Pale Blue Dot & Leaving the Sun (~30-34s)
    (
        "s04",
        "On Valentine's Day nineteen ninety, Voyager turned its camera backward one last time—capturing Earth as a Pale Blue Dot, smaller than a single pixel suspended in a sunbeam.",
        "+3%",
        "-1Hz",
        0.38,
    ),
    (
        "s04",
        "Then in twenty twelve, it punched cleanly past the heliopause—leaving the Sun's protective magnetic bubble forever to enter true interstellar space.",
        "+3%",
        "-1Hz",
        0.45,
    ),

    # s05: Dying Plutonium Heart (~30-34s)
    (
        "s05",
        "Out here, sunlight is thirty thousand times dimmer, making solar panels completely useless.",
        "+4%",
        "-1Hz",
        0.28,
    ),
    (
        "s05",
        "Instead, Voyager runs on a decaying core of plutonium-two-thirty-eight, losing roughly four watts of power every single year.",
        "+4%",
        "-1Hz",
        0.32,
    ),
    (
        "s05",
        "To squeeze out a few final years of science, NASA engineers keep shutting down heaters and instruments one by one—nursing a fifty-year-old heartbeat through freezing darkness.",
        "+4%",
        "-1Hz",
        0.45,
    ),

    # s06: The Golden Record (~30-34s)
    (
        "s06",
        "Bolted quietly to its flank rides a twelve-inch gold-plated copper disc: the Voyager Golden Record.",
        "+2%",
        "-1Hz",
        0.32,
    ),
    (
        "s06",
        "Inside are greetings in fifty-five languages, whalesong, ocean waves, Bach, Chuck Berry, and a pulsar map pointing directly back to Earth.",
        "+2%",
        "-1Hz",
        0.35,
    ),
    (
        "s06",
        "When Voyager's last watt finally fades to zero, the spacecraft won't burn up or stop. It will drift silently as an intact human artifact for billions of years.",
        "+2%",
        "-1Hz",
        0.50,
    ),

    # s07: 40,000 Years & Outro (~24-28s)
    (
        "s07",
        "On its escape path toward the constellation Ophiuchus, in roughly forty thousand years Voyager One will glide past another star entirely.",
        "+2%",
        "-2Hz",
        0.38,
    ),
    (
        "s07",
        "We are still anchored right here on that fragile blue dot—while our oldest messenger carries humanity's voice into the dark forever.",
        "+2%",
        "-2Hz",
        0.90,
    ),
]

# Exact telemetry / SFX sync cues matched against WordBoundary tokens:
# (line_idx, token_sequence, display_label, numeric_value)
NUMBER_TARGETS = [
    (3, ["twenty", "five", "point", "nine", "billion", "kilometers"], "25.9B km", 25_900_000_000),
    (3, ["one", "hundred", "seventy", "three"], "173 AU", 173),
    (4, ["twenty", "four", "straight", "hours"], "24 hours", 24),
    (4, ["forty", "eight", "hours"], "48 hours", 48),
    (5, ["nineteen", "seventy", "seven"], "1977", 1977),
    (6, ["hundred", "seventy", "six", "years"], "176 years", 176),
    (7, ["sixty", "one", "thousand", "kilometers", "per", "hour"], "61,000 km/h", 61_000),
    (10, ["thirty", "thousand", "times"], "30,000x", 30_000),
    (11, ["four", "watts"], "4 watts", 4),
    (14, ["fifty", "five", "languages"], "55 languages", 55),
    (16, ["forty", "thousand", "years"], "40,000 years", 40_000),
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

    # Trim leading & trailing silence + broadcast documentary EQ + acompressor -> 44100Hz mono wav
    af_chain = (
        f"atrim=start={lead_trim:.4f},asetpts=PTS-STARTPTS,"
        "areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,areverse,"
        "highpass=f=75,"
        "equalizer=f=125:t=q:w=1.1:g=2.4,"
        "equalizer=f=290:t=q:w=1.2:g=-3.5,"
        "equalizer=f=3000:t=q:w=1.2:g=3.8,"
        "equalizer=f=7500:t=q:w=1.3:g=2.6,"
        "acompressor=threshold=-16dB:ratio=2.5:attack=5:release=70"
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
    """Split hyphenated/punctuated WordBoundary text into lowercase alpha-num tokens."""
    return [t for t in re.split(r"[^a-z0-9]+", word_str.lower()) if t]


def extract_number_cues(lines_meta, all_words_abs):
    """Find exact start/end timestamps of spoken numbers for SFX + telemetry sync."""
    cues = []
    line_shot = {lm["idx"]: lm["shot"] for lm in lines_meta}

    for line_idx, target_seq, label, value in NUMBER_TARGETS:
        wlist = [w for w in all_words_abs if w["line_idx"] == line_idx]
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

    lead_sil_s = 0.22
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
            shot_bounds[shot_id] = {"start": round(0.0 if shot_id == "s01" else start_t - 0.16, 3)}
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
