import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, "beats.json"), "r", encoding="utf-8") as f:
    BEATS = json.load(f)

SHOT_LIST = [
    ("s01", "shot1.html"),
    ("s02", "shot2.html"),
    ("s03", "shot3.html"),
    ("s04", "shot4.html"),
    ("s05", "shot5.html"),
    ("s06", "shot6.html"),
    ("s07", "shot7.html"),
]

sections = []
for sid, fname in SHOT_LIST:
    st = BEATS["shots"][sid]["start"]
    en = BEATS["shots"][sid]["end"]
    dur = en - st
    fpath = os.path.join(ROOT, "shots", fname)
    assert os.path.exists(fpath), f"Missing shot file: {fpath}"
    sections.append(f'  <section><iframe src="shots/{fname}#t=0,{dur:.3f}" at="{st:.3f}"></iframe></section>')
    print(f"Mounted shots/{fname} (at={st:.3f}s dur={dur:.3f}s)")

sections.append('  <section><audio src="assets/audio/soundtrack_master.mp3" at="0"></audio></section>')

FILM_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1920, height=1080">
<title>We Just Lost Real Time Contact...</title>
</head>
<body style="margin:0;background:#02040a;">
{chr(10).join(sections)}
</body>
</html>
"""

out_film = os.path.join(ROOT, "film.html")
with open(out_film, "w", encoding="utf-8") as f:
    f.write(FILM_HTML)
print(f"Wrote 16:9 Voyager OpenFilm timeline: {out_film} (total {BEATS['total_duration']:.3f}s)")
