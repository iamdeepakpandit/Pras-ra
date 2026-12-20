# Deep Voice (`hollywood_belly_voice`) — Cloned Narration & Delivery Standard

**Trigger Alias:** `"deep voice"` *(also `"Hollywood Belly Voice"`)*
Derived from the user's reference video `Video_Project_21.mp4`, extracted and cloned locally via **VoiceStudio / `k2-fsa/OmniVoice`** (`narrator_voice.py`) into `voices/hollywood_belly_voice/`.

---

## 1. Acoustic & Vocal Fingerprint (`voices/hollywood_belly_voice/voice_profile.json`)
- **Measured Reference Pitch (`F0`):** Median **`93.6 Hz`** (Mean `96.6 Hz`, P10–P90 range `72.4–114.3 Hz`) — deep, diaphragmatic chest-resonant baritone ("Hollywood trailer voice").
- **Spectral Balance:**
  - `60–180 Hz` (Sub/Bass): **`80.3%`** (`-0.95 dB`) — heavy chest authority
  - `180–500 Hz` (Low-Mid): **`14.6%`** (`-8.37 dB`) — warm woody body
  - `500–2 kHz` (Mid): **`2.9%`** (`-15.41 dB`) — sculpted scoop, zero nasal harshness
  - `2–5 kHz` (Presence): **`1.4%`** (`-18.67 dB`) — crisp close-mic diction
  - `5–7.8 kHz` (Air): **`0.9%`** (`-20.31 dB`) — velvet top end
- **Pacing & Rhythm:**
  - **Target Speaking Rate:** **`140–148 WPM`** (reference measured at **`144.3 WPM`**) — calm, unhurried, absolute command over every word.
  - **Signature Pause:** Insert **`450–550 ms`** dead silence right before the payoff/punchline sentence (reference pause after `"belly."` → `"That's"` was **`500 ms`**).
  - **Anchor Word Weight:** Stretch key authoritative words slightly (`"This"`, `"That's"`, `"Hollywood"`, core reveal nouns).

---

## 2. How He Speaks (Scriptwriting & Phrasing Style)
Write narration scripts to match his natural vocal command:
- **Short, Grounded Declarative Sentences:** Lead with simple, tactile pointing words (*"This is..."*, *"That's how..."*, *"Right here..."*, *"Watch what happens..."*).
- **Concrete Physical Imagery:** Favor visceral, embodied words (*"sound of the belly"*, *"breathe through"*, *"weight"*, *"silence"*, *"crush"*) over academic textbook jargon.
- **Two-Beat Reveal Cadence:** Setup sentence (calm, explanatory, descending pitch) → **`500 ms` silence** → Payoff sentence (`"That's how..."` / `"And that's when..."`, heavy chest punch).

---

## 3. Local Cloning Command (100% Free & Offline)
Use the saved `hollywood_belly_voice` profile via `narrator_voice.py`:
```python
from pathlib import Path
from narrator_voice import synthesize_narrator

vdir = Path("voices/hollywood_belly_voice")
synthesize_narrator(
    "This is the sound of deep space. That's how a planet disappears in complete silence.",
    out_path="out.wav",
    ref_wav=vdir / "reference_5s.wav",
    ref_txt_path=vdir / "reference_5s.txt",
    speed=0.98,
    steps=24,
)
```
