import os, shutil

BASE = "openfilm_blackhole"
SHOTS_DIR = os.path.join(BASE, "shots")
IMG_DIR = os.path.join(BASE, "assets", "images")
AUDIO_DIR = os.path.join(BASE, "assets", "audio")
SPRITE_DIR = os.path.join(BASE, "assets", "sprites")

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(SPRITE_DIR, exist_ok=True)

# Copy plates
for i in range(1, 6):
    names = {1: "approach", 2: "dilation", 3: "horizon", 4: "spaghetti", 5: "singularity"}
    src = f"assets/blackhole/plates/plate_{i}_{names[i]}.png"
    dst = os.path.join(IMG_DIR, f"plate_{i}.png")
    shutil.copyfile(src, dst)

# Copy sprites
shutil.copyfile("assets/blackhole/sprites/astronaut_cutout.png", os.path.join(SPRITE_DIR, "astronaut_cutout.png"))
shutil.copyfile("assets/blackhole/sprites/astronaut_face_cutout.png", os.path.join(SPRITE_DIR, "astronaut_face_cutout.png"))

# Copy soundtrack
shutil.copyfile("assets/blackhole/audio/blackhole_soundtrack.mp3", os.path.join(AUDIO_DIR, "blackhole_soundtrack.mp3"))

