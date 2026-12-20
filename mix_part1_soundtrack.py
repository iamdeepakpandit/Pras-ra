import os, math, wave, struct, subprocess

def create_procedural_foley(path, duration=60.0, sample_rate=48000):
    num_samples = int(duration * sample_rate)
    samples = [0.0] * num_samples

    for i in range(num_samples):
        t = i / sample_rate
        val = 0.0

        # 0.0 - 43.5: 45 Hz sub-bass drone + 60 Hz ballast hum
        if t < 43.5:
            drone_vol = 0.14 + 0.06 * (t / 43.5)
            val += drone_vol * math.sin(2 * math.pi * 45 * t)
            val += 0.03 * math.sin(2 * math.pi * 60 * t)
            val += 0.015 * math.sin(2 * math.pi * 120 * t)

        # Radio squelches
        squelches = [(5.4, 5.7), (9.4, 9.7), (21.9, 22.3), (33.7, 34.1)]
        for s_start, s_end in squelches:
            if s_start <= t <= s_end:
                # White noise burst + high band
                h = math.sin(2 * math.pi * 1400 * t) * math.sin(2 * math.pi * 800 * t)
                noise = math.sin(t * 129381.12)
                val += 0.18 * (0.6 * noise + 0.4 * h)

        # Plastic mic click
        mic_clicks = [0.1, 18.6]
        for mc in mic_clicks:
            if mc <= t <= mc + 0.08:
                dt = (t - mc) / 0.08
                val += 0.25 * math.sin(2 * math.pi * 950 * (t - mc)) * math.exp(-dt * 20)

        # Chair screech at 22.1s
        if 22.1 <= t <= 23.3:
            dt = t - 22.1
            f = 480 + 350 * math.sin(dt * 30)
            screech = math.sin(2 * math.pi * f * dt) * math.exp(-dt * 3.5)
            val += 0.32 * screech

        # Infrasonic heartbeat build between 34.0 and 43.5
        if 34.0 <= t <= 43.5:
            # 8 pulses accelerating
            hb_t = (t - 34.0)
            hb_phase = (hb_t * 1.5) % 1.0
            if hb_phase < 0.25:
                p_dt = hb_phase / 0.25
                hb = math.sin(2 * math.pi * 38 * p_dt) * math.sin(math.pi * p_dt)
                val += 0.28 * (hb_t / 9.5) * hb

        # Metallic horror sting at 43.3 - 43.5
        if 43.3 <= t <= 43.5:
            dt = t - 43.3
            sting = (math.sin(2 * math.pi * 880 * dt) + math.sin(2 * math.pi * 1240 * dt) + math.sin(2 * math.pi * 1760 * dt)) / 3.0
            val += 0.35 * sting

        # 43.5 to 45.0: DEAD SILENCE (1.5 seconds) - absolute 0.0
        if 43.5 <= t <= 45.0:
            val = 0.0

        # 45.0 to 60.0: Minimalist piano chords + dark ambient atmospheric pad
        if t >= 45.0:
            pad_t = t - 45.0
            # Ambient synth pad: C minor (C2=65.4Hz, G2=98Hz, Eb3=155.5Hz)
            val += 0.12 * math.sin(2 * math.pi * 65.4 * pad_t)
            val += 0.08 * math.sin(2 * math.pi * 98.0 * pad_t)
            val += 0.06 * math.sin(2 * math.pi * 155.5 * pad_t)
            # Piano strikes
            piano_notes = [(46.0, 261.63), (49.5, 311.13), (53.0, 392.00), (56.5, 311.13)]
            for p_time, freq in piano_notes:
                if pad_t >= (p_time - 45.0):
                    dt = pad_t - (p_time - 45.0)
                    if dt < 3.5:
                        val += 0.15 * math.sin(2 * math.pi * freq * dt) * math.exp(-dt * 1.8)

        # Clamp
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
    foley_wav = "assets/part1_audio/part1_foley.wav"
    create_procedural_foley(foley_wav, duration=60.0)

    # Inputs:
    # 0: foley (60s)
    # 1: 1a_narrator (starts at 0.0)
    # 2: 1a_marcus (starts at 5.6)
    # 3: 1b_narrator (starts at 10.0)
    # 4: 1b_mic (starts at 18.8)
    # 5: 1c_narrator (starts at 22.4)
    # 6: 1d_marcus (starts at 34.0)
    # 7: 1e_narrator (starts at 45.2)

    filter_complex = (
        "[0:a]volume=1.0[foley];"
        "[1:a]adelay=0|0,volume=1.35[vo1];"
        "[2:a]highpass=f=350,lowpass=f=3600,adelay=5600|5600,volume=1.45[vo2];"
        "[3:a]adelay=10000|10000,volume=1.35[vo3];"
        "[4:a]highpass=f=300,adelay=18800|18800,volume=1.4[vo4];"
        "[5:a]adelay=22400|22400,volume=1.35[vo5];"
        "[6:a]highpass=f=350,lowpass=f=3600,adelay=34000|34000,volume=1.5[vo6];"
        "[7:a]adelay=45200|45200,volume=1.35[vo7];"
        "[foley][vo1][vo2][vo3][vo4][vo5][vo6][vo7]amix=inputs=8:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    )

    out_mp3 = "assets/part1_audio/part1_soundtrack.mp3"
    cmd = [
        "ffmpeg", "-y",
        "-i", foley_wav,
        "-i", "assets/part1_audio/1a_narrator.mp3",
        "-i", "assets/part1_audio/1a_marcus.mp3",
        "-i", "assets/part1_audio/1b_narrator.mp3",
        "-i", "assets/part1_audio/1b_mic.mp3",
        "-i", "assets/part1_audio/1c_narrator.mp3",
        "-i", "assets/part1_audio/1d_marcus.mp3",
        "-i", "assets/part1_audio/1e_narrator.mp3",
        "-filter_complex", filter_complex,
        "-map", "[aout]",
        "-c:a", "libmp3lame", "-b:a", "192k",
        "-t", "60.0",
        out_mp3
    ]

    subprocess.run(cmd, check=True)
    print(f"Master soundtrack generated: {out_mp3}")

if __name__ == "__main__":
    mix_master_soundtrack()
