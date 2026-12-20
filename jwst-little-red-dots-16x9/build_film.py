import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, "beats.json"), "r", encoding="utf-8") as f:
    beats = json.load(f)

s = beats["shots"]
rows = []
for i in range(1, 6):
    sid = f"s0{i}"
    d = s[sid]["end"] - s[sid]["start"]
    rows.append(f'  <section><iframe src="shots/shot{i}.html#t=0,{d:.3f}" at="{s[sid]["start"]:.3f}"></iframe></section>')

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1920, height=1080">
<title>We Found Objects That Break Time...</title>
</head>
<body style="margin:0;background:#02040a;">
{chr(10).join(rows)}
  <section><audio src="assets/audio/soundtrack_master.mp3" at="0"></audio></section>
</body>
</html>
"""

with open(os.path.join(ROOT, "film.html"), "w", encoding="utf-8") as f:
    f.write(HTML)
print("Generated film.html -> duration:", beats["total_duration"])
