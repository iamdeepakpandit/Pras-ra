import os, shutil

BASE = "openfilm_moon"
SHOTS_DIR = os.path.join(BASE, "shots")
IMG_DIR = os.path.join(BASE, "assets", "images")
AUDIO_DIR = os.path.join(BASE, "assets", "audio")

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

# Copy plates
for i in range(1, 6):
    names = {1: "approach", 2: "dust", 3: "nightfall", 4: "cockpit", 5: "earthrise"}
    src = f"assets/moon/plates/plate_{i}_{names[i]}.png"
    dst = os.path.join(IMG_DIR, f"plate_{i}.png")
    shutil.copyfile(src, dst)

# Copy soundtrack
shutil.copyfile("assets/moon/audio/moon_soundtrack.mp3", os.path.join(AUDIO_DIR, "moon_soundtrack.mp3"))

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
      background: #020308;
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

    function drawLunarLander(x, y, scale, angle, thrusterOn = false) {{
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.scale(scale, scale);

      // Thruster flame exhaust
      if (thrusterOn) {{
        ctx.save();
        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.moveTo(-16, 85);
        ctx.lineTo(0, 85 + 75 * (0.8 + 0.3 * Math.random()));
        ctx.lineTo(16, 85);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }}

      // Landing Gear Legs (Gold foil / struts)
      ctx.strokeStyle = '#eab308';
      ctx.lineWidth = 6;
      // Left leg
      ctx.beginPath();
      ctx.moveTo(-45, 50);
      ctx.lineTo(-95, 120);
      ctx.lineTo(-120, 125);
      ctx.stroke();
      // Right leg
      ctx.beginPath();
      ctx.moveTo(45, 50);
      ctx.lineTo(95, 120);
      ctx.lineTo(120, 125);
      ctx.stroke();
      // Footpads
      ctx.fillStyle = '#fef08a';
      ctx.beginPath();
      ctx.ellipse(-120, 125, 16, 6, 0, 0, Math.PI * 2);
      ctx.ellipse(120, 125, 16, 6, 0, 0, Math.PI * 2);
      ctx.fill();

      // Descent Stage Base (Gold Mylar wrapped octagonal base)
      ctx.fillStyle = '#ca8a04';
      ctx.strokeStyle = '#a16207';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(-60, 20);
      ctx.lineTo(60, 20);
      ctx.lineTo(50, 85);
      ctx.lineTo(-50, 85);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Ascent Stage (Upper crew cabin - white & black alloy)
      ctx.fillStyle = '#f8fafc';
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.moveTo(-50, 20);
      ctx.lineTo(-45, -55);
      ctx.lineTo(-25, -85);
      ctx.lineTo(25, -85);
      ctx.lineTo(45, -55);
      ctx.lineTo(50, 20);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Triangular Viewport Windows (dark with blue glow)
      ctx.fillStyle = '#0284c7';
      ctx.beginPath();
      ctx.moveTo(-35, -35);
      ctx.lineTo(-12, -35);
      ctx.lineTo(-24, -60);
      ctx.closePath();
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(12, -35);
      ctx.lineTo(35, -35);
      ctx.lineTo(24, -60);
      ctx.closePath();
      ctx.fill();

      // Antenna on top
      ctx.strokeStyle = '#94a3b8';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(0, -85);
      ctx.lineTo(0, -125);
      ctx.lineTo(20, -135);
      ctx.stroke();

      ctx.restore();
    }}

    function drawCartoonHUD(text, subtext, x, y, accentColor) {{
      ctx.save();
      ctx.translate(x, y);

      const pillW = 740, pillH = 130;
      ctx.fillStyle = 'rgba(10, 15, 30, 0.90)';
      ctx.strokeStyle = accentColor || '#38bdf8';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.roundRect(-pillW / 2, -pillH / 2, pillW, pillH, 24);
      ctx.fill();
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.fillStyle = '#ffffff';
      ctx.font = '900 38px "Arial Black", sans-serif';
      ctx.fillText(text, 0, subtext ? -6 : 14);

      if (subtext) {{
        ctx.fillStyle = accentColor || '#38bdf8';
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

# ================= SHOT 1: Approach & Deadly Night Divide =================
s1_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Curved descent trajectory line towards the dawn terminator
        ctx.save();
        ctx.strokeStyle = 'rgba(56, 189, 248, 0.45)';
        ctx.lineWidth = 4;
        ctx.setLineDash([16, 16]);
        ctx.beginPath();
        ctx.ellipse(W / 2, 850, 480, 240, Math.PI / 12, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Lander curving into approach
        const progress = Math.min(1.0, t / DURATION);
        const startX = -100, startY = 1500;
        const endX = 750, endY = 550;
        const cpX = 280, cpY = 880;

        const curX = (1 - progress) * (1 - progress) * startX + 2 * (1 - progress) * progress * cpX + progress * progress * endX;
        const curY = (1 - progress) * (1 - progress) * startY + 2 * (1 - progress) * progress * cpY + progress * progress * endY;

        drawLunarLander(curX, curY, 0.95, -Math.PI / 8 + Math.sin(t * 2) * 0.05, true);

        // Infographic Banner
        drawCartoonHUD("WHY ASTRONAUTS NEVER STAY FOR NIGHT!", "THE MOON'S DEADLY HIDDEN SECRET", W / 2, 220, '#38bdf8');
      }
    };
"""

# ================= SHOT 2: Lethal Lunar Dust Glass Shards =================
s2_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Floating microscopic razor-sharp glass particles swirling
        ctx.save();
        for (let i = 0; i < 20; i++) {
          const px = ((i * 75 + t * 45) % W);
          const py = 450 + (i * 35) + Math.sin(t * 3 + i) * 20;
          const sz = 14 + (i % 4) * 8;

          ctx.fillStyle = 'rgba(255, 255, 255, 0.7)';
          ctx.strokeStyle = '#38bdf8';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(px, py - sz);
          ctx.lineTo(px + sz * 0.7, py + sz * 0.5);
          ctx.lineTo(px - sz * 0.7, py + sz * 0.5);
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
        }
        ctx.restore();

        // Astronaut EVA Boot close-up being coated in jagged abrasive dust
        ctx.save();
        const bootX = W / 2, bootY = 920;
        ctx.translate(bootX, bootY);

        // Large spacesuit boot
        ctx.fillStyle = '#f8fafc';
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.roundRect(-120, -180, 240, 260, 30);
        ctx.fill();
        ctx.stroke();

        // Tread sole (orange & rubber tread)
        ctx.fillStyle = '#f97316';
        ctx.fillRect(-130, 80, 260, 45);
        ctx.strokeRect(-130, 80, 260, 45);

        // Microscopic abrasive scratches on the fabric
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 3;
        for (let s of [-60, -20, 30, 70]) {
          ctx.beginPath();
          ctx.moveTo(s, -120);
          ctx.lineTo(s + 25, -90);
          ctx.stroke();
        }
        ctx.restore();

        // Suit Degradation HUD
        ctx.save();
        const hudY = 1520;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.94)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 340, hudY, 680, 180, 24);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ef4444';
        ctx.textAlign = 'center';
        ctx.font = '900 34px sans-serif';
        ctx.fillText("LUNAR REGOLITH ABRASION", W / 2, hudY + 45);

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 28px monospace';
        ctx.fillText("PARTICLE SHAPE: RAZOR GLASS SHARDS", W / 2, hudY + 95);

        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 24px sans-serif';
        ctx.fillText("⚠ SEALS & LUNG TISSUE DESTROYED", W / 2, hudY + 140);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("LETHAL LUNAR DUST!", "MICROSCOPIC RAZOR-SHARP GLASS SHARDS", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 3: The -170°C Nightfall Plunge =================
s3_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Creeping shadow across the lander
        const shadowSweep = Math.min(1.0, t / DURATION);
        ctx.save();
        ctx.fillStyle = 'rgba(0, 0, 0, 0.85)';
        ctx.fillRect(0, 0, W * shadowSweep, H);
        ctx.restore();

        // Frozen Lunar Lander in the darkness
        drawLunarLander(W / 2, 1150, 1.25, 0, false);

        // Frost crystal growth on lander
        ctx.save();
        ctx.strokeStyle = '#e0f2fe';
        ctx.lineWidth = 3;
        for (let i = 0; i < 12; i++) {
          const fx = W / 2 - 120 + i * 20;
          const fy = 1100 + Math.sin(i) * 30;
          ctx.beginPath();
          ctx.moveTo(fx, fy);
          ctx.lineTo(fx + 10, fy - 15);
          ctx.lineTo(fx - 10, fy - 15);
          ctx.stroke();
        }
        ctx.restore();

        // Frozen Thermometer on Left
        ctx.save();
        const tx = 180, ty = 700;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.9)';
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(tx - 35, ty - 220, 70, 440, 20);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.roundRect(tx - 16, ty + 80, 32, 100, 12);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(tx, ty + 180, 32, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.font = '900 28px sans-serif';
        ctx.fillText("-170°C", tx, ty - 150);
        ctx.fillStyle = '#7dd3fc';
        ctx.font = 'bold 20px sans-serif';
        ctx.fillText("(-274°F)", tx, ty - 120);
        ctx.restore();

        // Night Telemetry HUD
        ctx.save();
        const nBoxY = 1520;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.94)';
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, nBoxY, 640, 160, 24);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#38bdf8';
        ctx.textAlign = 'center';
        ctx.font = '900 34px sans-serif';
        ctx.fillText("TEMPERATURE COLLAPSE", W / 2, nBoxY + 50);
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 26px monospace';
        ctx.fillText("SURFACE NIGHT: TWO WEEKS LONG", W / 2, nBoxY + 95);
        ctx.fillStyle = '#7dd3fc';
        ctx.font = 'bold 22px sans-serif';
        ctx.fillText("ZERO AIR TO HOLD SOLAR HEAT", W / 2, nBoxY + 130);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("-170°C LUNAR NIGHT PLUNGE!", "ZERO ATMOSPHERE TO TRAP HEAT", W / 2, 220, '#38bdf8');
      }
    };
"""

# ================= SHOT 4: Failed Ignition – Rocket Won't Restart =================
s4_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Violent red emergency strobe flash
        const isFlash = Math.sin(t * 12) > 0.3;
        if (isFlash) {
          ctx.fillStyle = 'rgba(239, 68, 68, 0.25)';
          ctx.fillRect(0, 0, W, H);
        }

        // Ignition sparks misfiring
        if (Math.sin(t * 8) > 0.6) {
          ctx.fillStyle = '#fde047';
          for (let i = 0; i < 15; i++) {
            const sx = W / 2 + (Math.sin(t * 30 + i) * 120);
            const sy = 800 + (Math.cos(t * 30 + i) * 90);
            ctx.beginPath();
            ctx.arc(sx, sy, 4, 0, Math.PI * 2);
            ctx.fill();
          }
        }

        // Failed Ignition Warning Dial
        ctx.save();
        const dialY = 950;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.95)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.arc(W / 2, dialY, 160, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ef4444';
        ctx.textAlign = 'center';
        ctx.font = '900 32px sans-serif';
        ctx.fillText("ENGINE IGNITION", W / 2, dialY - 50);

        ctx.fillStyle = '#ffffff';
        ctx.font = '900 48px monospace';
        ctx.fillText("FAILED", W / 2, dialY + 10);

        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 22px monospace';
        ctx.fillText("FUEL FROZEN AT -170°C", W / 2, dialY + 65);
        ctx.restore();

        // Emergency Alert HUD
        ctx.save();
        const aBoxY = 1520;
        ctx.fillStyle = 'rgba(15, 23, 42, 0.95)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, aBoxY, 640, 170, 24);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ef4444';
        ctx.textAlign = 'center';
        ctx.font = '900 34px sans-serif';
        ctx.fillText("CRITICAL SYSTEM SHUTDOWN", W / 2, aBoxY + 50);
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 26px sans-serif';
        ctx.fillText("BATTERIES DRAINED & LINES FROZEN", W / 2, aBoxY + 95);
        ctx.fillStyle = '#f87171';
        ctx.font = 'bold 22px monospace';
        ctx.fillText("⚠ ASCENT ENGINE UNRESPONSIVE", W / 2, aBoxY + 135);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("THE ROCKET WON'T RESTART!", "FROZEN FUEL LINES & DEAD BATTERIES", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 5: Escape Before Sunset & Safe Earth =================
s5_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Ascent Stage blasting off into sunlight towards Earth!
        const progress = Math.min(1.0, t / DURATION);
        const landerX = W / 2 + Math.sin(t * 2) * 20;
        const landerY = 1450 - progress * 950;
        const scale = 1.0 - progress * 0.4;

        drawLunarLander(landerX, landerY, scale, 0, true);

        // Rocket exhaust plume
        ctx.save();
        ctx.fillStyle = 'rgba(254, 240, 138, 0.4)';
        ctx.beginPath();
        ctx.moveTo(landerX - 25 * scale, landerY + 85 * scale);
        ctx.lineTo(landerX, landerY + 220 * scale);
        ctx.lineTo(landerX + 25 * scale, landerY + 85 * scale);
        ctx.fill();
        ctx.restore();

        // Resolution HUD
        ctx.save();
        const rBoxY = 1520;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.92)';
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 320, rBoxY, 640, 170, 24);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#38bdf8';
        ctx.textAlign = 'center';
        ctx.font = '900 34px sans-serif';
        ctx.fillText("SURVIVED BEFORE SUNSET", W / 2, rBoxY + 50);
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 26px sans-serif';
        ctx.fillText("RETURNING TO WARMTH OF EARTH", W / 2, rBoxY + 95);
        ctx.fillStyle = '#22c55e';
        ctx.font = 'bold 22px monospace';
        ctx.fillText("MISSION STATUS: ESCAPED DEATH TRAP", W / 2, rBoxY + 135);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("SURVIVE BEFORE SUNSET! 🌑", "WHY THE MOON IS A FROZEN DEATH TRAP", W / 2, 220, '#38bdf8');
      }
    };
"""

# Write shot files
write_shot_file(1, 9.0, "Shot 1: Moon Approach & Night Divide", s1_js)
write_shot_file(2, 10.0, "Shot 2: Razor Glass Dust", s2_js)
write_shot_file(3, 10.0, "Shot 3: The -170°C Nightfall", s3_js)
write_shot_file(4, 10.0, "Shot 4: Failed Ignition", s4_js)
write_shot_file(5, 9.0, "Shot 5: Escape to Earth", s5_js)

# Write master film.html
film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>What If You Stayed 24 Hours on the Moon?</title>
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
    <audio src="assets/audio/moon_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""

film_path = os.path.join(BASE, "film.html")
with open(film_path, "w", encoding="utf-8") as f:
    f.write(film_html)
print(f"Written master film at {film_path}")
print("OpenFilm Moon project successfully scaffolded at", BASE)
