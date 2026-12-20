import os, asyncio, subprocess
import edge_tts

async def main():
    os.makedirs("assets/part1_audio", exist_ok=True)
    
    # Narrator: en-US-BrianNeural (deep pitch)
    # Marcus: en-US-ChristopherNeural (radio filter)
    lines = [
        # Clip 1A (0:00 - 0:10)
        ("1a_narrator.mp3", "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.", "en-US-BrianNeural", "-6Hz", "-4%"),
        ("1a_marcus.mp3", "Are you sure nobody else has a key to the East Wing?", "en-US-ChristopherNeural", "+0Hz", "+0%"),
        
        # Clip 1B (0:10 - 0:22)
        ("1b_narrator.mp3", "I was standing ten feet from the double glass doors of Sector 4, shining a thousand-lumen flashlight straight through the pane. The hallway on the other side was completely empty. Dust motes floating in the beam. Dead silent. I pressed my mic button.", "en-US-BrianNeural", "-6Hz", "-2%"),
        ("1b_mic.mp3", "Positive, man. All exits are deadbolted from the inside. Why?", "en-US-BrianNeural", "-6Hz", "+0%"),
        
        # Clip 1C (0:22 - 0:34)
        ("1c_narrator.mp3", "Over the radio, I heard Marcus’s chair scrape backward in the control room. When he spoke again, his voice was shaking.", "en-US-BrianNeural", "-6Hz", "-3%"),
        
        # Clip 1D (0:34 - 0:45)
        ("1d_marcus.mp3", "Because I’m looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face.", "en-US-ChristopherNeural", "-2Hz", "-4%"),
        
        # Clip 1E (0:45 - 1:00)
        ("1e_narrator.mp3", "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023, I took a temporary night-shift security contract at a decommissioned medical records and logistics facility outside town.", "en-US-BrianNeural", "-6Hz", "-3%")
    ]
    
    for filename, text, voice, pitch, rate in lines:
        out_path = os.path.join("assets/part1_audio", filename)
        comm = edge_tts.Communicate(text=text, voice=voice, pitch=pitch, rate=rate)
        await comm.save(out_path)
        print(f"Generated {out_path}")

if __name__ == "__main__":
    asyncio.run(main())
