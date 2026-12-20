import os, shutil

BASE = "openfilm_blackhole"
SHOTS_DIR = os.path.join(BASE, "shots")
RIG_DST = os.path.join(BASE, "assets", "rig")
os.makedirs(RIG_DST, exist_ok=True)

# Copy all rig parts
for f in os.listdir("assets/blackhole/rig"):
    shutil.copyfile(os.path.join("assets/blackhole/rig", f), os.path.join(RIG_DST, f))
print("Copied rig assets to", RIG_DST)

# Universal helper script with the living astronaut model
def write_shot(shot_num, duration, title, custom_js):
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
  <img id="astroFull" class="hidden-img" src="../assets/rig/astronaut_full_clean.png" alt="AstroFull" />
  <img id="astroHead" class="hidden-img" src="../assets/rig/astronaut_head_live.png" alt="Head" />
  <img id="astroHelmet" class="hidden-img" src="../assets/rig/astronaut_helmet_live.png" alt="Helmet" />
  <img id="rigTorso" class="hidden-img" src="../assets/rig/rig_torso.png" alt="Torso" />
  <img id="rigArmL" class="hidden-img" src="../assets/rig/rig_arm_left.png" alt="ArmL" />
  <img id="rigArmR" class="hidden-img" src="../assets/rig/rig_arm_right.png" alt="ArmR" />
  <img id="rigLegs" class="hidden-img" src="../assets/rig/rig_legs.png" alt="Legs" />

  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = {duration:.2f};

    const bgImg = document.getElementById('bgImg');
    const imgFull = document.getElementById('astroFull');
    const imgHead = document.getElementById('astroHead');
    const imgHelmet = document.getElementById('astroHelmet');
    const imgTorso = document.getElementById('rigTorso');
    const imgArmL = document.getElementById('rigArmL');
    const imgArmR = document.getElementById('rigArmR');
    const imgLegs = document.getElementById('rigLegs');

    // Living Dynamic Articulated Astronaut Rig
    function drawLivingAstronaut(x, y, scale, baseAngle, t, options = {{}}) {{
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(baseAngle);
      ctx.scale(scale, scale);

      // Living organic physics
      const breath = Math.sin(t * 3.2) * 0.035; // Breathing chest expansion
      const spineSway = Math.sin(t * 1.4) * 0.04; // Microgravity floating sway
      const headTurn = Math.sin(t * 2.1) * 0.07; // Head scanning surroundings

      // Arm zero-g drift angles
      const armLAngle = Math.sin(t * 1.6) * 0.14 + (options.armLOffset || 0);
      const armRAngle = Math.cos(t * 1.8) * 0.16 + (options.armROffset || 0);

      // Leg zero-g float angles
      const legAngle = Math.sin(t * 1.1) * 0.05;

      ctx.rotate(spineSway);

      // 1. Draw Legs (Layer 1 - behind torso)
      ctx.save();
      ctx.translate(0, 70);
      ctx.rotate(legAngle);
      if (imgLegs.complete && imgLegs.naturalWidth > 0) {{
        ctx.drawImage(imgLegs, -imgLegs.width / 2, 0);
      }}
      ctx.restore();

      // 2. Draw Left Arm (Screen Left - pivots at shoulder: -75, -50)
      ctx.save();
      ctx.translate(-72, -45);
      ctx.rotate(armLAngle);
      if (imgArmL.complete && imgArmL.naturalWidth > 0) {{
        ctx.drawImage(imgArmL, -imgArmL.width * 0.8, -20);
      }}
      // Wrist thruster jet pulse
      if (options.thruster) {{
        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.arc(-imgArmL.width * 0.6, 210, 8 + Math.sin(t * 30) * 4, 0, Math.PI * 2);
        ctx.fill();
      }}
      ctx.restore();

      // 3. Draw Right Arm (Screen Right - pivots at shoulder: 75, -50)
      ctx.save();
      ctx.translate(72, -45);
      ctx.rotate(armRAngle);
      if (imgArmR.complete && imgArmR.naturalWidth > 0) {{
        ctx.drawImage(imgArmR, -imgArmR.width * 0.2, -20);
      }}
      if (options.thruster) {{
        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.arc(imgArmR.width * 0.6, 210, 8 + Math.cos(t * 30) * 4, 0, Math.PI * 2);
        ctx.fill();
      }}
      ctx.restore();

      // 4. Draw Torso with organic breathing expansion
      ctx.save();
      ctx.scale(1.0 + breath, 1.0 + breath * 0.8);
      if (imgTorso.complete && imgTorso.naturalWidth > 0) {{
        ctx.drawImage(imgTorso, -imgTorso.width / 2, -120);
      }}

      // Dynamic Chest HUD: Real-time telemetry indicators
      const heartBeat = (Math.sin(t * 9.0) > 0.85);
      ctx.fillStyle = heartBeat ? '#ef4444' : '#22c55e';
      ctx.beginPath();
      ctx.arc(8, -25, 4, 0, Math.PI * 2);
      ctx.fill();

      // Status indicator light
      ctx.fillStyle = '#38bdf8';
      ctx.beginPath();
      ctx.arc(-18, -25, 3.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      // 5. Draw Living Head / Helmet with Eye Blinking & Head Turns
      ctx.save();
      ctx.translate(0, -135);
      ctx.rotate(headTurn);

      if (options.showBareFace) {{
        // Unhelmeted face from reference with living blinking eyes
        if (imgHead.complete && imgHead.naturalWidth > 0) {{
          ctx.drawImage(imgHead, -imgHead.width / 2, -imgHead.height / 2);
        }}
        // Blinking eyelid overlay
        const blinkPhase = t % 3.6;
        if (blinkPhase > 3.42 && blinkPhase < 3.56) {{
          ctx.fillStyle = '#6b4f3b'; // skin eyelid tone
          ctx.fillRect(-38, -22, 28, 12);
          ctx.fillRect(10, -22, 28, 12);
        }}
      }} else {{
        // Helmeted with dynamic gold visor reflection sliding across glass
        if (imgHelmet.complete && imgHelmet.naturalWidth > 0) {{
          ctx.drawImage(imgHelmet, -imgHelmet.width / 2, -imgHelmet.height / 2 - 25);
        }}
        // Dynamic specular glare from black hole accretion disk
        const glareX = Math.sin(t * 1.5) * 22;
        ctx.save();
        ctx.fillStyle = 'rgba(255, 220, 140, 0.45)';
        ctx.beginPath();
        ctx.ellipse(glareX, -30, 24, 14, Math.PI / 8, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }}
      ctx.restore();

      ctx.restore();
    }}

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

    {custom_js}
  </script>
</body>
</html>"""
    path = os.path.join(SHOTS_DIR, f"shot{shot_num}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Written updated dynamic shot at {path}")

# ================= SHOT 1: Approach with Living Astronaut Spacewalk =================
s1_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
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
        for (let i = 0; i < 20; i++) {
          const angle = (t * 2.2 + i * (Math.PI / 10)) % (Math.PI * 2);
          const r = 240 + Math.sin(t * 3 + i) * 60;
          const px = diskCX + Math.cos(angle) * r * 1.6;
          const py = diskCY + Math.sin(angle) * r * 0.5;
          ctx.fillStyle = 'rgba(255, 235, 180, 0.9)';
          ctx.beginPath();
          ctx.arc(px, py, 3.5, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();

        // Spaceship on the left
        const progress = t / DURATION;
        const shipX = 180 + progress * 60;
        const shipY = 1450 - progress * 80;

        ctx.save();
        ctx.translate(shipX, shipY);
        ctx.rotate(-Math.PI / 6);
        ctx.scale(0.85, 0.85);

        // Ship hull
        ctx.fillStyle = '#f8fafc';
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(0, -110);
        ctx.lineTo(60, 80);
        ctx.lineTo(-60, 80);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#f97316';
        ctx.fillRect(-40, 20, 80, 16);

        // Thruster flame
        ctx.fillStyle = '#38bdf8';
        ctx.beginPath();
        ctx.moveTo(-18, 80);
        ctx.lineTo(0, 80 + 55 * (0.8 + 0.3 * Math.sin(t * 20)));
        ctx.lineTo(18, 80);
        ctx.closePath();
        ctx.fill();
        ctx.restore();

        // Dynamic tether connecting ship to astronaut
        const astroX = 680 - progress * 140;
        const astroY = 1250 - progress * 180;

        ctx.save();
        ctx.strokeStyle = '#f59e0b';
        ctx.lineWidth = 4;
        ctx.setLineDash([8, 8]);
        ctx.beginPath();
        ctx.moveTo(shipX + 20, shipY);
        ctx.quadraticCurveTo((shipX + astroX) / 2 - 40, (shipY + astroY) / 2 + 80, astroX, astroY);
        ctx.stroke();
        ctx.restore();

        // Living Astronaut floating in EVA zero-g with thruster bursts & moving limbs
        drawLivingAstronaut(astroX, astroY, 1.15, -Math.PI / 10 + Math.sin(t * 1.5) * 0.08, t, {
          thruster: true,
          armLOffset: -0.2,
          armROffset: 0.3
        });

        // Top Infographic
        drawCartoonHUD("FALLING INTO A BLACK HOLE", "GRAVITATIONAL LENSING & WARPED LIGHT", W / 2, 220, '#f59e0b');
      }
    };
"""

# ================= SHOT 2: Time Dilation with Close-Up Living Face & Breathing =================
s2_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        // Circular cockpit view frame
        ctx.save();
        ctx.strokeStyle = 'rgba(239, 68, 68, 0.4)';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.arc(W / 2, 680, 360, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Prominent Living Astronaut with Bare Face, Eye Blinking, and Breathing
        const astroY = 780 + Math.sin(t * 1.8) * 14;
        drawLivingAstronaut(W / 2, astroY, 1.7, Math.sin(t * 1.2) * 0.03, t, {
          showBareFace: true,
          armLOffset: 0.1,
          armROffset: -0.1
        });

        // Gravitational Time Dilation HUD Display
        ctx.save();
        const hudY = 1490;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.94)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 340, hudY, 680, 210, 24);
        ctx.fill();
        ctx.stroke();

        const earthYears = Math.floor(10 + (t / DURATION) * 120);
        const shipSeconds = (t * 0.5).toFixed(1);
        const heartRate = Math.floor(115 + Math.sin(t * 3) * 12);

        ctx.fillStyle = '#ef4444';
        ctx.textAlign = 'center';
        ctx.font = 'bold 24px monospace';
        ctx.fillText("GRAVITATIONAL TIME DILATION", W / 2, hudY + 45);

        ctx.fillStyle = '#ffffff';
        ctx.font = '900 36px monospace';
        ctx.fillText(`EARTH OBSERVER: +${earthYears} YEARS`, W / 2, hudY + 95);

        ctx.fillStyle = '#38bdf8';
        ctx.font = 'bold 26px monospace';
        ctx.fillText(`ASTRONAUT SHIP: +${shipSeconds} SECONDS`, W / 2, hudY + 140);

        ctx.fillStyle = '#22c55e';
        ctx.font = 'bold 24px monospace';
        ctx.fillText(`♥ ASTRONAUT HEART RATE: ${heartRate} BPM`, W / 2, hudY + 185);
        ctx.restore();

        // Top Banner
        drawCartoonHUD("TIME WARPS TO A FREEZE!", "TO OUTSIDERS, YOU NEVER CROSS THE HORIZON", W / 2, 220, '#ef4444');
      }
    };
