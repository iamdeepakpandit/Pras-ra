import os, shutil

BASE = "openfilm_saturn"
SHOTS_DIR = os.path.join(BASE, "shots")
IMG_DIR = os.path.join(BASE, "assets", "images")
AUDIO_DIR = os.path.join(BASE, "assets", "audio")

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

# Copy plates
for i in range(1, 6):
    names = {1: "space", 2: "rings", 3: "falling", 4: "ocean", 5: "earth"}
    src = f"assets/saturn/plates/plate_{i}_{names[i]}.png"
    dst = os.path.join(IMG_DIR, f"plate_{i}.png")
    shutil.copyfile(src, dst)

# Copy soundtrack
shutil.copyfile("assets/saturn/audio/saturn_soundtrack.mp3", os.path.join(AUDIO_DIR, "saturn_soundtrack.mp3"))

# Shot helper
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

    // Vector drawing helper functions for cartoon characters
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
      ctx.fillStyle = '#ef4444';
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
      ctx.fillStyle = '#ef4444';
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
      ctx.fillStyle = '#fde047'; // yellow helmet reflection / face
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

    function drawCartoonHUD(text, subtext, x, y, accentColor) {{
      ctx.save();
      ctx.translate(x, y);

      const pillW = 680, pillH = 130;
      ctx.fillStyle = 'rgba(15, 23, 42, 0.85)';
      ctx.strokeStyle = accentColor || '#38bdf8';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.roundRect(-pillW / 2, -pillH / 2, pillW, pillH, 24);
      ctx.fill();
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.fillStyle = '#ffffff';
      ctx.font = '900 42px "Arial Black", sans-serif';
      ctx.fillText(text, 0, subtext ? -6 : 14);

      if (subtext) {{
        ctx.fillStyle = accentColor || '#38bdf8';
        ctx.font = 'bold 26px sans-serif';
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
    print(f"Written {path}")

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
        ctx.strokeStyle = 'rgba(253, 224, 71, 0.4)';
        ctx.lineWidth = 4;
        ctx.setLineDash([16, 16]);
        ctx.beginPath();
        ctx.ellipse(W / 2, 850, 480, 260, Math.PI / 12, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Rocket curving along orbit
        const progress = Math.min(1.0, t / DURATION);
        const startX = -120, startY = 1600;
        const endX = 850, endY = 480;
        const cpX = 250, cpY = 850;

        // Quadratic Bezier
        const curX = (1 - progress) * (1 - progress) * startX + 2 * (1 - progress) * progress * cpX + progress * progress * endX;
        const curY = (1 - progress) * (1 - progress) * startY + 2 * (1 - progress) * progress * cpY + progress * progress * endY;

        // Angle tangent
        const dx = 2 * (1 - progress) * (cpX - startX) + 2 * progress * (endX - cpX);
        const dy = 2 * (1 - progress) * (cpY - startY) + 2 * progress * (endY - cpY);
        const angle = Math.atan2(dy, dx) + Math.PI / 2;

        const flamePulse = 0.8 + 0.3 * Math.sin(t * 18);
        drawCartoonRocket(curX, curY, 0.95, angle, flamePulse);

        // Infographic banner
        const bannerAlpha = Math.min(1.0, t / 0.8);
        ctx.globalAlpha = bannerAlpha;
        drawCartoonHUD("WHAT IF YOU LANDED ON SATURN?", "THE JEWEL OF OUR SOLAR SYSTEM", W / 2, 240, '#facc15');
        ctx.globalAlpha = 1.0;
      }
    };
"""

# ================= SHOT 2: Ring Dive & Supersonic Winds =================
s2_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          // Dynamic camera shake from 1,800 km/h winds
          const shakeX = (Math.sin(t * 32) * 8 + Math.cos(t * 47) * 5);
          const shakeY = (Math.cos(t * 28) * 6 + Math.sin(t * 53) * 4);
          ctx.drawImage(bgImg, shakeX, shakeY, W, H);
        }

        // Hurtling icy boulders rushing past
        ctx.save();
        for (let i = 0; i < 15; i++) {
          const speed = 700 + (i * 90);
          const rockY = ((i * 160 + t * speed) % 2200) - 200;
          const rockX = (120 + i * 75 + Math.sin(t * 4 + i) * 50) % W;
          const rSize = 25 + (i % 4) * 15;

          ctx.fillStyle = 'rgba(224, 242, 254, 0.85)';
          ctx.strokeStyle = '#ffffff';
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.arc(rockX, rockY, rSize, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          // Ice motion trail
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.4)';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(rockX, rockY);
          ctx.lineTo(rockX - 15, rockY - 60);
          ctx.stroke();
        }
        ctx.restore();

        // Shaking rocket descending nose-down
        const rockWobble = Math.sin(t * 22) * 0.12;
        const rx = W / 2 + Math.sin(t * 8) * 60;
        const ry = 950 + Math.cos(t * 6) * 40;
        drawCartoonRocket(rx, ry, 1.1, Math.PI + rockWobble, 0.6 + 0.4 * Math.sin(t * 25));

        // Speedometer Gauge HUD
        ctx.save();
        const gX = W / 2, gY = 460, gRad = 130;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.9)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.arc(gX, gY, gRad, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Needle vibrating in red zone
        const needleAngle = Math.PI * 0.65 + Math.sin(t * 24) * 0.15;
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(gX, gY);
        ctx.lineTo(gX + Math.cos(needleAngle) * (gRad - 20), gY + Math.sin(needleAngle) * (gRad - 20));
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 32px sans-serif';
        ctx.fillText("1,800 KM/H", gX, gY - 25);
        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("SUPERSONIC WINDS!", gX, gY + 45);
        ctx.restore();

        // Infographic Banner
        drawCartoonHUD("SUPERSONIC WIND SPEEDS!", "HURTLING THROUGH ICY RINGS", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 3: Endless Gas Plunge (No Solid Ground) =================
s3_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Swirling gas particles rising as ship falls
        ctx.save();
        for (let i = 0; i < 24; i++) {
          const py = (2000 - ((t * 450 + i * 90) % 2100));
          const px = (i * 47) % W;
          ctx.fillStyle = 'rgba(253, 230, 138, 0.35)';
          ctx.beginPath();
          ctx.arc(px, py, 14 + (i % 5) * 6, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();

        // Falling rocket tumbling / drifting downwards
        const fallY = 400 + (t / DURATION) * 900;
        const driftX = W / 2 + Math.sin(t * 3.5) * 90;
        const tilt = Math.sin(t * 4) * 0.25;
        drawCartoonRocket(driftX, fallY, 1.0, Math.PI + tilt, 0.3 + 0.2 * Math.sin(t * 12));

        // Animated Depth Counter on Right Side
        const currentDepth = Math.floor(100 + (t / DURATION) * 19900);
        ctx.save();
        const dBoxX = 220, dBoxY = 1580;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
        ctx.strokeStyle = '#eab308';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 280, dBoxY, 560, 140, 20);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 38px monospace';
        ctx.fillText(`DEPTH: ${currentDepth.toLocaleString()} KM`, W / 2, dBoxY + 55);
        ctx.fillStyle = '#fde047';
        ctx.font = 'bold 26px sans-serif';
        ctx.fillText("FALLING THROUGH GAS LAYERS", W / 2, dBoxY + 105);
        ctx.restore();

        // Warning Sign
        drawCartoonHUD("NO SOLID GROUND TO LAND ON!", "PURE HYDROGEN & HELIUM GAS", W / 2, 220, '#eab308');
      }
    };
"""

# ================= SHOT 4: Liquid Metallic Hydrogen Ocean & Lightning =================
s4_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Procedural Lightning Strike flashes
        const isLightning = (Math.sin(t * 14) > 0.82) || (Math.cos(t * 22) > 0.85);
        if (isLightning) {
          ctx.fillStyle = 'rgba(192, 132, 252, 0.25)';
          ctx.fillRect(0, 0, W, H);

          // Draw bright jagged fork
          ctx.strokeStyle = '#ffffff';
          ctx.lineWidth = 6;
          ctx.beginPath();
          let lx = 300 + Math.sin(t * 50) * 400;
          let ly = 200;
          ctx.moveTo(lx, ly);
          while (ly < 1300) {
            lx += (Math.sin(ly * 9 + t) * 60);
            ly += 110;
            ctx.lineTo(lx, ly);
          }
          ctx.stroke();
        }

        // Floating rocket protected by glowing electric energy shield
        const rocketX = W / 2;
        const rocketY = 920 + Math.sin(t * 3) * 35;

        // Energy shield bubble
        ctx.save();
        ctx.fillStyle = 'rgba(56, 189, 248, 0.2)';
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 5;
        ctx.setLineDash([12, 8]);
        ctx.beginPath();
        ctx.arc(rocketX, rocketY, 180, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.restore();

        drawCartoonRocket(rocketX, rocketY, 0.95, 0, 0.9 + 0.3 * Math.sin(t * 20));

        // Pressure Meter HUD
        ctx.save();
        const pBoxY = 1580;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.92)';
        ctx.strokeStyle = '#a855f7';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, pBoxY, 640, 140, 20);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 38px sans-serif';
        ctx.fillText("LIQUID METALLIC HYDROGEN", W / 2, pBoxY + 55);
        ctx.fillStyle = '#c084fc';
        ctx.font = 'bold 26px sans-serif';
        ctx.fillText("2,000,000 ATM CRUSHING PRESSURE!", W / 2, pBoxY + 105);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("BOILING METALLIC OCEAN!", "EXTREME PRESSURE & MEGA-LIGHTNING", W / 2, 220, '#c084fc');
      }
    };
