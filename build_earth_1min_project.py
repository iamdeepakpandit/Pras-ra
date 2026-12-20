import os, shutil

PROJ = "openfilm_earth_stops_1min"
SHOTS_DIR = os.path.join(PROJ, "shots")
AUDIO_DIR = os.path.join(PROJ, "assets", "audio")
os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

SHARED_JS = r"""
const W = 1080, H = 1920;

function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function lerp(a, b, t) { return a + (b - a) * clamp(t, 0, 1); }
function easeOutCubic(t) { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }
function easeOutBack(t) {
  t = clamp(t, 0, 1);
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
}
function easeInOutQuad(t) {
  t = clamp(t, 0, 1);
  return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
}
function seededRand(seed) {
  let x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
}

function drawStars(ctx, count, t, tint = '#ffffff') {
  for (let i = 0; i < count; i++) {
    const sx = seededRand(i * 3 + 1) * W;
    const sy = seededRand(i * 3 + 2) * H;
    const r = 1.2 + seededRand(i * 3 + 3) * 2.8;
    const tw = 0.45 + 0.55 * Math.sin(t * 2.5 + i * 1.7);
    ctx.globalAlpha = tw * 0.85;
    ctx.fillStyle = tint;
    ctx.beginPath();
    ctx.arc(sx, sy, r, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

function drawRocket(ctx, x, y, scale, angle, expr = 'curious', flame = 0, t = 0) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(angle);
  ctx.scale(scale, scale);

  if (flame > 0) {
    ctx.save();
    ctx.fillStyle = '#f97316';
    ctx.beginPath();
    ctx.moveTo(-24, 118);
    ctx.lineTo(0, 118 + 80 * flame);
    ctx.lineTo(24, 118);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#fef08a';
    ctx.beginPath();
    ctx.moveTo(-13, 118);
    ctx.lineTo(0, 118 + 46 * flame);
    ctx.lineTo(13, 118);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  // Fins
  ctx.fillStyle = '#dc2626';
  ctx.strokeStyle = '#0f172a';
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(-45, 58); ctx.lineTo(-86, 124); ctx.lineTo(-44, 114); ctx.closePath();
  ctx.fill(); ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(45, 58); ctx.lineTo(86, 124); ctx.lineTo(44, 114); ctx.closePath();
  ctx.fill(); ctx.stroke();

  // Body
  ctx.fillStyle = '#f8fafc';
  ctx.beginPath();
  ctx.moveTo(0, -140);
  ctx.bezierCurveTo(70, -60, 70, 80, 50, 120);
  ctx.lineTo(-50, 120);
  ctx.bezierCurveTo(-70, 80, -70, -60, 0, -140);
  ctx.closePath();
  ctx.fill(); ctx.stroke();

  // Nose cone
  ctx.fillStyle = '#dc2626';
  ctx.beginPath();
  ctx.moveTo(0, -140);
  ctx.bezierCurveTo(40, -90, 45, -70, 48, -55);
  ctx.lineTo(-48, -55);
  ctx.bezierCurveTo(-45, -70, -40, -90, 0, -140);
  ctx.closePath();
  ctx.fill(); ctx.stroke();

  // Porthole
  ctx.fillStyle = '#0284c7';
  ctx.beginPath();
  ctx.arc(0, 14, 38, 0, Math.PI * 2);
  ctx.fill(); ctx.stroke();

  // Character face inside porthole
  ctx.fillStyle = '#fde047';
  ctx.beginPath();
  ctx.arc(0, 16, 25, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#0f172a';
  ctx.strokeStyle = '#0f172a';
  ctx.lineWidth = 3;
  if (expr === 'wide' || expr === 'panic') {
    // Wide eyes
    ctx.fillStyle = '#ffffff';
    ctx.beginPath(); ctx.arc(-9, 12, 7, 0, Math.PI * 2); ctx.arc(9, 12, 7, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#0f172a';
    ctx.beginPath(); ctx.arc(-9, 12, 3, 0, Math.PI * 2); ctx.arc(9, 12, 3, 0, Math.PI * 2); ctx.fill();
    // O mouth
    ctx.beginPath();
    if (expr === 'panic') {
      ctx.ellipse(0, 27, 7, 9, 0, 0, Math.PI * 2);
    } else {
      ctx.arc(0, 26, 5, 0, Math.PI * 2);
    }
    ctx.fill();
  } else if (expr === 'sunglasses') {
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(-20, 6, 17, 11);
    ctx.fillRect(3, 6, 17, 11);
    ctx.fillRect(-3, 9, 6, 3);
    ctx.beginPath();
    ctx.arc(0, 21, 9, 0.15 * Math.PI, 0.85 * Math.PI);
    ctx.stroke();
  } else {
    // Curious / happy smiley
    ctx.beginPath();
    ctx.arc(-8, 12, 3.8, 0, Math.PI * 2);
    ctx.arc(8, 12, 3.8, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    if (expr === 'curious') {
      ctx.arc(0, 22, 6, 0.1 * Math.PI, 0.9 * Math.PI);
    } else {
      ctx.arc(0, 20, 9, 0.1 * Math.PI, 0.9 * Math.PI);
    }
    ctx.stroke();
  }

  // Glare
  ctx.fillStyle = 'rgba(255,255,255,0.4)';
  ctx.beginPath();
  ctx.arc(-13, -3, 10, 0, Math.PI * 2);
  ctx.fill();

  ctx.restore();
}

function drawTextBox(ctx, text, y, borderColor, bgAlpha = 0.88, scale = 1, alpha = 1, fontSize = 48) {
  if (alpha <= 0.01 || !text) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(W / 2, y);
  ctx.scale(scale, scale);
  ctx.font = `800 ${fontSize}px "Mukta", "Poppins", "Noto Sans Devanagari", sans-serif`;
  const metrics = ctx.measureText(text);
  const padX = 44, padY = 24;
  const bw = Math.min(960, Math.max(360, metrics.width + padX * 2));
  const bh = fontSize + padY * 2;

  ctx.fillStyle = `rgba(11, 18, 32, ${bgAlpha})`;
  ctx.beginPath();
  ctx.roundRect(-bw / 2, -bh / 2, bw, bh, 26);
  ctx.fill();

  ctx.strokeStyle = borderColor;
  ctx.lineWidth = 5;
  ctx.stroke();

  ctx.fillStyle = '#f8fafc';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 0, 4, 900);
  ctx.restore();
}

function drawTimer(ctx, text, isRed = false, alpha = 1, scale = 1) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(905, 118);
  ctx.scale(scale, scale);

  ctx.fillStyle = isRed ? 'rgba(69, 10, 10, 0.92)' : 'rgba(15, 23, 42, 0.88)';
  ctx.beginPath();
  ctx.roundRect(-95, -42, 190, 84, 22);
  ctx.fill();

  ctx.strokeStyle = isRed ? '#ef4444' : '#38bdf8';
  ctx.lineWidth = 5;
  ctx.stroke();

  ctx.fillStyle = isRed ? '#fca5a5' : '#e0f2fe';
  ctx.font = '800 46px "Poppins", "Mukta", sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 0, 3);
  ctx.restore();
}

function drawEarth(ctx, cx, cy, r, rotDeg, cloudRotDeg) {
  ctx.save();
  // Atmosphere glow
  const glow = ctx.createRadialGradient(cx, cy, r * 0.92, cx, cy, r * 1.24);
  glow.addColorStop(0, 'rgba(56, 189, 248, 0.55)');
  glow.addColorStop(1, 'rgba(56, 189, 248, 0)');
  ctx.fillStyle = glow;
  ctx.beginPath();
  ctx.arc(cx, cy, r * 1.24, 0, Math.PI * 2);
  ctx.fill();

  // Clip circle
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.clip();

  // Ocean
  const ocean = ctx.createLinearGradient(cx - r, cy - r, cx + r, cy + r);
  ocean.addColorStop(0, '#0284c7');
  ocean.addColorStop(1, '#1d4ed8');
  ctx.fillStyle = ocean;
  ctx.fillRect(cx - r, cy - r, r * 2, r * 2);

  // Continents scrolling horizontally for 2D flat-vector spin
  const shift = ((rotDeg % 360) / 360) * (r * 2.4);
  ctx.fillStyle = '#22c55e';
  const blobs = [
    [-0.9, -0.35, 0.42, 0.28],
    [-0.2, -0.55, 0.35, 0.25],
    [0.15, -0.1, 0.48, 0.38],
    [-0.5, 0.28, 0.38, 0.32],
    [0.65, 0.22, 0.42, 0.34],
  ];
  for (let rep = -1; rep <= 1; rep++) {
    for (const [bx, by, bw, bh] of blobs) {
      const px = cx + bx * r + shift + rep * (r * 2.4);
      const py = cy + by * r;
      ctx.beginPath();
      ctx.ellipse(px, py, bw * r, bh * r, 0.25, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Clouds
  const cShift = ((cloudRotDeg % 360) / 360) * (r * 2.6);
  ctx.fillStyle = 'rgba(255, 255, 255, 0.72)';
  const clouds = [
    [-0.7, -0.6, 0.38, 0.09],
    [0.05, -0.25, 0.44, 0.10],
    [-0.3, 0.15, 0.5, 0.11],
    [0.5, 0.45, 0.36, 0.08],
  ];
  for (let rep = -1; rep <= 1; rep++) {
    for (const [bx, by, bw, bh] of clouds) {
      const px = cx + bx * r + cShift + rep * (r * 2.6);
      const py = cy + by * r;
      ctx.beginPath();
      ctx.ellipse(px, py, bw * r, bh * r, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Shading rim
  const shade = ctx.createRadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.2, cx, cy, r);
  shade.addColorStop(0, 'rgba(255,255,255,0.12)');
  shade.addColorStop(0.75, 'rgba(0,0,0,0)');
  shade.addColorStop(1, 'rgba(2,6,23,0.45)');
  ctx.fillStyle = shade;
  ctx.fillRect(cx - r, cy - r, r * 2, r * 2);

  ctx.restore();

  // Crisp outline
  ctx.strokeStyle = '#0f172a';
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.stroke();
}

function drawPerson(ctx, x, y, scale, pose = 'chai', steamPhase = 0) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);

  // Legs
  ctx.fillStyle = '#1e293b';
  ctx.strokeStyle = '#0f172a';
  ctx.lineWidth = 4;
  ctx.fillRect(-16, 22, 12, 34); ctx.strokeRect(-16, 22, 12, 34);
  ctx.fillRect(4, 22, 12, 34); ctx.strokeRect(4, 22, 12, 34);

  // Torso
  ctx.fillStyle = '#38bdf8';
  ctx.beginPath();
  ctx.roundRect(-22, -22, 44, 48, 10);
  ctx.fill(); ctx.stroke();

  // Head
  ctx.fillStyle = '#fcd34d';
  ctx.beginPath();
  ctx.arc(0, -40, 18, 0, Math.PI * 2);
  ctx.fill(); ctx.stroke();

  // Hair
  ctx.fillStyle = '#0f172a';
  ctx.beginPath();
  ctx.arc(0, -45, 18, Math.PI, Math.PI * 2);
  ctx.fill();

  // Eyes
  ctx.fillStyle = '#0f172a';
  ctx.beginPath();
  ctx.arc(-6, -40, 2.5, 0, Math.PI * 2);
  ctx.arc(6, -40, 2.5, 0, Math.PI * 2);
  ctx.fill();

  if (pose === 'chai') {
    // Cup in hand
    ctx.fillStyle = '#f8fafc';
    ctx.fillRect(18, -10, 16, 16);
    ctx.strokeRect(18, -10, 16, 16);
    // Steam
    ctx.strokeStyle = 'rgba(255,255,255,0.75)';
    ctx.lineWidth = 3;
    for (let i = 0; i < 2; i++) {
      const sy = -18 - ((steamPhase * 28 + i * 14) % 28);
      const sx = 24 + i * 6 + Math.sin(steamPhase * 6 + i) * 4;
      ctx.beginPath();
      ctx.arc(sx, sy, 3.5, 0, Math.PI * 2);
      ctx.stroke();
    }
  } else if (pose === 'thumbs') {
    ctx.fillStyle = '#fcd34d';
    ctx.beginPath();
    ctx.arc(30, -14, 9, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
    ctx.fillRect(28, -28, 7, 14);
    ctx.strokeRect(28, -28, 7, 14);
  }
  ctx.restore();
}
"""

