import os, asyncio, subprocess, wave, numpy as np
import edge_tts

VOICE = 'en-US-BrianNeural'
VO_DIR = 'assets/voice_nightguard_deep'
AUDIO_DIR = 'openfilm_nightguard_map/assets/audio'

os.makedirs(VO_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

shots = [
    (1, 6.0, "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.", "+2%"),
    (2, 5.0, "Are you sure nobody else has a key to the East Wing?", "-2%"),
    (3, 10.0, "I was standing ten feet from the double glass doors of Sector 4. Dust motes floating in the beam. Dead silent.", "+2%"),
    (4, 7.0, "I pressed my mic button. Positive, man. All exits are deadbolted from the inside. Why?", "+2%"),
    (5, 6.0, "Over the radio, I heard Marcus's chair scrape backward in the control room. When he spoke again, his voice was shaking.", "+5%"),
    (6, 11.0, "Because I'm looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face.", "+0%"),
    (7, 13.0, "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023...", "+0%"),
    (8, 12.0, "Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties.", "+2%"),
    (9, 12.0, "The pay was decent, and the job was simple: sit at the front desk from 10:00 PM to 6:00 AM, check the perimeter doors every two hours, and keep vandals out.", "+4%"),
    (10, 13.0, "On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years.", "+2%"),
    (11, 11.0, "Instead, Walt stood on the concrete steps, took the keyring from my hand, and pulled the door shut from the outside.", "+2%"),
    (12, 12.0, "I stared at him through the glass. You're not coming in? Walt glanced past my shoulder down the dimly lit lobby. I don't go inside until the morning clerical crew arrives at seven.", "+4%"),
    (13, 10.0, "Walt didn't smile. He just looked at me and said: Do your rounds fast, keep your radio on, and if you ever hear footsteps on the fourth floor... don't go up to check.", "+2%"),
    (14, 7.0, "Then he walked back to his sedan, turned on his headlights, and sat there watching the front doors.", "+2%")
]

async def gen_all_deep_voices():
    tasks = []
    for num, dur, text, rate in shots:
        path = os.path.join(VO_DIR, f"shot{num}.mp3")
        # Deeper pitch (-8Hz) for resonant true-crime gravitas
        comm = edge_tts.Communicate(text, VOICE, rate=rate, pitch="-8Hz")
        tasks.append(comm.save(path))
    await asyncio.gather(*tasks)

asyncio.run(gen_all_deep_voices())
print("All 14 deep voiceover clips generated successfully.")

# Synthesize Layered Cinematic Audio Bed & SFX Foley (135.0s)
sr = 44100
total_dur = 135.0
total_samples = int(total_dur * sr)
t = np.linspace(0, total_dur, total_samples, endpoint=False)

track = np.zeros(total_samples, dtype=np.float32)

# 1. Atmospheric Fluorescent Hum & Facility Airflow
hum = 0.035 * np.sin(2 * np.pi * 60.0 * t) + 0.015 * np.sin(2 * np.pi * 120.0 * t)
airflow = np.random.normal(0, 0.018, total_samples)
track += hum + airflow

# 2. Cold Open Sub-Bass Tension (0:00 - 0:45)
t_cold = t[t < 45.0]
n_cold = len(t_cold)
drone_cold = 0.28 * np.sin(2 * np.pi * 44.0 * t_cold) + 0.14 * np.sin(2 * np.pi * 88.0 * t_cold)
track[:n_cold] += drone_cold

# 3. Specific Foley Sound Effects:
# Radio Squelch at 0.3s and 21.2s
for sq_t in [0.3, 21.2]:
    sq_idx = int(sq_t * sr)
    sq_dur = 0.22
    sq_samples = int(sq_dur * sr)
    track[sq_idx:sq_idx + sq_samples] += np.random.normal(0, 0.40, sq_samples)

# Concrete Footsteps at 11.5s, 13.0s, 14.5s, 16.0s
for step_t in [11.5, 13.0, 14.5, 16.0]:
    st_idx = int(step_t * sr)
    dur = 0.18
    samples = int(dur * sr)
    t_step = np.linspace(0, dur, samples, endpoint=False)
    footstep = 0.35 * np.sin(2 * np.pi * 70.0 * t_step) * np.exp(-t_step * 25.0)
    footstep += np.random.normal(0, 0.15, samples) * np.exp(-t_step * 30.0)
    track[st_idx:st_idx + samples] += footstep

# Plastic mic click at 21.0s
mc_idx = int(21.0 * sr)
mc_dur = 0.08
mc_samples = int(mc_dur * sr)
t_mc = np.linspace(0, mc_dur, mc_samples, endpoint=False)
track[mc_idx:mc_idx + mc_samples] += 0.45 * np.sin(2 * np.pi * 800.0 * t_mc) * np.exp(-t_mc * 50.0)

# Violent Chair Scrape at 28.2s
cs_idx = int(28.2 * sr)
cs_dur = 0.95
cs_samples = int(cs_dur * sr)
t_cs = np.linspace(0, cs_dur, cs_samples, endpoint=False)
scrape = 0.45 * np.sin(2 * np.pi * (180 + 90 * np.sin(t_cs * 28)) * t_cs) * np.exp(-t_cs * 1.8)
scrape += np.random.normal(0, 0.30, cs_samples) * np.exp(-t_cs * 2.5)
track[cs_idx:cs_idx + cs_samples] += scrape

# Chilling Heartbeat Pulses during Camera 4 Reveal (34.5s, 36.5s, 38.5s, 40.5s, 42.5s)
for hb_t in [34.5, 36.5, 38.5, 40.5, 42.5]:
    hb_idx = int(hb_t * sr)
    dur = 0.35
    samples = int(dur * sr)
    t_hb = np.linspace(0, dur, samples, endpoint=False)
    # Double-beat (lub-dub)
    beat1 = 0.60 * np.sin(2 * np.pi * 42.0 * t_hb) * np.exp(-t_hb * 18.0)
    beat2 = 0.40 * np.sin(2 * np.pi * 38.0 * (t_hb - 0.12)) * np.exp(-np.maximum(0, t_hb - 0.12) * 20.0) * (t_hb > 0.12)
    track[hb_idx:hb_idx + samples] += (beat1 + beat2)

# Hard Silence snap at 44.7s - 45.0s
track[int(44.7 * sr):int(45.0 * sr)] = 0.0

# 4. Act I Atmosphere (45.0s - 135.0s)
act1_idx = int(45.0 * sr)
n_act1 = total_samples - act1_idx
t_act1 = t[act1_idx:] - 45.0

# Autumn wind & low C-minor cello drone
wind = np.random.normal(0, 0.03, n_act1)
cello = 0.20 * np.sin(2 * np.pi * 65.4 * t_act1) + 0.12 * np.sin(2 * np.pi * 77.8 * t_act1)
track[act1_idx:] += cello + wind

# Minimalist Piano Chords at 50s, 64s, 78s, 92s, 108s, 122s
piano_cues = [5.0, 19.0, 33.0, 47.0, 63.0, 77.0]
for cue_t in piano_cues:
    p_idx = act1_idx + int(cue_t * sr)
    p_dur = 3.8
    p_samples = int(p_dur * sr)
    if p_idx + p_samples <= total_samples:
        t_p = np.linspace(0, p_dur, p_samples, endpoint=False)
        chord = (0.28 * np.sin(2 * np.pi * 130.8 * t_p) + 
                 0.18 * np.sin(2 * np.pi * 155.6 * t_p) + 
                 0.14 * np.sin(2 * np.pi * 196.0 * t_p)) * np.exp(-t_p * 1.1)
        track[p_idx:p_idx + p_samples] += chord

# Heavy Deadbolt Clunk at 78.5s
db_idx = int(78.5 * sr)
db_dur = 0.4
db_samples = int(db_dur * sr)
t_db = np.linspace(0, db_dur, db_samples, endpoint=False)
track[db_idx:db_idx + db_samples] += 0.55 * np.sin(2 * np.pi * 80.0 * t_db) * np.exp(-t_db * 14.0)

# Keys Jingling at 96.0s
kj_idx = int(96.0 * sr)
kj_dur = 0.6
kj_samples = int(kj_dur * sr)
t_kj = np.linspace(0, kj_dur, kj_samples, endpoint=False)
for k_freq in [2400, 3100, 3800, 4500]:
    track[kj_idx:kj_idx + kj_samples] += 0.08 * np.sin(2 * np.pi * k_freq * t_kj) * np.exp(-t_kj * 12.0)

# Heavy Door Slam at 104.5s
ds_idx = int(104.5 * sr)
ds_dur = 0.7
ds_samples = int(ds_dur * sr)
t_ds = np.linspace(0, ds_dur, ds_samples, endpoint=False)
track[ds_idx:ds_idx + ds_samples] += 0.60 * np.sin(2 * np.pi * 55.0 * t_ds) * np.exp(-t_ds * 10.0)

# Car ignition & engine idle at 128.5s
car_idx = int(128.5 * sr)
car_dur = total_samples - car_idx
t_car = np.linspace(0, car_dur / sr, car_dur, endpoint=False)
car_engine = 0.25 * np.sin(2 * np.pi * 36.0 * t_car) * (1.0 + 0.18 * np.sin(2 * np.pi * 12.0 * t_car))
track[car_idx:] += car_engine

# Normalize Bed
peak = np.max(np.abs(track)) + 1e-6
track = (track / peak) * 0.68

wav_bed_path = os.path.join(AUDIO_DIR, 'nightguard_deep_bed.wav')
int_samples = (track * 32767).astype(np.int16)
with wave.open(wav_bed_path, 'wb') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    wf.writeframes(int_samples.tobytes())
print(f"Synthesized rich bed & SFX to {wav_bed_path}")

# Mix Master Audio with Rich Vocal Bass & Treble Enhancement
out_mp3 = os.path.join(AUDIO_DIR, 'nightguard_deep_soundtrack.mp3')
cmd_inputs = ['ffmpeg', '-y', '-i', wav_bed_path]
filter_parts = []
mix_inputs = ['[0:a]']

cum_t = 0.0
for i, (num, dur, text, rate) in enumerate(shots):
    vo_file = os.path.join(VO_DIR, f"shot{num}.mp3")
    cmd_inputs.extend(['-i', vo_file])
    delay_ms = int((cum_t + 0.25) * 1000)
    in_idx = i + 1
    # Bass warmth + vocal presence filter
    filter_parts.append(
        f"[{in_idx}:a]adelay={delay_ms}|{delay_ms},volume=1.45,"
        f"bass=g=5:f=120,treble=g=2:f=3200[v{in_idx}];"
    )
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
print(f"Master deep soundtrack generated: {out_mp3}")
