import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

AUDIO_DIR = "assets/earth_stops/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 56.0
total_samples = int(SR * TOTAL_DUR)

VOICE = "en-US-AndrewNeural"

scenes = [
    {
        "id": "scene_1",
        "start": 0.5,
        "text": "If the Earth stopped spinning for a single second... you wouldn't feel it stop. You would be launched eastward at one thousand miles per hour!"
    },
    {
        "id": "scene_2",
        "start": 10.5,
        "text": "At the equator, the ground stops, but the air keeps moving. Supersonic winds blast continents, ripping concrete skyscrapers and billions of tons of soil clean off the crust!"
    },
    {
        "id": "scene_3",
        "start": 21.8,
        "text": "Then come the oceans. Earth's spin holds water at the equator. The moment it halts, trillions of tons of seawater surge toward the poles, unleashing fifteen-mile-high tsunamis!"
    },
    {
        "id": "scene_4",
        "start": 33.3,
        "text": "Earth's molten core sloshes violently, wiping out our magnetic shield and exposing survivors to deadly solar radiation. In less than sixty seconds... casualties exceed seven billion!"
    },
    {
        "id": "scene_5",
        "start": 45.3,
        "text": "When the Earth restarts spinning one second later... our civilization is gone. One second was all it took... to end human history!"
    }
]

async def synth_voices():
    print("Synthesizing AndrewNeural at natural rate (+1%) and natural pitch (+0Hz)...")
    for s in scenes:
        out_mp3 = os.path.join(AUDIO_DIR, f"{s['id']}.mp3")
        out_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        # rate +1%, pitch +0Hz gives an unhurried, natural human cadence
        comm = edge_tts.Communicate(s["text"], VOICE, rate="+1%", pitch="+0Hz")
        await comm.save(out_mp3)
        cmd = ["ffmpeg", "-y", "-i", out_mp3, "-ar", "44100", "-ac", "2", out_wav]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sr, data = wavfile.read(out_wav)
        dur = len(data) / sr
        print(f"  {s['id']}: duration = {dur:.2f}s (starts {s['start']}s -> ends {s['start']+dur:.2f}s)")

