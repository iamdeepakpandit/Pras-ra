import os
import shutil

PROJ_DIR = "openfilm_solar_flare"
os.makedirs(os.path.join(PROJ_DIR, "shots"), exist_ok=True)
os.makedirs(os.path.join(PROJ_DIR, "assets", "images"), exist_ok=True)
os.makedirs(os.path.join(PROJ_DIR, "assets", "audio"), exist_ok=True)

# 1. Copy Audio and Images
src_audio = "assets/solar_flare/audio/solar_flare_soundtrack.mp3"
dest_audio = os.path.join(PROJ_DIR, "assets", "audio", "solar_flare_soundtrack.mp3")
shutil.copyfile(src_audio, dest_audio)

for i in range(1, 6):
    src_plate = f"assets/solar_flare/images/plate_{i}.png"
    dest_plate = os.path.join(PROJ_DIR, "assets", "images", f"plate_{i}.png")
    shutil.copyfile(src_plate, dest_plate)

print("Assets copied into openfilm_solar_flare successfully.")

# 2. Generate film.html
film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>What if a Carrington Super-Flare Hit Earth Today? (Ultimate Hybrid Style)</title>
  <meta name="viewport" content="width=1080, height=1920">
  <meta name="film-format" content="1080x1920">
  <meta name="film-fps" content="30">
  <meta name="film-duration" content="48.00">
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
  </style>
</head>
<body>
  <audio id="soundtrack" src="assets/audio/solar_flare_soundtrack.mp3" preload="auto"></audio>

  <!-- Act 1: Cinematic 3D + Kurzgesagt Scale Comparison (0.00s - 7.00s) -->
  <iframe src="shots/shot1.html" data-duration="7.00"></iframe>

  <!-- Act 2: Vox Archival Collage & Forensic Evidence (7.00s - 17.00s) -->
  <iframe src="shots/shot2.html" data-duration="10.00"></iframe>

  <!-- Act 3: 3D Exploded Teardown & Isometric System (17.00s - 28.50s) -->
  <iframe src="shots/shot3.html" data-duration="11.50"></iframe>

  <!-- Act 4: Dark HUD Telemetry & Critical Hazard Collapse (28.50s - 39.00s) -->
  <iframe src="shots/shot4.html" data-duration="10.50"></iframe>

  <!-- Act 5: Kinetic Typography Slam & Aurora Earth Climax (39.00s - 48.00s) -->
  <iframe src="shots/shot5.html" data-duration="9.00"></iframe>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "film.html"), "w", encoding="utf-8") as f:
    f.write(film_html)

# 3. Common HUD styling helper script for shots
common_hud_js = """
function drawCard(ctx, text, subtext, x, y, accentColor) {
  ctx.save();
  ctx.translate(x, y);
  const pillW = 920;
  const pillH = subtext ? 130 : 90;

  ctx.fillStyle = 'rgba(10, 14, 24, 0.88)';
  ctx.strokeStyle = accentColor || '#38bdf8';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.roundRect(-pillW / 2, -pillH / 2, pillW, pillH, 20);
  ctx.fill();
  ctx.stroke();

  ctx.textAlign = 'center';
  ctx.fillStyle = '#ffffff';
  ctx.font = '900 36px "Arial Black", sans-serif';
  ctx.fillText(text, 0, subtext ? -10 : 12);

  if (subtext) {
    ctx.fillStyle = accentColor || '#38bdf8';
    ctx.font = 'bold 22px sans-serif';
    ctx.fillText(subtext, 0, 34);
  }
  ctx.restore();
}
"""

