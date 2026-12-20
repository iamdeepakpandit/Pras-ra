import asyncio
import os
import edge_tts
import subprocess
import numpy as np
from scipy.io import wavfile

AUDIO_DIR = "assets/aarav_bholu/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

# 1. Narrator lines (hi-IN-MadhurNeural)
# 2. Aarav lines (hi-IN-SwaraNeural, pitch +20Hz for 8yo boy)
# 3. Bholu lines (hi-IN-SwaraNeural or Madhur with +35Hz for baby ghost)

VOICE_NARRATOR = "hi-IN-MadhurNeural"
VOICE_AARAV = "hi-IN-SwaraNeural"
VOICE_BHOLU = "hi-IN-SwaraNeural"

lines = [
    # Scene 1 & 2: 0:00 - 0:10
    {
        "id": "narrator_1",
        "voice": VOICE_NARRATOR,
        "pitch": "-2Hz",
        "rate": "+0%",
        "text": "रात के बारह बजे थे। पूरा घर सो रहा था, पर आरव की नींद एक अजीब सी आवाज से खुल गई।"
    },
    # Scene 3: 0:10 - 0:16
    {
        "id": "aarav_1",
        "voice": VOICE_AARAV,
        "pitch": "+22Hz",
        "rate": "+2%",
        "text": "क-कौन है वहाँ? कोई भूत तो नहीं?"
    },
    # Scene 4: 0:16 - 0:22
    {
        "id": "narrator_2",
        "voice": VOICE_NARRATOR,
        "pitch": "-2Hz",
        "rate": "+0%",
        "text": "आरव ने हिम्मत जुटाई और किचन की तरफ बढ़ा।"
    },
    # Scene 5: 0:22 - 0:35
    {
        "id": "narrator_3",
        "voice": VOICE_NARRATOR,
        "pitch": "-3Hz",
        "rate": "-3%",
        "text": "किचन के पास कोई छुपा था… और उसकी आँखें अंधेरे में चमक रही थीं!"
    },
    # Scene 6: 0:35 - 0:48
    {
        "id": "bholu_1",
        "voice": VOICE_BHOLU,
        "pitch": "+38Hz",
        "rate": "+6%",
        "text": "उफ्फ! यह ढक्कन इतना टाइट क्यों है? मुझे बस एक बेसन का लड्डू खाना है!"
    },
    # Scene 7: 0:48 - 1:00
    {
        "id": "aarav_2",
        "voice": VOICE_AARAV,
        "pitch": "+22Hz",
        "rate": "+3%",
        "text": "लो भोलू, अब डराना बंद करो और लड्डू खाओ!"
    },
    {
        "id": "narrator_4",
        "voice": VOICE_NARRATOR,
        "pitch": "-2Hz",
        "rate": "+0%",
        "text": "और उस रात आरव को अपना सबसे क्यूट घोस्ट फ्रेंड मिल गया!"
    }
]

async def synthesize_all():
    for item in lines:
        out_mp3 = os.path.join(AUDIO_DIR, f"{item['id']}.mp3")
        out_wav = os.path.join(AUDIO_DIR, f"{item['id']}.wav")
        communicate = edge_tts.Communicate(
            text=item["text"],
            voice=item["voice"],
            pitch=item["pitch"],
            rate=item["rate"]
        )
        await communicate.save(out_mp3)
        # Convert to wav for precision mixing
        cmd = ["ffmpeg", "-y", "-i", out_mp3, "-ar", "44100", "-ac", "2", out_wav]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Check duration
        sr, data = wavfile.read(out_wav)
        dur = len(data) / sr
        print(f"Synthesized {item['id']}: duration = {dur:.2f}s")

if __name__ == "__main__":
    asyncio.run(synthesize_all())