def write_shot(num, duration, title, draw_body):
    html = f"""<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Mukta:wght@600;800&family=Poppins:wght@700;800&display=swap" rel="stylesheet">
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #020617; }}
    canvas {{ width: 1080px; height: 1920px; display: block; }}
  </style>
</head>
<body>
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const DURATION = {duration:.2f};
    {SHARED_JS}

    function drawFrame(t) {{
      ctx.clearRect(0, 0, W, H);
      {draw_body}
    }}

    window.film = {{
      frame(t) {{
        drawFrame(clamp(t, 0, DURATION));
      }}
    }};
    drawFrame(0);
  </script>
</body>
</html>
"""
    with open(os.path.join(SHOTS_DIR, f"shot{num}.html"), "w", encoding="utf-8") as f:
        f.write(html)

# SHOT 1 (0 - 4s)
write_shot(1, 4.0, "Scene 1: Hook", r"""
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#020617');
  bg.addColorStop(1, '#0f172a');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Push-in zoom 90% -> 110% over 4s
  const zoom = lerp(0.90, 1.10, t / 4.0);
  ctx.save();
  ctx.translate(W / 2, H / 2);
  ctx.scale(zoom, zoom);
  ctx.translate(-W / 2, -H / 2);

  drawStars(ctx, 75, t);

  // Earth spin ~6 deg/sec, easing to a stop at t=3.3..4.0
  let rot = t * 6.0;
  if (t > 3.2) {
    const stopP = easeOutCubic((t - 3.2) / 0.8);
    rot = 3.2 * 6.0 + (1 - stopP) * 1.5;
  }
  const cloudRot = rot * 1.35 + t * 2.5;
  drawEarth(ctx, W / 2, 930, 310, rot, cloudRot);

  // Rocket in bottom-left looking up
  const expr = t >= 3.0 ? 'wide' : 'curious';
  const bob = Math.sin(t * 2.4) * 10;
  drawRocket(ctx, 230, 1340 + bob, 0.95, 0.35, expr, 0.65 + 0.15 * Math.sin(t * 14), t);

  ctx.restore();

  // Top text drops in on "सोचो" (t=0.15..0.55)
  const topP = easeOutCubic((t - 0.15) / 0.35);
  const topY = lerp(120, 260, topP);
  drawTextBox(ctx, 'अगर धरती रुक जाए…', topY, '#38bdf8', 0.88, 1, topP, 52);

  // Bottom text pops in with bounce on "एक मिनट" (t=1.35..1.75)
  const botP = easeOutBack((t - 1.35) / 0.4);
  drawTextBox(ctx, 'सिर्फ़ 1 मिनट के लिए?', 1590, '#22c55e', 0.88, botP, clamp((t - 1.35) / 0.15, 0, 1), 50);
""")

