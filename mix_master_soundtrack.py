import numpy as np
from scipy.io import wavfile
import subprocess
import os

os.makedirs("assets/aarav_bholu/audio", exist_ok=True)
SR = 44100
TOTAL_DUR = 60.0
total_samples = int(SR * TOTAL_DUR)

master = np.zeros((total_samples, 2), dtype=np.float32)

def add_audio(src_path, start_sec, volume=1.0, pan=0.0):
    sr, data = wavfile.read(src_path)
    if data.dtype == np.int16:
        data = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        data = data.astype(np.float32) / 2147483648.0
    if len(data.shape) == 1:
        data = np.column_stack((data, data))
    
    start_sample = int(start_sec * SR)
    end_sample = min(start_sample + len(data), total_samples)
    seg_len = end_sample - start_sample
    if seg_len <= 0:
        return
    
    # Pan: -1 (left) to +1 (right)
    left_gain = volume * (1.0 - max(0.0, pan))
    right_gain = volume * (1.0 + min(0.0, pan))
    
    master[start_sample:end_sample, 0] += data[:seg_len, 0] * left_gain
    master[start_sample:end_sample, 1] += data[:seg_len, 1] * right_gain

# 1. Synthesize Procedural Clock Ticking (0:00 - 0:05)
clock_ticks = np.zeros((int(SR * 6.0), 2), dtype=np.float32)
for t in range(5):
    idx = int((t + 0.5) * SR)
    freq = 1800 if t % 2 == 0 else 1200
    dur = 0.04
    n_samp = int(SR * dur)
    t_arr = np.linspace(0, dur, n_samp)
    env = np.exp(-t_arr * 120)
    pulse = np.sin(2 * np.pi * freq * t_arr) * env * 0.4
    clock_ticks[idx:idx+n_samp, 0] += pulse
    clock_ticks[idx:idx+n_samp, 1] += pulse

# 2. Synthesize Sharp Knocking "Khat-khat-khat!" at 5.2s
knock = np.zeros((int(SR * 2.0), 2), dtype=np.float32)
for k in [0.0, 0.22, 0.44]:
    idx = int(k * SR)
    dur = 0.15
    n_samp = int(SR * dur)
    t_arr = np.linspace(0, dur, n_samp)
    env = np.exp(-t_arr * 40)
    # Wood resonance: 160 Hz + 420 Hz + noise
    pulse = (np.sin(2 * np.pi * 160 * t_arr) * 0.6 + np.sin(2 * np.pi * 420 * t_arr) * 0.3) * env
    noise = np.random.uniform(-0.15, 0.15, n_samp) * np.exp(-t_arr * 80)
    hit = (pulse + noise) * 0.95
    knock[idx:idx+n_samp, 0] += hit
    knock[idx:idx+n_samp, 1] += hit

# 3. Footsteps in hallway (10.0 - 16.0s)
steps = np.zeros((int(SR * 6.0), 2), dtype=np.float32)
for st in [0.8, 1.8, 2.9, 4.0, 5.1]:
    idx = int(st * SR)
    dur = 0.12
    n_samp = int(SR * dur)
    t_arr = np.linspace(0, dur, n_samp)
    env = np.exp(-t_arr * 35)
    f_noise = np.random.uniform(-0.1, 0.1, n_samp) * env * 0.35
    steps[idx:idx+n_samp, 0] += f_noise
    steps[idx:idx+n_samp, 1] += f_noise

# 4. Creaking Door (22.0s)
creak_dur = 2.5
creak_samp = int(SR * creak_dur)
t_creak = np.linspace(0, creak_dur, creak_samp)
creak_env = np.sin(np.pi * t_creak / creak_dur) * 0.35
# FM synthesis for wood/metal creak
creak_wave = np.sin(2 * np.pi * (240 + 60 * np.sin(2 * np.pi * 14 * t_creak)) * t_creak) * creak_env
door_creak = np.column_stack((creak_wave, creak_wave))

