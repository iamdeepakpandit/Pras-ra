import json
import os
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

VOICESTUDIO_RES = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "VoiceStudio" / "resources"
sys.path.insert(0, str(VOICESTUDIO_RES / "backend"))
sys.path.insert(0, str(VOICESTUDIO_RES))

from services.tts_backend import OmniVoiceBackend

OUT_DIR = Path(__file__).resolve().parent
CACHE_DIR = OUT_DIR / "cache" / "declan_lines"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR = OUT_DIR / "assets" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

REF_WAV = str((OUT_DIR / "cache" / "declan_ref_5s.wav").resolve())
REF_TXT = (OUT_DIR / "cache" / "declan_ref_5s.txt").read_text(encoding="utf-8").strip()

# Shot 1 already synthesized as line_00..02; Shots 2..9 synthesized per-shot paragraph for speed & natural flow!
SHOT_BLOCKS = [
    ("s01_0", "One drop knocks you out before sunrise.", 0.18, None),
    ("s01_1", "A king has one thousand barrels of wine,", 0.12, None),
    ("s01_2", "and only ten guards to find the poisoned one.", 0.38, None),
    ("s02", "Tomorrow is the royal banquet. Guess wrong, and the whole palace drinks poison. One barrel per guard? You would need a thousand tasters!", 0.40, None),
    ("s03", "Then Aria, a young alchemist, steps up with chalk. Give me ten guards and ten silver goblets. I will pinpoint the exact barrel by dawn.", 0.40, None),
    ("s04", "The king bursts out laughing. Ten guards for a thousand barrels? Impossible! Aria just smiles and opens the cellar door.", 0.40, None),
    ("s05", "She writes a secret code on every barrel, built only from zeros and ones. Next, she lines up ten numbered goblets. If a barrel has a one in slot four, guard four gets a drop. Slot seven? Guard seven gets a drop. Every barrel gets its own unique mix.", 0.40, None),
    ("s06", "At midnight, all ten guards drink their cups. Now they wait. The sand runs down. Dawn breaks!", 0.40, None),
    ("s07", "Guards two, four, seven, and nine turn bright green and dizzy. The rest? Totally fine! Read them as ones and zeros, it spells Barrel three hundred thirty!", 0.40, None),
    ("s08", "Aria pops Barrel three hundred thirty, and emerald smoke pours out! The king's jaw hits the floor.", 0.42, None),
    ("s09", "Ten yes or no clues can unlock a thousand secrets. That exact binary trick powers every phone on Earth today. Don't test everything. Ask smarter questions.", 0.85, None),
]


def probe_duration(wav_path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(wav_path)],
        text=True,
    ).strip()
    return float(out)


def group_captions(words, line_text, abs_offset, line_dur):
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

    if words and abs(len(words) - len(raw_tokens)) <= 4:
        out = []
        wi = 0
        total_w = len(words)
        for ci, ch in enumerate(chunks):
            n_w = max(1, len(ch.split()))
            s_i = min(wi, total_w - 1)
            e_i = min(wi + n_w - 1, total_w - 1)
            if ci == len(chunks) - 1:
                e_i = total_w - 1
            s_t = abs_offset + words[s_i]["start"]
            e_t = abs_offset + words[e_i]["end"] + 0.06
            out.append({"text": ch, "start": round(s_t, 3), "end": round(e_t, 3)})
            wi = e_i + 1
        return out

    total_chars = max(1, sum(len(c) for c in chunks))
    t_cur = abs_offset
    out = []
    for ci, ch in enumerate(chunks):
        frac = len(ch) / total_chars
        seg = line_dur * frac
        e_t = abs_offset + line_dur if ci == len(chunks) - 1 else t_cur + seg
        out.append({"text": ch, "start": round(t_cur, 3), "end": round(e_t, 3)})
        t_cur = e_t
    return out