# SHOT 2 (4 - 11s, dur 7s)
write_shot(2, 7.0, "Scene 2: 1,670 km/h", r"""
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#041226');
  bg.addColorStop(1, '#0b2545');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);
  drawStars(ctx, 50, t);

  // Earth cross-section / circle on left-center
  const ecx = 430, ecy = 1040, er = 290;
  drawEarth(ctx, ecx, ecy, er, t * 28, t * 38);

  // Dotted equator line
  ctx.save();
  ctx.strokeStyle = '#fef08a';
  ctx.lineWidth = 6;
  ctx.setLineDash([18, 14]);
  ctx.beginPath();
  ctx.moveTo(ecx - er - 30, ecy);
  ctx.lineTo(ecx + er + 30, ecy);
  ctx.stroke();
  ctx.restore();

  // Speed lines streaking off equator
  ctx.strokeStyle = 'rgba(125, 211, 252, 0.7)';
  ctx.lineWidth = 4;
  for (let i = 0; i < 6; i++) {
    const sy = ecy - 120 + i * 48;
    const sx = ecx + er - 20 + ((t * 500 + i * 90) % 240);
    ctx.beginPath();
    ctx.moveTo(sx, sy);
    ctx.lineTo(sx + 90, sy);
    ctx.stroke();
  }

  // Tiny person standing on top sipping chai
  const isThumbs = t >= 5.5;
  drawPerson(ctx, ecx, ecy - er - 56, 1.15, isThumbs ? 'thumbs' : 'chai', t);
  if (isThumbs) {
    const popS = easeOutBack((t - 5.5) / 0.3);
    ctx.save();
    ctx.translate(ecx + 55, ecy - er - 140);
    ctx.scale(popS, popS);
    ctx.font = '56px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('😌', 0, 0);
    ctx.restore();
  }

  // Rocket observing
  drawRocket(ctx, 150, 1280 + Math.sin(t * 2.5) * 8, 0.68, 0.25, 'curious', 0.4, t);

  // Speedometer gauge on right half
  const gx = 845, gy = 980, gr = 155;
  ctx.save();
  ctx.fillStyle = '#0f172a';
  ctx.strokeStyle = '#38bdf8';
  ctx.lineWidth = 8;
  ctx.beginPath(); ctx.arc(gx, gy, gr, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  // Colored arc
  ctx.strokeStyle = '#22c55e';
  ctx.lineWidth = 16;
  ctx.beginPath(); ctx.arc(gx, gy, gr - 26, Math.PI * 0.75, Math.PI * 1.6); ctx.stroke();
  ctx.strokeStyle = '#f97316';
  ctx.beginPath(); ctx.arc(gx, gy, gr - 26, Math.PI * 1.6, Math.PI * 2.25); ctx.stroke();

  // Needle sweeps 0 -> 1670 over 2.5s (t 0.5..3.0) with slight shake at top
  let needleFrac = easeInOutQuad((t - 0.5) / 2.5);
  if (t > 3.0) {
    needleFrac = 1.0 + Math.sin(t * 28) * 0.015;
  }
  const nAngle = lerp(Math.PI * 0.75, Math.PI * 2.25, needleFrac);
  ctx.strokeStyle = '#ef4444';
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.moveTo(gx, gy);
  ctx.lineTo(gx + Math.cos(nAngle) * (gr - 36), gy + Math.sin(nAngle) * (gr - 36));
  ctx.stroke();

  ctx.fillStyle = '#f8fafc';
  ctx.beginPath(); ctx.arc(gx, gy, 16, 0, Math.PI * 2); ctx.fill();

  const val = Math.round(1670 * clamp(needleFrac, 0, 1));
  ctx.font = '800 34px "Poppins", sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText(val.toLocaleString(), gx, gy + 72);
  ctx.font = '700 22px "Poppins", sans-serif';
  ctx.fillStyle = '#94a3b8';
  ctx.fillText('km/h', gx, gy + 102);
  ctx.restore();

  drawTimer(ctx, '1:00', false, clamp(t / 0.5, 0, 1));
  drawTextBox(ctx, 'आप अभी घूम रहे हैं!', 260, '#38bdf8', 0.88, 1, 1, 50);
  drawTextBox(ctx, 'भूमध्य रेखा पर रफ़्तार ≈ 1,670 km/h', 1590, '#22c55e', 0.88, 1, 1, 40);
""")

