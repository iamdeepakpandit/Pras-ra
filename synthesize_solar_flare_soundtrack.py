import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

AUDIO_DIR = "assets/solar_flare/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 48.0
total_samples = int(SR * TOTAL_DUR)

VOICE = "en-US-AndrewNeural"

scenes = [
    {
        "id": "scene_1",
        "start": 0.5,
        "text": "What if the Sun fired a monster Carrington super-flare directly at Earth... right now?"
    },
    {
        "id": "scene_2",
        "start": 7.5,
        "text": "In 1859, a solar superstorm melted telegraph wires and shocked operators. But today? Our entire civilization runs on fragile circuits!"
    },
    {
        "id": "scene_3",
        "start": 17.5,
        "text": "Eighteen hours later, billions of tons of magnetized plasma slam our magnetic shield. Induced currents surge through national grids, exploding transformer cores!"
    },
    {
        "id": "scene_4",
        "start": 29.0,
        "text": "Within minutes: no internet, no GPS, no banking, and no running water. Modern supply chains freeze instantly... plunging billions into darkness!"
    },
    {
        "id": "scene_5",
        "start": 39.5,
        "text": "Scientists warn a super-flare strikes every one hundred and fifty years. And right now... we are forty years overdue!"
    }
]

async def synth_voices():
    print("Synthesizing AndrewNeural catchy narration for Solar Flare...")
    for s in scenes:
        out_mp3 = os.path.join(AUDIO_DIR, f"{s['id']}.mp3")
        out_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        comm = edge_tts.Communicate(s["text"], VOICE, rate="+4%", pitch="-1Hz")
        await comm.save(out_mp3)
        cmd = ["ffmpeg", "-y", "-i", out_mp3, "-ar", "44100", "-ac", "2", out_wav]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sr, data = wavfile.read(out_wav)
        dur = len(data) / sr
        print(f"  {s['id']}: duration = {dur:.2f}s (starts {s['start']}s -> ends {s['start']+dur:.2f}s)")

