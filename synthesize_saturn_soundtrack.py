import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

AUDIO_DIR = "assets/saturn/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 48.0
total_samples = int(SR * TOTAL_DUR)

VOICE = "en-US-BrianNeural"

scenes = [
    {
        "id": "scene_1",
        "start": 0.5,
        "text": "What if you tried to land on Saturn? It's famous for having the most magnificent rings in the solar system... but trying to land on it is completely impossible!"
    },
    {
        "id": "scene_2",
        "start": 9.5,
        "text": "First, you'd plummet past rings packed with billions of hurtling icy boulders, straight into monster hurricane winds screaming at eighteen hundred kilometers per hour!"
    },
    {
        "id": "scene_3",
        "start": 19.5,
        "text": "And here's the crazy part: Saturn has NO solid surface! It is basically a giant ball of hydrogen and helium gas. You wouldn't land at all... you'd just keep falling forever!"
    },
    {
        "id": "scene_4",
        "start": 29.5,
        "text": "Plunge deeper, and the crushing pressure turns gas into a boiling ocean of liquid metallic hydrogen, crackling with gargantuan planetary lightning bolts!"
    },
    {
        "id": "scene_5",
        "start": 39.5,
        "text": "So admire Saturn's golden rings from a safe telescope here on Earth... because on Saturn, there's literally nowhere to stand!"
    }
]

async def synth_voices():
    print("Synthesizing Saturn voiceovers...")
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
    print("Synthesizing cartoon sound design & Foley for Saturn...")
    master = np.zeros((total_samples, 2), dtype=np.float32)

    def add_sound(data, start_sec, volume=1.0):
        if len(data.shape) == 1:
            data = np.column_stack((data, data))
        start_samp = int(start_sec * SR)
        end_samp = min(start_samp + len(data), total_samples)
        seg_len = end_samp - start_samp
        if seg_len > 0:
            master[start_samp:end_samp] += data[:seg_len] * volume

    # 1. Cheerful Space Rocket Hum (0 - 9s)
    t1 = np.linspace(0, 9.0, int(SR * 9.0))
    hum = (np.sin(2 * np.pi * 90 * t1) * 0.16 + np.sin(2 * np.pi * 180 * t1) * 0.08) * (1.0 + 0.1 * np.sin(2 * np.pi * 3 * t1))
    add_sound(hum, 0.0, volume=0.45)

    # Ding / Twinkle at 0.5s
    t_ding = np.linspace(0, 0.8, int(SR * 0.8))
    ding = np.sin(2 * np.pi * 1980 * t_ding) * np.exp(-t_ding * 5.5) * 0.35
    add_sound(ding, 0.5, volume=0.55)

    # 2. Ring Ice Impacts & Supersonic Storm Wind (9 - 19s)
    t_wind = np.linspace(0, 10.0, int(SR * 10.0))
    noise = np.random.uniform(-0.15, 0.15, len(t_wind))
    # Filtered howling wind envelope
    wind_mod = (1.0 + 0.5 * np.sin(2 * np.pi * 1.5 * t_wind)) * np.linspace(0.4, 0.85, len(t_wind))
    wind_sound = noise * wind_mod * 0.4
    add_sound(wind_sound, 9.0, volume=0.6)

    # Ice boulder clicks / pings at 9.8s, 11.5s, 13.2s
    for hit_t in [9.8, 11.2, 12.6, 14.0]:
        t_hit = np.linspace(0, 0.15, int(SR * 0.15))
        f_hit = np.random.choice([1200, 1500, 1800, 2200])
        hit_sound = np.sin(2 * np.pi * f_hit * t_hit) * np.exp(-t_hit * 35) * 0.3
        add_sound(hit_sound, hit_t, volume=0.5)

    # Cartoon whoosh at 15.5s
    t_whoosh = np.linspace(0, 0.6, int(SR * 0.6))
    f_whoosh = np.linspace(700, 180, len(t_whoosh))
    whoosh = np.sin(2 * np.pi * f_whoosh * t_whoosh) * np.sin(np.pi * np.linspace(0, 1, len(t_whoosh))) * 0.45
    add_sound(whoosh, 15.5, volume=0.6)

    # 3. Cartoon Falling Whistle & Sinking Echo (19 - 29s)
    t_fall = np.linspace(0, 2.5, int(SR * 2.5))
    f_fall = np.linspace(1400, 250, len(t_fall))
    whistle = np.sin(2 * np.pi * f_fall * t_fall) * (0.8 + 0.2 * np.sin(2 * np.pi * 8 * t_fall)) * 0.35
    add_sound(whistle, 20.0, volume=0.5)

    # Cartoon "Boing!" at 24.5s
    t_boing = np.linspace(0, 0.5, int(SR * 0.5))
    f_boing = np.linspace(220, 850, len(t_boing))
    boing = np.sin(2 * np.pi * f_boing * t_boing) * np.exp(-t_boing * 7) * 0.5
    add_sound(boing, 24.5, volume=0.65)

    # Deep atmospheric rumble during fall
    t_gas = np.linspace(0, 10.0, int(SR * 10.0))
    gas_rumble = (np.sin(2 * np.pi * 50 * t_gas) * 0.2 + np.sin(2 * np.pi * 75 * t_gas) * 0.12) * np.linspace(0.3, 0.7, len(t_gas))
    add_sound(gas_rumble, 19.0, volume=0.5)

    # 4. Extreme Pressure & Lightning Strikes (29 - 39s)
    t_press = np.linspace(0, 10.0, int(SR * 10.0))
    heavy_bass = (np.sin(2 * np.pi * 38 * t_press) * 0.3 + np.sin(2 * np.pi * 60 * t_press) * 0.2)
    add_sound(heavy_bass, 29.0, volume=0.7)

    # Mega-lightning zaps at 31.0s and 35.5s
    for zap_t in [31.0, 35.5]:
        t_zap = np.linspace(0, 0.45, int(SR * 0.45))
        zap_noise = np.random.uniform(-0.3, 0.3, len(t_zap)) * np.exp(-t_zap * 10)
        zap_tone = np.sin(2 * np.pi * np.linspace(600, 80, len(t_zap)) * t_zap) * 0.4
        add_sound((zap_noise + zap_tone) * 0.5, zap_t, volume=0.75)

    # Metal stress creak at 33.5s
    t_creak = np.linspace(0, 0.8, int(SR * 0.8))
    creak = (np.sin(2 * np.pi * 320 * t_creak) * np.sin(2 * np.pi * 14 * t_creak)) * np.exp(-t_creak * 3) * 0.3
    add_sound(creak, 33.5, volume=0.6)

    # 5. Happy Upbeat Ukulele Chords & Telescope Pop (39 - 48s)
    t_happy = np.linspace(0, 9.0, int(SR * 9.0))
    # Gentle arpeggiated acoustic progression (C - G - Am - F)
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

    # Telescope click/pop at 40.0s
    t_pop = np.linspace(0, 0.12, int(SR * 0.12))
    pop = np.sin(2 * np.pi * 800 * t_pop) * np.exp(-t_pop * 40) * 0.4
    add_sound(pop, 40.0, volume=0.6)

    # Magic chime at 46.5s
    t_chime = np.linspace(0, 1.2, int(SR * 1.2))
    chime = (np.sin(2 * np.pi * 2093 * t_chime) + np.sin(2 * np.pi * 2637 * t_chime)) * np.exp(-t_chime * 3.5) * 0.2
    add_sound(chime, 46.5, volume=0.55)

    return master