"""

# ================= SHOT 3: Event Horizon with Bracing Astronaut & Thrusters =================
s3_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }

        const ringProgress = t / DURATION;
        const apertureR = Math.max(30, 440 * (1.0 - ringProgress * 0.7));

        // Concentrated outside universe ring
        ctx.save();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 8;
        ctx.shadowColor = '#38bdf8';
        ctx.shadowBlur = 30;
        ctx.beginPath();
        ctx.arc(W / 2, 850, apertureR, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();

        // Living Astronaut floating past threshold into the dark event horizon
        const fallY = 650 + ringProgress * 420;
        const fallScale = 1.35 - ringProgress * 0.45;
        const tilt = Math.sin(t * 3) * 0.08;

        drawLivingAstronaut(W / 2, fallY, fallScale, tilt, t, {
          thruster: true,
          armLOffset: -0.3 + Math.sin(t * 5) * 0.1,
          armROffset: 0.3 - Math.sin(t * 5) * 0.1
        });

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

# ================= SHOT 4: Spaghettification with Dynamic Tidal Stretching =================
s4_js = """
    window.film = {
      frame(t) {
        ctx.clearRect(0, 0, W, H);
        if (bgImg.complete && bgImg.naturalWidth > 0) {
          const shake = Math.sin(t * 40) * 8;
          ctx.drawImage(bgImg, shake, 0, W, H);
        }

        // Dynamic organic Spaghettification:
        // Progressive elongation + micro-vibrations across the living model
        const progress = t / DURATION;
        const stretchY = 1.0 + progress * 1.6 + Math.sin(t * 22) * 0.08;
        const squeezeX = Math.max(0.35, 1.0 / Math.sqrt(stretchY));

        ctx.save();
        ctx.translate(W / 2, 850);
        ctx.scale(squeezeX, stretchY);

        // Living model actively stretching and reacting
        drawLivingAstronaut(0, 0, 1.45, Math.sin(t * 15) * 0.04, t, {
          armLOffset: -0.5,
          armROffset: 0.5
        });
        ctx.restore();

        // Gravitational force field shear vectors
        ctx.save();
        ctx.strokeStyle = 'rgba(239, 68, 68, 0.7)';
        ctx.lineWidth = 3;
        ctx.setLineDash([14, 10]);
        for (let xOff of [-200, -100, 100, 200]) {
          ctx.beginPath();
          ctx.moveTo(W / 2 + xOff, 400);
          ctx.lineTo(W / 2 + xOff * 0.3, 1400);
          ctx.stroke();
        }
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

        // Dissolving particles into singularity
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

write_shot(1, 9.0, "Shot 1: Black Hole Approach", s1_js)
write_shot(2, 10.0, "Shot 2: Gravitational Time Dilation", s2_js)
write_shot(3, 10.0, "Shot 3: Event Horizon Breach", s3_js)
write_shot(4, 10.0, "Shot 4: Spaghettification", s4_js)
write_shot(5, 9.0, "Shot 5: The Singularity", s5_js)

print("All OpenFilm shots successfully updated with the living dynamic astronaut model!")
