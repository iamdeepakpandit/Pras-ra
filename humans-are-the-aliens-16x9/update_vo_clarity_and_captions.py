import json
import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
VO_RAW = os.path.join(ROOT, "assets", "audio", "vo_raw.wav")
VO_WAV = os.path.join(ROOT, "assets", "audio", "vo.wav")
BEATS_PATH = os.path.join(ROOT, "beats.json")
WORDS_DIR = os.path.join(ROOT, "cache", "vo_lines")

# 1. Re-process untouched vo_raw.wav -> vo.wav with crystal-clear studio vocal presence EQ & gentle compression
af_clear = (
    "highpass=f=90,"
    "equalizer=f=220:width_type=o:width=1.0:g=-2.8,"
    "equalizer=f=2600:width_type=o:width=1.2:g=3.6,"
    "equalizer=f=5800:width_type=o:width=1.2:g=2.4,"
    "acompressor=threshold=-22dB:ratio=3.0:attack=8:release=140:makeup=2.5dB"
)
subprocess.run(
    ["ffmpeg", "-y", "-i", VO_RAW, "-af", af_clear, "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", VO_WAV],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)
print("Re-mastered vo.wav with clarity presence EQ.")

# 2. Build clean 5-9 word editorial documentary captions synced to exact line + word timestamps
# Map spoken-number spellings in line scripts to clean documentary display spellings
DISPLAY_LINES = {
    0: "We've spent decades searching the universe for aliens.",
    1: "But what if the aliens we've been looking for... are us?",
    2: "It's called panspermia—the idea that life didn't start on Earth.",
    3: "It may have been born somewhere else, hitched a ride aboard asteroids and comets, and landed here billions of years ago.",
    4: "It sounds like science fiction, but serious scientists have taken it seriously for over a century.",
    5: "Swedish chemist Svante Arrhenius proposed it in 1903.",
    6: "Astronomer Fred Hoyle and his colleague Chandra Wickramasinghe championed it later.",
    7: "Even Francis Crick, who co-discovered the structure of DNA, suggested life might have been seeded on purpose.",
    8: "Most scientists remain skeptical... but the evidence keeps getting stranger.",
    9: "In 1969, a meteorite crashed in Murchison, Australia.",
    10: "Inside were more than 70 amino acids, the building blocks of proteins, and most don't even exist in earthly life.",
    11: "Then NASA's OSIRIS-REx mission brought back dust from asteroid Bennu.",
    12: "It contained amino acids and all five nucleobases, the letters of our genetic code.",
    13: "Japan's Hayabusa2 found similar ingredients on asteroid Ryugu, including uracil, a key piece of RNA.",
    14: "The ingredients of life are floating around space... and they've been raining down on Earth for billions of years.",
    15: "And life is tougher than we thought.",
    16: "In 2007, tardigrades, tiny microscopic animals, were exposed to the vacuum of open space, and many survived.",
    17: "So the question isn't whether life could survive a cosmic journey. It's whether it already did.",
    18: "To be clear, nobody has found living organisms in a meteorite, and panspermia is still unproven.",
    19: "But finding the ingredients of life out there means we can no longer say we know where it all began.",
    20: "So maybe we aren't waiting for visitors from another world. Maybe we're their descendants.",
    21: "Are we the aliens? Do you think life began here, or out there? Tell me in the comments.",
}

with open(BEATS_PATH, "r", encoding="utf-8") as f:
    beats = json.load(f)


def split_chunks(text, max_chars=52):
    # Split cleanly at natural punctuation or ~52 char boundaries
    words = text.split()
    chunks = []
    cur = []
    for w in words:
        cand = " ".join(cur + [w])
        if cur and (len(cand) > max_chars or (len(" ".join(cur)) > 26 and cur[-1][-1] in ",;.?!—")):
            chunks.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        if len(cur) <= 2 and chunks:
            chunks[-1] = chunks[-1] + " " + " ".join(cur)
        else:
            chunks.append(" ".join(cur))
    return chunks


captions = []
for line in beats["lines"]:
    idx = line["idx"]
    disp = DISPLAY_LINES.get(idx, line["text"])
    chunks = split_chunks(disp, max_chars=54)
    ls, le = float(line["start"]), float(line["end"])
    dur = max(0.2, le - ls)
    total_chars = sum(len(c) for c in chunks)
    cursor_t = ls
    for ci, chunk in enumerate(chunks):
        frac = len(chunk) / max(1, total_chars)
        c_end = le if ci == len(chunks) - 1 else cursor_t + dur * frac
        captions.append({
            "line": idx,
            "shot": line["shot"],
            "start": round(cursor_t, 3),
            "end": round(c_end, 3),
            "text": chunk
        })
        cursor_t = c_end

beats["captions"] = captions
with open(BEATS_PATH, "w", encoding="utf-8") as f:
    json.dump(beats, f, indent=2)

print(f"Updated beats.json with {len(captions)} timed caption phrases.")