# SHOT 3 (11 - 15s, dur 4s)
write_shot(3, 4.0, "Scene 3: Earth Stops", r"""
  const stopped = t >= 0.75;
  const shakeX = (t >= 0.75 && t < 0.95) ? Math.sin(t * 140) * 16 : 0;
  const shakeY = (t >= 0.75 && t < 0.95) ? Math.cos(t * 120) * 14 : 0;

  ctx.save();
  ctx.translate(shakeX, shakeY);

  // Sky / backdrop
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  if (!stopped) {
    bg.addColorStop(0, '#0c4a6e');
    bg.addColorStop(1, '#38bdf8');
  } else {
    bg.addColorStop(0, '#450a0a');
    bg.addColorStop(1, '#ea580c');
  }
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // City buildings silhouette
  const bCols = stopped ? ['#7c2d12', '#9a3412', '#431407'] : ['#1e293b', '#334155', '#0f172a'];
  for (let i = 0; i < 6; i++) {
    const bx = i * 190 - 20;
    const bh = 380 + seededRand(i + 10) * 260;
    ctx.fillStyle = bCols[i % 3];
    ctx.fillRect(bx, 1340 - bh, 175, bh);
    // Shop awnings
    ctx.fillStyle = stopped ? '#f97316' : '#f59e0b';
    ctx.fillRect(bx + 15, 1260, 145, 32);
  }

  // Road & sidewalk
  ctx.fillStyle = stopped ? '#292524' : '#334155';
  ctx.fillRect(0, 1340, W, 580);
  ctx.fillStyle = stopped ? '#78350f' : '#64748b';
  ctx.fillRect(0, 1340, W, 65);

  // Auto-rickshaw (yellow/green)
  ctx.save();
  ctx.translate(760, 1310);
  ctx.fillStyle = '#facc15';
  ctx.strokeStyle = '#0f172a';
  ctx.lineWidth = 5;
  ctx.beginPath(); ctx.roundRect(-80, -75, 160, 85, 22); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#16a34a';
  ctx.fillRect(-80, -25, 160, 35); ctx.strokeRect(-80, -25, 160, 35);
  ctx.fillStyle = '#0f172a';
  ctx.beginPath(); ctx.arc(-48, 15, 22, 0, Math.PI * 2); ctx.arc(48, 15, 22, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // Car
  ctx.save();
  ctx.translate(180, 1320);
  ctx.fillStyle = '#38bdf8';
  ctx.strokeStyle = '#0f172a';
  ctx.lineWidth = 5;
  ctx.beginPath(); ctx.roundRect(-95, -55, 190, 65, 18); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#0f172a';
  ctx.beginPath(); ctx.arc(-55, 14, 20, 0, Math.PI * 2); ctx.arc(55, 14, 20, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // Lean forward on "तुम नहीं!" (t >= 2.3)
  const lean = t >= 2.3 ? easeOutCubic((t - 2.3) / 0.4) * 0.32 : 0;
  if (lean > 0.05) {
    ctx.strokeStyle = 'rgba(255, 237, 213, 0.85)';
    ctx.lineWidth = 6;
    for (let i = 0; i < 6; i++) {
      const ly = 1120 + i * 48;
      ctx.beginPath(); ctx.moveTo(140, ly); ctx.lineTo(310, ly); ctx.stroke();
    }
  }

  ctx.save();
  ctx.translate(450, 1340);
  ctx.rotate(lean);
  drawPerson(ctx, 0, -60, 1.4, 'stand', 0);
  ctx.restore();

  drawRocket(ctx, 320 + lean * 80, 1230, 0.82, lean, stopped ? 'wide' : 'curious', 0, t);

  // White/red flash at stop moment
  if (t >= 0.72 && t <= 0.92) {
    ctx.fillStyle = t < 0.80 ? 'rgba(255,255,255,0.88)' : 'rgba(239,68,68,0.55)';
    ctx.fillRect(0, 0, W, H);
  }

  ctx.restore();

  drawTimer(ctx, '0:59', true, 1);
  if (stopped) {
    const slam = t < 1.1 ? lerp(1.35, 1.0, easeOutCubic((t - 0.75) / 0.35)) : 1.0;
    drawTextBox(ctx, '⚠ धरती रुक गई!', 260, '#ef4444', 0.92, slam, 1, 54);
    drawTextBox(ctx, 'लेकिन आप नहीं…', 1590, '#f97316', 0.92, 1, clamp((t - 2.0) / 0.3, 0, 1), 50);
  }
""")