"""

# ================= SHOT 5: Safe on Earth =================
s5_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Cartoon palm tree on left
        ctx.save();
        ctx.strokeStyle = '#78350f';
        ctx.lineWidth = 22;
        ctx.beginPath();
        ctx.moveTo(180, 1550);
        ctx.quadraticCurveTo(200, 1100, 260, 800);
        ctx.stroke();

        // Palm leaves
        ctx.fillStyle = '#22c55e';
        for (let angle of [-1.2, -0.6, 0, 0.6, 1.2]) {
          ctx.save();
          ctx.translate(260, 800);
          ctx.rotate(angle + Math.sin(t * 2) * 0.08);
          ctx.beginPath();
          ctx.ellipse(90, 0, 120, 35, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        }
        ctx.restore();

        // Cartoon telescope on tripod on right
        ctx.save();
        const teleX = 850, teleY = 1350;
        // Tripod legs
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(teleX, teleY);
        ctx.lineTo(teleX - 80, teleY + 220);
        ctx.moveTo(teleX, teleY);
        ctx.lineTo(teleX + 80, teleY + 220);
        ctx.moveTo(teleX, teleY);
        ctx.lineTo(teleX, teleY + 220);
        ctx.stroke();

        // Telescope barrel pointing up at sky
        ctx.save();
        ctx.translate(teleX, teleY);
        ctx.rotate(-Math.PI / 3);
        ctx.fillStyle = '#38bdf8';
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 5;
        ctx.fillRect(-30, -140, 60, 180);
        ctx.strokeRect(-30, -140, 60, 180);
        // Eyepiece
        ctx.fillStyle = '#f59e0b';
        ctx.fillRect(-15, 40, 30, 40);
        ctx.restore();
        ctx.restore();

        // Tiny cute Saturn visible in the upper right sky
        ctx.save();
        const satSkyX = 880, satSkyY = 320;
        ctx.fillStyle = '#fde047';
        ctx.beginPath();
        ctx.arc(satSkyX, satSkyY, 30, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = 'rgba(253, 224, 71, 0.8)';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.ellipse(satSkyX, satSkyY, 65, 16, -Math.PI / 10, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Leo relaxing in hammock between palm and pole
        const swing = Math.sin(t * 2.5) * 8;
        const hamY = 1250 + swing;
        ctx.save();
        // Hammock curve
        ctx.strokeStyle = '#f97316';
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(250, 1100);
        ctx.quadraticCurveTo(500, hamY + 120, 750, 1100);
        ctx.stroke();

        // Leo lying down
        ctx.fillStyle = '#f8fafc';
        ctx.beginPath();
        ctx.ellipse(500, hamY + 40, 75, 45, 0, 0, Math.PI * 2);
        ctx.fill();

        // Leo's head
        ctx.fillStyle = '#fde047';
        ctx.beginPath();
        ctx.arc(440, hamY + 25, 30, 0, Math.PI * 2);
        ctx.fill();

        // Sunglasses on Leo
        ctx.fillStyle = '#0f172a';
        ctx.fillRect(425, hamY + 18, 30, 14);

        // Coconut drink with straw next to hammock
        ctx.fillStyle = '#78350f';
        ctx.beginPath();
        ctx.arc(620, hamY + 130, 24, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(620, hamY + 115);
        ctx.lineTo(635, hamY + 85);
        ctx.stroke();
        ctx.restore();

        // Top Banner
        drawCartoonHUD("STAY SAFE ON EARTH! 🌍", "ADMIRE THE RINGS THROUGH A TELESCOPE", W / 2, 220, '#22c55e');
      }
    };
"""

# Write shot HTML files
write_shot_file(1, 9.0, "Shot 1: Orbiting Saturn in Space", s1_js)
write_shot_file(2, 10.0, "Shot 2: Supersonic Winds & Rings", s2_js)
write_shot_file(3, 10.0, "Shot 3: No Solid Surface", s3_js)
write_shot_file(4, 10.0, "Shot 4: Liquid Metallic Ocean", s4_js)
write_shot_file(5, 9.0, "Shot 5: Safe on Earth", s5_js)

# Write film.html
film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>What If You Landed on Saturn?</title>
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
    <audio src="assets/audio/saturn_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""

film_path = os.path.join(BASE, "film.html")
with open(film_path, "w", encoding="utf-8") as f:
    f.write(film_html)
print(f"Written master film at {film_path}")
print("OpenFilm Saturn project fully scaffolded at", BASE)
