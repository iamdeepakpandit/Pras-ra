import os, shutil

BASE = "openfilm_venus"
SHOTS_DIR = os.path.join(BASE, "shots")
IMG_DIR = os.path.join(BASE, "assets", "images")
AUDIO_DIR = os.path.join(BASE, "assets", "audio")

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

# Copy plates
for i in range(1, 6):
    names = {1: "space", 2: "clouds", 3: "pressure", 4: "surface", 5: "earth"}
    src = f"assets/venus/plates/plate_{i}_{names[i]}.png"
    dst = os.path.join(IMG_DIR, f"plate_{i}.png")
    shutil.copyfile(src, dst)

# Copy soundtrack
shutil.copyfile("assets/venus/audio/venus_soundtrack.mp3", os.path.join(AUDIO_DIR, "venus_soundtrack.mp3"))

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
        ctx.lineTo(0, 120 + 80 * flamePulse);
        ctx.lineTo(25, 120);
        ctx.closePath();
        ctx.fill();

        ctx.fillStyle = '#fef08a';
        ctx.beginPath();
        ctx.moveTo(-15, 120);
        ctx.lineTo(0, 120 + 45 * flamePulse);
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

      // Large Circular Porthole Window
      ctx.fillStyle = '#0f172a';
      ctx.beginPath();
      ctx.arc(0, 0, 46, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#38bdf8';
      ctx.beginPath();
      ctx.arc(0, 0, 40, 0, Math.PI * 2);
      ctx.fill();

      // Cute Cartoon Astronaut Leo waving inside
      ctx.fillStyle = '#ffffff'; // astronaut helmet
      ctx.beginPath();
      ctx.arc(0, 5, 26, 0, Math.PI * 2);
      ctx.fill();

      // Visor
      ctx.fillStyle = '#0284c7';
      ctx.beginPath();
      ctx.arc(0, 5, 20, 0, Math.PI * 2);
      ctx.fill();

      // Visor reflection
      ctx.fillStyle = 'rgba(255, 255, 255, 0.7)';
      ctx.beginPath();
      ctx.ellipse(-6, 0, 6, 12, -0.3, 0, Math.PI * 2);
      ctx.fill();

      ctx.restore();
    }}

    {custom_js}
  </script>
</body>
</html>
"""
    shot_p = os.path.join(SHOTS_DIR, f"shot{shot_num}.html")
    with open(shot_p, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Written {shot_p}")

# =========================================================================
# SHOT 1: Approaching Venus (0:00 - 0:09 | 9.0s)
# =========================================================================
shot1_js = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#030712';
        ctx.fillRect(0, 0, W, H);

        if (bgImg.complete && bgImg.naturalWidth > 0) {
          // Slow parallax push
          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          const zoom = 1.0 + prog * 0.05;
          ctx.save();
          ctx.translate(W/2, H/2);
          ctx.scale(zoom, zoom);
          ctx.translate(-W/2, -H/2);
          ctx.drawImage(bgImg, 0, 0, W, H);
          ctx.restore();
        }

        // Cartoon Rocket cruising diagonally towards Venus
        const prog = t / DURATION;
        const rocketX = 220 + prog * 420;
        const rocketY = 1350 - prog * 500;
        const bob = Math.sin(t * 3.5) * 14;
        const flame = 0.8 + 0.3 * Math.sin(t * 22);

        // Rocket flight angle (-45 degrees)
        drawCartoonRocket(rocketX, rocketY + bob, 1.35, 0.45, flame);

        // Cute Title badge
        ctx.save();
        ctx.fillStyle = 'rgba(15, 23, 42, 0.85)';
        ctx.strokeStyle = '#f59e0b';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(140, 220, 800, 140, 28);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#fef08a';
        ctx.font = '900 48px -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("WHAT IF YOU LANDED", W / 2, 280);
        ctx.fillStyle = '#fbbf24';
        ctx.font = '900 56px -apple-system, sans-serif';
        ctx.fillText("ON VENUS?", W / 2, 340);
        ctx.restore();
      }
    };
"""