# 5. Heartbeat thumps (23.0 - 34.0s)
hb_len = int(SR * 11.0)
heartbeats = np.zeros((hb_len, 2), dtype=np.float32)
for hbt in range(8):
    for offset, ampl in [(0.0, 0.6), (0.24, 0.4)]:
        idx = int((hbt * 1.3 + offset) * SR)
        if idx + int(SR * 0.3) < hb_len:
            dur = 0.25
            n_samp = int(SR * dur)
            t_arr = np.linspace(0, dur, n_samp)
            env = np.exp(-t_arr * 18)
            pulse = np.sin(2 * np.pi * 55 * t_arr) * env * ampl
            heartbeats[idx:idx+n_samp, 0] += pulse
            heartbeats[idx:idx+n_samp, 1] += pulse

# 6. Flashlight Click + Cartoon POP (35.0s)
pop_dur = 0.4
pop_samp = int(SR * pop_dur)
t_pop = np.linspace(0, pop_dur, pop_samp)
pop_pitch = np.linspace(300, 950, pop_samp) # rising cartoon pop
pop_env = np.exp(-t_pop * 18)
pop_wave = np.sin(2 * np.pi * pop_pitch * t_pop) * pop_env * 0.7
pop_sfx = np.column_stack((pop_wave, pop_wave))

# 7. Low Horror Suspense Drone (0.0 - 47.0s)
drone_len = int(SR * 48.0)
t_drone = np.linspace(0, 48.0, drone_len)
drone_env = np.ones(drone_len, dtype=np.float32)
drone_env[-int(SR * 3.0):] = np.linspace(1.0, 0.0, int(SR * 3.0)) # fade out at 45-48s
drone_wave = (
    np.sin(2 * np.pi * 48 * t_drone) * 0.18 +
    np.sin(2 * np.pi * 72 * t_drone) * 0.12 +
    np.sin(2 * np.pi * 114 * t_drone + np.sin(2 * np.pi * 0.2 * t_drone)) * 0.08
) * drone_env
horror_drone = np.column_stack((drone_wave, drone_wave))

# 8. Cheerful Warm Ambient Bed (47.0 - 60.0s)
happy_len = int(SR * 13.0)
t_happy = np.linspace(0, 13.0, happy_len)
happy_env = np.ones(happy_len, dtype=np.float32)
happy_env[:int(SR * 1.5)] = np.linspace(0.0, 1.0, int(SR * 1.5)) # fade in
happy_env[-int(SR * 1.5):] = np.linspace(1.0, 0.0, int(SR * 1.5)) # fade out
# Warm musical chords (C major / F major arpeggios: C4=261.6, E4=329.6, G4=392.0, A4=440.0)
happy_music = np.zeros((happy_len, 2), dtype=np.float32)
chords = [261.63, 329.63, 392.00, 523.25, 440.00, 329.63]
for idx, freq in enumerate(chords):
    t_c = t_happy - (idx * 1.8)
    mask = (t_c >= 0) & (t_c < 4.0)
    chord_env = np.zeros_like(t_happy)
    chord_env[mask] = np.sin(np.pi * t_c[mask] / 4.0) * 0.18
    tone = np.sin(2 * np.pi * freq * t_happy) * chord_env
    happy_music[:, 0] += tone
    happy_music[:, 1] += tone

# Save SFX to disk
wavfile.write("assets/aarav_bholu/audio/clock_ticks.wav", SR, (clock_ticks * 32767).astype(np.int16))
wavfile.write("assets/aarav_bholu/audio/knock.wav", SR, (knock * 32767).astype(np.int16))
wavfile.write("assets/aarav_bholu/audio/steps.wav", SR, (steps * 32767).astype(np.int16))
wavfile.write("assets/aarav_bholu/audio/door_creak.wav", SR, (door_creak * 32767).astype(np.int16))
wavfile.write("assets/aarav_bholu/audio/heartbeats.wav", SR, (heartbeats * 32767).astype(np.int16))
wavfile.write("assets/aarav_bholu/audio/pop_sfx.wav", SR, (pop_sfx * 32767).astype(np.int16))
wavfile.write("assets/aarav_bholu/audio/horror_drone.wav", SR, (horror_drone * 32767).astype(np.int16))
wavfile.write("assets/aarav_bholu/audio/happy_music.wav", SR, (happy_music * 32767).astype(np.int16))

