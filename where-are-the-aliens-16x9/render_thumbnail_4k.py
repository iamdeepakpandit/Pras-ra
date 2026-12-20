import base64
import os
import shutil
import subprocess
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
KEY_ART_SRC = r"C:\Users\c-deepak.sharma\.gemini\antigravity\brain\4112e092-8290-4573-b8b4-466ece4271f7\where_are_the_aliens_key_art_1796897752503.jpg"
KEY_ART_DST = os.path.join(ROOT, "assets", "images", "thumbnail_key_art.jpg")
FONT_PATH = os.path.join(ROOT, "assets", "fonts", "Jost.ttf")
OUT_PNG = os.path.join(os.path.dirname(ROOT), "1.final content", "where_are_the_aliens_thumbnail_4k.png")
LOCAL_PNG = os.path.join(ROOT, "thumbnail_4k.png")

os.makedirs(os.path.dirname(KEY_ART_DST), exist_ok=True)
os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
shutil.copyfile(KEY_ART_SRC, KEY_ART_DST)

with open(KEY_ART_DST, "rb") as f:
    bg_b64 = base64.b64encode(f.read()).decode("ascii")
with open(FONT_PATH, "rb") as f:
    font_b64 = base64.b64encode(f.read()).decode("ascii")

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @font-face {{
    font-family: 'JostDisplay';
    src: url('file:///{FONT_PATH.replace(chr(92), "/")}') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: 3840px;
    height: 2160px;
    background: #020307;
    overflow: hidden;
  }}
  canvas {{ display: block; width: 3840px; height: 2160px; }}
</style>
</head>
<body>
<img id="bg" src="data:image/jpeg;base64,{bg_b64}" style="display:none" />
<canvas id="c" width="3840" height="2160"></canvas>
<script>
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const bgImg = document.getElementById('bg');
const W = 3840, H = 2160;

