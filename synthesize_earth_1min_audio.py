import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

PROJ = "openfilm_earth_stops_1min"
AUDIO_DIR = os.path.join(PROJ, "assets", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 48.0
total_samples = int(SR * TOTAL_DUR)

VOICE = "hi-IN-MadhurNeural"

scenes = [
    {"id": "scene_1", "start": 0.15, "max_dur": 3.7, "rate": "+12%", "text": "सोचो अगर धरती सिर्फ़ एक मिनट के लिए रुक जाए… तो क्या होगा?"},
    {"id": "scene_2", "start": 4.15, "max_dur": 6.7, "rate": "+18%", "text": "अभी इसी वक़्त, धरती भूमध्य रेखा पर लगभग सोलह सौ सत्तर किलोमीटर प्रति घंटे की रफ़्तार से घूम रही है… और तुम्हें ज़रा भी पता नहीं चलता!"},
    {"id": "scene_3", "start": 11.15, "max_dur": 3.7, "rate": "+10%", "text": "और अब… धरती रुक गई! लेकिन तुम नहीं!"},
    {"id": "scene_4", "start": 15.15, "max_dur": 7.7, "rate": "+18%", "text": "क्योंकि धरती तो रुक गई, पर हम उसी रफ़्तार से आगे बढ़ते रहेंगे! गाड़ियाँ, पेड़, इमारतें, और इंसान, सब कुछ पूर्व की तरफ़ उड़ने लगेगा!"},
    {"id": "scene_5", "start": 23.15, "max_dur": 6.7, "rate": "+15%", "text": "सिर्फ़ ज़मीन नहीं, हवा भी नहीं रुकेगी! वह हज़ार किलोमीटर प्रति घंटे से भी तेज़ चलेगी, दुनिया का सबसे ख़तरनाक तूफ़ान!"},
    {"id": "scene_6", "start": 30.15, "max_dur": 6.7, "rate": "+15%", "text": "और समुद्र का पानी भी आगे बढ़ता रहेगा! विशाल लहरें ज़मीन पर चढ़ आएँगी और तटीय शहरों को पल भर में डुबो देंगी!"},
    {"id": "scene_7", "start": 37.15, "max_dur": 4.7, "rate": "+14%", "text": "इतने भारी झटके से धरती के अंदर भी हलचल मचेगी… भूकंप आएँगे और ज्वालामुखी जाग सकते हैं!"},
    {"id": "scene_8", "start": 42.15, "max_dur": 5.7, "rate": "+14%", "text": "तो शुक्र मनाओ कि धरती घूमती रहती है! अगला वीडियो: अगर चाँद अचानक ग़ायब हो जाए तो? देखना मत भूलना, और सुरक्षित रहो!"},
]

async def synth_voices():
    print("Synthesizing Hindi VO (silence-trimmed & tempo-fitted)...")
    for s in scenes:
        out_mp3 = os.path.join(AUDIO_DIR, f"{s['id']}.mp3")
        trim_wav = os.path.join(AUDIO_DIR, f"{s['id']}_trim.wav")
        out_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        comm = edge_tts.Communicate(s["text"], VOICE, rate="+22%", pitch="-1Hz")
        await comm.save(out_mp3)
        subprocess.run([
            "ffmpeg", "-y", "-i", out_mp3,
            "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,areverse",
            "-ar", "44100", "-ac", "2", trim_wav
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sr, data = wavfile.read(trim_wav)
        dur = len(data) / sr
        if dur > s["max_dur"]:
            tempo = min(1.55, dur / s["max_dur"])
            subprocess.run([
                "ffmpeg", "-y", "-i", trim_wav,
                "-af", f"atempo={tempo:.4f}",
                "-ar", "44100", "-ac", "2", out_wav
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            os.replace(trim_wav, out_wav)
        sr, data = wavfile.read(out_wav)
        dur_final = len(data) / sr
        print(f"  {s['id']}: dur={dur_final:.2f}s (window {s['max_dur']}s)")

def add_sound(master, data, start_sec, volume=1.0):
    if len(data.shape) == 1:
        data = np.column_stack((data, data))
    start_samp = int(start_sec * SR)
    end_samp = min(start_samp + len(data), total_samples)
    seg_len = end_samp - start_samp
    if seg_len > 0:
        master[start_samp:end_samp] += data[:seg_len] * volume

def lowpass_noise(length, cutoff_ratio=0.1, seed=42):
    rng = np.random.default_rng(seed)
    n = rng.uniform(-1.0, 1.0, length)
    k = max(3, int(1.0 / max(0.01, cutoff_ratio)))
    kernel = np.ones(k) / k
    return np.convolve(n, kernel, mode='same')

def build_sound_design():
    print("Synthesizing sound design & music beds...")
    master = np.zeros((total_samples, 2), dtype=np.float32)

    # Scene 1 (0 - 4s): Calm, airy synth pad + single low "tick" on "एक मिनट" (~1.6s)
    t1 = np.linspace(0, 4.0, int(SR * 4.0), endpoint=False)
    pad = (
        np.sin(2 * np.pi * 130.81 * t1) * 0.25 +
        np.sin(2 * np.pi * 196.00 * t1) * 0.18 +
        np.sin(2 * np.pi * 261.63 * t1) * 0.12 +
        np.sin(2 * np.pi * 329.63 * t1) * 0.08
    ) * np.minimum(1.0, t1 / 0.8) * np.minimum(1.0, (4.0 - t1) / 0.4)
    add_sound(master, pad, 0.0, volume=0.22)

    # Low tick at 1.65s
    t_tick = np.linspace(0, 0.12, int(SR * 0.12), endpoint=False)
    tick = np.sin(2 * np.pi * 160 * t_tick) * np.exp(-t_tick * 45) * 0.65
    add_sound(master, tick, 1.65, volume=0.7)

    # Scene 2 (4 - 11s): Pulse builds with needle (4.0 - 6.8s), whoosh on "रफ़्तार" (~7.6s), beat of silence before last phrase (~8.8-9.2s), soft pop on thumbs-up (~10.2s)
    t2 = np.linspace(0, 4.8, int(SR * 4.8), endpoint=False)
    pulse = np.sin(2 * np.pi * 110 * t2) * (0.5 + 0.5 * np.sin(2 * np.pi * 4.0 * t2)) * np.linspace(0.2, 0.7, len(t2))
    add_sound(master, pulse, 4.0, volume=0.18)

    t_w = np.linspace(0, 0.55, int(SR * 0.55), endpoint=False)
    whoosh = lowpass_noise(len(t_w), 0.15, seed=1) * np.sin(np.pi * t_w / 0.55)
    add_sound(master, whoosh, 7.5, volume=0.45)

    t_pop = np.linspace(0, 0.12, int(SR * 0.12), endpoint=False)
    pop = np.sin(2 * np.pi * np.linspace(500, 1100, len(t_pop)) * t_pop) * np.exp(-t_pop * 30)
    add_sound(master, pop, 10.2, volume=0.35)

    # Scene 3 (11 - 15s): Silence for 0.5s freeze (11.0-11.7s), heavy bass BOOM on "रुक गई!" (~11.9s), tension hum after
    t_boom = np.linspace(0, 1.4, int(SR * 1.4), endpoint=False)
    f_boom = np.linspace(110, 36, len(t_boom))
    boom = np.sin(2 * np.pi * f_boom * t_boom) * np.exp(-t_boom * 3.2) * 0.9
    add_sound(master, boom, 11.9, volume=0.8)

    t_alm = np.linspace(0, 2.5, int(SR * 2.5), endpoint=False)
    alm = np.sin(2 * np.pi * 88 * t_alm) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.0 * t_alm)) * 0.25
    add_sound(master, alm, 12.2, volume=0.35)

    # Scene 4 (15 - 23s): Rising wind swoosh, crash/impact pop on each object word (~18.8, 19.4, 20.0, 20.7), comedic wheee (~20.8)
    t4 = np.linspace(0, 8.0, int(SR * 8.0), endpoint=False)
    wind4 = lowpass_noise(len(t4), 0.08, seed=2) * np.linspace(0.25, 0.65, len(t4))
    add_sound(master, wind4, 15.0, volume=0.32)

    for idx, pt in enumerate([18.7, 19.3, 19.9, 20.6]):
        t_p = np.linspace(0, 0.18, int(SR * 0.18), endpoint=False)
        imp = np.sin(2 * np.pi * (180 - idx * 20) * t_p) * np.exp(-t_p * 24) * 0.55
        add_sound(master, imp, pt, volume=0.55)

    t_whee = np.linspace(0, 0.45, int(SR * 0.45), endpoint=False)
    f_whee = 650 + 450 * np.sin(np.pi * t_whee / 0.45)
    whee = np.sin(2 * np.pi * f_whee * t_whee) * np.sin(np.pi * t_whee / 0.45) * 0.28
    add_sound(master, whee, 20.7, volume=0.45)

    # Scene 5 (23 - 30s): Howling wind building + thunder crack on "ख़तरनाक" (~28.4s)
    t5 = np.linspace(0, 7.0, int(SR * 7.0), endpoint=False)
    wind5 = lowpass_noise(len(t5), 0.12, seed=3) * np.linspace(0.35, 0.9, len(t5))
    howl = np.sin(2 * np.pi * (240 + 70 * np.sin(2 * np.pi * 0.45 * t5)) * t5) * 0.12
    add_sound(master, wind5 + howl, 23.0, volume=0.4)

    t_th = np.linspace(0, 1.2, int(SR * 1.2), endpoint=False)
    thunder = (lowpass_noise(len(t_th), 0.35, seed=4) * 0.7 + np.sin(2 * np.pi * 55 * t_th) * 0.6) * np.exp(-t_th * 3.5)
    add_sound(master, thunder, 28.4, volume=0.75)

    # Scene 6 (30 - 37s): Deep rumble building to big water crash on "डुबो देंगी" (~35.3s) + foam hiss
    t6 = np.linspace(0, 5.2, int(SR * 5.2), endpoint=False)
    rumble6 = lowpass_noise(len(t6), 0.04, seed=5) * np.linspace(0.2, 0.7, len(t6))
    add_sound(master, rumble6, 30.0, volume=0.45)

    t_crash = np.linspace(0, 1.8, int(SR * 1.8), endpoint=False)
    crash = (lowpass_noise(len(t_crash), 0.25, seed=6) * 0.8 + np.sin(2 * np.pi * 65 * t_crash) * 0.4) * np.exp(-t_crash * 2.2)
    add_sound(master, crash, 35.2, volume=0.7)

    # Scene 7 (37 - 42s): Low rumbling bass, rock-crack sounds, big eruption boom on "जाग" (~40.6s)
    t7 = np.linspace(0, 5.0, int(SR * 5.0), endpoint=False)
    rumble7 = (np.sin(2 * np.pi * 52 * t7) * 0.35 + lowpass_noise(len(t7), 0.05, seed=7) * 0.4)
    add_sound(master, rumble7, 37.0, volume=0.45)

    for ct in [38.0, 39.1]:
        t_c = np.linspace(0, 0.25, int(SR * 0.25), endpoint=False)
        crack = lowpass_noise(len(t_c), 0.45, seed=8) * np.exp(-t_c * 20)
        add_sound(master, crack, ct, volume=0.55)

    t_erupt = np.linspace(0, 1.3, int(SR * 1.3), endpoint=False)
    erupt = (np.sin(2 * np.pi * np.linspace(95, 38, len(t_erupt)) * t_erupt) * 0.7 + lowpass_noise(len(t_erupt), 0.2, seed=9) * 0.5) * np.exp(-t_erupt * 2.8)
    add_sound(master, erupt, 40.5, volume=0.8)

    # Scene 8 (42 - 48s): Happy ding on "शुक्र मनाओ" (~42.3s) + warm ukulele-like plucked melody fading out
    t_ding = np.linspace(0, 0.9, int(SR * 0.9), endpoint=False)
    ding = (np.sin(2 * np.pi * 1046.5 * t_ding) * 0.5 + np.sin(2 * np.pi * 1567.98 * t_ding) * 0.3) * np.exp(-t_ding * 5.0)
    add_sound(master, ding, 42.15, volume=0.45)

    notes = [523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.0, 783.99, 523.25, 659.25, 783.99, 1046.5]
    for i, freq in enumerate(notes):
        nt = 42.4 + i * 0.45
        if nt >= 47.5:
            break
        t_n = np.linspace(0, 0.42, int(SR * 0.42), endpoint=False)
        fade = max(0.15, 1.0 - (nt - 42.4) / 5.5)
        pluck = (np.sin(2 * np.pi * freq * t_n) * 0.6 + np.sin(2 * np.pi * freq * 2 * t_n) * 0.2) * np.exp(-t_n * 7.5) * fade
        add_sound(master, pluck, nt, volume=0.22)

    sfx_wav = os.path.join(AUDIO_DIR, "sfx_bed.wav")
    master_int = np.clip(master * 32767.0, -32767, 32767).astype(np.int16)
    wavfile.write(sfx_wav, SR, master_int)
    print("SFX bed written:", sfx_wav)

def mix_final():
    sfx_wav = os.path.join(AUDIO_DIR, "sfx_bed.wav")
    sr, mix = wavfile.read(sfx_wav)
    mix = mix.astype(np.float32) / 32767.0

    for s in scenes:
        vo_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        _, vo_data = wavfile.read(vo_wav)
        vo_f = vo_data.astype(np.float32) / 32767.0
        # Slight presence boost & ducking of SFX under VO
        start_samp = int(s["start"] * SR)
        end_samp = min(start_samp + len(vo_f), total_samples)
        seg = end_samp - start_samp
        if seg > 0:
            mix[start_samp:end_samp] *= 0.42
            mix[start_samp:end_samp] += vo_f[:seg] * 1.15

    # Normalize & export MP3 via ffmpeg loudnorm (-14 LUFS)
    raw_mix = os.path.join(AUDIO_DIR, "raw_mix.wav")
    mix_int = np.clip(mix * 32767.0, -32767, 32767).astype(np.int16)
    wavfile.write(raw_mix, SR, mix_int)

    out_mp3 = os.path.join(AUDIO_DIR, "earth_1min_soundtrack.mp3")
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_mix,
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-ar", "44100", "-b:a", "192k", out_mp3
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Final normalized soundtrack ready:", out_mp3)

if __name__ == "__main__":
    asyncio.run(synth_voices())
    build_sound_design()
    mix_final()