# Shot 1: Cinematic 3D + Kurzgesagt Scale Comparison (7.0s)
shot1_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 1: Cosmic Scale Hook</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #04040a; }}
    canvas {{ width: 1080px; height: 1920px; }}
    .hidden-img {{ display: none; }}
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/plate_1.png" alt="Plate 1" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = 7.00;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          // Subtle orbital push-in (scale 1.00 -> 1.06)
          const scale = 1.0 + (t / DURATION) * 0.06;
          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(scale, scale);
          ctx.drawImage(bgImg, -W / 2, -H / 2, W, H);
          ctx.restore();
        }}

        // Plasma Ejection Filament Wave
        ctx.save();
        ctx.strokeStyle = 'rgba(255, 200, 60, 0.7)';
        ctx.lineWidth = 6;
        ctx.setLineDash([20, 15]);
        ctx.beginPath();
        const arcProgress = Math.min(1.0, t / 4.0);
        ctx.arc(300, 1500, 950, -Math.PI / 2.5, -Math.PI / 2.5 + arcProgress * 0.75);
        ctx.stroke();
        ctx.restore();

        // Kurzgesagt Relative Scale Benchmark Window
        const benchX = 720, benchY = 650;
        ctx.save();
        ctx.translate(benchX, benchY);

        // Circular magnifying benchmark
        ctx.fillStyle = 'rgba(15, 23, 42, 0.9)';
        ctx.strokeStyle = '#f59e0b';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.arc(0, 0, 180, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Earth tiny scale dot inside
        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.arc(-80, 20, 12, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 18px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("EARTH: 12,742 KM", -55, 26);

        // Huge CME loop vector arc inside benchmark
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 14;
        ctx.beginPath();
        ctx.arc(40, -120, 130, Math.PI * 0.3, Math.PI * 0.85);
        ctx.stroke();

        ctx.fillStyle = '#ef4444';
        ctx.font = '900 20px "Arial Black", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("CME LOOP: 380,000 KM", 0, 110);
        ctx.font = 'bold 16px sans-serif';
        ctx.fillStyle = '#fbbf24';
        ctx.fillText("(30x EARTHS STACKED!)", 0, 135);
        ctx.restore();

        // Header Title Card
        drawCard(ctx, "SUPER-FLARE LAUNCH: CLASS X-50+", "DIRECT EARTH IMPACT TRAJECTORY", W / 2, 200, '#f59e0b');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot1.html"), "w", encoding="utf-8") as f:
    f.write(shot1_html)

# Shot 2: Vox Archival Collage & Forensic Evidence (10.0s)
shot2_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 2: Vox Archival Evidence</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #ebdcd0; }}
    canvas {{ width: 1080px; height: 1920px; }}
    .hidden-img {{ display: none; }}
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/plate_2.png" alt="Plate 2" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = 10.00;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          ctx.drawImage(bgImg, 0, 0, W, H);
        }}

        // Telegram Morse Tape sliding across
        const tapeY = 1420;
        const tapeOffset = (t * 120) % 600;
        ctx.save();
        ctx.fillStyle = '#fef08a';
        ctx.strokeStyle = '#ca8a04';
        ctx.lineWidth = 3;
        ctx.shadowColor = 'rgba(0,0,0,0.25)';
        ctx.shadowBlur = 12;
        ctx.fillRect(60, tapeY, W - 120, 90);
        ctx.strokeRect(60, tapeY, W - 120, 90);
        ctx.shadowBlur = 0;

        ctx.fillStyle = '#1e293b';
        ctx.font = 'bold 26px "Courier New", monospace';
        ctx.textAlign = 'left';
        ctx.fillText("••-• •- -•- •  CARRINGTON 1859: WIRES ON FIRE  -• •-•• --", 100 - tapeOffset * 0.5, tapeY + 52);
        ctx.restore();

        // Forensic Telegraph Key Cutout with electrical sparks
        const keyX = W / 2, keyY = 1680;
        ctx.save();
        ctx.translate(keyX, keyY);
        // Brass base
        ctx.fillStyle = '#b45309';
        ctx.fillRect(-200, -30, 400, 60);
        // Pivot lever
        ctx.fillStyle = '#d97706';
        ctx.fillRect(-160, -60, 320, 25);
        // Contact point spark
        if (Math.sin(t * 18) > 0.2) {{
          ctx.strokeStyle = '#38bdf8';
          ctx.lineWidth = 5;
          ctx.beginPath();
          ctx.moveTo(120, -35);
          ctx.lineTo(135 + Math.sin(t * 30) * 20, -75);
          ctx.lineTo(150, -45);
          ctx.stroke();

          ctx.fillStyle = '#fef08a';
          ctx.font = 'bold 20px sans-serif';
          ctx.fillText("⚡ 1,000V INDUCED ARC", 50, -95);
        }}
        ctx.restore();

        // Upper Vox Card
        drawCard(ctx, "THE 1859 CARRINGTON EVENT", "TELEGRAPH WIRES MELTED • BATTERIES DISCONNECTED", W / 2, 200, '#b91c1c');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot2.html"), "w", encoding="utf-8") as f:
    f.write(shot2_html)

