import os
import shutil

PROJ_DIR = "openfilm_earth_stops"
os.makedirs(os.path.join(PROJ_DIR, "shots"), exist_ok=True)
os.makedirs(os.path.join(PROJ_DIR, "assets", "images"), exist_ok=True)
os.makedirs(os.path.join(PROJ_DIR, "assets", "audio"), exist_ok=True)

# Common Dark HUD & Kinetic Typography helper script
common_hud_js = """
function drawCard(ctx, text, subtext, x, y, accentColor) {
  ctx.save();
  ctx.translate(x, y);
  const pillW = 940;
  const pillH = subtext ? 130 : 90;

  ctx.fillStyle = 'rgba(6, 10, 20, 0.92)';
  ctx.strokeStyle = accentColor || '#38bdf8';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.roundRect(-pillW / 2, -pillH / 2, pillW, pillH, 16);
  ctx.fill();
  ctx.stroke();

  // Corner HUD Tech Accents
  ctx.strokeStyle = accentColor || '#38bdf8';
  ctx.lineWidth = 2;
  const cw = 14;
  ctx.strokeRect(-pillW / 2 + 6, -pillH / 2 + 6, cw, cw);
  ctx.strokeRect(pillW / 2 - 6 - cw, -pillH / 2 + 6, cw, cw);
  ctx.strokeRect(-pillW / 2 + 6, pillH / 2 - 6 - cw, cw, cw);
  ctx.strokeRect(pillW / 2 - 6 - cw, pillH / 2 - 6 - cw, cw, cw);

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

# Shot 1: Dark HUD Earth Spin & Sudden Deceleration Jolt (10.0s)
shot1_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 1: Dark HUD Cosmic Spin</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #030611; }}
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
    const DURATION = 10.00;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          const scale = 1.0 + (t / DURATION) * 0.05;
          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(scale, scale);
          ctx.drawImage(bgImg, -W / 2, -H / 2, W, H);
          ctx.restore();
        }}

        // At t >= 7.6s, sudden deceleration screech & shockwave ring
        if (t >= 7.6) {{
          const haltT = t - 7.6;
          const rShock = 440 + haltT * 300;
          ctx.save();
          ctx.strokeStyle = 'rgba(239, 68, 68, ' + Math.max(0, 1 - haltT / 2.2) + ')';
          ctx.lineWidth = 8;
          ctx.beginPath();
          ctx.arc(W / 2, 950, rShock, 0, Math.PI * 2);
          ctx.stroke();

          ctx.strokeStyle = 'rgba(255, 255, 255, ' + Math.max(0, 1 - haltT / 1.5) + ')';
          ctx.lineWidth = 4;
          ctx.beginPath();
          ctx.arc(W / 2, 950, rShock * 0.7, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }}

        // Dark HUD Telemetry Console Box
        ctx.save();
        ctx.translate(W / 2, 1480);
        ctx.fillStyle = 'rgba(6, 10, 20, 0.94)';
        ctx.strokeStyle = (t >= 7.6) ? '#ef4444' : '#f59e0b';
        ctx.lineWidth = 4;
        ctx.strokeRect(-440, -80, 880, 160);
        ctx.fillRect(-440, -80, 880, 160);

        ctx.textAlign = 'center';
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("PLANETARY ROTATION VELOCITY MATRIX", 0, -32);

        ctx.fillStyle = (t >= 7.6) ? '#ef4444' : '#f59e0b';
        ctx.font = '900 48px "Arial Black", sans-serif';
        const spdText = (t >= 7.6) ? "DECELERATION JOLT: 0 MPH!" : "1,037 MPH (1,670 KM/H)";
        ctx.fillText(spdText, 0, 30);
        ctx.restore();

        // Header Title Card
        drawCard(ctx, "WHAT IF EARTH STOPPED FOR 1 SECOND?", "THE SUPERSONIC INERTIAL DISASTER", W / 2, 200, '#f59e0b');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot1.html"), "w", encoding="utf-8") as f:
    f.write(shot1_html)

# Shot 2: Dark HUD Supersonic Mach 1.3 Collapse (11.5s) - NO BEIGE PAPER!
shot2_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 2: Dark HUD Supersonic Collapse</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #040714; }}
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
    const DURATION = 11.50;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    const debris = [];
    for (let i = 0; i < 50; i++) {{
      debris.push({{
        x: (i * 24) % 1080,
        y: 620 + (i * 19) % 600,
        w: 14 + (i % 22),
        h: 8 + (i % 16),
        spd: 380 + (i % 260),
        rot: i * 0.4
      }});
    }}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          ctx.drawImage(bgImg, 0, 0, W, H);
        }}

        // Central Dark Tactical Telemetry Console
        const boxX0 = 70, boxY0 = 420;
        const boxW = W - 140, boxH = 960;
        ctx.save();
        ctx.fillStyle = 'rgba(8, 14, 28, 0.94)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.strokeRect(boxX0, boxY0, boxW, boxH);
        ctx.fillRect(boxX0, boxY0, boxW, boxH);

        // Header Alert
        ctx.fillStyle = '#dc2626';
        ctx.fillRect(boxX0 + 30, boxY0 + 30, boxW - 60, 75);
        ctx.fillStyle = '#ffffff';
        ctx.font = '900 30px "Arial Black", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("ATMOSPHERIC MOMENTUM SHEAR ANALYSIS", W / 2, boxY0 + 80);

        // Skyscraper Shearing Wireframe Animation
        const bldgX = W / 2, bldgY = boxY0 + 440;
        ctx.save();
        ctx.translate(bldgX, bldgY);

        // Base foundation
        ctx.fillStyle = '#1e293b';
        ctx.fillRect(-120, 0, 240, 140);
        ctx.strokeStyle = '#64748b';
        ctx.lineWidth = 3;
        ctx.strokeRect(-120, 0, 240, 140);

        // Upper tower sheared EAST (+X)
        const shear = Math.min(420, t * 120);
        ctx.save();
        ctx.translate(shear, -Math.sin(t * 1.5) * 15);
        ctx.rotate(shear * 0.0006);
        ctx.fillStyle = 'rgba(30, 41, 59, 0.9)';
        ctx.fillRect(-120, -320, 240, 320);
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.strokeRect(-120, -320, 240, 320);

        // Shear Plane Warning
        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 22px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("⚡ INERTIAL SHEAR: MACH 1.3", -110, -20);
        ctx.restore();
        ctx.restore();

        // Dark Flying Shrapnel Particles
        ctx.fillStyle = '#f87171';
        for (let d of debris) {{
          const curX = (d.x + t * d.spd) % 1200 - 60;
          ctx.save();
          ctx.translate(curX, d.y);
          ctx.rotate(d.rot + t * 4);
          ctx.fillRect(-d.w / 2, -d.h / 2, d.w, d.h);
          ctx.restore();
        }}

        // Telemetry Data Points
        ctx.textAlign = 'left';
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("SURFACE GROUND VELOCITY:", boxX0 + 60, boxY0 + 680);
        ctx.fillStyle = '#ef4444';
        ctx.font = '900 28px "Arial Black", sans-serif';
        ctx.fillText("0 MPH (INSTANT HALT)", boxX0 + 440, boxY0 + 680);

        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("ATMOSPHERIC WIND SPEED:", boxX0 + 60, boxY0 + 760);
        ctx.fillStyle = '#f59e0b';
        ctx.font = '900 28px "Arial Black", sans-serif';
        ctx.fillText("1,037 MPH (SUPERSONIC)", boxX0 + 440, boxY0 + 760);

        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("STRUCTURAL SURVIVAL RATE:", boxX0 + 60, boxY0 + 840);
        ctx.fillStyle = '#ef4444';
        ctx.font = '900 28px "Arial Black", sans-serif';
        ctx.fillText("0.0% TOTAL OBLITERATION", boxX0 + 440, boxY0 + 840);

        ctx.restore();

        // Header Title
        drawCard(ctx, "SUPERSONIC INERTIAL BLAST", "SURFACE STOPS • ATMOSPHERE FLIES AT MACH 1.3", W / 2, 200, '#ef4444');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot2.html"), "w", encoding="utf-8") as f:
    f.write(shot2_html)

# Shot 3: Dark HUD Oceanic Displacement Matrix (11.5s)
shot3_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 3: Dark HUD Mega-Tsunami</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #040816; }}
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

        // Dark HUD Maritime Telemetry Box
        const boxX0 = 70, boxY0 = 420;
        const boxW = W - 140, boxH = 960;
        ctx.save();
        ctx.fillStyle = 'rgba(6, 12, 26, 0.94)';
        ctx.strokeStyle = '#0284c7';
        ctx.lineWidth = 4;
        ctx.strokeRect(boxX0, boxY0, boxW, boxH);
        ctx.fillRect(boxX0, boxY0, boxW, boxH);

        // Header
        ctx.fillStyle = '#0284c7';
        ctx.fillRect(boxX0 + 30, boxY0 + 30, boxW - 60, 75);
        ctx.fillStyle = '#ffffff';
        ctx.font = '900 30px "Arial Black", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("GLOBAL OCEAN DISPLACEMENT RADAR", W / 2, boxY0 + 80);

        // Expanding Tsunami Radar Wavefronts
        const ox = W / 2, oy = boxY0 + 440;
        ctx.save();
        ctx.translate(ox, oy);

        for (let i = 0; i < 4; i++) {{
          const wavePhase = (t * 0.4 + i * 0.25) % 1.0;
          const rx = 100 + wavePhase * 360;
          const ry = rx * 0.45;

          ctx.strokeStyle = 'rgba(56, 189, 248, ' + (1.0 - wavePhase) * 0.85 + ')';
          ctx.lineWidth = 6 + (1 - wavePhase) * 8;
          ctx.beginPath();
          ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
          ctx.stroke();
        }}

        // Center Equatorial Depression
        ctx.fillStyle = '#0369a1';
        ctx.beginPath();
        ctx.ellipse(0, 0, 90, 42, 0, 0, Math.PI * 2);
        ctx.fill();

        // Wave Height Telemetry Callout
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(180, -40);
        ctx.lineTo(280, -120);
        ctx.lineTo(380, -120);
        ctx.stroke();

        ctx.fillStyle = '#38bdf8';
        ctx.font = '900 24px "Arial Black", sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("TSUNAMI CREST: 15 MILES", 180, -140);
        ctx.font = 'bold 18px sans-serif';
        ctx.fillStyle = '#7dd3fc';
        ctx.fillText("WATER WALL: 24,000 METERS", 180, -165);

        ctx.restore();

        // Telemetry Readouts
        ctx.textAlign = 'left';
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("EQUATORIAL BULGE DEPRESSION:", boxX0 + 60, boxY0 + 680);
        ctx.fillStyle = '#38bdf8';
        ctx.font = '900 28px "Arial Black", sans-serif';
        ctx.fillText("-21.4 KM SEA LEVEL DROP", boxX0 + 460, boxY0 + 680);

        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("POLAR TSUNAMI SURGE SPEED:", boxX0 + 60, boxY0 + 760);
        ctx.fillStyle = '#f59e0b';
        ctx.font = '900 28px "Arial Black", sans-serif';
        ctx.fillText("500 MPH JET VELOCITY", boxX0 + 460, boxY0 + 760);

        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("COASTAL INUNDATION DEPTH:", boxX0 + 60, boxY0 + 840);
        ctx.fillStyle = '#ef4444';
        ctx.font = '900 28px "Arial Black", sans-serif';
        ctx.fillText("CONTINENTAL SUBMERGENCE", boxX0 + 460, boxY0 + 840);

        ctx.restore();

        // Header Title
        drawCard(ctx, "DARK HUD: 15-MILE MEGA-TSUNAMIS", "EQUATORIAL WATER SURGES TOWARDS THE POLES", W / 2, 200, '#0284c7');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot3.html"), "w", encoding="utf-8") as f:
    f.write(shot3_html)

# Shot 4: Dark HUD Planetary Extinction Terminal (12.0s)
shot4_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Shot 4: Dark HUD Planetary Extinction</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ width: 1080px; height: 1920px; overflow: hidden; background: #050812; }}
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
    const DURATION = 12.00;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          ctx.drawImage(bgImg, 0, 0, W, H);
        }}

        // Central Red Threat HUD Console
        const boxX0 = 70, boxY0 = 400;
        const boxW = W - 140, boxH = 960;
        ctx.save();
        ctx.fillStyle = 'rgba(8, 12, 24, 0.95)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.strokeRect(boxX0, boxY0, boxW, boxH);
        ctx.fillRect(boxX0, boxY0, boxW, boxH);

        // Flashing Alert Header
        const flash = Math.sin(t * 8) > 0;
        ctx.fillStyle = flash ? '#ef4444' : '#991b1b';
        ctx.fillRect(boxX0 + 30, boxY0 + 30, boxW - 60, 80);
        ctx.fillStyle = '#ffffff';
        ctx.font = '900 32px "Arial Black", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("PLANETARY EXTINCTION THRESHOLD", W / 2, boxY0 + 82);

        // Telemetry Metrics
        ctx.textAlign = 'left';

        // 1. Core Dynamo Slosh & Magnetic Shield Collapse
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("GEODYNAMO MAGNETIC SHIELD:", boxX0 + 60, boxY0 + 185);
        ctx.fillStyle = '#ef4444';
        ctx.font = '900 34px "Arial Black", sans-serif';
        ctx.fillText("COLLAPSED [0.00 μT] • RADIATION LETHAL", boxX0 + 60, boxY0 + 235);

        // 2. Rolling Global Casualty Counter
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("GLOBAL CASUALTY TOLL (60 SECONDS):", boxX0 + 60, boxY0 + 340);
        const casualties = Math.min(7240000000, Math.floor((t / DURATION) * 7240000000));
        ctx.fillStyle = '#f59e0b';
        ctx.font = '900 56px "Arial Black", sans-serif';
        ctx.fillText(casualties.toLocaleString() + " DEAD", boxX0 + 60, boxY0 + 415);

        // 3. Status Readouts
        const statuses = [
          {{ label: "GLOBAL MEGAPOLISES", val: "OBLITERATED BY WIND" }},
          {{ label: "COASTAL POPULATIONS", val: "SUBMERGED UNDERWATER" }},
          {{ label: "SOLAR RADIATION LEVEL", val: "CLASS-5 LETHAL EXPOSURE" }},
          {{ label: "CIVILIZATION CONTINUITY", val: "0% RECOVERY VIABLE" }}
        ];
        statuses.forEach((st, idx) => {{
          const sy = boxY0 + 510 + idx * 75;
          ctx.fillStyle = '#cbd5e1';
          ctx.font = 'bold 22px sans-serif';
          ctx.fillText("• " + st.label + ":", boxX0 + 60, sy);
          ctx.fillStyle = '#ef4444';
          ctx.font = '900 22px "Arial Black", sans-serif';
          ctx.fillText(st.val, boxX0 + 400, sy);
        }});

        ctx.restore();

        // Header Title
        drawCard(ctx, "DARK HUD: 7 BILLION DEAD IN 60s", "MAGNETIC SHIELD COLLAPSE • SOLAR EXPOSURE", W / 2, 200, '#ef4444');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot4.html"), "w", encoding="utf-8") as f:
    f.write(shot4_html)

# Shot 5: Kinetic Typography Slam & Extinction Resolution (11.0s)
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
    const DURATION = 11.00;
    const bgImg = document.getElementById('bgImg');

    {common_hud_js}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {{
          const scale = 1.0 + (t / DURATION) * 0.05;
          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(scale, scale);
          ctx.drawImage(bgImg, -W / 2, -H / 2, W, H);
          ctx.restore();
        }}

        // Pulsing Extinction Aurora Glow
        ctx.save();
        ctx.fillStyle = 'rgba(239, 68, 68, ' + (0.16 + 0.08 * Math.sin(t * 2.5)) + ')';
        ctx.beginPath();
        ctx.ellipse(W / 2, 1050, 560, 260, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // 3 Kinetic Typography Beat Cards
        // Card 1: 0.0s - 3.8s
        if (t < 3.8) {{
          drawCard(ctx, "ONE SECOND TO END ALL LIFE", "THE MOMENTUM NEVER STOPPED", W / 2, 700, '#ef4444');
        }}
        // Card 2: 3.8s - 7.5s
        else if (t < 7.5) {{
          drawCard(ctx, "HUMAN HISTORY ERASED IN 60 SECONDS", "EARTH RESTARTS... BUT NO ONE IS LEFT", W / 2, 700, '#f59e0b');
        }}
        // Card 3: 7.5s - 11.0s (Final Call to Action)
        else {{
          drawCard(ctx, "SUBSCRIBE • STAY CURIOUS", "WOULD YOU SURVIVE? COMMENT BELOW", W / 2, 700, '#38bdf8');
        }}

        // Permanent Bottom Outro HUD
        drawCard(ctx, "GEOPHYSICAL REALITY: 1,037 MPH", "THE DELICATE BALANCE OF OUR WORLD", W / 2, 1680, '#38bdf8');
      }}
    }};
  </script>
</body>
</html>
"""

with open(os.path.join(PROJ_DIR, "shots", "shot5.html"), "w", encoding="utf-8") as f:
    f.write(shot5_html)

print("OpenFilm Earth Stops shots re-scaffolded in pure Dark HUD & Kinetic Typography style!")
