# Sound Design & SFX Standard (Mandatory Audio Prerequisite)

Whenever generating soundtracks, foley, or transitions for **any future video (`9:16` Shorts or `16:9` documentaries)**, strictly enforce these audio engineering and sync rules:

---

## 1. Gain Staging & Vocal Clarity (VO Always Wins)

- **Narration Anchor:** Clean mono/centered narration (`VO`) with presence EQ (`highpass ~85 Hz`, subtle `+2.5 dB` at `3.2 kHz`, gentle `2.8:1` compression) is always the loudest element in the mix.
- **SFX Loudness Ceiling (Never Harsh or Overpowering):**
  - Keep peak SFX amplitude **tasteful and subordinate to VO** (`-12 dB` to `-18 dB` below VO peak; never raw `0.45–0.60` synthetic blasts).
  - Apply **active speech ducking to SFX too** (duck SFX `-3 dB` to `-4 dB` whenever a syllable is actively spoken) so impacts and whooshes never mask narration consonants.
- **Music / Ambient Bed:** Sit `-20 dB` to `-24 dB` below VO with smooth sidechain ducking during speech.
- **Master Normalization:** Target `-14.0 LUFS` integrated loudness with `-1.5 dBTP` true-peak ceiling.

---

## 2. Acoustic Quality & Filtering (Zero Raw Sine/Noise Blasts)

- **NEVER** use unfiltered white noise bursts or raw unshaped sine sweeps for impacts/whooshes.
- **Always shape & filter SFX (`scipy.signal` Butterworth/bandpass or real foley via `openfilm_get`):**
  - **Soft Attack (`5–15 ms`):** Prevent digital clicks/pops on every cue start.
  - **Band-Limited Warmth:** Roll off piercing frequencies (`> 5.5 kHz` low-pass on whooshes/impacts) and avoid boomy sub-clipping (`< 35 Hz` high-pass).
  - **Physical Layering:**
    - *Shatter / Crack:* 4–6 staggered micro-transients (`15–40ms` apart) band-passed around `1.5–4.8 kHz` + tight low-mid thud (`70 Hz`).
    - *Whoosh / Scene Transition:* Smooth swept-lowpass filtered air noise (`180 Hz → 1.3 kHz → 220 Hz` over `0.55s–0.75s`).
    - *Liquid / Boiling / Bubbles:* Short `35–60ms` upward-chirping resonant droplets (`280→620 Hz` randomized subtly).
    - *UI / Archive Telemetry:* Delicate `12–20ms` damped mechanical click (`1.8–2.6 kHz`) or soft harmonic glass chime (`600–880 Hz`, `amp <= 0.10`).

---

## 3. Exact Visual-Frame Synchronization

- Every SFX timestamp MUST lock directly to the exact visual beat in `beats.json` / `shots/*.html` (`±0.03s`):
  - Pattern-break stamp / shatter → exact stamp frame timestamp
  - Scene cuts → subtle air/space whoosh centered on `shot.start`
  - Physics / telemetry counters & bubble animations → matched continuous subtle foley bed during that visual window only
