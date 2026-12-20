import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, "beats.json"), "r", encoding="utf-8") as f:
    beats = json.load(f)

s = beats["shots"]
d1 = s["s01"]["end"] - s["s01"]["start"]
d2 = s["s02"]["end"] - s["s02"]["start"]
d3 = s["s03"]["end"] - s["s03"]["start"]

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<title>We Could Never Survive One Rainstorm There...</title>
</head>
<body style="margin:0;background:#02040a;">
  <section><iframe src="shots/shot1.html#t=0,{d1:.3f}" at="{s['s01']['start']:.3f}"></iframe></section>
  <section><iframe src="shots/shot2.html#t=0,{d2:.3f}" at="{s['s02']['start']:.3f}"></iframe></section>
  <section><iframe src="shots/shot3.html#t=0,{d3:.3f}" at="{s['s03']['start']:.3f}"></iframe></section>
  <section><audio src="assets/audio/soundtrack_master.mp3" at="0"></audio></section>
</body>
</html>
"""

with open(os.path.join(ROOT, "film.html"), "w", encoding="utf-8") as f:
    f.write(HTML)
print("Generated declarative film.html -> total:", beats["total_duration"])
