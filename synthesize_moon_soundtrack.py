import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

AUDIO_DIR = "assets/moon/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 48.0
total_samples = int(SR * TOTAL_DUR)

# AndrewNeural: crisp, punchy, modern viral explainer voice
VOICE = "en-US-AndrewNeural"

scenes = [
    {
        "id": "scene_1",
        "start": 0.5,
        "text": "Ever wonder why astronauts NEVER stay the night on the Moon? Because spending twenty-four hours here... is a literal death sentence!"
    },
    {
        "id": "scene_2",
        "start": 9.5,
        "text": "First danger? Moon dust! With zero erosion, every grain is microscopic razor glass. It slices through spacesuits... and rips your lungs to shreds!"
    },
    {
        "id": "scene_3",
        "start": 19.5,
        "text": "Then, the sun vanishes! A lunar night lasts two whole weeks! With zero air to trap heat, the cold crashes down to minus one hundred and seventy degrees!"
    },
    {
        "id": "scene_4",
        "start": 29.5,
        "text": "And here’s the real nightmare! Battery cells die, fuel turns to gel, and metal shrinks. You slam ignition... and your rocket won't restart!"
    },
    {
        "id": "scene_5",
        "start": 39.5,
        "text": "That’s why every mission raced home before dark! The Moon looks peaceful from Earth... but stay twenty-four hours, and you'll never leave alive!"
    }
]

async def synth_voices():
    print("Synthesizing catchy Moon voiceovers with AndrewNeural...")
    for s in scenes:
        out_mp3 = os.path.join(AUDIO_DIR, f"{s['id']}.mp3")
        out_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        # rate +4%, pitch -1Hz: crisp, commanding, engaging cadence
        comm = edge_tts.Communicate(s["text"], VOICE, rate="+4%", pitch="-1Hz")
        await comm.save(out_mp3)
        cmd = ["ffmpeg", "-y", "-i", out_mp3, "-ar", "44100", "-ac", "2", out_wav]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sr, data = wavfile.read(out_wav)
        dur = len(data) / sr
        print(f"  {s['id']}: duration = {dur:.2f}s (starts at {s['start']}s -> ends at {s['start']+dur:.2f}s)")