# Now Assemble the Master Track:
# Drone & Ambience
add_audio("assets/aarav_bholu/audio/horror_drone.wav", 0.0, volume=0.55)
add_audio("assets/aarav_bholu/audio/clock_ticks.wav", 0.0, volume=0.45)
add_audio("assets/aarav_bholu/audio/knock.wav", 5.2, volume=0.95)
add_audio("assets/aarav_bholu/audio/steps.wav", 10.2, volume=0.40)
add_audio("assets/aarav_bholu/audio/door_creak.wav", 22.2, volume=0.60)
add_audio("assets/aarav_bholu/audio/heartbeats.wav", 23.5, volume=0.65)
add_audio("assets/aarav_bholu/audio/pop_sfx.wav", 35.8, volume=0.85)
add_audio("assets/aarav_bholu/audio/happy_music.wav", 47.0, volume=0.70)

# Voiceovers (centered, clean, clear dialogue)
# 1. Narrator 1: 0:00 - 0:10 (starts at 0.6s)
add_audio("assets/aarav_bholu/audio/narrator_1.wav", 0.6, volume=1.0)
# 2. Aarav 1: 0:10 - 0:16 (starts at 10.8s)
add_audio("assets/aarav_bholu/audio/aarav_1.wav", 10.8, volume=1.05)
# 3. Narrator 2: 0:16 - 0:22 (starts at 16.2s)
add_audio("assets/aarav_bholu/audio/narrator_2.wav", 16.2, volume=1.0)
# 4. Narrator 3: 0:22 - 0:35 (starts at 25.0s, giving room for door creak + heartbeat suspense)
add_audio("assets/aarav_bholu/audio/narrator_3.wav", 25.0, volume=1.0)
# 5. Bholu 1: 0:35 - 0:48 (starts at 36.5s, right after pop)
add_audio("assets/aarav_bholu/audio/bholu_1.wav", 36.5, volume=1.1)
# 6. Aarav 2: 0:48 - 1:00 (starts at 48.5s)
add_audio("assets/aarav_bholu/audio/aarav_2.wav", 48.5, volume=1.05)
# 7. Narrator 4: (starts at 54.0s)
add_audio("assets/aarav_bholu/audio/narrator_4.wav", 54.0, volume=1.0)

# Peak normalize to -1.0 dBFS
max_peak = np.max(np.abs(master))
if max_peak > 0:
    target_peak = 10.0 ** (-1.0 / 20.0) # approx 0.891
    master = master * (target_peak / max_peak)

raw_wav = "assets/aarav_bholu/audio/aarav_bholu_raw_master.wav"
wavfile.write(raw_wav, SR, (master * 32767).astype(np.int16))

# Apply EBU R128 (-14 LUFS) broadcast loudness normalization via FFmpeg loudnorm filter
final_mp3 = "assets/aarav_bholu/audio/aarav_bholu_soundtrack.mp3"
final_wav = "assets/aarav_bholu/audio/aarav_bholu_soundtrack.wav"

cmd_norm = [
    "ffmpeg", "-y", "-i", raw_wav,
    "-af", "loudnorm=I=-14:LRA=7:TP=-1.5",
    "-ar", "44100", "-b:a", "256k",
    final_mp3
]
subprocess.run(cmd_norm, check=True)

cmd_wav = [
    "ffmpeg", "-y", "-i", final_mp3,
    "-ar", "44100", "-ac", "2",
    final_wav
]
subprocess.run(cmd_wav, check=True)

print("Master soundtrack generated successfully!")
print(f"Output MP3: {final_mp3} ({os.path.getsize(final_mp3)} bytes)")
print(f"Output WAV: {final_wav} ({os.path.getsize(final_wav)} bytes)")
