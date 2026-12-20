import os, shutil

BASE = "openfilm_mars"
SHOTS_DIR = os.path.join(BASE, "shots")
IMG_DIR = os.path.join(BASE, "assets", "images")
AUDIO_DIR = os.path.join(BASE, "assets", "audio")

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

# Copy plates
for i in range(1, 6):
    names = {1: "space", 2: "sky", 3: "storm", 4: "surface", 5: "dome"}
    src = f"assets/mars/plates/plate_{i}_{names[i]}.png"
    dst = os.path.join(IMG_DIR, f"plate_{i}.png")
    shutil.copyfile(src, dst)

# Copy soundtrack
shutil.copyfile("assets/mars/audio/mars_soundtrack.mp3", os.path.join(AUDIO_DIR, "mars_soundtrack.mp3"))

def write_shot_file(shot_num, duration, title, custom_js):
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>{title}</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1080px;
      height: 1920px;
      overflow: hidden;
      background: #02040a;
      position: relative;
    }}
    canvas {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
    }}
    .hidden-img {{ display: none; }}
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/plate_{shot_num}.png" alt="BG" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = {duration:.2f};
    const bgImg = document.getElementById('bgImg');

    function drawCartoonRocket(x, y, scale, angle, flamePulse) {{
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.scale(scale, scale);

      // Rocket flame
      if (flamePulse > 0) {{
        ctx.save();
        ctx.fillStyle = '#f97316';
        ctx.beginPath();
        ctx.moveTo(-25, 120);
        ctx.lineTo(0, 120 + 85 * flamePulse);
        ctx.lineTo(25, 120);
        ctx.closePath();
        ctx.fill();

        ctx.fillStyle = '#fef08a';
        ctx.beginPath();
        ctx.moveTo(-15, 120);
        ctx.lineTo(0, 120 + 50 * flamePulse);
        ctx.lineTo(15, 120);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }}

      // Fins (red)
      ctx.fillStyle = '#dc2626';
      ctx.beginPath();
      ctx.moveTo(-45, 60);
      ctx.lineTo(-85, 125);
      ctx.lineTo(-45, 115);
      ctx.closePath();
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(45, 60);
      ctx.lineTo(85, 125);
      ctx.lineTo(45, 115);
      ctx.closePath();
      ctx.fill();

      // Main Rocket Body (chubby white retro cartoon fuselage)
      ctx.fillStyle = '#f8fafc';
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.moveTo(0, -140);
      ctx.bezierCurveTo(70, -60, 70, 80, 50, 120);
      ctx.lineTo(-50, 120);
      ctx.bezierCurveTo(-70, 80, -70, -60, 0, -140);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Red nose cone
      ctx.fillStyle = '#dc2626';
      ctx.beginPath();
      ctx.moveTo(0, -140);
      ctx.bezierCurveTo(40, -90, 45, -70, 48, -55);
      ctx.lineTo(-48, -55);
      ctx.bezierCurveTo(-45, -70, -40, -90, 0, -140);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Circular Porthole Window with Leo inside
      ctx.fillStyle = '#0284c7';
      ctx.beginPath();
      ctx.arc(0, 10, 36, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 5;
      ctx.stroke();

      // Leo the Astronaut face in porthole
      ctx.fillStyle = '#fde047';
      ctx.beginPath();
      ctx.arc(0, 12, 22, 0, Math.PI * 2);
      ctx.fill();

      // Leo's cute cartoon eyes
      ctx.fillStyle = '#0f172a';
      ctx.beginPath();
      ctx.arc(-8, 10, 4, 0, Math.PI * 2);
      ctx.arc(8, 10, 4, 0, Math.PI * 2);
      ctx.fill();

      // Window glass highlight glare
      ctx.fillStyle = 'rgba(255, 255, 255, 0.45)';
      ctx.beginPath();
      ctx.arc(-10, -6, 12, 0, Math.PI * 2);
      ctx.fill();

      ctx.restore();
    }}

    function drawCartoonAstronaut(x, y, scale, angle, pose = 'stand') {{
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.scale(scale, scale);

      // Backpack
      ctx.fillStyle = '#cbd5e1';
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 4;
      ctx.fillRect(-45, -30, 90, 80);
      ctx.strokeRect(-45, -30, 90, 80);

      // Body (White EVA suit)
      ctx.fillStyle = '#f8fafc';
      ctx.beginPath();
      ctx.roundRect(-35, -20, 70, 75, 12);
      ctx.fill();
      ctx.stroke();

      // Orange NASA chest stripe
      ctx.fillStyle = '#f97316';
      ctx.fillRect(-35, 0, 70, 12);

      // Legs
      if (pose === 'jump') {{
        // Splayed legs for high leap
        ctx.fillStyle = '#f8fafc';
        ctx.lineWidth = 4;
        ctx.fillRect(-32, 50, 24, 45);
        ctx.strokeRect(-32, 50, 24, 45);
        ctx.fillRect(8, 50, 24, 45);
        ctx.strokeRect(8, 50, 24, 45);

        // Boots
        ctx.fillStyle = '#f97316';
        ctx.fillRect(-36, 90, 32, 18);
        ctx.strokeRect(-36, 90, 32, 18);
        ctx.fillRect(4, 90, 32, 18);
        ctx.strokeRect(4, 90, 32, 18);
      }} else {{
        // Standing legs
        ctx.fillStyle = '#f8fafc';
        ctx.lineWidth = 4;
        ctx.fillRect(-28, 50, 22, 55);
        ctx.strokeRect(-28, 50, 22, 55);
        ctx.fillRect(6, 50, 22, 55);
        ctx.strokeRect(6, 50, 22, 55);

        // Boots
        ctx.fillStyle = '#f97316';
        ctx.fillRect(-32, 100, 30, 20);
        ctx.strokeRect(-32, 100, 30, 20);
        ctx.fillRect(2, 100, 30, 20);
        ctx.strokeRect(2, 100, 30, 20);
      }}

      // Arms
      if (pose === 'jump') {{
        // Arms raised in excitement
        ctx.fillStyle = '#f8fafc';
        ctx.save();
        ctx.translate(-30, -5);
        ctx.rotate(-Math.PI / 4);
        ctx.fillRect(-15, 0, 20, 45);
        ctx.strokeRect(-15, 0, 20, 45);
        ctx.restore();

        ctx.save();
        ctx.translate(30, -5);
        ctx.rotate(Math.PI / 4);
        ctx.fillRect(-5, 0, 20, 45);
        ctx.strokeRect(-5, 0, 20, 45);
        ctx.restore();
      }} else {{
        ctx.fillStyle = '#f8fafc';
        ctx.fillRect(-45, -10, 16, 50);
        ctx.strokeRect(-45, -10, 16, 50);
        ctx.fillRect(29, -10, 16, 50);
        ctx.strokeRect(29, -10, 16, 50);
      }}

      // Helmet (Large round bubble helmet)
      ctx.fillStyle = '#ffffff';
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.arc(0, -50, 36, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Gold reflective visor
      ctx.fillStyle = '#eab308';
      ctx.beginPath();
      ctx.ellipse(0, -48, 26, 18, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#ca8a04';
      ctx.lineWidth = 3;
      ctx.stroke();

      // Glare highlight
      ctx.fillStyle = 'rgba(255, 255, 255, 0.6)';
      ctx.beginPath();
      ctx.ellipse(-8, -52, 10, 5, -Math.PI / 8, 0, Math.PI * 2);
      ctx.fill();

      ctx.restore();
    }}

    function drawCartoonHUD(text, subtext, x, y, accentColor) {{
      ctx.save();
      ctx.translate(x, y);

      const pillW = 720, pillH = 130;
      ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
      ctx.strokeStyle = accentColor || '#f97316';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.roundRect(-pillW / 2, -pillH / 2, pillW, pillH, 24);
      ctx.fill();
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.fillStyle = '#ffffff';
      ctx.font = '900 40px "Arial Black", sans-serif';
      ctx.fillText(text, 0, subtext ? -6 : 14);

      if (subtext) {{
        ctx.fillStyle = accentColor || '#f97316';
        ctx.font = 'bold 24px sans-serif';
        ctx.fillText(subtext, 0, 38);
      }}

      ctx.restore();
    }}

    {custom_js}
  </script>
</body>
</html>"""
    path = os.path.join(SHOTS_DIR, f"shot{shot_num}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Written shot {shot_num}: {path}")

# ================= SHOT 1: Space Orbit =================
s1_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Animated orbital path dotted line
        ctx.save();
        ctx.strokeStyle = 'rgba(239, 68, 68, 0.4)';
        ctx.lineWidth = 4;
        ctx.setLineDash([16, 16]);
        ctx.beginPath();
        ctx.ellipse(W / 2, 850, 480, 240, -Math.PI / 10, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Rocket curving along entry orbit
        const progress = Math.min(1.0, t / DURATION);
        const startX = -100, startY = 1550;
        const endX = 850, endY = 520;
        const cpX = 300, cpY = 850;

        const curX = (1 - progress) * (1 - progress) * startX + 2 * (1 - progress) * progress * cpX + progress * progress * endX;
        const curY = (1 - progress) * (1 - progress) * startY + 2 * (1 - progress) * progress * cpY + progress * progress * endY;

        const dx = 2 * (1 - progress) * (cpX - startX) + 2 * progress * (endX - cpX);
        const dy = 2 * (1 - progress) * (cpY - startY) + 2 * progress * (endY - cpY);
        const angle = Math.atan2(dy, dx) + Math.PI / 2;

        const flamePulse = 0.8 + 0.3 * Math.sin(t * 18);
        drawCartoonRocket(curX, curY, 0.95, angle, flamePulse);

        // Infographic Banner
        drawCartoonHUD("WHAT IF YOU LANDED ON MARS?", "THE RUST-RED DESERT PLANET", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 2: Thin Atmosphere (95% CO2) =================
s2_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Descending rocket with heat shield glow
        const rY = 500 + (t / DURATION) * 750;
        const rWobble = Math.sin(t * 18) * 0.08;
        drawCartoonRocket(W / 2, rY, 1.05, Math.PI + rWobble, 0.5 + 0.3 * Math.sin(t * 22));

        // Atmospheric Gas Gauge HUD
        ctx.save();
        const gBoxY = 1520;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.92)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, gBoxY, 640, 180, 24);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ef4444';
        ctx.textAlign = 'center';
        ctx.font = '900 36px sans-serif';
        ctx.fillText("ATMOSPHERIC COMPOSITION", W / 2, gBoxY + 45);

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 30px monospace';
        ctx.fillText("CO2: 95.3% · OXYGEN: 0.13%", W / 2, gBoxY + 95);

        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 24px sans-serif';
        ctx.fillText("PRESSURE: 0.006 ATM (BLOOD BOILS!)", W / 2, gBoxY + 145);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("NO BREATHABLE OXYGEN!", "95% TOXIC CARBON DIOXIDE ATMOSPHERE", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 3: Freezing Cold & Monster Dust Storm =================
s3_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          const shakeX = Math.sin(t * 30) * 10;
          ctx.drawImage(bgImg, shakeX, 0, W, H);
        }

        // Whirling red dust particles
        ctx.save();
        for (let i = 0; i < 25; i++) {
          const dx = ((t * 900 + i * 85) % 1500) - 200;
          const dy = 600 + (i * 45) + Math.sin(t * 6 + i) * 30;
          ctx.fillStyle = 'rgba(251, 146, 60, 0.55)';
          ctx.beginPath();
          ctx.arc(dx, dy, 6 + (i % 4) * 4, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();

        // Shivering landed rocket
        const shiver = Math.sin(t * 45) * 4;
        drawCartoonRocket(W / 2 + shiver, 1050, 1.0, 0, 0);

        // Animated Thermometer Gauge on Left
        ctx.save();
        const tx = 180, ty = 700;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.9)';
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(tx - 35, ty - 200, 70, 420, 20);
        ctx.fill();
        ctx.stroke();

        // Mercury level dropped into deep freeze
        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.roundRect(tx - 16, ty + 60, 32, 120, 12);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(tx, ty + 180, 32, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 28px sans-serif';
        ctx.fillText("-65°C", tx, ty - 140);
        ctx.fillStyle = '#7dd3fc';
        ctx.font = 'bold 20px sans-serif';
        ctx.fillText("(-85°F)", tx, ty - 110);
        ctx.restore();

        // Storm Telemetry HUD
        ctx.save();
        const sBoxY = 1520;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.92)';
        ctx.strokeStyle = '#f97316';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, sBoxY, 640, 160, 24);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#f97316';
        ctx.textAlign = 'center';
        ctx.font = '900 34px sans-serif';
        ctx.fillText("GLOBAL DUST STORM ACTIVE", W / 2, sBoxY + 50);
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 26px monospace';
        ctx.fillText("DURATION: UP TO 6 MONTHS", W / 2, sBoxY + 95);
        ctx.fillStyle = '#38bdf8';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("BITTER POLAR MINIMUM: -125°C", W / 2, sBoxY + 130);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("BITTERLY FREEZING & STORMY!", "AVERAGE TEMPERATURE: -65°C (-85°F)", W / 2, 220, '#38bdf8');
      }
    };
"""

# ================= SHOT 4: Cosmic Radiation & 0.38G Leap =================
s4_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Astronaut super-bounce leap (0.38G low gravity parabola)
        const leapCycle = (t * 0.45) % 1.0;
        // Parabolic height curve
        const leapH = Math.sin(leapCycle * Math.PI) * 480;
        const astroY = 1350 - leapH;
        const isAirborne = leapH > 15;

        drawCartoonAstronaut(W / 2, astroY, 1.4, Math.sin(t * 3) * 0.05, isAirborne ? 'jump' : 'stand');

        // Shadow under astronaut on the ground
        const shadowScale = Math.max(0.3, 1.0 - (leapH / 500) * 0.6);
        ctx.save();
        ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
        ctx.beginPath();
        ctx.ellipse(W / 2, 1420, 60 * shadowScale, 18 * shadowScale, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Radiation Geiger Counter HUD on Right
        ctx.save();
        const rBoxY = 1520;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.92)';
        ctx.strokeStyle = '#eab308';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, rBoxY, 640, 170, 24);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#eab308';
        ctx.textAlign = 'center';
        ctx.font = '900 34px sans-serif';
        ctx.fillText("LOW GRAVITY: 0.38 G", W / 2, rBoxY + 50);
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 26px sans-serif';
        ctx.fillText("JUMP 3X HIGHER THAN ON EARTH!", W / 2, rBoxY + 95);
        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 22px monospace';
        ctx.fillText("⚠ RADIATION EXPOSURE: 50x EARTH NORMAL", W / 2, rBoxY + 135);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("LOW GRAVITY & COSMIC RADIATION!", "LEAP 3X HIGHER WITH 38% GRAVITY", W / 2, 220, '#eab308');
      }
    };