# Shot 3: 3D Exploded Teardown & Isometric System (11.5s)
shot3_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 3: 3D Exploded Teardown</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0e121c; }}
    canvas {{ width: 1080px; height: 1920px; }}
    .hidden-img {{ display: none; }}
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/plate_3.png" alt="Plate 3" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = 11.50;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          ctx.drawImage(bgImg, 0, 0, W, H);
        }}

        // 3D Exploded Substation Transformer Animation
        // Parts separate along Y & X axis over first 4 seconds
        const sepProgress = Math.min(1.0, t / 4.0);
        const sepY = sepProgress * 140;
        const sepX = sepProgress * 110;

        const cx = W / 2, cy = 950;

        ctx.save();
        ctx.translate(cx, cy);

        // 1. Ceramic High-Voltage Bushings (separate UP)
        ctx.save();
        ctx.translate(0, -220 - sepY);
        // Three porcelain fins
        for (let bx of [-120, 0, 120]) {{
          ctx.fillStyle = '#94a3b8';
          ctx.fillRect(bx - 18, -100, 36, 120);
          for (let fy = -80; fy < 10; fy += 20) {{
            ctx.fillStyle = '#cbd5e1';
            ctx.beginPath();
            ctx.ellipse(bx, fy, 32, 10, 0, 0, Math.PI * 2);
            ctx.fill();
          }}
        }}
        // Bushing Callout
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(138, -60);
        ctx.lineTo(260, -110);
        ctx.lineTo(340, -110);
        ctx.stroke();
        ctx.fillStyle = '#38bdf8';
        ctx.font = 'bold 20px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("500kV BUSHINGS", 260, -125);
        ctx.restore();

        // 2. Transformer Steel Tank Shell (ghosted X-ray wireframe)
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.45)';
        ctx.lineWidth = 4;
        ctx.strokeRect(-240, -140, 480, 320);

        // 3. Copper Core Induction Windings (separate horizontally -X and +X)
        // Left Coil
        ctx.save();
        ctx.translate(-sepX, 0);
        ctx.fillStyle = '#d97706';
        ctx.fillRect(-180, -100, 130, 240);
        // Hot glowing magnetic flux lines
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 3;
        for (let ly = -80; ly <= 120; ly += 30) {{
          ctx.beginPath();
          ctx.moveTo(-180, ly);
          ctx.lineTo(-50, ly);
          ctx.stroke();
        }}
        ctx.restore();

        // Right Coil
        ctx.save();
        ctx.translate(sepX, 0);
        ctx.fillStyle = '#d97706';
        ctx.fillRect(50, -100, 130, 240);
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 3;
        for (let ly = -80; ly <= 120; ly += 30) {{
          ctx.beginPath();
          ctx.moveTo(50, ly);
          ctx.lineTo(180, ly);
          ctx.stroke();
        }}
        ctx.restore();

        // Critical Core Overheating Callout
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(180 + sepX, 40);
        ctx.lineTo(300, 120);
        ctx.lineTo(380, 120);
        ctx.stroke();
        ctx.fillStyle = '#ef4444';
        ctx.font = '900 22px "Arial Black", sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("MAGNETIC SATURATION", 240, 150);
        ctx.font = 'bold 18px sans-serif';
        ctx.fillStyle = '#f87171';
        ctx.fillText("CORE MELTDOWN AT 1,200°C", 240, 175);

        ctx.restore();

        // Lower Isometric Power Grid Nodes (tripping in cascade)
        const isoY = 1580;
        ctx.save();
        ctx.translate(W / 2, isoY);
        for (let i = 0; i < 5; i++) {{
          const nx = (i - 2) * 190;
          const ny = Math.abs(i - 2) * 45;
          const isTripped = t > (6.0 + i * 0.9);

          ctx.fillStyle = isTripped ? '#ef4444' : '#22c55e';
          ctx.beginPath();
          ctx.arc(nx, ny, 24, 0, Math.PI * 2);
          ctx.fill();

          if (isTripped) {{
            // Pulse shockwave ring
            const pR = 24 + ((t * 40 + i * 20) % 45);
            ctx.strokeStyle = 'rgba(239, 68, 68, 0.6)';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(nx, ny, pR, 0, Math.PI * 2);
            ctx.stroke();
          }}
        }}
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 22px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("CASCADE GRID FAILURE: SUBSTATIONS TRIPPING", 0, 120);
        ctx.restore();

        // Header Card
        drawCard(ctx, "3D TEARDOWN: 500kV TRANSFORMER", "GEOMAGNETIC CURRENTS MELT CORES", W / 2, 200, '#38bdf8');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot3.html"), "w", encoding="utf-8") as f:
    f.write(shot3_html)

