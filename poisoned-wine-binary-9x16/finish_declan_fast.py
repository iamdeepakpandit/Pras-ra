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
AUDIO_DIR = OUT_DIR / "assets" / "audio"
REF_WAV = str((OUT_DIR / "cache" / "declan_ref_fast.wav").resolve())
REF_TXT = "In the stillness of contemplation,"

TRIM_STARTS = {
    "s02": 0.48,
    "s03": 0.30,
    "s04": 0.35,
    "s05": 0.00,
    "s06": 0.30,
    "s07": 0.56,
}

# Reuse crisp s01_0..2 and cleanly trimmed raw_s02..07; synthesize only s08, s09_0, s09_1
BLOCKS = [
    ("s01_0", "One drop knocks you out before sunrise.", 0.18, "reuse", CACHE_DIR / "clean_s01_0.wav"),
    ("s01_1", "A king has one thousand barrels of wine,", 0.12, "reuse", CACHE_DIR / "clean_s01_1.wav"),
    ("s01_2", "and only ten guards to find the poisoned one.", 0.38, "reuse", CACHE_DIR / "clean_s01_2.wav"),
    ("s02", "Tomorrow is the royal banquet. Guess wrong, and the whole palace drinks poison. One barrel per guard? You would need a thousand tasters!", 0.40, "trim", CACHE_DIR / "raw_s02.wav"),
    ("s03", "Then Aria, a young alchemist, steps up with chalk. Give me ten guards and ten silver goblets. I will pinpoint the exact barrel by dawn.", 0.40, "trim", CACHE_DIR / "raw_s03.wav"),
    ("s04", "The king bursts out laughing. Ten guards for a thousand barrels? Impossible! Aria just smiles and opens the cellar door.", 0.40, "trim", CACHE_DIR / "raw_s04.wav"),
    ("s05", "She writes a secret code on every barrel, built only from zeros and ones. Next, she lines up ten numbered goblets. If a barrel has a one in slot four, guard four gets a drop. Slot seven? Guard seven gets a drop. Every barrel gets its own unique mix.", 0.40, "trim", CACHE_DIR / "raw_s05.wav"),
    ("s06", "At midnight, all ten guards drink their cups. Now they wait. The sand runs down. Dawn breaks!", 0.40, "trim", CACHE_DIR / "raw_s06.wav"),
    ("s07", "Guards two, four, seven, and nine turn bright green and dizzy. The rest? Totally fine! Read them as ones and zeros, it spells Barrel three hundred thirty!", 0.40, "trim", CACHE_DIR / "raw_s07.wav"),
    ("s08", "Aria pops Barrel three hundred thirty, and emerald smoke pours out! The king's jaw hits the floor.", 0.42, "synth", None),
    ("s09_0", "Ten yes or no clues can unlock a thousand secrets.", 0.22, "synth", None),
    ("s09_1", "That exact binary trick powers every phone on Earth today. Don't test everything. Ask smarter questions.", 0.85, "synth", None),
]


def probe_duration(wav_path: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(wav_path)],
        text=True,
    ).strip())


def eq_process(in_wav: Path, out_wav: Path, ss: float = 0.0):
    cmd = ["ffmpeg", "-y"]
    if ss > 0:
        cmd.extend(["-ss", f"{ss:.3f}"])
    cmd.extend([
        "-i", str(in_wav),
        "-af", (
            "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,"
            "areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,areverse,"
            "afade=t=in:st=0:d=0.012,"
            "highpass=f=65,equalizer=f=120:t=q:w=1.1:g=2.0,equalizer=f=3200:t=q:w=1.4:g=1.5,"
            "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120"
        ),
        "-ar", "44100", "-ac", "2", str(out_wav),
    ])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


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
        seg = line_dur * (len(ch) / total_chars)
        e_t = abs_offset + line_dur if ci == len(chunks) - 1 else t_cur + seg
        out.append({"text": ch, "start": round(t_cur, 3), "end": round(e_t, 3)})
        t_cur = e_t
    return out


def main():
    backend = None
    block_files = []
    for idx, (tag, text, pause_after, mode, src) in enumerate(BLOCKS):
        clean_wav = CACHE_DIR / f"fast_clean_{tag}.wav"
        if mode == "reuse":
            clean_wav = src
            print(f"Reusing crisp {tag}", flush=True)
        elif mode == "trim":
            ss = TRIM_STARTS.get(tag, 0.0)
            eq_process(src, clean_wav, ss=ss)
            print(f"Trimmed {tag} (ss={ss:.2f}s)", flush=True)
        else:
            if backend is None:
                print("Loading OmniVoiceBackend for s08 & s09...", flush=True)
                backend = OmniVoiceBackend()
            print(f"Synthesizing {tag} ({len(text)} chars)...", flush=True)
            raw_wav = CACHE_DIR / f"fast_raw_{tag}.wav"
            audio = backend.generate(
                text,
                ref_audio=REF_WAV,
                ref_text=REF_TXT,
                language="English",
                num_step=10,
                guidance_scale=2.2,
                speed=1.06,
                denoise=True,
                postprocess_output=True,
                seed=500 + idx,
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
            eq_process(raw_wav, clean_wav, ss=0.0)

        dur = probe_duration(clean_wav)
        block_files.append((tag, text, pause_after, clean_wav, dur))
        print(f"  -> {tag}: {dur:.2f}s", flush=True)

    from faster_whisper import WhisperModel
    asr = WhisperModel("base", device="cpu", compute_type="int8")

    concat_list = []
    cursor = 0.18
    lead_wav = CACHE_DIR / "lead.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{cursor:.3f}", str(lead_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_list.append(lead_wav)

    lines_meta = []
    all_captions = []
    shots = {}

    for idx, (tag, text, pause_after, clean_wav, dur) in enumerate(block_files):
        shot_id = tag.split("_")[0]
        words = []
        segs, _ = asr.transcribe(str(clean_wav), word_timestamps=True, language="en")
        for s in segs:
            for w in (s.words or []):
                words.append({"word": w.word.strip(), "start": w.start, "end": w.end})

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
        sil_wav = CACHE_DIR / f"fast_sil_{idx:02d}.wav"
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

    list_txt = CACHE_DIR / "concat_fast.txt"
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

    print(f"DONE Declan Sage VO: {total_duration:.3f}s", flush=True)
    for sid, sinfo in shots.items():
        print(f"  {sid}: {sinfo['start']:.3f} -> {sinfo['end']:.3f} (dur {sinfo['end']-sinfo['start']:.3f}s)", flush=True)


if __name__ == "__main__":
    main()