"""

# ================= SHOT 5: The Martian Frontier & Dome =================
s5_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Futuristic Bio-Dome on the right side
        ctx.save();
        const domeX = 780, domeY = 1450, domeR = 220;
        // Glass dome
        ctx.fillStyle = 'rgba(56, 189, 248, 0.25)';
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.arc(domeX, domeY, domeR, Math.PI, 0);
        ctx.fill();
        ctx.stroke();

        // Green plants inside dome
        ctx.fillStyle = '#22c55e';
        ctx.beginPath();
        ctx.arc(domeX - 60, domeY - 20, 35, 0, Math.PI * 2);
        ctx.arc(domeX, domeY - 30, 45, 0, Math.PI * 2);
        ctx.arc(domeX + 60, domeY - 20, 35, 0, Math.PI * 2);
        ctx.fill();

        // Solar panels next to dome
        ctx.fillStyle = '#1e3a8a';
        ctx.strokeStyle = '#3b82f6';
        ctx.lineWidth = 3;
        ctx.fillRect(domeX - 180, domeY - 40, 60, 35);
        ctx.strokeRect(domeX - 180, domeY - 40, 60, 35);
        ctx.restore();

        // Palm tree on Earth side (Left)
        ctx.save();
        ctx.strokeStyle = '#78350f';
        ctx.lineWidth = 18;
        ctx.beginPath();
        ctx.moveTo(160, 1500);
        ctx.quadraticCurveTo(180, 1150, 220, 850);
        ctx.stroke();

        ctx.fillStyle = '#22c55e';
        for (let angle of [-1.2, -0.6, 0, 0.6, 1.2]) {
          ctx.save();
          ctx.translate(220, 850);
          ctx.rotate(angle + Math.sin(t * 2) * 0.08);
          ctx.beginPath();
          ctx.ellipse(80, 0, 100, 30, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        }
        ctx.restore();

        // Astronaut Leo relaxing in center between Earth & Mars
        const swing = Math.sin(t * 2.5) * 8;
        const hamY = 1200 + swing;
        ctx.save();
        // Hammock
        ctx.strokeStyle = '#f97316';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(210, 1050);
        ctx.quadraticCurveTo(420, hamY + 110, 620, 1050);
        ctx.stroke();

        // Astronaut in hammock with sunglasses
        ctx.fillStyle = '#f8fafc';
        ctx.beginPath();
        ctx.ellipse(420, hamY + 40, 70, 40, 0, 0, Math.PI * 2);
        ctx.fill();

        // Head
        ctx.fillStyle = '#fde047';
        ctx.beginPath();
        ctx.arc(370, hamY + 25, 28, 0, Math.PI * 2);
        ctx.fill();

        // Sunglasses
        ctx.fillStyle = '#0f172a';
        ctx.fillRect(355, hamY + 18, 28, 14);

        // Coconut drink with straw
        ctx.fillStyle = '#78350f';
        ctx.beginPath();
        ctx.arc(520, hamY + 110, 22, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(520, hamY + 98);
        ctx.lineTo(535, hamY + 70);
        ctx.stroke();
        ctx.restore();

        // Top Banner
        drawCartoonHUD("THE FUTURE MARTIAN FRONTIER! 🚀", "BRING YOUR SUIT, OXYGEN & WINTER COAT", W / 2, 220, '#22c55e');
      }
    };
"""

# Write shot files
write_shot_file(1, 9.0, "Shot 1: Mars Space Approach", s1_js)
write_shot_file(2, 10.0, "Shot 2: Thin Atmosphere Hazard", s2_js)
write_shot_file(3, 10.0, "Shot 3: Freezing Dust Storm", s3_js)
write_shot_file(4, 10.0, "Shot 4: Low Gravity Leap", s4_js)
write_shot_file(5, 9.0, "Shot 5: Martian Frontier & Earth", s5_js)

# Write master film.html
film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>What If You Landed on Mars?</title>
</head>
<body>
  <section>
    <iframe src="shots/shot1.html#t=0,9.0" at="0.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot2.html#t=0,10.0" at="9.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot3.html#t=0,10.0" at="19.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot4.html#t=0,10.0" at="29.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot5.html#t=0,9.0" at="39.0"></iframe>
  </section>
  <section>
    <audio src="assets/audio/mars_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""

film_path = os.path.join(BASE, "film.html")
with open(film_path, "w", encoding="utf-8") as f:
    f.write(film_html)
print(f"Written master film at {film_path}")
print("OpenFilm Mars project successfully scaffolded at", BASE)