async function drawAll() {{
  if (bgImg.decode) {{ try {{ await bgImg.decode(); }} catch(e) {{}} }}
  if (document.fonts && document.fonts.ready) {{ await document.fonts.ready; }}

  ctx.fillStyle = '#020307';
  ctx.fillRect(0, 0, W, H);

  // Shifted slightly right (+190px) for clean modern left-third typography space
  const iw = bgImg.naturalWidth, ih = bgImg.naturalHeight;
  const scale = Math.max(W / iw, H / ih) * 1.03;
  const dw = iw * scale, dh = ih * scale;
  ctx.drawImage(bgImg, (W - dw) * 0.5 + 190, (H - dh) * 0.5, dw, dh);

  // Deep obsidian left blend for sharp contrast
  const leftShadow = ctx.createLinearGradient(0, 0, W * 0.54, 0);
  leftShadow.addColorStop(0.0, 'rgba(2, 3, 7, 0.98)');
  leftShadow.addColorStop(0.46, 'rgba(2, 3, 7, 0.84)');
  leftShadow.addColorStop(0.82, 'rgba(2, 3, 7, 0.22)');
  leftShadow.addColorStop(1.0, 'rgba(2, 3, 7, 0.0)');
  ctx.fillStyle = leftShadow;
  ctx.fillRect(0, 0, W, H);

  // Deterministic left-field pinprick stars
  function hash(n) {{
    const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
    return s - Math.floor(s);
  }}
  for (let i = 0; i < 160; i++) {{
    const sx = hash(i * 1.7 + 2.1) * (W * 0.58);
    const sy = hash(i * 3.1 + 5.7) * H;
    const sr = 1.2 + Math.pow(hash(i * 4.9), 2.8) * 3.2;
    const al = 0.22 + hash(i * 7.3) * 0.65;
    ctx.fillStyle = i % 7 === 0 ? `rgba(253, 230, 138, ${{al}})` : (i % 4 === 0 ? `rgba(186, 230, 253, ${{al}})` : `rgba(248, 250, 252, ${{al}})`);
    ctx.beginPath(); ctx.arc(sx, sy, sr, 0, Math.PI * 2); ctx.fill();
  }}

  // Optical vignette
  const vig = ctx.createRadialGradient(W * 0.56, H * 0.5, W * 0.30, W * 0.5, H * 0.5, W * 0.72);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(1,2,6,0.72)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);

  // Ultra-soft organic cinema sunrise glow along Earth's glowing terminator (no hard diagonal bar)
  ctx.save();
  const fx = 3115, fy = 1045;
  const sunBloom = ctx.createRadialGradient(fx, fy, 12, fx, fy, 680);
  sunBloom.addColorStop(0.0, 'rgba(255, 251, 235, 0.72)');
  sunBloom.addColorStop(0.18, 'rgba(251, 191, 36, 0.32)');
  sunBloom.addColorStop(0.55, 'rgba(56, 189, 248, 0.12)');
  sunBloom.addColorStop(1.0, 'rgba(56, 189, 248, 0)');
  ctx.fillStyle = sunBloom;
  ctx.beginPath(); ctx.arc(fx, fy, 680, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // Subtle dashed orbital reticle around the dark eclipse shadow in top-right corner
  ctx.save();
  const rx = 3595, ry = 175, rr = 285;
  ctx.strokeStyle = 'rgba(245, 158, 11, 0.42)';
  ctx.lineWidth = 2.5;
  ctx.setLineDash([16, 18]);
  ctx.beginPath(); ctx.arc(rx, ry, rr, 0.4, Math.PI * 1.15); ctx.stroke();
  ctx.restore();

  // Sleek precision viewfinder brackets
  ctx.save();
  ctx.strokeStyle = 'rgba(148, 163, 184, 0.24)';
  ctx.lineWidth = 3;
  const pad = 88, clen = 54;
  for (const [cx, cy, dx, dy] of [[pad,pad,1,1],[W-pad,pad,-1,1],[pad,H-pad,1,-1],[W-pad,H-pad,-1,-1]]) {{
    ctx.beginPath();
    ctx.moveTo(cx, cy + dy * clen); ctx.lineTo(cx, cy); ctx.lineTo(cx + dx * clen, cy);
    ctx.stroke();
  }}
  ctx.restore();

  // Modern 4K Typography (Left Third)
  const tx = 250;
  ctx.save();
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';

  ctx.fillStyle = '#F59E0B';
  ctx.beginPath(); ctx.arc(tx + 12, 546, 10, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(245, 158, 11, 0.28)';
  ctx.beginPath(); ctx.arc(tx + 12, 546, 22, 0, Math.PI * 2); ctx.fill();

  ctx.fillStyle = '#E2E8F0';
  ctx.font = '700 42px JostDisplay, sans-serif';
  ctx.fillText('THE FERMI PARADOX', tx + 48, 560);

  ctx.shadowColor = 'rgba(0, 0, 0, 0.92)';
  ctx.shadowBlur = 48;
  ctx.shadowOffsetY = 14;

  ctx.fillStyle = '#F8FAFC';
  ctx.font = '800 245px JostDisplay, sans-serif';
  ctx.fillText('WHERE', tx, 825);
  ctx.fillText('ARE THE', tx, 1085);

  const titleGrad = ctx.createLinearGradient(tx, 1120, tx + 1150, 1380);
  titleGrad.addColorStop(0.0, '#FEF08A');
  titleGrad.addColorStop(0.45, '#FBBF24');
  titleGrad.addColorStop(1.0, '#D97706');
  ctx.fillStyle = titleGrad;
  ctx.font = '800 278px JostDisplay, sans-serif';
  ctx.fillText('ALIENS?', tx, 1368);

  ctx.shadowColor = 'transparent';
  const ruleGrad = ctx.createLinearGradient(tx, 0, tx + 980, 0);
  ruleGrad.addColorStop(0.0, '#F59E0B');
  ruleGrad.addColorStop(0.65, '#38BDF8');
  ruleGrad.addColorStop(1.0, 'rgba(56, 189, 248, 0)');
  ctx.fillStyle = ruleGrad;
  ctx.fillRect(tx, 1440, 980, 8);

  ctx.fillStyle = '#94A3B8';
  ctx.font = '600 44px JostDisplay, sans-serif';
  ctx.fillText('400 BILLION STARS  ·  ZERO SIGNALS', tx, 1545);

  ctx.restore();
}}

window.addEventListener('load', drawAll);
</script>
</body>
</html>
"""

html_path = os.path.join(ROOT, "cache", "thumb_4k.html")
os.makedirs(os.path.dirname(html_path), exist_ok=True)
with open(html_path, "w", encoding="utf-8") as f:
    f.write(HTML)

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run([
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--virtual-time-budget=1500",
    "--window-size=3840,2160",
    "--force-device-scale-factor=1",
    "--hide-scrollbars",
    f"--screenshot={LOCAL_PNG}",
    "file:///" + html_path.replace("\\", "/")
], check=True)

shutil.copyfile(LOCAL_PNG, OUT_PNG)
img = Image.open(OUT_PNG)
print("4K Thumbnail written:", OUT_PNG, "Size:", img.size, "Bytes:", os.path.getsize(OUT_PNG))