# SHOT 4 (15 - 23s, dur 8s)
write_shot(4, 8.0, "Scene 4: Everything Flies East", r"""
  const waveShake = (t >= 6.0 && t < 6.7) ? Math.sin(t * 110) * 14 : 0;
  ctx.save();
  ctx.translate(waveShake, waveShake * 0.6);

  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#450a0a');
  bg.addColorStop(0.6, '#9a3412');
  bg.addColorStop(1, '#431407');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Horizontal speed streaks
  ctx.strokeStyle = 'rgba(254, 215, 170, 0.5)';
  ctx.lineWidth = 5;
  for (let i = 0; i < 14; i++) {
    const sy = 380 + i * 88;
    const sx = ((t * 1500 + i * 230) % (W + 400)) - 300;
    ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 220, sy); ctx.stroke();
  }

  // Ground
  ctx.fillStyle = '#292524';
  ctx.fillRect(0, 1420, W, 500);

  // Lamppost + Rocket flapping sideways like a flag
  ctx.fillStyle = '#475569';
  ctx.fillRect(190, 900, 22, 520);
  ctx.fillStyle = '#fde047';
  ctx.beginPath(); ctx.arc(201, 895, 24, 0, Math.PI * 2); ctx.fill();
  const flap = Math.sin(t * 18) * 0.14;
  drawRocket(ctx, 315, 1020, 0.85, Math.PI * 0.48 + flap, 'panic', 0.3, t);

  // Flying objects synced to words: cars (3.3s), trees (3.9s), buildings (4.5s), people (5.2s)
  function flyObj(startT, yBase, rotSpeed, drawFn) {
    if (t < startT) return;
    const p = (t - startT) / 1.8;
    const x = lerp(-160, W + 240, p);
    const y = yBase - Math.sin(p * Math.PI) * 140;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(p * rotSpeed);
    drawFn();
    ctx.restore();
  }

  // Cars
  flyObj(3.3, 1250, 0.25, () => {
    ctx.fillStyle = '#38bdf8'; ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.roundRect(-80, -40, 160, 55, 15); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#0f172a';
    ctx.beginPath(); ctx.arc(-45, 18, 16, 0, Math.PI * 2); ctx.arc(45, 18, 16, 0, Math.PI * 2); ctx.fill();
  });
  // Trees
  flyObj(3.9, 1050, 0.4, () => {
    ctx.fillStyle = '#78350f'; ctx.fillRect(-14, 0, 28, 80);
    ctx.fillStyle = '#16a34a'; ctx.beginPath(); ctx.arc(0, -25, 55, 0, Math.PI * 2); ctx.fill();
  });
  // Buildings
  flyObj(4.5, 860, 0.2, () => {
    ctx.fillStyle = '#64748b'; ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 5;
    ctx.fillRect(-55, -90, 110, 180); ctx.strokeRect(-55, -90, 110, 180);
    ctx.fillStyle = '#fef08a';
    ctx.fillRect(-35, -60, 25, 30); ctx.fillRect(10, -60, 25, 30);
    ctx.fillRect(-35, -10, 25, 30); ctx.fillRect(10, -10, 25, 30);
  });
  // People
  flyObj(5.2, 720, 0.6, () => {
    drawPerson(ctx, 0, 0, 1.2, 'stand', 0);
  });

  // Mass wave at t >= 6.0
  if (t >= 6.0) {
    for (let i = 0; i < 5; i++) {
      flyObj(6.0 + i * 0.12, 650 + i * 160, 0.35, () => {
        ctx.fillStyle = i % 2 === 0 ? '#facc15' : '#38bdf8';
        ctx.beginPath(); ctx.roundRect(-50, -30, 100, 60, 12); ctx.fill();
      });
    }
  }

  ctx.restore();

  // "पूर्व →" badge
  ctx.save();
  ctx.fillStyle = 'rgba(15,23,42,0.85)';
  ctx.strokeStyle = '#f97316';
  ctx.lineWidth = 4;
  ctx.beginPath(); ctx.roundRect(100, 82, 230, 72, 20); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#fed7aa';
  ctx.font = '800 40px "Mukta", sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('पूर्व →', 215, 120);
  ctx.restore();

  const secLeft = 55 - Math.floor((t / 8.0) * 3.5);
  drawTimer(ctx, `0:${secLeft}`, true, 1);
  drawTextBox(ctx, 'सब कुछ पूर्व की ओर उड़ेगा!', 260, '#ef4444', 0.9, 1, 1, 48);

  // Word-by-word bottom text
  let botTxt = '';
  if (t >= 5.2) botTxt = 'गाड़ियाँ · पेड़ · इमारतें · इंसान';
  else if (t >= 4.5) botTxt = 'गाड़ियाँ · पेड़ · इमारतें';
  else if (t >= 3.9) botTxt = 'गाड़ियाँ · पेड़';
  else if (t >= 3.3) botTxt = 'गाड़ियाँ';
  if (botTxt) drawTextBox(ctx, botTxt, 1590, '#f97316', 0.92, 1, 1, 44);
""")