# Shot 4: Dark HUD Telemetry & Critical Failure (10.5s)
shot4_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 4: Dark HUD Telemetry</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #06080e; }}
    canvas {{ width: 1080px; height: 1920px; }}
    .hidden-img {{ display: none; }}
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/plate_4.png" alt="Plate 4" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = 10.50;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          ctx.drawImage(bgImg, 0, 0, W, H);
        }}

        // Central Red Emergency HUD Box
        const boxX0 = 80, boxY0 = 420;
        const boxW = W - 160, boxH = 920;
        ctx.save();
        ctx.fillStyle = 'rgba(15, 23, 42, 0.92)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.strokeRect(boxX0, boxY0, boxW, boxH);
        ctx.fillRect(boxX0, boxY0, boxW, boxH);

        // Flashing Emergency Banner
        const flash = Math.sin(t * 10) > 0;
        ctx.fillStyle = flash ? '#ef4444' : '#7f1d1d';
        ctx.fillRect(boxX0 + 30, boxY0 + 30, boxW - 60, 80);
        ctx.fillStyle = '#ffffff';
        ctx.font = '900 34px "Arial Black", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("CRITICAL SYSTEM TOTAL BLACKOUT", W / 2, boxY0 + 82);

        // Telemetry Metrics
        ctx.textAlign = 'left';
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 24px sans-serif';

        // 1. GPS Satellites
        ctx.fillText("GLOBAL GPS CONSTELLATION:", boxX0 + 60, boxY0 + 190);
        ctx.fillStyle = '#ef4444';
        ctx.font = '900 32px "Arial Black", sans-serif';
        ctx.fillText("OFFLINE [0 / 31 LOCK]", boxX0 + 60, boxY0 + 235);

        // 2. Grid Frequency Drop Gauge
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 24px sans-serif';
        ctx.fillText("GRID FREQUENCY TARGET: 60.00 Hz", boxX0 + 60, boxY0 + 330);
        const freq = Math.max(47.2, 60.0 - t * 1.2).toFixed(2);
        ctx.fillStyle = '#ef4444';
        ctx.font = '900 48px "Arial Black", sans-serif';
        ctx.fillText(freq + " Hz  (TRIPPED)", boxX0 + 60, boxY0 + 395);

        // 3. Population Disconnected Counter
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 24px sans-serif';
        ctx.fillText("POPULATION WITHOUT POWER:", boxX0 + 60, boxY0 + 490);
        const count = Math.min(4850000000, Math.floor((t / DURATION) * 4850000000));
        ctx.fillStyle = '#f59e0b';
        ctx.font = '900 52px "Arial Black", sans-serif';
        ctx.fillText(count.toLocaleString() + " PEOPLE", boxX0 + 60, boxY0 + 560);

        // 4. Critical Infrastructure Status Icons
        const icons = [
          {{ label: "INTERNET", status: "SEVERED" }},
          {{ label: "WATER PUMPS", status: "HALTED" }},
          {{ label: "BANKING", status: "FROZEN" }}
        ];
        icons.forEach((ic, idx) => {{
          const iy = boxY0 + 660 + idx * 75;
          ctx.fillStyle = '#ffffff';
          ctx.font = 'bold 24px sans-serif';
          ctx.fillText("• " + ic.label + ":", boxX0 + 60, iy);
          ctx.fillStyle = '#ef4444';
          ctx.font = '900 24px "Arial Black", sans-serif';
          ctx.fillText(ic.status, boxX0 + 320, iy);
        }});

        ctx.restore();

        // Header Title
        drawCard(ctx, "CIVILIZATION COLLAPSE IN MINUTES", "INTERNET • SATELLITES • WATER HALTED", W / 2, 200, '#ef4444');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot4.html"), "w", encoding="utf-8") as f:
    f.write(shot4_html)

