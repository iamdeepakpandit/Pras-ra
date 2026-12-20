import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

AUDIO_DIR = "assets/venus/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 48.0
total_samples = int(SR * TOTAL_DUR)

# 5 Narrative Scenes (Energetic, engaging, friendly cartoon science narrator)
# Voice: en-US-BrianNeural (warm, expressive, dynamic British/American explainer tone)
VOICE = "en-US-BrianNeural"

scenes = [
    {
        "id": "scene_1",
        "start": 0.5,
        "text": "Ever wondered what would happen if you tried to land on Venus? It's called Earth's twin, but trust me... it is our solar system's ultimate death trap!"
    },
    {
        "id": "scene_2",
        "start": 9.5,
        "text": "The second you plunge into the atmosphere, you hit thick, swirling yellow clouds of pure sulfuric acid! Yes, it literally rains battery acid that burns straight through metal!"
    },
    {
        "id": "scene_3",
        "start": 19.5,
        "text": "Descend deeper, and the air becomes so dense it feels like swimming through soup! The pressure is ninety times greater than Earth—the exact same as being nine hundred meters deep under the ocean!"
    },
    {
        "id": "scene_4",
        "start": 29.5,
        "text": "Finally, you touch down on the volcanic rock. Thanks to a runaway greenhouse effect, it's a blistering four hundred and sixty-five degrees Celsius! Hot enough to melt solid lead in seconds!"
    },
    {
        "id": "scene_5",
        "start": 39.5,
        "text": "So between acid rain, crushing pressure, and being roasted alive... maybe we're much better off staying right here on Earth!"
    }
]

async def synth_voices():
    print("Synthesizing voiceovers...")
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
    print("Synthesizing cartoon sound design & Foley...")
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
    hum = (np.sin(2 * np.pi * 95 * t1) * 0.15 + np.sin(2 * np.pi * 190 * t1) * 0.08) * (1.0 + 0.1 * np.sin(2 * np.pi * 4 * t1))
    add_sound(hum, 0.0, volume=0.5)

    # 2. Ding / Twinkle at 0.4s
    t_ding = np.linspace(0, 0.8, int(SR * 0.8))
    ding = np.sin(2 * np.pi * 1760 * t_ding) * np.exp(-t_ding * 6) * 0.35
    add_sound(ding, 0.4, volume=0.6)

    # 3. Acid Sizzle / Hissing Steam (9 - 19s)
    t_acid = np.linspace(0, 10.0, int(SR * 10.0))
    noise = np.random.uniform(-0.15, 0.15, len(t_acid))
    sizzle_env = (1.0 + 0.4 * np.sin(2 * np.pi * 8 * t_acid)) * np.linspace(0.4, 0.8, len(t_acid))
    # High frequency hiss
    acid_sizzle = noise * sizzle_env * 0.35
    add_sound(acid_sizzle, 9.0, volume=0.55)

    # Cartoon eye-pop "Boing!" at 11.2s
    t_boing = np.linspace(0, 0.4, int(SR * 0.4))
    f_boing = np.linspace(250, 950, len(t_boing))
    boing = np.sin(2 * np.pi * f_boing * t_boing) * np.exp(-t_boing * 8) * 0.5
    add_sound(boing, 11.2, volume=0.7)

    # 4. Deep Submarine Groan & Metallic Crunch (19 - 29s)
    t_sub = np.linspace(0, 10.0, int(SR * 10.0))
    deep_rumble = np.sin(2 * np.pi * 45 * t_sub) * 0.25 + np.sin(2 * np.pi * 68 * t_sub) * 0.18
    add_sound(deep_rumble, 19.0, volume=0.6)

    # Metal crunch at 23.5s
    t_crunch = np.linspace(0, 0.5, int(SR * 0.5))
    crunch = np.random.uniform(-0.3, 0.3, len(t_crunch)) * np.exp(-t_crunch * 9) * 0.7
    add_sound(crunch, 23.5, volume=0.7)

    # 5. Sizzling Heat & Bubble Pop on Surface (29 - 39s)
    t_heat = np.linspace(0, 10.0, int(SR * 10.0))
    heat_drone = np.sin(2 * np.pi * 80 * t_heat) * 0.2 + np.random.uniform(-0.08, 0.08, len(t_heat))
    add_sound(heat_drone, 29.0, volume=0.5)

    # Thermometer pop at 33.2s
    t_pop = np.linspace(0, 0.3, int(SR * 0.3))
    pop_sfx = np.sin(2 * np.pi * np.linspace(400, 1200, len(t_pop)) * t_pop) * np.exp(-t_pop * 18) * 0.6
    add_sound(pop_sfx, 33.2, volume=0.75)

    # 6. Cheerful Refreshing Music Bed & Ice Clink on Earth (39 - 48s)
    t_happy = np.linspace(0, 9.0, int(SR * 9.0))
    happy_chords = [523.25, 659.25, 783.99, 1046.50, 880.00, 659.25] # C major arpeggio
    happy_track = np.zeros(len(t_happy))
    for i, freq in enumerate(happy_chords):
        c_time = t_happy - (i * 1.3)
        mask = (c_time >= 0) & (c_time < 3.0)
        c_env = np.zeros_like(t_happy)
        c_env[mask] = np.sin(np.pi * c_time[mask] / 3.0) * 0.22
        happy_track += np.sin(2 * np.pi * freq * t_happy) * c_env
    add_sound(happy_track, 39.0, volume=0.65)

    # Ice clink at 41.5s
    t_ice = np.linspace(0, 0.4, int(SR * 0.4))
    clink = (np.sin(2 * np.pi * 2400 * t_ice) + np.sin(2 * np.pi * 3200 * t_ice)) * np.exp(-t_ice * 14) * 0.45
    add_sound(clink, 41.5, volume=0.8)

    # Add Voiceovers
    print("Mixing voiceover tracks into master timeline...")
    for s in scenes:
        v_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        sr, v_data = wavfile.read(v_wav)
        if v_data.dtype == np.int16:
            v_data = v_data.astype(np.float32) / 32768.0
        add_sound(v_data, s["start"], volume=1.15)

    # Peak normalization
    max_peak = np.max(np.abs(master))
    if max_peak > 0:
        master = master * (0.89 / max_peak)

    raw_wav = os.path.join(AUDIO_DIR, "venus_raw_master.wav")
    wavfile.write(raw_wav, SR, (master * 32767).astype(np.int16))

    # EBU R128 (-14 LUFS) broadcast loudness normalization
    final_mp3 = os.path.join(AUDIO_DIR, "venus_soundtrack.mp3")
    cmd_norm = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14:LRA=7:TP=-1.5",
        "-ar", "44100", "-b:a", "256k",
        final_mp3
    ]
    subprocess.run(cmd_norm, check=True)
    print("Master soundtrack generated successfully:", final_mp3)

if __name__ == "__main__":
    asyncio.run(synth_voices())
    build_sound_design()