# SHOT 5 (23 - 30s, dur 7s)
write_shot(5, 7.0, "Scene 5: 1,000+ km/h Wind", r"""
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#292524');
  bg.addColorStop(0.5, '#7c2d12');
  bg.addColorStop(1, '#451a03');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Lightning flicker at t=5.1..5.4
  if ((t > 5.1 && t < 5.2) || (t > 5.28 && t < 5.38)) {
    ctx.fillStyle = 'rgba(255,255,255,0.65)';
    ctx.fillRect(0, 0, W, H);
  }

  // Thick wind streaks
  ctx.strokeStyle = 'rgba(255,255,255,0.65)';
  for (let i = 0; i < 20; i++) {
    ctx.lineWidth = 4 + (i % 4) * 3;
    const sy = 250 + i * 75;
    const speed = 1800 + (i % 3) * 600;
    const sx = ((t * speed + i * 190) % (W + 500)) - 400;
    ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 280, sy); ctx.stroke();
  }

  // Dust & debris
  for (let i = 0; i < 26; i++) {
    const dx = ((t * (1100 + (i % 4) * 350) + i * 150) % (W + 200)) - 100;
    const dy = 380 + seededRand(i + 40) * 1050;
    ctx.fillStyle = i % 2 === 0 ? '#a8a29e' : '#16a34a';
    ctx.beginPath();
    ctx.ellipse(dx, dy, 16, 8, t * 8 + i, 0, Math.PI * 2);
    ctx.fill();
  }

  // Rocket pushed sideways and bouncing off right edge
  let rx = lerp(180, 920, easeOutCubic(t / 3.8));
  if (t > 3.8) rx = 920 - Math.abs(Math.sin((t - 3.8) * 4)) * 180;
  drawRocket(ctx, rx, 920 + Math.sin(t * 10) * 30, 0.85, 0.75 + Math.sin(t * 16) * 0.15, 'panic', 0, t);

  // Storm cloud icon slams in at t >= 5.1
  if (t >= 5.1) {
    const sc = easeOutBack((t - 5.1) / 0.35);
    ctx.save();
    ctx.translate(540, 620);
    ctx.scale(sc, sc);
    ctx.fillStyle = '#475569';
    ctx.beginPath();
    ctx.arc(-50, 0, 55, 0, Math.PI * 2);
    ctx.arc(10, -20, 70, 0, Math.PI * 2);
    ctx.arc(70, 5, 50, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#facc15';
    ctx.beginPath();
    ctx.moveTo(0, 20); ctx.lineTo(-22, 75); ctx.lineTo(5, 75); ctx.lineTo(-10, 130); ctx.lineTo(35, 60); ctx.lineTo(5, 60); ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  // Wind gauge in lower right
  const gx = 840, gy = 1280, gr = 140;
  ctx.save();
  ctx.fillStyle = '#0f172a'; ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 7;
  ctx.beginPath(); ctx.arc(gx, gy, gr, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  const np = clamp(t / 2.2, 0, 1);
  const ang = lerp(Math.PI * 0.75, Math.PI * 2.2, np) + (np >= 1 ? Math.sin(t * 45) * 0.08 : 0);
  ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 7;
  ctx.beginPath(); ctx.moveTo(gx, gy); ctx.lineTo(gx + Math.cos(ang) * (gr - 30), gy + Math.sin(ang) * (gr - 30)); ctx.stroke();
  ctx.fillStyle = '#fca5a5'; ctx.font = '800 32px "Poppins", sans-serif'; ctx.textAlign = 'center';
  ctx.fillText('1,000+', gx, gy + 72);
  ctx.restore();

  drawTimer(ctx, '0:45', true, 1);
  drawTextBox(ctx, 'हवा भी नहीं रुकेगी!', 260, '#ef4444', 0.9, 1, 1, 52);
  const botText = t >= 4.8 ? 'दुनिया का सबसे ख़तरनाक तूफ़ान!' : 'हवा की रफ़्तार: 1,000+ km/h';
  drawTextBox(ctx, botText, 1590, '#f97316', 0.92, 1, 1, 44);
""")