def main():
    print("Loading OmniVoiceBackend (Declan Sage)...", flush=True)
    backend = OmniVoiceBackend()

    concat_list = []
    cursor = 0.18
    lead_wav = CACHE_DIR / "lead.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{cursor:.3f}", str(lead_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_list.append(lead_wav)

    block_files = []
    for idx, (tag, text, pause_after, pre_wav) in enumerate(SHOT_BLOCKS):
        if pre_wav is not None and pre_wav.exists():
            clean_wav = pre_wav
            print(f"Reusing {tag}: {clean_wav.name}", flush=True)
        else:
            raw_wav = CACHE_DIR / f"raw_{tag}.wav"
            clean_wav = CACHE_DIR / f"clean_{tag}.wav"
            print(f"Synthesizing {tag} ({len(text)} chars)...", flush=True)
            audio = backend.generate(
                text,
                ref_audio=REF_WAV,
                ref_text=REF_TXT,
                language="English",
                num_step=12,
                guidance_scale=2.2,
                speed=1.06,
                denoise=True,
                postprocess_output=True,
                seed=300 + idx,
            )
            wav_np = audio.detach().cpu().float().numpy().squeeze()
            peak = float(np.max(np.abs(wav_np))) if wav_np.size else 1.0
            if peak > 1.0:
                wav_np = wav_np / peak
            pcm16 = (np.clip(wav_np, -1.0, 1.0) * 32767.0).astype(np.int16)
            with wave.open(str(raw_wav), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(int(backend.sample_rate))
                wf.writeframes(pcm16.tobytes())

            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(raw_wav),
                    "-af", (
                        "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,"
                        "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse,"
                        "afade=t=in:st=0:d=0.012,"
                        "highpass=f=65,equalizer=f=120:t=q:w=1.1:g=2.0,equalizer=f=3200:t=q:w=1.4:g=1.5,"
                        "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120"
                    ),
                    "-ar", "44100", "-ac", "2", str(clean_wav),
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        dur = probe_duration(clean_wav)
        block_files.append((tag, text, pause_after, clean_wav, dur))
        print(f"  -> {tag} ready ({dur:.2f}s)", flush=True)

    # Run faster_whisper once across all blocks for exact word alignment
    try:
        from faster_whisper import WhisperModel
        asr = WhisperModel("base", device="cpu", compute_type="int8")
        print("Loaded faster_whisper base for word alignment", flush=True)
    except Exception as e:
        print(f"faster_whisper fallback ({e})", flush=True)
        asr = None

    lines_meta = []
    all_captions = []
    shots = {}

    for idx, (tag, text, pause_after, clean_wav, dur) in enumerate(block_files):
        shot_id = tag.split("_")[0]
        words = []
        if asr is not None:
            try:
                segs, _ = asr.transcribe(str(clean_wav), word_timestamps=True, language="en")
                for s in segs:
                    for w in (s.words or []):
                        words.append({"word": w.word.strip(), "start": w.start, "end": w.end})
            except Exception:
                words = []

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

        concat_list.append(clean_wav)
        sil_wav = CACHE_DIR / f"sil_blk_{idx:02d}.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{pause_after:.3f}", str(sil_wav)],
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
        if all_captions[i + 1]["start"] - all_captions[i]["end"] < 0.12:
            all_captions[i]["end"] = all_captions[i + 1]["start"]
        elif all_captions[i]["end"] > all_captions[i + 1]["start"]:
            all_captions[i]["end"] = all_captions[i + 1]["start"]

    list_txt = CACHE_DIR / "concat.txt"
    with open(list_txt, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{str(p).replace(chr(92), '/')}'\n")

    vo_wav = AUDIO_DIR / "vo.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_txt), "-c:a", "pcm_s16le", str(vo_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    beats = {
        "voice": "Declan Sage (OmniVoice clone)",
        "total_duration": total_duration,
        "shots": shots,
        "lines": lines_meta,
        "captions": all_captions,
    }
    with open(OUT_DIR / "beats.json", "w", encoding="utf-8") as f:
        json.dump(beats, f, indent=2)

    print(f"Declan Sage VO complete: {total_duration:.2f}s", flush=True)
    for sid, sinfo in shots.items():
        print(f"  {sid}: {sinfo['start']:.3f}s -> {sinfo['end']:.3f}s (dur {sinfo['end'] - sinfo['start']:.3f}s)", flush=True)


if __name__ == "__main__":
    main()
