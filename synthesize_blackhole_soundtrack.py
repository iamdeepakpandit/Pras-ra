import os
import asyncio
import numpy as np
from scipy.io import wavfile
import subprocess
import edge_tts

AUDIO_DIR = "assets/blackhole/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 44100
TOTAL_DUR = 48.0
total_samples = int(SR * TOTAL_DUR)

VOICE = "en-US-BrianNeural"

scenes = [
    {
        "id": "scene_1",
        "start": 0.5,
        "text": "What would actually happen if you fell into a supermassive black hole? As your ship gets pulled in, you see its fiery accretion disk warping space and light into a glowing halo!"
    },
    {
        "id": "scene_2",
        "start": 9.5,
        "text": "First, extreme gravity warps time itself! To anyone watching you from Earth, your ship would appear to slow down, freeze at the edge, and fade into a red ghostly shadow!"
    },
    {
        "id": "scene_3",
        "start": 19.5,
        "text": "Next, you cross the Event Horizon — the cosmic point of no return! The entire outside universe compresses into a tiny ring of light behind you. Not even light can escape!"
    },
    {
        "id": "scene_4",
        "start": 29.5,
        "text": "Then comes spaghettification! The gravitational pull on your feet is millions of times stronger than on your head, stretching your ship and your body into a razor-thin string of atoms!"
    },
    {
        "id": "scene_5",
        "start": 39.5,
        "text": "Finally, you plunge into the Singularity — infinite density where space and time swap roles and physics breaks down! You become part of the black hole forever!"
    }
]

async def synth_voices():
    print("Synthesizing Black Hole voiceovers...")
    for s in scenes:
        out_mp3 = os.path.join(AUDIO_DIR, f"{s['id']}.mp3")
        out_wav = os.path.join(AUDIO_DIR, f"{s['id']}.wav")
        comm = edge_tts.Communicate(s["text"], VOICE, rate="+6%", pitch="+0Hz")
        await comm.save(out_mp3)
        cmd = ["ffmpeg", "-y", "-i", out_mp3, "-ar", "44100", "-ac", "2", out_wav]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sr, data = wavfile.read(out_wav)
        dur = len(data) / sr
        print(f"  {s['id']}: duration = {dur:.2f}s (starts at {s['start']}s)")