# SHOT 6 (30 - 37s, dur 7s)
write_shot(6, 7.0, "Scene 6: Mega Tsunami", r"""
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#450a0a');
  bg.addColorStop(1, '#c2410c');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Coastline ground on right
  ctx.fillStyle = '#d97706';
  ctx.fillRect(420, 1340, 660, 580);

  // Houses & lighthouse on right
  const submerged = t >= 4.9;
  const tilt = submerged ? (t - 4.9) * 0.25 : 0;

  // Lighthouse
  ctx.save();
  ctx.translate(930, 1340);
  ctx.rotate(tilt * 0.5);
  ctx.fillStyle = '#f8fafc'; ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(-35, 0); ctx.lineTo(-20, -260); ctx.lineTo(20, -260); ctx.lineTo(35, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#ef4444'; ctx.fillRect(-26, -150, 52, 45);
  if (!submerged && Math.sin(t * 8) > 0) {
    ctx.fillStyle = 'rgba(254, 240, 138, 0.5)';
    ctx.beginPath(); ctx.moveTo(0, -260); ctx.lineTo(-220, -320); ctx.lineTo(-220, -200); ctx.closePath(); ctx.fill();
  }
  ctx.restore();

  // Tiny houses
  for (let i = 0; i < 3; i++) {
    ctx.save();
    ctx.translate(580 + i * 115, 1340 + (submerged ? -Math.sin(t * 4 + i) * 18 : 0));
    ctx.rotate(tilt * (i % 2 === 0 ? 1 : -1));
    ctx.fillStyle = '#fef3c7'; ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 4;
    ctx.fillRect(-35, -65, 70, 65); ctx.strokeRect(-35, -65, 70, 65);
    ctx.fillStyle = '#dc2626';
    ctx.beginPath(); ctx.moveTo(-42, -65); ctx.lineTo(0, -105); ctx.lineTo(42, -65); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
  }

  // Giant wave rising 20% -> 70% height and crashing right
  const waveProg = t < 2.8 ? easeOutCubic(t / 2.8) * 0.45 : (t < 4.2 ? 0.45 + ((t - 2.8) / 1.4) * 0.15 : 0.60 + easeOutCubic((t - 4.2) / 1.4) * 0.40);
  const waveFrontX = lerp(340, 1140, waveProg);
  const waveH = lerp(350, 1150, clamp(t / 3.5, 0, 1));

  ctx.save();
  ctx.fillStyle = 'rgba(2, 132, 199, 0.90)';
  ctx.beginPath();
  ctx.moveTo(0, 1450);
  ctx.lineTo(0, 1450 - waveH);
  ctx.quadraticCurveTo(waveFrontX * 0.85, 1450 - waveH - 90, waveFrontX, 1450 - waveH * 0.35);
  ctx.lineTo(waveFrontX + 60, 1450);
  ctx.closePath();
  ctx.fill();

  // Foam crest
  ctx.fillStyle = '#e0f2fe';
  ctx.beginPath();
  ctx.arc(waveFrontX - 25, 1450 - waveH * 0.72, 65, 0, Math.PI * 2);
  ctx.arc(waveFrontX + 15, 1450 - waveH * 0.58, 52, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Rocket surfing on a floating door
  const surfX = lerp(160, 740, clamp((t - 1.5) / 5.0, 0, 1));
  const surfY = 1450 - waveH * 0.55 + Math.sin(t * 7) * 14;
  ctx.save();
  ctx.translate(surfX, surfY);
  ctx.rotate(-0.18 + Math.sin(t * 6) * 0.08);
  ctx.fillStyle = '#92400e'; ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 4;
  ctx.fillRect(-75, 45, 150, 22); ctx.strokeRect(-75, 45, 150, 22);
  drawRocket(ctx, 0, -25, 0.68, 0.1, 'curious', 0, t);
  ctx.restore();

  drawTimer(ctx, '0:38', true, 1);
  drawTextBox(ctx, 'समंदर चढ़ आएँगे!', 260, '#ef4444', 0.9, 1, 1, 52);
  drawTextBox(ctx, 'तटीय शहर पल भर में डूबेंगे', 1590, '#f97316', 0.92, 1, 1, 46);
""")

# SHOT 7 (37 - 42s, dur 5s)
write_shot(7, 5.0, "Scene 7: Quakes & Volcanoes", r"""
  const shakeX = Math.sin(t * 85) * 8;
  const shakeY = Math.cos(t * 95) * 8;
  ctx.save();
  ctx.translate(shakeX, shakeY);

  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#450a0a');
  bg.addColorStop(0.55, '#991b1b');
  bg.addColorStop(1, '#1c1917');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Volcano in background
  ctx.fillStyle = '#44403c';
  ctx.beginPath();
  ctx.moveTo(460, 1080); ctx.lineTo(660, 620); ctx.lineTo(780, 620); ctx.lineTo(980, 1080);
  ctx.closePath(); ctx.fill();

  // Eruption at t >= 3.0
  if (t >= 3.0) {
    const ep = (t - 3.0) / 2.0;
    ctx.fillStyle = '#f97316';
    for (let i = 0; i < 14; i++) {
      const lx = 720 + Math.sin(i * 2.1) * 140 * ep;
      const ly = 620 - Math.sin(clamp(ep * 1.4, 0, 1) * Math.PI) * (220 + (i % 3) * 80);
      ctx.beginPath(); ctx.arc(lx, ly, 16, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = 'rgba(120, 113, 108, 0.75)';
    ctx.beginPath(); ctx.arc(720, 520 - ep * 120, 90 + ep * 60, 0, Math.PI * 2); ctx.fill();
  }

  // Surface crust & cutaway magma
  ctx.fillStyle = '#78350f';
  ctx.fillRect(0, 1080, W, 130);
  const magmaPulse = 0.8 + 0.2 * Math.sin(t * 10);
  const mag = ctx.createLinearGradient(0, 1210, 0, H);
  mag.addColorStop(0, `rgba(249, 115, 22, ${magmaPulse})`);
  mag.addColorStop(1, '#dc2626');
  ctx.fillStyle = mag;
  ctx.fillRect(0, 1210, W, 710);

  // Glowing branching cracks
  ctx.strokeStyle = '#fde047';
  ctx.lineWidth = 7;
  const crackProg = clamp(t / 2.5, 0, 1);
  ctx.beginPath();
  ctx.moveTo(220, 1080); ctx.lineTo(260, 1080 + 65 * crackProg); ctx.lineTo(210, 1080 + 130 * crackProg);
  ctx.moveTo(520, 1080); ctx.lineTo(490, 1080 + 70 * crackProg); ctx.lineTo(540, 1080 + 130 * crackProg);
  ctx.stroke();

  drawRocket(ctx, 250, 860 + Math.sin(t * 8) * 16, 0.85, -0.15, 'panic', 0.7, t);

  ctx.restore();

  const secNum = Math.max(1, 10 - Math.floor(t * 1.6));
  const timerPulse = 1.0 + 0.12 * Math.sin(t * Math.PI * 2);
  drawTimer(ctx, `0:${secNum < 10 ? '0' + secNum : secNum}`, true, 1, timerPulse);
  drawTextBox(ctx, 'धरती के अंदर भी हलचल!', 260, '#ef4444', 0.92, 1, 1, 50);
  drawTextBox(ctx, 'भूकंप · ज्वालामुखी', 1590, '#f97316', 0.92, 1, 1, 50);
""")

