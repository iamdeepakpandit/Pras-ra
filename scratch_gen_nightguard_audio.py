import os, asyncio, subprocess, wave, numpy as np
import edge_tts

VOICE = 'en-US-BrianNeural'
VO_DIR = 'assets/voice_nightguard'
AUDIO_DIR = 'openfilm_nightguard/assets/audio'

os.makedirs(VO_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

shots = [
    (1, 6.0, "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.", "+10%"),
    (2, 5.0, "Are you sure nobody else has a key to the East Wing?", "+5%"),
    (3, 10.0, "I was standing ten feet from the double glass doors of Sector 4. Dust motes floating in the beam. Dead silent.", "+10%"),
    (4, 7.0, "I pressed my mic button. Positive, man. All exits are deadbolted from the inside. Why?", "+10%"),
    (5, 6.0, "Over the radio, I heard Marcus's chair scrape backward in the control room. When he spoke again, his voice was shaking.", "+12%"),
    (6, 11.0, "Because I'm looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face.", "+8%"),
    (7, 13.0, "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023...", "+8%"),
    (8, 12.0, "Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties.", "+10%"),
    (9, 12.0, "The pay was decent, and the job was simple: sit at the front desk from 10:00 PM to 6:00 AM, check the perimeter doors every two hours, and keep vandals out.", "+12%"),
    (10, 13.0, "On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years.", "+10%"),
    (11, 11.0, "Instead, Walt stood on the concrete steps, took the keyring from my hand, and pulled the door shut from the outside.", "+10%"),
    (12, 12.0, "I stared at him through the glass. You're not coming in? Walt glanced past my shoulder down the dimly lit lobby. I don't go inside until the morning clerical crew arrives at seven.", "+12%"),
    (13, 10.0, "Walt didn't smile. He just looked at me and said: Do your rounds fast, keep your radio on, and if you ever hear footsteps on the fourth floor... don't go up to check.", "+10%"),
    (14, 7.0, "Then he walked back to his sedan, turned on his headlights, and sat there watching the front doors.", "+10%")
]

async def gen_all_voices():
    tasks = []
    for num, dur, text, rate in shots:
        path = os.path.join(VO_DIR, f"shot{num}.mp3")
        comm = edge_tts.Communicate(text, VOICE, rate=rate)
        tasks.append(comm.save(path))
    await asyncio.gather(*tasks)

asyncio.run(gen_all_voices())
print("All 14 voiceover clips generated successfully.")

# Synthesize True-Crime Cinematic Sound Design (135.0s)
sr = 44100
total_dur = 135.0
total_samples = int(total_dur * sr)
t = np.linspace(0, total_dur, total_samples, endpoint=False)

track = np.zeros(total_samples, dtype=np.float32)

# 1. Fluorescent ballast buzz (60 Hz + harmonics) throughout facility
ballast = 0.04 * np.sin(2 * np.pi * 60.0 * t) + 0.02 * np.sin(2 * np.pi * 120.0 * t)
track += ballast

# 2. Cold Open Tension Drone (0:00 - 0:45)
t_cold = t[t < 45.0]
n_cold = len(t_cold)
drone_cold = 0.25 * np.sin(2 * np.pi * 48.0 * t_cold) + 0.12 * np.sin(2 * np.pi * 96.0 * t_cold)
# Swell to peak at 0:44 then cut to zero
swell = np.ones(n_cold)
swell_start = int(34.0 * sr)
swell[swell_start:] = 1.0 + 1.2 * np.linspace(0, 1, n_cold - swell_start)
track[:n_cold] += drone_cold * swell

# Sharp Radio Squelch at 0.5s and 21.0s
for sq_t in [0.5, 21.0]:
    sq_idx = int(sq_t * sr)
    sq_dur = 0.25
    sq_samples = int(sq_dur * sr)
    noise = np.random.normal(0, 0.35, sq_samples)
    track[sq_idx:sq_idx + sq_samples] += noise

# Loud Chair Scrape at 28.2s
cs_idx = int(28.2 * sr)
cs_dur = 0.8
cs_samples = int(cs_dur * sr)
t_cs = np.linspace(0, cs_dur, cs_samples, endpoint=False)
scrape = 0.40 * np.sin(2 * np.pi * (160 + 80 * np.sin(t_cs * 30)) * t_cs) * np.exp(-t_cs * 2.0)
scrape += np.random.normal(0, 0.25, cs_samples) * np.exp(-t_cs * 3.0)
track[cs_idx:cs_idx + cs_samples] += scrape

# Hard silence at 44.8s - 45.0s
track[int(44.8 * sr):int(45.0 * sr)] = 0.0

# 3. Act I Minimalist Piano & Ambient Wind (0:45 - 2:15)
t_act1 = t[t >= 45.0] - 45.0
n_act1 = len(t_act1)
act1_idx = int(45.0 * sr)

# Low autumn wind pad
wind = np.random.normal(0, 0.035, n_act1)
# Dark drone in C minor (65.4 Hz C2, 77.8 Hz Eb2)
drone_act1 = 0.18 * np.sin(2 * np.pi * 65.4 * t_act1) + 0.10 * np.sin(2 * np.pi * 77.8 * t_act1)
track[act1_idx:] += drone_act1 + wind

# Minimalist slow piano notes (C3 130.8Hz, G2 98Hz, Eb3 155.6Hz) at 50s, 65s, 80s, 95s, 110s, 125s
piano_cues = [5.0, 20.0, 35.0, 50.0, 65.0, 80.0] # relative to 45s
for cue_t in piano_cues:
    p_idx = act1_idx + int(cue_t * sr)
    p_dur = 3.5
    p_samples = int(p_dur * sr)
    if p_idx + p_samples <= total_samples:
        t_p = np.linspace(0, p_dur, p_samples, endpoint=False)
        piano_chord = (0.28 * np.sin(2 * np.pi * 130.8 * t_p) + 
                       0.18 * np.sin(2 * np.pi * 155.6 * t_p) + 
                       0.15 * np.sin(2 * np.pi * 196.0 * t_p)) * np.exp(-t_p * 1.2)
        track[p_idx:p_idx + p_samples] += piano_chord

# Metallic deadbolt thud at 78.0s (Shot 9 end) and 105.0s (Shot 11)
for bolt_t in [78.0, 105.0]:
    b_idx = int(bolt_t * sr)
    b_dur = 0.4
    b_samples = int(b_dur * sr)
    t_b = np.linspace(0, b_dur, b_samples, endpoint=False)
    thud = 0.50 * np.sin(2 * np.pi * 75.0 * t_b) * np.exp(-t_b * 12.0)
    thud += np.random.normal(0, 0.20, b_samples) * np.exp(-t_b * 15.0)
    track[b_idx:b_idx + b_samples] += thud

# Car ignition & idle hum at 128.0s (Shot 14)
car_idx = int(128.0 * sr)
car_dur = 7.0
car_samples = min(int(car_dur * sr), total_samples - car_idx)
t_car = np.linspace(0, car_dur, car_samples, endpoint=False)
car_hum = 0.22 * np.sin(2 * np.pi * 38.0 * t_car) * (1.0 + 0.15 * np.sin(2 * np.pi * 14.0 * t_car))
track[car_idx:car_idx + car_samples] += car_hum

# Normalize audio bed
peak = np.max(np.abs(track)) + 1e-6
track = (track / peak) * 0.65

wav_bed_path = os.path.join(AUDIO_DIR, 'nightguard_bed.wav')
int_samples = (track * 32767).astype(np.int16)
with wave.open(wav_bed_path, 'wb') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    wf.writeframes(int_samples.tobytes())
print(f"Synthesized bed to {wav_bed_path}")

# Mix master soundtrack using FFmpeg with voiceover synchronization
out_mp3 = os.path.join(AUDIO_DIR, 'nightguard_soundtrack.mp3')
cmd_inputs = ['ffmpeg', '-y', '-i', wav_bed_path]
filter_parts = []
mix_inputs = ['[0:a]']

# Calculate start time for each shot
cum_t = 0.0
for i, (num, dur, text, rate) in enumerate(shots):
    vo_file = os.path.join(VO_DIR, f"shot{num}.mp3")
    cmd_inputs.extend(['-i', vo_file])
    delay_ms = int((cum_t + 0.3) * 1000)
    in_idx = i + 1
    # Specific volume tuning
    vol = "1.35"
    filter_parts.append(f"[{in_idx}:a]adelay={delay_ms}|{delay_ms},volume={vol}[v{in_idx}];")
    mix_inputs.append(f"[v{in_idx}]")
    cum_t += dur

filter_complex = "".join(filter_parts) + "".join(mix_inputs) + f"amix=inputs={len(mix_inputs)}:duration=first:dropout_transition=0[out]"

cmd = cmd_inputs + [
    '-filter_complex', filter_complex,
    '-map', '[out]',
    '-t', str(total_dur),
    '-c:a', 'libmp3lame', '-b:a', '256k',
    out_mp3
]
subprocess.run(cmd, check=True)
print(f"Master soundtrack generated: {out_mp3}")