# =========================================================================
# SHOT 2: Toxic Sulfuric Acid Clouds (0:09 - 0:19 | 10.0s)
# =========================================================================
shot2_js = """
    // Pre-calculate acid rain drops
    const drops = [];
    for (let i = 0; i < 60; i++) {
      drops.push({
        x: (i * 47) % W,
        y: (i * 83) % H,
        len: 30 + (i % 6) * 15,
        speed: 600 + (i % 7) * 80
      });
    }

    window.film = {
      frame(t) {
        ctx.fillStyle = '#a3a314';
        ctx.fillRect(0, 0, W, H);

        // Heavy atmospheric turbulence shake
        const shakeX = Math.sin(t * 28) * 9;
        const shakeY = Math.cos(t * 32) * 9;

        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.save();
          ctx.translate(shakeX, shakeY);
          ctx.drawImage(bgImg, 0, 0, W, H);
          ctx.restore();
        }

        // Swirling green-yellow toxic fog streams
        for (let i = 0; i < 6; i++) {
          const fogY = ((i * 350) - t * 450 + H * 3) % (H + 400) - 200;
          ctx.fillStyle = `rgba(163, 230, 53, ${0.18 + 0.08 * Math.sin(t * 4 + i)})`;
          ctx.beginPath();
          ctx.ellipse(W / 2 + Math.sin(t * 2 + i) * 120, fogY, 520, 140, 0.1, 0, Math.PI * 2);
          ctx.fill();
        }

        // Rocket diving through the storm
        const rocketBob = Math.sin(t * 5) * 16;
        drawCartoonRocket(W / 2 + shakeX, 980 + rocketBob + shakeY, 1.45, 3.14 + 0.1 * Math.sin(t * 4), 0.3);

        // Acid Rain Streaks
        ctx.save();
        ctx.strokeStyle = '#bef264';
        ctx.lineWidth = 4;
        for (let d of drops) {
          const dy = (d.y + t * d.speed) % H;
          ctx.beginPath();
          ctx.moveTo(d.x, dy);
          ctx.lineTo(d.x - 10, dy + d.len);
          ctx.stroke();
        }
        ctx.restore();

        // Warning Badge: ACID RAIN!
        ctx.save();
        const warnPulse = 0.85 + 0.15 * Math.sin(t * 12);
        ctx.fillStyle = '#dc2626';
        ctx.beginPath();
        ctx.roundRect(W / 2 - 280, 260, 560, 110, 24);
        ctx.fill();
        ctx.strokeStyle = '#fef08a';
        ctx.lineWidth = 5;
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = '900 46px -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("⚠️ BATTERY ACID RAIN!", W / 2, 332);
        ctx.restore();
      }
    };
"""

# =========================================================================
# SHOT 3: Crushing Pressure (0:19 - 0:29 | 10.0s)
# =========================================================================
shot3_js = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#451a03';
        ctx.fillRect(0, 0, W, H);

        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Deep ocean density fog
        const prog = t / DURATION;
        ctx.fillStyle = `rgba(120, 53, 15, ${0.45 + 0.15 * Math.sin(t * 2)})`;
        ctx.fillRect(0, 0, W, H);

        // Huge Cartoon Pressure Gauge in Center
        const gaugeX = W / 2;
        const gaugeY = 720;
        const gaugeR = 260;

        ctx.save();
        // Outer metallic rim
        ctx.fillStyle = '#334155';
        ctx.beginPath();
        ctx.arc(gaugeX, gaugeY, gaugeR + 24, 0, Math.PI * 2);
        ctx.fill();

        // White gauge face
        ctx.fillStyle = '#f8fafc';
        ctx.beginPath();
        ctx.arc(gaugeX, gaugeY, gaugeR, 0, Math.PI * 2);
        ctx.fill();

        // Danger zone arc (red from 60 to 90 atm)
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 32;
        ctx.beginPath();
        ctx.arc(gaugeX, gaugeY, gaugeR - 25, -Math.PI * 0.1, Math.PI * 0.8);
        ctx.stroke();

        // Green safe zone (0 to 1 atm)
        ctx.strokeStyle = '#22c55e';
        ctx.beginPath();
        ctx.arc(gaugeX, gaugeY, gaugeR - 25, -Math.PI * 0.9, -Math.PI * 0.6);
        ctx.stroke();

        // Needle rotation: starts at 1 atm, rapidly sweeps to 92 atm!
        const needleAngle = -Math.PI * 0.75 + prog * (Math.PI * 1.5) + (Math.sin(t * 30) * 0.08 * prog);
        ctx.strokeStyle = '#dc2626';
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(gaugeX, gaugeY);
        ctx.lineTo(gaugeX + Math.cos(needleAngle) * (gaugeR - 40), gaugeY + Math.sin(needleAngle) * (gaugeR - 40));
        ctx.stroke();

        // Center hub
        ctx.fillStyle = '#0f172a';
        ctx.beginPath();
        ctx.arc(gaugeX, gaugeY, 26, 0, Math.PI * 2);
        ctx.fill();

        // Gauge Text
        const currentAtm = Math.min(92, Math.floor(1 + prog * 91));
        ctx.fillStyle = '#0f172a';
        ctx.font = '900 68px -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(`${currentAtm} ATM`, gaugeX, gaugeY + 120);

        ctx.fillStyle = '#dc2626';
        ctx.font = '800 34px -apple-system, sans-serif';
        ctx.fillText("CRUSHING DEPTH: 900M", gaugeX, gaugeY + 175);
        ctx.restore();

        // Crushed cartoon rocket below
        const crushFactor = 1.0 - prog * 0.35; // squished like a soda can
        ctx.save();
        ctx.translate(W / 2, 1380);
        ctx.scale(1.0 + (1 - crushFactor) * 0.5, crushFactor);
        drawCartoonRocket(0, 0, 1.3, 0, 0);
        ctx.restore();

        // Red emergency flasher
        const flashAlpha = 0.3 + 0.3 * Math.sin(t * 10);
        ctx.fillStyle = `rgba(239, 68, 68, ${flashAlpha})`;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# =========================================================================