def write_shot_file(shot_num, duration, title, custom_js, extra_imgs=""):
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
      background: #010206;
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
  <img id="astroCutout" class="hidden-img" src="../assets/sprites/astronaut_cutout.png" alt="Astro" />
  <img id="astroFace" class="hidden-img" src="../assets/sprites/astronaut_face_cutout.png" alt="Face" />
  {extra_imgs}
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = {duration:.2f};
    const bgImg = document.getElementById('bgImg');
    const astroImg = document.getElementById('astroCutout');
    const faceImg = document.getElementById('astroFace');

    function drawCartoonHUD(text, subtext, x, y, accentColor) {{
      ctx.save();
      ctx.translate(x, y);

      const pillW = 720, pillH = 130;
      ctx.fillStyle = 'rgba(10, 15, 30, 0.88)';
      ctx.strokeStyle = accentColor || '#f59e0b';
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
        ctx.fillStyle = accentColor || '#f59e0b';
        ctx.font = 'bold 24px sans-serif';
        ctx.fillText(subtext, 0, 38);
      }}

      ctx.restore();
    }}

    function drawSpaceship(x, y, scale, angle, thrustPower) {{
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.scale(scale, scale);

      // Thruster flame exhaust
      if (thrustPower > 0) {{
        ctx.save();
        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.moveTo(-20, 110);
        ctx.lineTo(0, 110 + 90 * thrustPower);
        ctx.lineTo(20, 110);
        ctx.closePath();
        ctx.fill();

        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.moveTo(-10, 110);
        ctx.lineTo(0, 110 + 45 * thrustPower);
        ctx.lineTo(10, 110);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }}

      // Solar / Radiator Wings
      ctx.fillStyle = '#1e293b';
      ctx.strokeStyle = '#f59e0b';
      ctx.lineWidth = 3;
      ctx.fillRect(-120, 20, 70, 70);
      ctx.strokeRect(-120, 20, 70, 70);
      ctx.fillRect(50, 20, 70, 70);
      ctx.strokeRect(50, 20, 70, 70);

      // Main Hull (Sleek sci-fi command module)
      ctx.fillStyle = '#f8fafc';
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.moveTo(0, -130);
      ctx.bezierCurveTo(60, -60, 55, 60, 45, 110);
      ctx.lineTo(-45, 110);
      ctx.bezierCurveTo(-55, 60, -60, -60, 0, -130);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Orange NASA stripe accent
      ctx.fillStyle = '#f97316';
      ctx.fillRect(-45, 40, 90, 20);

      // Cockpit Viewport (Gold reflective glass)
      ctx.fillStyle = '#f59e0b';
      ctx.beginPath();
      ctx.arc(0, -10, 32, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 5;
      ctx.stroke();

      // Astronaut helmet outline inside cockpit
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(0, -8, 20, 0, Math.PI * 2);
      ctx.fill();
      // Astronaut visor reflection
      ctx.fillStyle = '#0f172a';
      ctx.beginPath();
      ctx.ellipse(0, -8, 14, 10, 0, 0, Math.PI * 2);
      ctx.fill();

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

# ================= SHOT 1: Approach & Orbit =================
s1_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          // Subtle slow camera push into the black hole
          const zoom = 1.0 + (t / DURATION) * 0.08;
          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(zoom, zoom);
          ctx.drawImage(bgImg, -W / 2, -H / 2, W, H);
          ctx.restore();
        }

        // Accretion disk matter streaming in
        ctx.save();
        const diskCX = W / 2, diskCY = 750;
        for (let i = 0; i < 18; i++) {
          const angle = (t * 2.2 + i * (Math.PI / 9)) % (Math.PI * 2);
          const r = 240 + Math.sin(t * 3 + i) * 60;
          const px = diskCX + Math.cos(angle) * r * 1.6;
          const py = diskCY + Math.sin(angle) * r * 0.5;
          ctx.fillStyle = 'rgba(255, 235, 180, 0.9)';
          ctx.beginPath();
          ctx.arc(px, py, 3.5, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();

        // Spaceship drifting towards event horizon
        const progress = Math.min(1.0, t / DURATION);
        const sx = 140 + progress * 400;
        const sy = 1650 - progress * 550;
        const shipAngle = -Math.PI / 4 + Math.sin(t * 2) * 0.05;
        drawSpaceship(sx, sy, 0.9, shipAngle, 0.8 + 0.3 * Math.sin(t * 15));

        // Top Infographic
        drawCartoonHUD("FALLING INTO A BLACK HOLE", "GRAVITATIONAL LENSING & WARPED LIGHT", W / 2, 220, '#f59e0b');
      }
    };
"""

# ================= SHOT 2: Time Dilation & Redshift =================
s2_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Cockpit instrument frame overlay
        ctx.save();
        ctx.strokeStyle = 'rgba(245, 158, 11, 0.3)';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(W / 2, 600, 360, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Astronaut in Suit with authentic reference face
        ctx.save();
        const astroScale = 1.6;
        const ax = W / 2 - (astroImg.width * astroScale) / 2;
        const ay = 750 + Math.sin(t * 2) * 12;
        if (astroImg.complete && astroImg.naturalWidth > 0) {
          ctx.drawImage(astroImg, ax, ay, astroImg.width * astroScale, astroImg.height * astroScale);
        }
        ctx.restore();

        // Gravitational Time Dilation HUD Display
        ctx.save();
        const hudY = 1520;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.92)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 340, hudY, 680, 180, 24);
        ctx.fill();
        ctx.stroke();

        // Dynamic Earth Time advancing rapidly vs Ship Time
        const earthYears = Math.floor(10 + (t / DURATION) * 120);
        const shipSeconds = (t * 0.5).toFixed(1);

        ctx.fillStyle = '#ef4444';
        ctx.textAlign = 'center';
        ctx.font = 'bold 24px monospace';
        ctx.fillText("GRAVITATIONAL TIME DILATION", W / 2, hudY + 45);

        ctx.fillStyle = '#ffffff';
        ctx.font = '900 36px monospace';
        ctx.fillText(`EARTH OBSERVER: +${earthYears} YEARS`, W / 2, hudY + 95);

        ctx.fillStyle = '#38bdf8';
        ctx.font = 'bold 26px monospace';
        ctx.fillText(`ASTRONAUT SHIP: +${shipSeconds} SECONDS`, W / 2, hudY + 145);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("TIME WARPS TO A FREEZE!", "TO OUTSIDERS, YOU NEVER CROSS THE HORIZON", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 3: Crossing the Event Horizon =================
s3_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          // Dynamic camera distortion at event horizon
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Concentrated aperture of outside universe
        const ringProgress = t / DURATION;
        const apertureR = Math.max(30, 440 * (1.0 - ringProgress * 0.7));

        ctx.save();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 8;
        ctx.shadowColor = '#38bdf8';
        ctx.shadowBlur = 30;
        ctx.beginPath();
        ctx.arc(W / 2, 850, apertureR, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Spaceship crossing threshold (thrusters maxed out, falling backwards into void)
        const shipY = 700 + ringProgress * 450;
        const shipScale = 1.0 - ringProgress * 0.45;
        drawSpaceship(W / 2, shipY, shipScale, 0, 1.2);

        // Horizon HUD
        ctx.save();
        const bY = 1550;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.9)';
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, bY, 640, 140, 20);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 36px sans-serif';
        ctx.fillText("EVENT HORIZON BREACHED", W / 2, bY + 55);
        ctx.fillStyle = '#38bdf8';
        ctx.font = 'bold 24px monospace';
        ctx.fillText("ESCAPE VELOCITY > SPEED OF LIGHT", W / 2, bY + 105);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("CROSSING THE EVENT HORIZON", "THE ABSOLUTE POINT OF NO RETURN", W / 2, 220, '#38bdf8');
      }
    };
"""

# ================= SHOT 4: Spaghettification =================
s4_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          // Shake from tidal shear
          const shake = Math.sin(t * 40) * 8;
          ctx.drawImage(bgImg, shake, 0, W, H);
        }

        // Stretched astronaut experiencing extreme tidal forces
        const stretchFactor = 1.0 + (t / DURATION) * 1.5;
        const squeezeFactor = Math.max(0.3, 1.0 / Math.sqrt(stretchFactor));

        ctx.save();
        ctx.translate(W / 2, 850);
        ctx.scale(squeezeFactor, stretchFactor);

        if (astroImg.complete && astroImg.naturalWidth > 0) {
          ctx.drawImage(astroImg, -astroImg.width / 2, -astroImg.height / 2);
        }
        ctx.restore();

        // Tidal shear force lines around astronaut
        ctx.save();
        ctx.strokeStyle = 'rgba(239, 68, 68, 0.8)';
        ctx.lineWidth = 4;
        ctx.setLineDash([12, 12]);
        ctx.beginPath();
        ctx.moveTo(W / 2 - 120, 450);
        ctx.lineTo(W / 2 - 120, 1350);
        ctx.moveTo(W / 2 + 120, 450);
        ctx.lineTo(W / 2 + 120, 1350);
        ctx.stroke();
        ctx.restore();

        // Tidal Meter HUD
        ctx.save();
        const tY = 1550;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.92)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, tY, 640, 140, 20);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 36px sans-serif';
        ctx.fillText("TIDAL GRAVITATIONAL SHEAR", W / 2, tY + 55);
        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 24px monospace';
        ctx.fillText("DIFFERENTIAL PULL: 10,000,000 G", W / 2, tY + 105);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("SPAGHETTIFICATION!", "GRAVITY STRETCHES MATTER INTO STRINGS", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 5: The Singularity =================
s5_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Rotating hyperspace singularity portal
        ctx.save();
        ctx.translate(W / 2, 900);
        ctx.rotate(t * 0.4);

        for (let i = 0; i < 8; i++) {
          ctx.save();
          ctx.rotate((i * Math.PI) / 4);
          ctx.strokeStyle = 'rgba(147, 197, 253, 0.4)';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.ellipse(0, 0, 320, 110, 0, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }
        ctx.restore();

        // Concentrated beam of dissolving energy/particles
        ctx.save();
        for (let i = 0; i < 30; i++) {
          const pAngle = t * 3 + i * (Math.PI / 15);
          const pDist = 380 * (1.0 - ((t * 0.4 + i * 0.05) % 1.0));
          const px = W / 2 + Math.cos(pAngle) * pDist;
          const py = 900 + Math.sin(pAngle) * pDist;
          ctx.fillStyle = '#ffffff';
          ctx.beginPath();
          ctx.arc(px, py, 4, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();

        // Singularity core pulse
        const pulse = 1.0 + 0.3 * Math.sin(t * 12);
        ctx.save();
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = '#60a5fa';
        ctx.shadowBlur = 40;
        ctx.beginPath();
        ctx.arc(W / 2, 900, 24 * pulse, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Bottom HUD
        ctx.save();
        const sY = 1550;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.92)';
        ctx.strokeStyle = '#818cf8';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, sY, 640, 140, 20);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 36px sans-serif';
        ctx.fillText("THE CENTRAL SINGULARITY", W / 2, sY + 55);
        ctx.fillStyle = '#a5b4fc';
        ctx.font = 'bold 24px monospace';
        ctx.fillText("INFINITE DENSITY · SPACE & TIME COLLAPSE", W / 2, sY + 105);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("THE CENTRAL SINGULARITY ✦", "WHERE KNOWN PHYSICS ENDS", W / 2, 220, '#818cf8');
      }
    };
"""

# Write shot HTML files
write_shot_file(1, 9.0, "Shot 1: Black Hole Approach", s1_js)
write_shot_file(2, 10.0, "Shot 2: Gravitational Time Dilation", s2_js)
write_shot_file(3, 10.0, "Shot 3: Event Horizon Breach", s3_js)
write_shot_file(4, 10.0, "Shot 4: Spaghettification", s4_js)
write_shot_file(5, 9.0, "Shot 5: The Singularity", s5_js)

# Write film.html
film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>What If You Fall into a Black Hole?</title>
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
    <audio src="assets/audio/blackhole_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""

film_path = os.path.join(BASE, "film.html")
with open(film_path, "w", encoding="utf-8") as f:
    f.write(film_html)
print(f"Written master film at {film_path}")
print("OpenFilm Black Hole project fully scaffolded at", BASE)