# SHOT 8 (42 - 48s, dur 6s)
write_shot(8, 6.0, "Scene 8: Sunny Resolution", r"""
  // Sunny blue sky & green hills
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, '#0284c7');
  sky.addColorStop(1, '#7dd3fc');
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  // Calm spinning Earth in sky behind
  drawEarth(ctx, 540, 620, 175, t * 8, t * 11);

  // Green hills
  ctx.fillStyle = '#22c55e';
  ctx.beginPath(); ctx.arc(280, 1520, 480, Math.PI, 0); ctx.fill();
  ctx.fillStyle = '#16a34a';
  ctx.beginPath(); ctx.arc(820, 1560, 520, Math.PI, 0); ctx.fill();
  ctx.fillRect(0, 1450, W, 470);

  // Palm tree & hammock
  ctx.strokeStyle = '#78350f'; ctx.lineWidth = 28;
  ctx.beginPath(); ctx.moveTo(180, 1500); ctx.quadraticCurveTo(210, 1180, 260, 960); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(880, 1500); ctx.quadraticCurveTo(850, 1180, 810, 960); ctx.stroke();

  // Palm leaves swaying
  ctx.fillStyle = '#15803d';
  for (let i = 0; i < 4; i++) {
    ctx.save();
    ctx.translate(260, 960);
    ctx.rotate(-0.8 + i * 0.55 + Math.sin(t * 2.2) * 0.06);
    ctx.beginPath(); ctx.ellipse(75, 0, 85, 22, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  // Hammock
  const sway = Math.sin(t * 2.0) * 14;
  ctx.strokeStyle = '#fef3c7'; ctx.lineWidth = 14;
  ctx.beginPath(); ctx.moveTo(235, 1160); ctx.quadraticCurveTo(540, 1290 + sway, 835, 1160); ctx.stroke();

  // Rocket relaxing in sunglasses
  drawRocket(ctx, 540, 1150 + sway * 0.7, 0.78, Math.PI * 0.45 + Math.sin(t * 2) * 0.05, 'sunglasses', 0, t);

  // Moon teaser icon (appears t=2.8..4.5 then vanishes)
  if (t >= 2.6 && t <= 4.7) {
    const mAlpha = t < 3.2 ? (t - 2.6) / 0.6 : (t > 4.0 ? 1 - (t - 4.0) / 0.7 : 1);
    ctx.save();
    ctx.globalAlpha = clamp(mAlpha, 0, 1);
    ctx.fillStyle = '#e2e8f0';
    ctx.beginPath(); ctx.arc(920, 420, 48, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#94a3b8';
    ctx.beginPath(); ctx.arc(905, 405, 10, 0, Math.PI * 2); ctx.arc(935, 435, 7, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  // Subscribe bell bouncing in bottom corner last 1.5s
  if (t >= 4.5) {
    const bScale = easeOutBack((t - 4.5) / 0.35);
    ctx.save();
    ctx.translate(930, 1740);
    ctx.scale(bScale, bScale);
    ctx.fillStyle = '#ef4444';
    ctx.beginPath(); ctx.roundRect(-65, -42, 130, 84, 20); ctx.fill();
    ctx.font = '44px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('🔔', 0, 4);
    ctx.restore();
  }

  // Bright white wipe from 0:00 timer (t 0..0.45)
  if (t < 0.45) {
    drawTimer(ctx, '0:00', true, 1 - t / 0.45);
    ctx.fillStyle = `rgba(255,255,255,${1 - t / 0.45})`;
    ctx.fillRect(0, 0, W, H);
  }

  drawTextBox(ctx, 'शुक्र है, धरती घूमती रहती है! 🌍', 260, '#22c55e', 0.88, 1, 1, 46);
  if (t >= 2.8) {
    drawTextBox(ctx, 'अगला वीडियो: अगर चाँद ग़ायब हो जाए?', 1590, '#38bdf8', 0.9, 1, clamp((t - 2.8) / 0.3, 0, 1), 42);
  }
""")

# Write film.html
film_html = """<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>अगर धरती 1 मिनट के लिए रुक जाए?</title>
</head>
<body>
  <section><iframe src="shots/shot1.html#t=0,4.0" at="0.0"></iframe></section>
  <section><iframe src="shots/shot2.html#t=0,7.0" at="4.0"></iframe></section>
  <section><iframe src="shots/shot3.html#t=0,4.0" at="11.0"></iframe></section>
  <section><iframe src="shots/shot4.html#t=0,8.0" at="15.0"></iframe></section>
  <section><iframe src="shots/shot5.html#t=0,7.0" at="23.0"></iframe></section>
  <section><iframe src="shots/shot6.html#t=0,7.0" at="30.0"></iframe></section>
  <section><iframe src="shots/shot7.html#t=0,5.0" at="37.0"></iframe></section>
  <section><iframe src="shots/shot8.html#t=0,6.0" at="42.0"></iframe></section>
  <section><audio src="assets/audio/earth_1min_soundtrack.mp3" at="0"></audio></section>
</body>
</html>
"""
with open(os.path.join(PROJ, "film.html"), "w", encoding="utf-8") as f:
    f.write(film_html)

print("Built OpenFilm project:", PROJ)
