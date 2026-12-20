# Cinematic Documentary Caption Standard (Permanent Prerequisite)

Whenever generating captions or subtitles for any future video (`16:9` widescreen or `9:16` vertical unless the user explicitly asks for a different style), strictly enforce this standard:

---

## 1. Visual Design (Zero Cartoon Styling)

- **Text Color & Font:** Pure, high-contrast cinema white (`#F8FAFC`) in crisp semibold typography (`'600 28px Jost, sans-serif'` for `1920×1080`). Render as a single unified phrase (`ctx.fillText(text, 0, 0)`), never spaced-out isolated tokens.
- **Backdrop Scrim:** Slim low-profile translucent dark obsidian bar:
  - Fill: `rgba(3, 7, 14, 0.82)`
  - Height: `50px` (`border-radius: 10px`)
  - Hairline Border: `1.15px` solid `rgba(255, 255, 255, 0.14)`
  - Elevation Shadow: `rgba(0, 0, 0, 0.85)`, `blur: 22`, `offsetY: 5`
  - Text Drop Shadow: `rgba(0, 0, 0, 0.96)`, `blur: 12`, `offsetY: 2`
- **Placement & Overflow Protection:**
  - Center horizontally at `W * 0.5`, vertically at **`y = 988`** in `1920×1080` (keeping clear below HUD/telemetry bars and safely inside bottom cinema margins).
  - Auto-scale horizontally if `measureText(text).width > 1480` (`maxTw = 1480`, `bw = Math.min(1560, drawW + 56)`) so wide lines never touch frame edges.
- **Strictly Forbidden ("No Cartoon Captions"):**
  - **NO** giant bubbly capsules (`pillH >= 64px` or full-pill `border-radius >= 24px`).
  - **NO** word-by-word neon/orange/cyan karaoke highlights or bold `900` weight jumps.
  - **NO** per-word pop/bounce scale animations (`scale > 1.0`).

---

## 2. Audio Sync & Grammatical Clause Grouping

- **Natural Grammatical Clauses:** Never chop narration into awkward 3–4 word fragments mid-phrase. Split at natural punctuation (`periods`, `em-dashes`, `colons`, `commas`) and phrase boundaries into readable single-line clauses (~24–76 characters, ~5–12 words).
- **Exact WordBoundary Sync:** Anchor each clause's `start` directly to its first spoken word's Edge-TTS `WordBoundary` timestamp and `end` directly to its last spoken word's timestamp.
- **Non-Overlapping Windowing:** Clamp display visibility cleanly against the next subtitle cue (`winStart = cap.start - 0.03`, `winEnd = Math.min(cap.end + 0.08, nextCap.start - 0.01)`) with subtle ~`0.06s` fades so captions lock tightly to spoken cadence with zero lag or bleed.

---

## 3. Canonical Reference Implementations

- `voyager-one-light-day-16x9/rechunk_captions.py` (WordBoundary clause splitter)
- `voyager-one-light-day-16x9/build_shared.py` (`drawHUD` section 5 — white documentary subtitles at `y = 988`)