def build_sound_design():
    print("Synthesizing cinematic black hole sound design...")
    master = np.zeros((total_samples, 2), dtype=np.float32)

    def add_sound(data, start_sec, volume=1.0):
        if len(data.shape) == 1:
            data = np.column_stack((data, data))
        start_samp = int(start_sec * SR)
        end_samp = min(start_samp + len(data), total_samples)
        seg_len = end_samp - start_samp
        if seg_len > 0:
            master[start_samp:end_samp] += data[:seg_len] * volume

    # 1. Continuous Sub-Bass Gravitational Drone (Entire 48s)
    t_all = np.linspace(0, TOTAL_DUR, total_samples)
    drone = (np.sin(2 * np.pi * 36 * t_all) * 0.18 + np.sin(2 * np.pi * 54 * t_all) * 0.12) * (1.0 + 0.15 * np.sin(2 * np.pi * 0.25 * t_all))
    add_sound(drone, 0.0, volume=0.5)

    # 2. Scene 1 (0 - 9s): Cosmic accretion disk hum & celestial twinkle
    t_swirl = np.linspace(0, 9.0, int(SR * 9.0))
    swirl = (np.sin(2 * np.pi * 120 * t_swirl) * 0.1 + np.sin(2 * np.pi * 240 * t_swirl) * 0.05) * (1.0 + 0.3 * np.sin(2 * np.pi * 2 * t_swirl))
    add_sound(swirl, 0.0, volume=0.4)

    t_ding = np.linspace(0, 1.2, int(SR * 1.2))
    chime = (np.sin(2 * np.pi * 1568 * t_ding) + np.sin(2 * np.pi * 2093 * t_ding)) * np.exp(-t_ding * 4) * 0.3
    add_sound(chime, 0.5, volume=0.5)

    # 3. Scene 2 (9 - 19s): Time dilation slowing clock ticks & ship alarm
    # Clock ticks slowing down
    tick_times = [10.0, 11.0, 12.2, 13.6, 15.2, 17.0]
    for tt in tick_times:
        t_tick = np.linspace(0, 0.08, int(SR * 0.08))
        tick = np.sin(2 * np.pi * 1100 * t_tick) * np.exp(-t_tick * 60) * 0.4
        add_sound(tick, tt, volume=0.6)

    # Glitch beep
    t_beep = np.linspace(0, 0.3, int(SR * 0.3))
    beep = (np.sin(2 * np.pi * 880 * t_beep) * 0.3) * np.exp(-t_beep * 5)
    add_sound(beep, 14.5, volume=0.55)
    add_sound(beep, 16.0, volume=0.55)

    # 4. Scene 3 (19 - 29s): Event horizon crossing vortex & shockwave
    t_vortex = np.linspace(0, 5.0, int(SR * 5.0))
    f_vortex = np.linspace(350, 60, len(t_vortex))
    vortex = np.sin(2 * np.pi * f_vortex * t_vortex) * (0.8 + 0.2 * np.sin(2 * np.pi * 10 * t_vortex)) * 0.35
    add_sound(vortex, 19.5, volume=0.65)

    # Horizon crossing boom at 21.0s
    t_boom = np.linspace(0, 2.5, int(SR * 2.5))
    boom = (np.sin(2 * np.pi * 42 * t_boom) + np.sin(2 * np.pi * 28 * t_boom)) * np.exp(-t_boom * 1.5) * 0.6
    add_sound(boom, 21.0, volume=0.8)

    # 5. Scene 4 (29 - 39s): Spaghettification tension stretch & metal groan
    t_stretch = np.linspace(0, 6.0, int(SR * 6.0))
    f_stretch = np.linspace(120, 1600, len(t_stretch))
    stretch_sound = np.sin(2 * np.pi * f_stretch * t_stretch) * np.linspace(0.1, 0.4, len(t_stretch)) * 0.35
    add_sound(stretch_sound, 29.5, volume=0.55)

    # Hull stress creaks at 31.0s and 35.0s
    for crk_t in [31.0, 35.0]:
        t_crk = np.linspace(0, 1.0, int(SR * 1.0))
        crk = (np.sin(2 * np.pi * 260 * t_crk) * np.sin(2 * np.pi * 18 * t_crk)) * np.exp(-t_crk * 2) * 0.4
        add_sound(crk, crk_t, volume=0.65)

    # 6. Scene 5 (39 - 48s): Singularity implosion & celestial resolution
    t_imp = np.linspace(0, 3.0, int(SR * 3.0))
    implosion = (np.sin(2 * np.pi * 30 * t_imp) * 0.5) * np.exp(-t_imp * 0.8)
    add_sound(implosion, 39.5, volume=0.85)

    # Cosmic resolution shimmer (43 - 48s)
    t_res = np.linspace(0, 5.0, int(SR * 5.0))
    res_bell = (np.sin(2 * np.pi * 523.25 * t_res) + np.sin(2 * np.pi * 659.25 * t_res) + np.sin(2 * np.pi * 783.99 * t_res)) * np.exp(-t_res * 0.6) * 0.25
    add_sound(res_bell, 42.5, volume=0.6)

    return master

async def main():
    await synth_voices()
    sfx = build_sound_design()

    print("Mixing speech with cinematic sound design...")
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

    raw_wav = os.path.join(AUDIO_DIR, "blackhole_soundtrack_raw.wav")
    final_mp3 = os.path.join(AUDIO_DIR, "blackhole_soundtrack.mp3")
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