def build_sound_design():
    print("Synthesizing 3-layer trailer sound design with 120 BPM pulse, risers & magnetic sizzle...")
    master = np.zeros((total_samples, 2), dtype=np.float32)

    def add_sound(data, start_sec, volume=1.0):
        if len(data.shape) == 1:
            data = np.column_stack((data, data))
        start_samp = int(start_sec * SR)
        end_samp = min(start_samp + len(data), total_samples)
        seg_len = end_samp - start_samp
        if seg_len > 0:
            master[start_samp:end_samp] += data[:seg_len] * volume

    # 1. Continuous Low-Frequency Cosmic Tension Drone & Rhythmic 120 BPM Pulse
    t_all = np.linspace(0, TOTAL_DUR, total_samples)
    tension_drone = (np.sin(2 * np.pi * 48 * t_all) * 0.14 + np.sin(2 * np.pi * 72 * t_all) * 0.08)
    add_sound(tension_drone, 0.0, volume=0.45)

    # Rhythmic Cinematic Trailer Pulse (120 BPM = every 1.0s or 0.5s)
    for beat_t in np.arange(0.5, 47.0, 1.0):
        t_pulse = np.linspace(0, 0.2, int(SR * 0.2))
        pulse = np.sin(2 * np.pi * 58 * t_pulse) * np.exp(-t_pulse * 22) * 0.2
        add_sound(pulse, beat_t, volume=0.55)

    # 2. Opening Solar Plasma Eruption Whoosh (0.0s - 1.2s)
    t_eruption = np.linspace(0, 1.5, int(SR * 1.5))
    eruption = np.random.uniform(-0.25, 0.25, len(t_eruption)) * np.linspace(0.1, 1.0, len(t_eruption)) * np.exp(-t_eruption * 1.2)
    eruption += np.sin(2 * np.pi * 65 * t_eruption) * 0.3 * np.exp(-t_eruption * 2)
    add_sound(eruption, 0.2, volume=0.6)

    # Heavy Sub-Bass Impact Boom drops at Act transitions: 7.0s, 17.0s, 28.5s, 39.0s
    for drop_t in [7.0, 17.0, 28.5, 39.0]:
        t_drop = np.linspace(0, 0.9, int(SR * 0.9))
        drop_wave = np.sin(2 * np.pi * np.linspace(130, 32, len(t_drop)) * t_drop) * np.exp(-t_drop * 4.0) * 0.5
        add_sound(drop_wave, drop_t, volume=0.7)

    # 3. Scene 2 (7.0 - 17.0s): Archival Telegraph Morse Clicks & Paper Rustle
    for click_t in [8.2, 8.5, 8.7, 9.1, 9.4, 10.0, 10.3, 11.2, 11.5, 12.0]:
        t_c = np.linspace(0, 0.08, int(SR * 0.08))
        click = np.sin(2 * np.pi * 800 * t_c) * np.exp(-t_c * 45) * 0.25
        add_sound(click, click_t, volume=0.5)

    # Telegraph electrical spark arc at 12.5s
    t_spark = np.linspace(0, 0.4, int(SR * 0.4))
    spark = np.random.uniform(-0.35, 0.35, len(t_spark)) * np.exp(-t_spark * 10) * 0.4
    add_sound(spark, 12.5, volume=0.6)

    # 4. Scene 3 (17.0 - 28.5s): High-Voltage Hum, Transformer Explosion & Magnetic Arc
    t_hum = np.linspace(0, 10.0, int(SR * 10.0))
    grid_hum = (np.sin(2 * np.pi * 60 * t_hum) * 0.25 + np.sin(2 * np.pi * 120 * t_hum) * 0.2 + np.sin(2 * np.pi * 180 * t_hum) * 0.1) * np.linspace(0.4, 1.2, len(t_hum))
    add_sound(grid_hum, 17.2, volume=0.5)

    # Transformer explosion blast at 25.0s
    t_blast = np.linspace(0, 1.8, int(SR * 1.8))
    blast = np.random.uniform(-0.4, 0.4, len(t_blast)) * np.exp(-t_blast * 3.5)
    blast += np.sin(2 * np.pi * 45 * t_blast) * 0.5 * np.exp(-t_blast * 2.0)
    add_sound(blast, 25.0, volume=0.75)

    # 5. Scene 4 (28.5 - 39.0s): Emergency Hazard Klaxon, Power Failure Drop & Glitches
    # Glitch / power shutdown thud at 29.2s
    t_shut = np.linspace(0, 0.5, int(SR * 0.5))
    shutdown = np.sin(2 * np.pi * np.linspace(400, 30, len(t_shut)) * t_shut) * np.exp(-t_shut * 8) * 0.45
    add_sound(shutdown, 29.2, volume=0.65)

    # Warning siren whoop from 33.0s to 38.0s
    t_siren = np.linspace(0, 5.0, int(SR * 5.0))
    siren_freq = 720 + 280 * np.sin(2 * np.pi * 1.6 * t_siren)
    siren = np.sin(2 * np.pi * siren_freq * t_siren) * 0.22
    add_sound(siren, 33.0, volume=0.45)

    # 6. Scene 5 (39.0 - 48.0s): Ominous Epic Synth Horizon & Countdown Heartbeat
    t_res = np.linspace(0, 9.0, int(SR * 9.0))
    # D minor to A minor dramatic resolution
    chords = [
        (146.83, 174.61, 220.00), # Dm
        (110.00, 130.81, 164.81)  # Am
    ]
    for ci, chord in enumerate(chords):
        t_c = t_res[(t_res >= ci * 4.2) & (t_res < (ci + 1) * 4.2)] - ci * 4.2
        if len(t_c) > 0:
            c_wave = np.zeros(len(t_c))
            for f in chord:
                c_wave += np.sin(2 * np.pi * f * t_c) * np.exp(-t_c * 0.3) * 0.16
            start_i = int((39.0 + ci * 4.2) * SR)
            end_i = min(start_i + len(c_wave), total_samples)
            master[start_i:end_i, 0] += c_wave[:end_i-start_i] * 0.6
            master[start_i:end_i, 1] += c_wave[:end_i-start_i] * 0.6

    # Final Quindar tone at 46.5s
    t_q_end = np.linspace(0, 0.25, int(SR * 0.25))
    add_sound(np.sin(2 * np.pi * 2524 * t_q_end) * 0.22, 46.5, volume=0.45)

    return master

async def main():
    await synth_voices()
    sfx = build_sound_design()

    print("Mixing speech with 3-layer trailer sound design...")
    final_mix = sfx.copy()
    for s in scenes:
        wav_path = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        sr, v_data = wavfile.read(wav_path)
        v_float = v_data.astype(np.float32) / 32768.0
        start_samp = int(s["start"] * SR)
        end_samp = min(start_samp + len(v_float), total_samples)
        seg_len = end_samp - start_samp
        final_mix[start_samp:end_samp] += v_float[:seg_len] * 1.25

    peak = np.max(np.abs(final_mix))
    if peak > 0:
        target_peak = 0.89
        final_mix = (final_mix / peak) * target_peak

    raw_wav = os.path.join(AUDIO_DIR, "solar_flare_soundtrack_raw.wav")
    final_mp3 = os.path.join(AUDIO_DIR, "solar_flare_soundtrack.mp3")
    wavfile.write(raw_wav, SR, (final_mix * 32767).astype(np.int16))

    cmd = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14:LRA=11:TP=-1.5",
        "-b:a", "192k",
        final_mp3
    ]
    subprocess.run(cmd, check=True)
    print(f"Master Solar Flare soundtrack saved to {final_mp3} ({os.path.getsize(final_mp3):,} bytes)")

if __name__ == "__main__":
    asyncio.run(main())
