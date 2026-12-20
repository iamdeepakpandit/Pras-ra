import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

AUDIO_DIR = "assets/mars/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 48.0
total_samples = int(SR * TOTAL_DUR)

VOICE = "en-US-BrianNeural"

scenes = [
    {
        "id": "scene_1",
        "start": 0.5,
        "text": "What if you actually landed on Mars? It's humanity's biggest dream for a second home... but surviving on the red planet is no walk in the park!"
    },
    {
        "id": "scene_2",
        "start": 9.5,
        "text": "First, the atmosphere is razor-thin and ninety-five percent carbon dioxide! Without a pressurized suit, your blood would boil, and you'd pass out in fifteen seconds!"
    },
    {
        "id": "scene_3",
        "start": 19.5,
        "text": "Next, it's bitterly freezing! Temperatures average minus sixty-five degrees Celsius. Plus, colossal dust storms can engulf the entire planet for months at a time!"
    },
    {
        "id": "scene_4",
        "start": 29.5,
        "text": "With no magnetic field, lethal cosmic radiation bombards the ground! But on the bright side, with one-third gravity, you could leap three times higher than on Earth!"
    },
    {
        "id": "scene_5",
        "start": 39.5,
        "text": "So if you're packing your bags for the ultimate Martian adventure, bring your own oxygen, a heated suit, and plenty of potato seeds!"
    }
]

async def synth_voices():
    print("Synthesizing Mars voiceovers...")
    for s in scenes:
        out_mp3 = os.path.join(AUDIO_DIR, f"{s['id']}.mp3")
        out_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        comm = edge_tts.Communicate(s["text"], VOICE, rate="+8%", pitch="+2Hz")
        await comm.save(out_mp3)
        cmd = ["ffmpeg", "-y", "-i", out_mp3, "-ar", "44100", "-ac", "2", out_wav]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sr, data = wavfile.read(out_wav)
        dur = len(data) / sr
        print(f"  {s['id']}: duration = {dur:.2f}s (starts at {s['start']}s)")