def build_sound_design():
    print("Synthesizing high-energy cinematic trailer sound design & risers...")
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
    tension_drone = (np.sin(2 * np.pi * 50 * t_all) * 0.14 + np.sin(2 * np.pi * 75 * t_all) * 0.08)
    add_sound(tension_drone, 0.0, volume=0.45)

    # Rhythmic Cinematic Heartbeat / Trailer Thud every 1.0s (120 BPM pulse)
    for beat_t in np.arange(0.5, 47.0, 1.0):
        t_pulse = np.linspace(0, 0.18, int(SR * 0.18))
        pulse = np.sin(2 * np.pi * 60 * t_pulse) * np.exp(-t_pulse * 24) * 0.18
        add_sound(pulse, beat_t, volume=0.5)

    # 2. Cinematic Risers and Sub-Bass Drops at Scene Transitions
    # Opening Whoosh Riser at 0.0s -> 0.5s drop
    t_rise0 = np.linspace(0, 0.6, int(SR * 0.6))
    rise0 = np.random.uniform(-0.15, 0.15, len(t_rise0)) * np.linspace(0.01, 1.0, len(t_rise0))
    add_sound(rise0, 0.0, volume=0.4)

    # Apollo Quindar Beeps for authenticity
    for q_t in [0.4, 8.8, 38.8]:
        t_q = np.linspace(0, 0.22, int(SR * 0.22))
        q_beep = np.sin(2 * np.pi * 2524 * t_q) * 0.22
        add_sound(q_beep, q_t, volume=0.45)

    # Sub-Bass Impact Boom (Drop) at transition points: 9.2s, 19.2s, 29.2s, 39.2s
    for drop_t in [9.2, 19.2, 29.2, 39.2]:
        t_drop = np.linspace(0, 0.8, int(SR * 0.8))
        drop_wave = np.sin(2 * np.pi * np.linspace(120, 35, len(t_drop)) * t_drop) * np.exp(-t_drop * 4.5) * 0.45
        add_sound(drop_wave, drop_t, volume=0.7)

    # 3. Scene 2 (9.5 - 19.5s): Microscopic Razor Glass Shards & Alarm
    t_scratch = np.linspace(0, 9.5, int(SR * 9.5))
    scratch_noise = np.random.uniform(-0.2, 0.2, len(t_scratch))
    scratch_env = (1.0 + 0.6 * np.sin(2 * np.pi * 8 * t_scratch)) * np.linspace(0.4, 0.9, len(t_scratch))
    add_sound(scratch_noise * scratch_env * 0.35, 9.5, volume=0.5)

    # Warning alert beep at 14.5s
    for b_offset in [14.5, 14.8]:
        t_b = np.linspace(0, 0.12, int(SR * 0.12))
        beep = np.sin(2 * np.pi * 1250 * t_b) * 0.3
        add_sound(beep, b_offset, volume=0.55)

    # 4. Scene 3 (19.5 - 29.5s): Arctic Deep Freeze Rumble & Contraction Snaps
    t_freeze = np.linspace(0, 9.5, int(SR * 9.5))
    freeze_rumble = (np.sin(2 * np.pi * 38 * t_freeze) * 0.25 + np.sin(2 * np.pi * 55 * t_freeze) * 0.15) * np.linspace(0.5, 1.0, len(t_freeze))
    add_sound(freeze_rumble, 19.5, volume=0.55)

    # Thermal contraction metal snaps
    for snap_t in [21.5, 23.8, 26.0, 28.0]:
        t_snap = np.linspace(0, 0.15, int(SR * 0.15))
        snap = np.sin(2 * np.pi * 380 * t_snap) * np.exp(-t_snap * 28) * 0.4
        add_sound(snap, snap_t, volume=0.6)

    # 5. Scene 4 (29.5 - 39.5s): Engine Clicks, Electric Arc Spark & Warning Klaxon
    for c_t in [30.8, 32.2, 33.6]:
        t_click = np.linspace(0, 0.2, int(SR * 0.2))
        click = np.sin(2 * np.pi * 200 * t_click) * np.sin(2 * np.pi * 1800 * t_click) * np.exp(-t_click * 22) * 0.5
        add_sound(click, c_t, volume=0.7)

    # Electrical failure spark at 32.4s
    t_spark = np.linspace(0, 0.35, int(SR * 0.35))
    spark = np.random.uniform(-0.35, 0.35, len(t_spark)) * np.exp(-t_spark * 12) * 0.45
    add_sound(spark, 32.4, volume=0.65)

    # Klaxon siren from 34.5 to 39.0s
    t_siren = np.linspace(0, 4.5, int(SR * 4.5))
    siren_freq = 680 + 320 * np.sin(2 * np.pi * 1.8 * t_siren)
    siren = np.sin(2 * np.pi * siren_freq * t_siren) * 0.25
    add_sound(siren, 34.5, volume=0.5)

    # 6. Scene 5 (39.5 - 48.0s): Triumphant Epic Horizon Synth Chords
    t_res = np.linspace(0, 8.5, int(SR * 8.5))
    chord_freqs = [
        (196.00, 233.08, 293.66), # Gm
        (261.63, 329.63, 392.00)  # C
    ]
    for ci, chord in enumerate(chord_freqs):
        t_c = t_res[(t_res >= ci * 4.0) & (t_res < (ci + 1) * 4.0)] - ci * 4.0
        if len(t_c) > 0:
            c_wave = np.zeros(len(t_c))
            for f in chord:
                c_wave += np.sin(2 * np.pi * f * t_c) * np.exp(-t_c * 0.35) * 0.15
            start_i = int((39.5 + ci * 4.0) * SR)
            end_i = min(start_i + len(c_wave), total_samples)
            master[start_i:end_i, 0] += c_wave[:end_i-start_i] * 0.55
            master[start_i:end_i, 1] += c_wave[:end_i-start_i] * 0.55

    # Final Quindar outro beep at 46.8s
    t_q_end = np.linspace(0, 0.25, int(SR * 0.25))
    add_sound(np.sin(2 * np.pi * 2524 * t_q_end) * 0.25, 46.8, volume=0.5)

    return master

async def main():
    await synth_voices()
    sfx = build_sound_design()

    print("Mixing speech with trailer-grade sound design...")
    final_mix = sfx.copy()
    for s in scenes:
        wav_path = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        sr, v_data = wavfile.read(wav_path)
        v_float = v_data.astype(np.float32) / 32768.0
        start_samp = int(s["start"] * SR)
        end_samp = min(start_samp + len(v_float), total_samples)
        seg_len = end_samp - start_samp
        # 1.25 volume boost on speech so the catchy narration punches through
        final_mix[start_samp:end_samp] += v_float[:seg_len] * 1.25

    peak = np.max(np.abs(final_mix))
    if peak > 0:
        target_peak = 0.89  # -1.0 dBFS
        final_mix = (final_mix / peak) * target_peak

    raw_wav = os.path.join(AUDIO_DIR, "moon_soundtrack_raw.wav")
    final_mp3 = os.path.join(AUDIO_DIR, "moon_soundtrack.mp3")
    wavfile.write(raw_wav, SR, (final_mix * 32767).astype(np.int16))

    cmd = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14:LRA=11:TP=-1.5",
        "-b:a", "192k",
        final_mp3
    ]
    subprocess.run(cmd, check=True)
    print(f"Master Moon soundtrack saved to {final_mp3} ({os.path.getsize(final_mp3):,} bytes)")

if __name__ == "__main__":
    asyncio.run(main())