# SHOT 4: Blistering Surface & Melting Lead (0:29 - 0:39 | 10.0s)
# =========================================================================
shot4_js = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#450a0a';
        ctx.fillRect(0, 0, W, H);

        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        const prog = t / DURATION;

        // Rising Heat Shimmer waves
        ctx.save();
        for (let i = 0; i < 12; i++) {
          const sy = 1000 + i * 70;
          ctx.strokeStyle = `rgba(251, 146, 60, ${0.25 + 0.15 * Math.sin(t * 6 + i)})`;
          ctx.lineWidth = 6;
          ctx.beginPath();
          ctx.moveTo(0, sy + Math.sin(t * 5 + i) * 20);
          ctx.bezierCurveTo(300, sy - 30, 700, sy + 30, W, sy + Math.sin(t * 5 + i) * 20);
          ctx.stroke();
        }
        ctx.restore();

        // Giant Cartoon Thermometer (Left Side)
        const thX = 260;
        const thY = 480;
        const thH = 680;
        const mercuryH = Math.min(thH - 80, 120 + prog * (thH - 180));

        ctx.save();
        // Glass tube background
        ctx.fillStyle = 'rgba(255, 255, 255, 0.85)';
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 7;
        ctx.beginPath();
        ctx.roundRect(thX - 35, thY, 70, thH, 35);
        ctx.fill();
        ctx.stroke();

        // Red Mercury rising to 465°C
        ctx.fillStyle = '#ef4444';
        ctx.beginPath();
        ctx.roundRect(thX - 22, thY + thH - mercuryH - 20, 44, mercuryH + 10, 22);
        ctx.fill();

        // Bottom mercury bulb
        ctx.beginPath();
        ctx.arc(thX, thY + thH + 20, 55, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Thermometer readout card
        ctx.fillStyle = '#0f172a';
        ctx.beginPath();
        ctx.roundRect(thX + 65, thY + 120, 360, 140, 20);
        ctx.fill();

        ctx.fillStyle = '#f87171';
        ctx.font = '900 64px -apple-system, sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("465°C", thX + 90, thY + 215);

        ctx.fillStyle = '#fef08a';
        ctx.font = '800 30px -apple-system, sans-serif';
        ctx.fillText("(900°F - MELTS LEAD!)", thX + 90, thY + 250);
        ctx.restore();

        // Melting cartoon lead bar / puddle on the volcanic rock
        const puddleW = 160 + prog * 240;
        const puddleH = 45 + prog * 40;
        ctx.save();
        ctx.fillStyle = '#94a3b8'; // molten lead silver
        ctx.strokeStyle = '#cbd5e1';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.ellipse(720, 1560, puddleW, puddleH, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Sizzling steam rising from molten puddle
        for (let i = 0; i < 8; i++) {
          const steamX = 720 + Math.sin(t * 3 + i) * (puddleW * 0.7);
          const steamY = 1520 - ((t * 90 + i * 40) % 180);
          ctx.fillStyle = 'rgba(254, 215, 170, 0.4)';
          ctx.beginPath();
          ctx.arc(steamX, steamY, 14 + i * 2, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();
      }
    };
"""

# =========================================================================
# SHOT 5: Better Stay On Earth! (0:39 - 0:48 | 9.0s)
# =========================================================================
shot5_js = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#38bdf8';
        ctx.fillRect(0, 0, W, H);

        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Tiny Venus visible in daytime sky as a safe golden dot
        ctx.save();
        ctx.shadowColor = '#fbbf24';
        ctx.shadowBlur = 18;
        ctx.fillStyle = '#fef08a';
        ctx.beginPath();
        ctx.arc(880, 240, 14, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#0369a1';
        ctx.font = '800 28px -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("Venus (Safe Distance!)", 880, 290);
        ctx.restore();

        // Palm Trees on Left and Right
        ctx.save();
        ctx.strokeStyle = '#78350f';
        ctx.lineWidth = 26;
        // Left trunk
        ctx.beginPath();
        ctx.moveTo(120, H);
        ctx.quadraticCurveTo(160, 1200, 240, 920);
        ctx.stroke();

        // Palm leaves
        ctx.fillStyle = '#16a34a';
        for (let a = -1.2; a <= 1.2; a += 0.5) {
          ctx.beginPath();
          ctx.ellipse(240 + Math.cos(a) * 110, 920 + Math.sin(a) * 50, 130, 40, a + Math.sin(t * 2) * 0.1, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();

        // Relaxing Hammock between trees
        const hammockSwing = Math.sin(t * 2.5) * 6;
        ctx.save();
        ctx.strokeStyle = '#f59e0b';
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(220, 1080);
        ctx.quadraticCurveTo(540, 1350 + hammockSwing, 860, 1080);
        ctx.stroke();

        // Cartoon Astronaut Leo relaxing with sunglasses!
        const leoX = 540;
        const leoY = 1240 + hammockSwing;

        // White puffy suit body
        ctx.fillStyle = '#f8fafc';
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.roundRect(leoX - 90, leoY - 50, 180, 90, 45);
        ctx.fill();
        ctx.stroke();

        // Helmet head
        ctx.beginPath();
        ctx.arc(leoX, leoY - 90, 60, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Cool black sunglasses
        ctx.fillStyle = '#0f172a';
        ctx.beginPath();
        ctx.roundRect(leoX - 48, leoY - 105, 42, 28, 8);
        ctx.roundRect(leoX + 6, leoY - 105, 42, 28, 8);
        ctx.fill();
        ctx.fillRect(leoX - 8, leoY - 98, 16, 8);

        // Smiling mouth
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(leoX, leoY - 65, 22, 0.2, Math.PI - 0.2);
        ctx.stroke();

        // Chilled Coconut drink with tiny umbrella on side table
        ctx.fillStyle = '#78350f'; // coconut
        ctx.beginPath();
        ctx.arc(760, 1380, 42, 0, Math.PI);
        ctx.fill();
        ctx.stroke();

        // Little straw & umbrella
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(760, 1370);
        ctx.lineTo(790, 1310);
        ctx.stroke();
        ctx.restore();

        // Concluding Banner
        ctx.save();
        ctx.fillStyle = '#15803d';
        ctx.strokeStyle = '#86efac';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.roundRect(140, 460, 800, 140, 28);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = '900 48px -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("STAY SAFE ON EARTH! 🌍", W / 2, 545);
        ctx.restore();
      }
    };
"""

write_shot_file(1, 9.0, "Shot 1: Approaching Venus", shot1_js)
write_shot_file(2, 10.0, "Shot 2: Acid Clouds", shot2_js)
write_shot_file(3, 10.0, "Shot 3: Crushing Pressure", shot3_js)
write_shot_file(4, 10.0, "Shot 4: Hellish Surface", shot4_js)
write_shot_file(5, 9.0, "Shot 5: Better Stay on Earth", shot5_js)

# Master film.html
film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>What If You Landed on Venus?</title>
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
    <audio src="assets/audio/venus_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""

with open(os.path.join(BASE, "film.html"), "w", encoding="utf-8") as f:
    f.write(film_html)

print("OpenFilm Venus project fully scaffolded at", BASE)