async def main():
    await synth_voices()
    sfx = build_sound_design()

    # Mix voices into master
    print("Mixing speech with sound design...")
    final_mix = sfx.copy()
    for s in scenes:
        wav_path = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        sr, v_data = wavfile.read(wav_path)
        v_float = v_data.astype(np.float32) / 32768.0
        start_samp = int(s["start"] * SR)
        end_samp = min(start_samp + len(v_float), total_samples)
        seg_len = end_samp - start_samp
        final_mix[start_samp:end_samp] += v_float[:seg_len] * 1.1

    # Normalize to -14 LUFS (peak normalize to -1.0 dBFS)
    peak = np.max(np.abs(final_mix))
    if peak > 0:
        target_peak = 0.89  # -1.0 dBFS
        final_mix = (final_mix / peak) * target_peak

    raw_wav = os.path.join(AUDIO_DIR, "saturn_soundtrack_raw.wav")
    final_mp3 = os.path.join(AUDIO_DIR, "saturn_soundtrack.mp3")
    wavfile.write(raw_wav, SR, (final_mix * 32767).astype(np.int16))

    cmd = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14:LRA=11:TP=-1.5",
        "-b:a", "192k",
        final_mp3
    ]
    subprocess.run(cmd, check=True)
    print(f"Master soundtrack saved to {final_mp3} ({os.path.getsize(final_mp3):,} bytes)")

if __name__ == "__main__":
    asyncio.run(main())
