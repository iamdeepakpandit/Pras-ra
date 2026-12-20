import os, asyncio, math, wave, struct, subprocess
import edge_tts

async def synthesize_voices():
    os.makedirs("assets/part2_audio", exist_ok=True)
    # Voices:
    # Narrator: en-US-BrianNeural (deep pitch -6Hz)
    # Walt: en-US-GuyNeural (older, weathered -4Hz)
    lines = [
        # Clip 2A (0:00 - 0:18)
        ("2a_narrator.mp3", "Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties. The pay was decent, and the job was simple: sit at the front desk from 10:00 PM to 6:00 AM, check the perimeter doors every two hours, and keep vandals out.", "en-US-BrianNeural", "-6Hz", "-2%"),
        
        # Clip 2B (0:18 - 0:35)
        ("2b_narrator.mp3", "On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years. I walked out to the front entrance, unlocked the deadbolt, and held the heavy metal door open for him, expecting him to step inside and grab the logbook. Instead, Walt stood on the concrete steps, took the keyring from my hand, and pulled the door shut from the outside.", "en-US-BrianNeural", "-6Hz", "-1%"),
        
        # Clip 2C (0:35 - 0:48)
        ("2c_n1.mp3", "I stared at him through the glass.", "en-US-BrianNeural", "-6Hz", "-2%"),
        ("2c_dlg.mp3", "You're not coming in?", "en-US-BrianNeural", "-6Hz", "+0%"),
        ("2c_n2.mp3", "Walt glanced past my shoulder down the dimly lit lobby.", "en-US-BrianNeural", "-6Hz", "-2%"),
        ("2c_walt.mp3", "I don't go inside until the morning clerical crew arrives at seven. I wait in my car.", "en-US-GuyNeural", "-4Hz", "-3%"),
        
        # Clip 2D (0:48 - 1:00)
        ("2d_n1.mp3", "I laughed, thinking he was messing with the new guy.", "en-US-BrianNeural", "-6Hz", "-2%"),
        ("2d_dlg.mp3", "Right. What, is the coffee that bad?", "en-US-BrianNeural", "-6Hz", "+0%"),
        ("2d_n2.mp3", "Walt didn't smile. He just looked at me and said—", "en-US-BrianNeural", "-6Hz", "-2%"),
        ("2d_walt.mp3", "Do your rounds fast, keep your radio on, and if you ever hear footsteps on the fourth floor... don't go up to check.", "en-US-GuyNeural", "-4Hz", "-4%"),
        ("2d_n3.mp3", "Then he walked back to his sedan, turned on his headlights, and sat there watching the front doors.", "en-US-BrianNeural", "-6Hz", "-2%")
    ]
    for filename, text, voice, pitch, rate in lines:
        out_p = os.path.join("assets/part2_audio", filename)
        comm = edge_tts.Communicate(text=text, voice=voice, pitch=pitch, rate=rate)
        await comm.save(out_p)
        print(f"Generated {out_p}")

