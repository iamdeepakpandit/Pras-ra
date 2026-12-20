import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
BEATS_PATH = os.path.join(ROOT, "beats.json")

with open(BEATS_PATH, "r", encoding="utf-8") as f:
    beats = json.load(f)

lines = beats["lines"]
all_words = beats["words"]


def norm_tok(s: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", s.lower())


def split_line_into_clauses(line_obj, line_words):
    """Split a full spoken sentence into balanced cinematic documentary subtitle clauses
    at natural punctuation / phrase boundaries, aligned to exact WordBoundary timestamps."""
    text = line_obj["text"]
    # Mark em-dash as clean split point attached to preceding token
    raw_words = text.replace("—", "— ").split()

    aligned = []
    wi = 0
    for tok in raw_words:
        ntok = norm_tok(tok)
        if wi >= len(line_words):
            aligned.append({"disp": tok, "start": aligned[-1]["end"], "end": aligned[-1]["end"]})
            continue

        nw = norm_tok(line_words[wi]["word"])
        if ntok == nw or wi == len(line_words) - 1:
            aligned.append({
                "disp": tok,
                "start": line_words[wi]["start"],
                "end": line_words[wi]["end"],
            })
            wi += 1
        else:
            comb = nw
            j = wi + 1
            while j < len(line_words) and len(comb) < len(ntok):
                comb += norm_tok(line_words[j]["word"])
                j += 1
            if comb == ntok:
                aligned.append({
                    "disp": tok,
                    "start": line_words[wi]["start"],
                    "end": line_words[j - 1]["end"],
                })
                wi = j
            else:
                aligned.append({
                    "disp": tok,
                    "start": line_words[wi]["start"],
                    "end": line_words[wi]["end"],
                })
                wi += 1

    # First pass: split at natural strong boundaries (., ?, !, :, —) whenever left side >= 20 chars
    # or clean comma breaks inside long sentences
    def clean_txt(items):
        s = " ".join(x["disp"] for x in items)
        s = s.replace("—", ",").strip()
        s = re.sub(r",\s*,", ",", s)
        s = re.sub(r"[,\s]+$", "", s) if not re.search(r"[.?!]$", s) else s
        return re.sub(r"\s{2,}", " ", s)

    # Smart DP / greedy natural phrase splitter keeping clauses 22..76 chars
    clauses = []
    cur = []
    HARD_MAX = 76
    SOFT_TARGET = 58

    for idx, item in enumerate(aligned):
        cur.append(item)
        joined = " ".join(x["disp"] for x in cur)
        rem_items = aligned[idx + 1 :]
        rem_len = len(" ".join(x["disp"] for x in rem_items))
        is_last = len(rem_items) == 0

        ends_dash_or_colon = bool(re.search(r"[.:?!—]$", item["disp"]))
        ends_comma = item["disp"].endswith(",")

        if is_last:
            clauses.append(cur)
            cur = []
        elif ends_dash_or_colon and len(joined) >= 22 and rem_len >= 14:
            clauses.append(cur)
            cur = []
        elif ends_comma and len(joined) >= 28 and (rem_len >= 20 or len(joined) >= 42):
            clauses.append(cur)
            cur = []
        elif not ends_dash_or_colon and not ends_comma:
            next_joined_len = len(joined) + 1 + len(aligned[idx + 1]["disp"])
            # Only force split if exceeding HARD_MAX and no punctuation split is coming in next 2 words
            upcoming_punct = any(
                bool(re.search(r"[.,:?!—]$", x["disp"]))
                for x in aligned[idx + 1 : idx + 3]
            )
            limit = HARD_MAX + 6 if upcoming_punct else HARD_MAX
            if next_joined_len > limit:
                split_at = None
                for back in range(len(cur) - 1, max(2, len(cur) - 6), -1):
                    wlow = cur[back]["disp"].lower()
                    if wlow in {"and", "but", "or", "while", "where", "when", "that", "which", "to", "for", "from", "into", "at", "by", "as", "in", "meaning"} and len(" ".join(x["disp"] for x in cur[:back])) >= 22:
                        split_at = back
                        break
                if split_at:
                    clauses.append(cur[:split_at])
                    cur = cur[split_at:]
                elif len(joined) >= SOFT_TARGET:
                    clauses.append(cur)
                    cur = []

    if cur:
        clauses.append(cur)

    # Merge any tiny short tail (< 3 words and combined <= 82 chars)
    merged = []
    for cl in clauses:
        if merged and len(cl) <= 3:
            comb = " ".join(x["disp"] for x in (merged[-1] + cl))
            if len(comb) <= 84:
                merged[-1].extend(cl)
                continue
        merged.append(cl)

    out = []
    for cl in merged:
        txt = " ".join(x["disp"] for x in cl)
        txt = re.sub(r"—\s*", ", ", txt)
        txt = re.sub(r"\s*,\s*$", "", txt).strip()
        txt = re.sub(r"\s{2,}", " ", txt)
        out.append({
            "shot": line_obj["shot"],
            "line_idx": line_obj["idx"],
            "start": cl[0]["start"],
            "end": cl[-1]["end"],
            "text": txt,
            "words": [
                {"word": x["disp"], "start": x["start"], "end": x["end"]}
                for x in cl
            ],
        })
    return out


new_captions = []
for lm in lines:
    lw = [w for w in all_words if w["line_idx"] == lm["idx"]]
    new_captions.extend(split_line_into_clauses(lm, lw))

beats["captions"] = new_captions
with open(BEATS_PATH, "w", encoding="utf-8") as f:
    json.dump(beats, f, indent=2)

print(f"Updated beats.json captions -> {len(new_captions)} balanced documentary clauses:")
for idx, c in enumerate(new_captions):
    print(f"  {idx+1:02d}. [{c['start']:7.3f} -> {c['end']:7.3f}] ({len(c['text']):2d}ch) {c['text']}")