def build_sound_design():
    print("Synthesizing cartoon sound design & Foley for Mars...")
    master = np.zeros((total_samples, 2), dtype=np.float32)

    def add_sound(data, start_sec, volume=1.0):
        if len(data.shape) == 1:
            data = np.column_stack((data, data))
        start_samp = int(start_sec * SR)
        end_samp = min(start_samp + len(data), total_samples)
        seg_len = end_samp - start_samp
        if seg_len > 0:
            master[start_samp:end_samp] += data[:seg_len] * volume

    # 1. Rocket Space Hum & Cosmic Chime (0 - 9s)
    t1 = np.linspace(0, 9.0, int(SR * 9.0))
    hum = (np.sin(2 * np.pi * 92 * t1) * 0.15 + np.sin(2 * np.pi * 184 * t1) * 0.08) * (1.0 + 0.1 * np.sin(2 * np.pi * 3.5 * t1))
    add_sound(hum, 0.0, volume=0.45)

    t_ding = np.linspace(0, 0.8, int(SR * 0.8))
    ding = np.sin(2 * np.pi * 1864 * t_ding) * np.exp(-t_ding * 6) * 0.35
    add_sound(ding, 0.5, volume=0.55)

    # 2. Suffocating Air Hiss & Warning Gasp (9 - 19s)
    t_hiss = np.linspace(0, 10.0, int(SR * 10.0))
    noise = np.random.uniform(-0.15, 0.15, len(t_hiss))
    hiss_env = (1.0 + 0.3 * np.sin(2 * np.pi * 5 * t_hiss)) * np.linspace(0.3, 0.7, len(t_hiss))
    add_sound(noise * hiss_env * 0.3, 9.0, volume=0.55)

    # Cartoon "Boing/Gasp" at 11.2s
    t_boing = np.linspace(0, 0.4, int(SR * 0.4))
    f_boing = np.linspace(300, 900, len(t_boing))
    boing = np.sin(2 * np.pi * f_boing * t_boing) * np.exp(-t_boing * 8) * 0.45
    add_sound(boing, 11.2, volume=0.6)

    # 3. Whistling Martian Dust Storm & Shivering Icy Chimes (19 - 29s)
    t_storm = np.linspace(0, 10.0, int(SR * 10.0))
    storm_noise = np.random.uniform(-0.2, 0.2, len(t_storm))
    storm_mod = (1.0 + 0.6 * np.sin(2 * np.pi * 0.8 * t_storm)) * np.linspace(0.4, 0.85, len(t_storm))
    add_sound(storm_noise * storm_mod * 0.38, 19.0, volume=0.65)

    # Sand grains pinging hull at 22s, 24s, 26s
    for p_t in [21.5, 23.0, 24.8, 26.2]:
        t_p = np.linspace(0, 0.1, int(SR * 0.1))
        ping = np.sin(2 * np.pi * np.random.choice([1600, 2100, 2400]) * t_p) * np.exp(-t_p * 45) * 0.25
        add_sound(ping, p_t, volume=0.5)

    # 4. Geiger Counter Radiation Clicks & Cartoon Super Bounce (29 - 39s)
    # Radiation clicks (29.5 - 34.5s)
    np.random.seed(42)
    click_times = np.sort(np.random.uniform(29.8, 34.5, 25))
    for ct in click_times:
        t_c = np.linspace(0, 0.015, int(SR * 0.015))
        click = np.random.uniform(-0.4, 0.4, len(t_c)) * np.exp(-t_c * 200)
        add_sound(click, ct, volume=0.55)

    # Cartoon Super Bounce Spring (0.38G leap) at 34.8s
    t_spring = np.linspace(0, 0.9, int(SR * 0.9))
    f_spring = np.linspace(150, 750, len(t_spring))
    spring = np.sin(2 * np.pi * f_spring * t_spring) * (0.8 + 0.2 * np.sin(2 * np.pi * 20 * t_spring)) * np.exp(-t_spring * 3) * 0.6
    add_sound(spring, 34.8, volume=0.7)

    # 5. Cheerful Martian Frontier / Ukulele Melody (39 - 48s)
    t_happy = np.linspace(0, 9.0, int(SR * 9.0))
    chord_freqs = [
        (261.63, 329.63, 392.00), # C
        (196.00, 246.94, 293.66), # G
        (220.00, 261.63, 329.63), # Am
        (174.61, 220.00, 261.63)  # F
    ]
    for ci, chord in enumerate(chord_freqs * 2):
        t_c = t_happy[(t_happy >= ci * 1.1) & (t_happy < (ci + 1) * 1.1)] - ci * 1.1
        if len(t_c) > 0:
            c_wave = np.zeros(len(t_c))
            for f in chord:
                c_wave += np.sin(2 * np.pi * f * t_c) * np.exp(-t_c * 2.5) * 0.12
            start_i = int((39.2 + ci * 1.1) * SR)
            end_i = min(start_i + len(c_wave), total_samples)
            master[start_i:end_i, 0] += c_wave[:end_i-start_i] * 0.5
            master[start_i:end_i, 1] += c_wave[:end_i-start_i] * 0.5

    # Pop at 40.0s
    t_pop = np.linspace(0, 0.12, int(SR * 0.12))
    pop = np.sin(2 * np.pi * 850 * t_pop) * np.exp(-t_pop * 40) * 0.4
    add_sound(pop, 40.0, volume=0.6)

    # Magic Chime at 46.5s
    t_chime = np.linspace(0, 1.2, int(SR * 1.2))
    chime = (np.sin(2 * np.pi * 2093 * t_chime) + np.sin(2 * np.pi * 2637 * t_chime)) * np.exp(-t_chime * 3.5) * 0.2
    add_sound(chime, 46.5, volume=0.55)

    return master

async def main():
    await synth_voices()
    sfx = build_sound_design()

    print("Mixing speech with Mars sound design...")
    final_mix = sfx.copy()
    for s in scenes:
        wav_path = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        sr, v_data = wavfile.read(wav_path)
        v_float = v_data.astype(np.float32) / 32768.0
        start_samp = int(s["start"] * SR)
        end_samp = min(start_samp + len(v_float), total_samples)
        seg_len = end_samp - start_samp
        final_mix[start_samp:end_samp] += v_float[:seg_len] * 1.1

    peak = np.max(np.abs(final_mix))
    if peak > 0:
        target_peak = 0.89  # -1.0 dBFS
        final_mix = (final_mix / peak) * target_peak

    raw_wav = os.path.join(AUDIO_DIR, "mars_soundtrack_raw.wav")
    final_mp3 = os.path.join(AUDIO_DIR, "mars_soundtrack.mp3")
    wavfile.write(raw_wav, SR, (final_mix * 32767).astype(np.int16))

    cmd = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14:LRA=11:TP=-1.5",
        "-b:a", "192k",
        final_mp3
    ]
    subprocess.run(cmd, check=True)
    print(f"Master Mars soundtrack saved to {final_mp3} ({os.path.getsize(final_mp3):,} bytes)")

if __name__ == "__main__":
    asyncio.run(main())