def create_part2_foley(path, duration=60.0, sample_rate=48000):
    num_samples = int(duration * sample_rate)
    samples = [0.0] * num_samples

    for i in range(num_samples):
        t = i / sample_rate
        val = 0.0

        # Background ambient pad (C minor moody pad throughout)
        val += 0.08 * math.sin(2 * math.pi * 65.4 * t)
        val += 0.05 * math.sin(2 * math.pi * 98.0 * t)
        val += 0.04 * math.sin(2 * math.pi * 130.8 * t)

        # Subtle distant wind howl
        wind_mod = 0.03 * (math.sin(t * 0.4) + math.sin(t * 0.9))
        val += wind_mod * math.sin(2 * math.pi * 180 * t)

        # Minimalist piano motif during Clip 2A (0 - 18s)
        piano_times = [1.0, 5.0, 9.5, 14.0]
        notes = [261.63, 311.13, 392.00, 311.13]
        for pt, freq in zip(piano_times, notes):
            if t >= pt and (t - pt) < 3.5:
                dt = t - pt
                val += 0.12 * math.sin(2 * math.pi * freq * dt) * math.exp(-dt * 1.5)

        # Metallic deadbolt unlocking at ~25.5s
        if 25.5 <= t <= 26.2:
            dt = t - 25.5
            val += 0.28 * math.sin(2 * math.pi * 320 * dt) * math.exp(-dt * 6.0)

        # Keys jingling at ~26.8s and ~31.0s
        for kt in [26.8, 31.2]:
            if kt <= t <= kt + 0.6:
                dt = t - kt
                val += 0.18 * (math.sin(2 * math.pi * 2400 * dt) + math.sin(2 * math.pi * 3100 * dt)) * math.exp(-dt * 5.0)

        # Heavy door latch / thud shut at ~32.8s
        if 32.8 <= t <= 33.6:
            dt = t - 32.8
            val += 0.35 * math.sin(2 * math.pi * 85 * dt) * math.exp(-dt * 5.0)

        # Muffled acoustic filter effect during dialogue through glass (35s - 48s)
        # Gravel footsteps at ~56.0s
        if 56.0 <= t <= 58.5:
            step_phase = ((t - 56.0) * 2.2) % 1.0
            if step_phase < 0.2:
                s_dt = step_phase / 0.2
                val += 0.15 * math.sin(2 * math.pi * 220 * s_dt) * math.exp(-s_dt * 15.0)

        # Car door thud at ~57.8s
        if 57.8 <= t <= 58.6:
            dt = t - 57.8
            val += 0.32 * math.sin(2 * math.pi * 75 * dt) * math.exp(-dt * 6.0)

        # Low idling engine hum (58.5s - 60.0s)
        if t >= 58.5:
            dt = t - 58.5
            val += 0.18 * math.sin(2 * math.pi * 42 * dt)

        val = max(-0.95, min(0.95, val))
        samples[i] = val

    with wave.open(path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        packed = struct.pack(f'<{num_samples}h', *(int(s * 32767) for s in samples))
        wf.writeframes(packed)
    print(f"Created foley track: {path}")

def mix_master_soundtrack():
    foley_wav = "assets/part2_audio/part2_foley.wav"
    create_part2_foley(foley_wav, duration=60.0)

    # 11 voice clips:
    # 0: foley
    # 1: 2a_narrator (0.2s)
    # 2: 2b_narrator (18.2s)
    # 3: 2c_n1 (35.2s)
    # 4: 2c_dlg (37.2s)
    # 5: 2c_n2 (39.5s)
    # 6: 2c_walt (42.5s)
    # 7: 2d_n1 (48.2s)
    # 8: 2d_dlg (50.5s)
    # 9: 2d_n2 (52.2s)
    # 10: 2d_walt (54.5s)
    # 11: 2d_n3 (57.5s)

    filter_complex = (
        "[0:a]volume=1.0[foley];"
        "[1:a]adelay=200|200,volume=1.35[vo1];"
        "[2:a]adelay=18200|18200,volume=1.35[vo2];"
        "[3:a]adelay=35200|35200,volume=1.35[vo3];"
        "[4:a]adelay=37200|37200,volume=1.4[vo4];"
        "[5:a]adelay=39500|39500,volume=1.35[vo5];"
        "[6:a]lowpass=f=2800,adelay=42500|42500,volume=1.45[vo6];"
        "[7:a]adelay=48200|48200,volume=1.35[vo7];"
        "[8:a]adelay=50500|50500,volume=1.4[vo8];"
        "[9:a]adelay=52200|52200,volume=1.35[vo9];"
        "[10:a]lowpass=f=2800,adelay=54500|54500,volume=1.5[vo10];"
        "[11:a]adelay=57500|57500,volume=1.35[vo11];"
        "[foley][vo1][vo2][vo3][vo4][vo5][vo6][vo7][vo8][vo9][vo10][vo11]"
        "amix=inputs=12:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    )

    out_mp3 = "assets/part2_audio/part2_soundtrack.mp3"
    cmd = [
        "ffmpeg", "-y",
        "-i", foley_wav,
        "-i", "assets/part2_audio/2a_narrator.mp3",
        "-i", "assets/part2_audio/2b_narrator.mp3",
        "-i", "assets/part2_audio/2c_n1.mp3",
        "-i", "assets/part2_audio/2c_dlg.mp3",
        "-i", "assets/part2_audio/2c_n2.mp3",
        "-i", "assets/part2_audio/2c_walt.mp3",
        "-i", "assets/part2_audio/2d_n1.mp3",
        "-i", "assets/part2_audio/2d_dlg.mp3",
        "-i", "assets/part2_audio/2d_n2.mp3",
        "-i", "assets/part2_audio/2d_walt.mp3",
        "-i", "assets/part2_audio/2d_n3.mp3",
        "-filter_complex", filter_complex,
        "-map", "[aout]",
        "-c:a", "libmp3lame", "-b:a", "192k",
        "-t", "60.0",
        out_mp3
    ]
    subprocess.run(cmd, check=True)
    print(f"Master soundtrack generated: {out_mp3}")

if __name__ == "__main__":
    asyncio.run(synthesize_voices())
    mix_master_soundtrack()