# Shot 5: Kinetic Typography Slam & Aurora Earth Climax (9.0s)
shot5_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 5: Kinetic Typography Climax</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #020308; }}
    canvas {{ width: 1080px; height: 1920px; }}
    .hidden-img {{ display: none; }}
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/plate_5.png" alt="Plate 5" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = 9.00;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          // Camera slowly orbits upward
          const scale = 1.0 + (t / DURATION) * 0.05;
          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(scale, scale);
          ctx.drawImage(bgImg, -W / 2, -H / 2, W, H);
          ctx.restore();
        }}

        // Dynamic Shimmering Auroral Wave across Earth
        ctx.save();
        ctx.fillStyle = 'rgba(239, 68, 68, ' + (0.15 + 0.08 * Math.sin(t * 3)) + ')';
        ctx.beginPath();
        ctx.ellipse(W / 2, 1000, 520, 240, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // 3 Kinetic Typography Beat Cards
        // Card 1: 0.0s - 3.0s
        if (t < 3.0) {{
          drawCard(ctx, "CIVILIZATION IN THE DARK", "EVERY 150 YEARS, A SUPER-FLARE STRIKES", W / 2, 700, '#ef4444');
        }}
        // Card 2: 3.0s - 6.0s
        else if (t < 6.0) {{
          drawCard(ctx, "10 YEARS TO REBUILD THE GRID", "REPLACEMENT TRANSFORMERS TAKE YEARS TO MANUFACTURE", W / 2, 700, '#f59e0b');
        }}
        // Card 3: 6.0s - 9.0s (Final Call to Action)
        else {{
          drawCard(ctx, "WE ARE 40 YEARS OVERDUE!", "SUBSCRIBE • STAY CURIOUS • PREPARE", W / 2, 700, '#38bdf8');
        }}

        // Permanent Bottom Outro HUD
        drawCard(ctx, "SOLAR STORM RECOVERY HORIZON", "PREDICTION WINDOW: NOW", W / 2, 1680, '#38bdf8');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot5.html"), "w", encoding="utf-8") as f:
    f.write(shot5_html)

print("OpenFilm Solar Flare project scaffolded with 5 shots successfully!")