def build_sound_design():
    print("Synthesizing natural, balanced disaster sound design with subtle tension pulse...")
    master = np.zeros((total_samples, 2), dtype=np.float32)

    def add_sound(data, start_sec, volume=1.0):
        if len(data.shape) == 1:
            data = np.column_stack((data, data))
        start_samp = int(start_sec * SR)
        end_samp = min(start_samp + len(data), total_samples)
        seg_len = end_samp - start_samp
        if seg_len > 0:
            master[start_samp:end_samp] += data[:seg_len] * volume

    # 1. Subtle, natural ambient cosmic drone & warm tension bed
    t_all = np.linspace(0, TOTAL_DUR, total_samples)
    tension_drone = (np.sin(2 * np.pi * 48 * t_all) * 0.12 + np.sin(2 * np.pi * 72 * t_all) * 0.06)
    add_sound(tension_drone, 0.0, volume=0.4)

    # Balanced 120 BPM heartbeat pulse (natural, non-intrusive)
    for beat_t in np.arange(0.5, 55.0, 1.0):
        t_pulse = np.linspace(0, 0.2, int(SR * 0.2))
        pulse = np.sin(2 * np.pi * 56 * t_pulse) * np.exp(-t_pulse * 22) * 0.16
        add_sound(pulse, beat_t, volume=0.45)

    # 2. Supersonic Halt Screech & Shockwave Boom at 7.6s - 8.6s
    t_halt = np.linspace(0, 1.8, int(SR * 1.8))
    screech = (np.sin(2 * np.pi * np.linspace(3200, 420, len(t_halt)) * t_halt)) * np.exp(-t_halt * 3.2) * 0.22
    boom = (np.sin(2 * np.pi * np.linspace(140, 32, len(t_halt)) * t_halt)) * np.exp(-t_halt * 2.6) * 0.55
    add_sound(screech + boom, 7.8, volume=0.65)

    # Sub-Bass Impact Boom drops at Act transitions: 10.0s, 21.5s, 33.0s, 45.0s
    for drop_t in [10.0, 21.5, 33.0, 45.0]:
        t_drop = np.linspace(0, 1.0, int(SR * 1.0))
        drop_wave = np.sin(2 * np.pi * np.linspace(130, 30, len(t_drop)) * t_drop) * np.exp(-t_drop * 4.0) * 0.5
        add_sound(drop_wave, drop_t, volume=0.65)

    # 3. Scene 2 (10.0 - 21.5s): Mach 1.3 Wind Howl & Concrete Collapse
    t_wind = np.linspace(0, 11.0, int(SR * 11.0))
    wind_noise = np.random.uniform(-0.3, 0.3, len(t_wind))
    wind_filter = (1.0 + 0.35 * np.sin(2 * np.pi * 1.2 * t_wind)) * np.linspace(0.35, 0.85, len(t_wind))
    add_sound(wind_noise * wind_filter * 0.28, 10.2, volume=0.5)

    # Structural crunches
    for c_t in [14.2, 16.8, 19.0]:
        t_c = np.linspace(0, 0.8, int(SR * 0.8))
        crunch = np.random.uniform(-0.35, 0.35, len(t_c)) * np.exp(-t_c * 5.2)
        crunch += np.sin(2 * np.pi * 62 * t_c) * 0.35 * np.exp(-t_c * 3.2)
        add_sound(crunch, c_t, volume=0.55)

    # 4. Scene 3 (21.5 - 33.0s): Oceanic Deluge Roar
    t_deluge = np.linspace(0, 11.0, int(SR * 11.0))
    water_roar = np.random.uniform(-0.25, 0.25, len(t_deluge)) * np.linspace(0.3, 0.9, len(t_deluge))
    water_sub = np.sin(2 * np.pi * 44 * t_deluge) * 0.25 * np.linspace(0.35, 0.75, len(t_deluge))
    add_sound((water_roar + water_sub) * 0.35, 21.6, volume=0.55)

    # Wave impact blast at 28.5s
    t_wave_blast = np.linspace(0, 1.5, int(SR * 1.5))
    wave_blast = np.random.uniform(-0.4, 0.4, len(t_wave_blast)) * np.exp(-t_wave_blast * 3.0) * 0.45
    add_sound(wave_blast, 28.5, volume=0.65)

    # 5. Scene 4 (33.0 - 45.0s): Geodynamo Hum, Static & Emergency Klaxon
    t_static = np.linspace(0, 11.5, int(SR * 11.5))
    static_noise = np.random.uniform(-0.18, 0.18, len(t_static)) * (1.0 + 0.25 * np.sin(2 * np.pi * 5.0 * t_static)) * 0.22
    add_sound(static_noise, 33.2, volume=0.4)

    # Emergency siren whoop from 38.0s to 43.5s
    t_siren = np.linspace(0, 5.5, int(SR * 5.5))
    siren_freq = 660 + 300 * np.sin(2 * np.pi * 1.5 * t_siren)
    siren = np.sin(2 * np.pi * siren_freq * t_siren) * 0.2
    add_sound(siren, 38.0, volume=0.45)

    # 6. Scene 5 (45.0 - 56.0s): Ominous Epic Resolution & Final Heartbeat
    t_res = np.linspace(0, 11.0, int(SR * 11.0))
    chords = [
        (130.81, 155.56, 196.00), # Cm
        (103.83, 130.81, 155.56), # Ab
        (98.00,  123.47, 146.83)  # G
    ]
    for ci, chord in enumerate(chords):
        t_c = t_res[(t_res >= ci * 3.5) & (t_res < (ci + 1) * 3.5)] - ci * 3.5
        if len(t_c) > 0:
            c_wave = np.zeros(len(t_c))
            for f in chord:
                c_wave += np.sin(2 * np.pi * f * t_c) * np.exp(-t_c * 0.25) * 0.15
            start_i = int((45.2 + ci * 3.5) * SR)
            end_i = min(start_i + len(c_wave), total_samples)
            master[start_i:end_i, 0] += c_wave[:end_i-start_i] * 0.6
            master[start_i:end_i, 1] += c_wave[:end_i-start_i] * 0.6

    # Final Quindar tone at 54.0s
    t_q_end = np.linspace(0, 0.25, int(SR * 0.25))
    add_sound(np.sin(2 * np.pi * 2524 * t_q_end) * 0.2, 54.0, volume=0.4)

    return master

async def main():
    await synth_voices()
    sfx = build_sound_design()

    print("Mixing natural narration with cinematic sound design...")
    final_mix = sfx.copy()
    for s in scenes:
        wav_path = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        sr, v_data = wavfile.read(wav_path)
        v_float = v_data.astype(np.float32) / 32768.0
        start_samp = int(s["start"] * SR)
        end_samp = min(start_samp + len(v_float), total_samples)
        seg_len = end_samp - start_samp
        # 1.22x presence boost so natural speech sits warmly and cleanly above soundbed
        final_mix[start_samp:end_samp] += v_float[:seg_len] * 1.22

    peak = np.max(np.abs(final_mix))
    if peak > 0:
        target_peak = 0.89
        final_mix = (final_mix / peak) * target_peak

    raw_wav = os.path.join(AUDIO_DIR, "earth_stops_soundtrack_raw.wav")
    final_mp3 = os.path.join(AUDIO_DIR, "earth_stops_soundtrack.mp3")
    wavfile.write(raw_wav, SR, (final_mix * 32767).astype(np.int16))

    cmd = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14:LRA=11:TP=-1.5",
        "-b:a", "192k",
        final_mp3
    ]
    subprocess.run(cmd, check=True)
    print(f"Master Earth Stops natural soundtrack saved to {final_mp3} ({os.path.getsize(final_mp3):,} bytes)")

if __name__ == "__main__":
    asyncio.run(main())
