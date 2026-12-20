import os, shutil

BASE = "openfilm_aarav_bholu"
SHOTS_DIR = os.path.join(BASE, "shots")
ASSETS_DIR = os.path.join(BASE, "assets")
IMG_DIR = os.path.join(ASSETS_DIR, "images")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

# Copy vertical plates
for i in range(1, 8):
    shutil.copyfile(f"assets/aarav_bholu/vertical_plates/plate_{i}_comp.png", os.path.join(IMG_DIR, f"plate_{i}_comp.png"))
    shutil.copyfile(f"assets/aarav_bholu/vertical_plates/plate_{i}_fg.png", os.path.join(IMG_DIR, f"plate_{i}_fg.png"))
    shutil.copyfile(f"assets/aarav_bholu/vertical_plates/plate_{i}_bg.png", os.path.join(IMG_DIR, f"plate_{i}_bg.png"))
print("Copied all image plates to project assets.")

# Copy soundtrack
shutil.copyfile("assets/aarav_bholu/audio/aarav_bholu_soundtrack.mp3", os.path.join(AUDIO_DIR, "aarav_bholu_soundtrack.mp3"))
print("Copied soundtrack to project assets.")

# Helper to build shot files
def write_shot(shot_idx, duration, title, custom_draw_code):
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
  <img id="bgImg" class="hidden-img" src="../assets/images/plate_{shot_idx}_bg.png" alt="BG" />
  <img id="fgImg" class="hidden-img" src="../assets/images/plate_{shot_idx}_fg.png" alt="FG" />
  <img id="compImg" class="hidden-img" src="../assets/images/plate_{shot_idx}_comp.png" alt="Comp" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = {duration:.2f};

    const bgImg = document.getElementById('bgImg');
    const fgImg = document.getElementById('fgImg');
    const compImg = document.getElementById('compImg');

    // Pre-calculate deterministic pseudo-random particle fields
    const particles = [];
    for (let i = 0; i < 40; i++) {{
      particles.push({{
        x: ((i * 137.5) % W),
        y: ((i * 223.7) % H),
        r: 1.5 + (i % 5) * 0.8,
        speed: 15 + (i % 7) * 8,
        alpha: 0.2 + (i % 6) * 0.12
      }});
    }}

    {custom_draw_code}
  </script>
</body>
</html>
"""
    shot_path = os.path.join(SHOTS_DIR, f"shot{shot_idx}.html")
    with open(shot_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Written shot {shot_idx}: {shot_path}")

# Shot 1: Midnight Bedroom (0:00 - 0:05, 5.0s)
shot1_code = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.min(1.0, Math.max(0.0, t / DURATION));
        // Slow cinematic push-in
        const scale = 1.0 + progress * 0.045;
        const panY = -progress * 15;

        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2 + panY);

        if (compImg.complete && compImg.naturalWidth > 0) {
          ctx.drawImage(compImg, 0, 0, W, H);
        }
        ctx.restore();

        // Moonlight shimmer ray from top-left window
        const moonAlpha = 0.15 + 0.05 * Math.sin(t * 2.5);
        const moonGrad = ctx.createLinearGradient(120, 0, 680, 1400);
        moonGrad.addColorStop(0, `rgba(186, 230, 253, ${moonAlpha * 1.5})`);
        moonGrad.addColorStop(0.5, `rgba(125, 211, 252, ${moonAlpha * 0.8})`);
        moonGrad.addColorStop(1, 'rgba(15, 23, 42, 0)');
        ctx.fillStyle = moonGrad;
        ctx.beginPath();
        ctx.moveTo(80, 0);
        ctx.lineTo(420, 0);
        ctx.lineTo(820, 1600);
        ctx.lineTo(240, 1600);
        ctx.closePath();
        ctx.fill();

        // Bedroom wall clock ticking hand (clock located near x: 420, y: 720 in plate)
        const clockX = 428, clockY = 724;
        const tickAngle = (t * 6.0) * Math.PI / 180;
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(clockX, clockY);
        ctx.lineTo(clockX + Math.sin(tickAngle) * 16, clockY - Math.cos(tickAngle) * 16);
        ctx.stroke();

        // Gentle floating dust particles in moonlight
        for (let p of particles) {
          const py = (p.y - t * p.speed + H) % H;
          const px = p.x + Math.sin(t + p.r) * 12;
          ctx.fillStyle = `rgba(224, 242, 254, ${p.alpha * 0.7})`;
          ctx.beginPath();
          ctx.arc(px, py, p.r, 0, Math.PI * 2);
          ctx.fill();
        }

        // Cinematic vignette
        const vig = ctx.createRadialGradient(W/2, H/2, 450, W/2, H/2, 950);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(1, 'rgba(2, 6, 23, 0.75)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# Shot 2: Sudden Knock & Blanket Pull (5:00 - 10:00, 5.0s)
shot2_code = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.min(1.0, Math.max(0.0, t / DURATION));

        // Screen shake at 0.2s - 0.7s (matching the loud Khat-khat-khat knock!)
        let shakeX = 0, shakeY = 0;
        if (t >= 0.2 && t <= 0.7) {
          const shakeMag = (0.7 - t) * 22;
          shakeX = Math.sin(t * 85) * shakeMag;
          shakeY = Math.cos(t * 95) * shakeMag;
        }

        const scale = 1.02 + progress * 0.04;

        ctx.save();
        ctx.translate(W / 2 + shakeX, H / 2 + shakeY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (compImg.complete && compImg.naturalWidth > 0) {
          ctx.drawImage(compImg, 0, 0, W, H);
        }
        ctx.restore();

        // Pulse of shock tension light at moment of knock
        if (t >= 0.2 && t <= 0.6) {
          const flashAlpha = (0.6 - t) * 0.55;
          ctx.fillStyle = `rgba(255, 237, 213, ${flashAlpha})`;
          ctx.fillRect(0, 0, W, H);
        }

        // Aarav eye highlight glint
        const eyeLeftX = 648 + shakeX, eyeLeftY = 824 + shakeY;
        const eyeRightX = 698 + shakeX, eyeRightY = 828 + shakeY;
        const glintAlpha = 0.5 + 0.3 * Math.sin(t * 8);
        ctx.fillStyle = `rgba(255, 255, 255, ${glintAlpha})`;
        ctx.beginPath();
        ctx.arc(eyeLeftX, eyeLeftY, 3.5, 0, Math.PI * 2);
        ctx.arc(eyeRightX, eyeRightY, 3.5, 0, Math.PI * 2);
        ctx.fill();

        // Spooky creeping dark edge vignette
        const vig = ctx.createRadialGradient(W/2, H/2, 400, W/2, H/2, 900);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(1, 'rgba(2, 6, 23, 0.85)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# Shot 3: Hallway Tiptoeing with Flashlight (10:00 - 16:00, 6.0s)
shot3_code = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.min(1.0, Math.max(0.0, t / DURATION));
        // Tiptoe cadence bobbing (0.5 Hz vertical shift)
        const bob = Math.sin(t * 3.8) * 6.5;
        const scale = 1.0 + progress * 0.05;

        ctx.save();
        ctx.translate(W / 2, H / 2 + bob);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (compImg.complete && compImg.naturalWidth > 0) {
          ctx.drawImage(compImg, 0, 0, W, H);
        }
        ctx.restore();

        // Dynamic blue flashlight cone sweeping across the dark hallway
        const torchOriginX = 350, torchOriginY = 960 + bob;
        const sweepAngle = Math.sin(t * 1.8) * 0.12; // sweeping flashlight
        const beamTargetX = 850, beamTargetY = 920 + Math.sin(t * 1.8) * 60 + bob;

        ctx.save();
        const beamGrad = ctx.createRadialGradient(torchOriginX, torchOriginY, 30, beamTargetX, beamTargetY, 400);
        beamGrad.addColorStop(0, 'rgba(147, 197, 253, 0.85)');
        beamGrad.addColorStop(0.3, 'rgba(56, 189, 248, 0.45)');
        beamGrad.addColorStop(0.7, 'rgba(14, 165, 233, 0.15)');
        beamGrad.addColorStop(1, 'rgba(2, 6, 23, 0)');

        ctx.fillStyle = beamGrad;
        ctx.beginPath();
        ctx.moveTo(torchOriginX, torchOriginY);
        ctx.lineTo(beamTargetX + 180, beamTargetY - 140);
        ctx.lineTo(beamTargetX + 220, beamTargetY + 160);
        ctx.closePath();
        ctx.fill();
        ctx.restore();

        // Flashlight dust particles drifting inside the beam
        for (let p of particles) {
          const px = (p.x + t * 20) % W;
          const py = (p.y - t * p.speed + H) % H;
          if (px > 300 && px < 900 && py > 700 && py < 1200) {
            ctx.fillStyle = `rgba(224, 242, 254, ${p.alpha * 1.2})`;
            ctx.beginPath();
            ctx.arc(px, py, p.r * 1.3, 0, Math.PI * 2);
            ctx.fill();
          }
        }

        // Dark atmosphere vignette
        const vig = ctx.createRadialGradient(W/2, H/2, 420, W/2, H/2, 920);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(1, 'rgba(1, 4, 12, 0.82)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# Shot 4: Looming Shadow on the Wall (16:00 - 22:00, 6.0s)
shot4_code = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.min(1.0, Math.max(0.0, t / DURATION));
        const scale = 1.0 + progress * 0.055;

        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (compImg.complete && compImg.naturalWidth > 0) {
          ctx.drawImage(compImg, 0, 0, W, H);
        }
        ctx.restore();

        // Spooky shadow breathing & claw undulation overlay
        const shadowWave = Math.sin(t * 3.2) * 8;
        const clawWave = Math.cos(t * 2.8) * 12;

        // Glowing white/cyan eyes on the shadow silhouette (around x: 745, y: 795)
        const shadowEyeL = 735, shadowEyeR = 765, shadowEyeY = 792 + shadowWave * 0.3;
        const eyePulse = 0.6 + 0.4 * Math.sin(t * 4);
        ctx.fillStyle = `rgba(224, 242, 254, ${eyePulse})`;
        ctx.shadowColor = '#38bdf8';
        ctx.shadowBlur = 18;
        ctx.beginPath();
        ctx.arc(shadowEyeL, shadowEyeY, 7, 0, Math.PI * 2);
        ctx.arc(shadowEyeR, shadowEyeY, 7, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0; // reset

        // Warm light spill from the kitchen archway (around x: 920, y: 950)
        const warmFlicker = 0.25 + 0.08 * Math.sin(t * 6.5);
        const warmGrad = ctx.createRadialGradient(940, 950, 40, 940, 950, 320);
        warmGrad.addColorStop(0, `rgba(251, 191, 36, ${warmFlicker * 1.4})`);
        warmGrad.addColorStop(0.6, `rgba(245, 158, 11, ${warmFlicker * 0.6})`);
        warmGrad.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = warmGrad;
        ctx.fillRect(750, 700, 330, 600);

        // Flashlight beam focus on the spooky shadow
        const beamGrad = ctx.createRadialGradient(640, 1020, 20, 750, 820, 360);
        beamGrad.addColorStop(0, 'rgba(186, 230, 253, 0.45)');
        beamGrad.addColorStop(0.7, 'rgba(56, 189, 248, 0.15)');
        beamGrad.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = beamGrad;
        ctx.beginPath();
        ctx.arc(750, 820, 340, 0, Math.PI * 2);
        ctx.fill();

        // Dark horror vignette
        const vig = ctx.createRadialGradient(W/2, H/2, 400, W/2, H/2, 920);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(1, 'rgba(1, 4, 12, 0.85)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# Shot 5: Kitchen Glowing Eyes (22:00 - 35:00, 13.0s)
shot5_code = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#010308';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.min(1.0, Math.max(0.0, t / DURATION));
        // Slow tense push-in over 13 seconds
        const scale = 1.0 + progress * 0.08;

        // Heartbeat screen throb synchronized with audio heartbeat at 23.5s..34s
        let hbThrob = 0;
        if (t >= 1.5 && t <= 12.0) {
          const hbPhase = ((t - 1.5) % 1.3);
          if (hbPhase < 0.25) {
            hbThrob = Math.sin(hbPhase / 0.25 * Math.PI) * 0.015;
          }
        }

        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(scale + hbThrob, scale + hbThrob);
        ctx.translate(-W / 2, -H / 2);

        if (compImg.complete && compImg.naturalWidth > 0) {
          ctx.drawImage(compImg, 0, 0, W, H);
        }
        ctx.restore();

        // Deepen the darkness in the kitchen to heighten suspense
        const darkMask = ctx.createLinearGradient(400, 0, 1080, 0);
        darkMask.addColorStop(0, 'rgba(1, 3, 8, 0)');
        darkMask.addColorStop(0.35, 'rgba(1, 3, 8, 0.7)');
        darkMask.addColorStop(1, 'rgba(1, 3, 8, 0.92)');
        ctx.fillStyle = darkMask;
        ctx.fillRect(400, 0, 680, H);

        // Aarav trembling flashlight beam
        const torchTrembleX = Math.sin(t * 14) * 3.5;
        const torchTrembleY = Math.cos(t * 16) * 3.5;
        const beamX = 680 + torchTrembleX;
        const beamY = 820 + torchTrembleY;

        const torchCone = ctx.createRadialGradient(280, 920, 40, beamX, beamY, 450);
        torchCone.addColorStop(0, 'rgba(186, 230, 253, 0.7)');
        torchCone.addColorStop(0.4, 'rgba(56, 189, 248, 0.28)');
        torchCone.addColorStop(1, 'rgba(1, 3, 8, 0)');
        ctx.fillStyle = torchCone;
        ctx.beginPath();
        ctx.moveTo(250, 900);
        ctx.lineTo(beamX + 160, beamY - 140);
        ctx.lineTo(beamX + 160, beamY + 140);
        ctx.closePath();
        ctx.fill();

        // Two bright glowing spherical eyes hovering in the kitchen darkness!
        // Position: around x: 740, 785, y: 800
        const eyeHoverY = Math.sin(t * 2.2) * 9;
        const eyeHoverX = Math.cos(t * 1.5) * 5;
        const eye1X = 735 + eyeHoverX;
        const eye2X = 780 + eyeHoverX;
        const eyeY = 795 + eyeHoverY;

        // Blinking logic: blink at t = 3.5s and t = 8.5s
        let eyeScaleY = 1.0;
        if ((t > 3.4 && t < 3.65) || (t > 8.4 && t < 8.65)) {
          eyeScaleY = 0.12; // closed eye blink!
        }

        const eyePulse = 0.85 + 0.15 * Math.sin(t * 4);
        ctx.save();
        ctx.shadowColor = '#fef08a';
        ctx.shadowBlur = 35 * eyePulse;

        // Draw left glowing eye
        const eyeGrad1 = ctx.createRadialGradient(eye1X, eyeY, 2, eye1X, eyeY, 18);
        eyeGrad1.addColorStop(0, '#ffffff');
        eyeGrad1.addColorStop(0.5, '#fef08a');
        eyeGrad1.addColorStop(0.9, '#f59e0b');
        eyeGrad1.addColorStop(1, 'rgba(245, 158, 11, 0)');
        ctx.fillStyle = eyeGrad1;
        ctx.beginPath();
        ctx.ellipse(eye1X, eyeY, 16, 16 * eyeScaleY, 0, 0, Math.PI * 2);
        ctx.fill();

        // Draw right glowing eye
        const eyeGrad2 = ctx.createRadialGradient(eye2X, eyeY, 2, eye2X, eyeY, 18);
        eyeGrad2.addColorStop(0, '#ffffff');
        eyeGrad2.addColorStop(0.5, '#fef08a');
        eyeGrad2.addColorStop(0.9, '#f59e0b');
        eyeGrad2.addColorStop(1, 'rgba(245, 158, 11, 0)');
        ctx.fillStyle = eyeGrad2;
        ctx.beginPath();
        ctx.ellipse(eye2X, eyeY, 16, 16 * eyeScaleY, 0, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();

        // Heavy tension vignette
        const vig = ctx.createRadialGradient(W/2, H/2, 380, W/2, H/2, 900);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(1, 'rgba(1, 3, 8, 0.88)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# Shot 6: Bholu Struggling with Laddoo Box (35:00 - 48:00, 13.0s)
shot6_code = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.min(1.0, Math.max(0.0, t / DURATION));
        const scale = 1.0 + progress * 0.04;

        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (compImg.complete && compImg.naturalWidth > 0) {
          ctx.drawImage(compImg, 0, 0, W, H);
        }
        ctx.restore();

        // Bholu gentle levitation float (around x: 680, y: 840)
        const ghostFloatY = Math.sin(t * 3.4) * 11;
        const ghostFloatX = Math.cos(t * 2.2) * 5;

        // Bholu ethereal sky-blue glowing aura
        const auraPulse = 0.7 + 0.3 * Math.sin(t * 3.5);
        ctx.save();
        const auraGrad = ctx.createRadialGradient(680 + ghostFloatX, 840 + ghostFloatY, 40, 680 + ghostFloatX, 840 + ghostFloatY, 260);
        auraGrad.addColorStop(0, `rgba(56, 189, 248, ${0.45 * auraPulse})`);
        auraGrad.addColorStop(0.6, `rgba(14, 165, 233, ${0.2 * auraPulse})`);
        auraGrad.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = auraGrad;
        ctx.beginPath();
        ctx.arc(680 + ghostFloatX, 840 + ghostFloatY, 260, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Comical lid tugging wobble on the brass laddoo box (around x: 580, y: 920)
        const lidWobble = Math.sin(t * 14.0) * 0.055;
        ctx.save();
        ctx.translate(585, 915);
        ctx.rotate(lidWobble);
        // Golden metallic gleam on the box
        const gleamX = Math.sin(t * 4) * 40;
        const boxGleam = ctx.createLinearGradient(-50 + gleamX, -10, 50 + gleamX, 20);
        boxGleam.addColorStop(0, 'rgba(254, 240, 138, 0)');
        boxGleam.addColorStop(0.5, 'rgba(254, 240, 138, 0.45)');
        boxGleam.addColorStop(1, 'rgba(254, 240, 138, 0)');
        ctx.fillStyle = boxGleam;
        ctx.fillRect(-60, -25, 120, 50);
        ctx.restore();

        // Cute glowing sparkles around Bholu
        for (let i = 0; i < 12; i++) {
          const spX = 680 + Math.sin(t * 2.5 + i * 1.3) * (80 + i * 8);
          const spY = 820 + Math.cos(t * 2.8 + i * 1.5) * (70 + i * 7);
          const spAlpha = 0.4 + 0.5 * Math.sin(t * 5 + i);
          ctx.fillStyle = `rgba(186, 230, 253, ${spAlpha})`;
          ctx.beginPath();
          ctx.arc(spX, spY, 2.8, 0, Math.PI * 2);
          ctx.fill();
        }

        // Flashlight beam illuminating Bholu from Aarav
        const torchGrad = ctx.createRadialGradient(280, 960, 20, 680, 840, 480);
        torchGrad.addColorStop(0, 'rgba(186, 230, 253, 0.6)');
        torchGrad.addColorStop(0.4, 'rgba(56, 189, 248, 0.25)');
        torchGrad.addColorStop(1, 'rgba(2, 6, 23, 0)');
        ctx.fillStyle = torchGrad;
        ctx.beginPath();
        ctx.moveTo(270, 950);
        ctx.lineTo(820, 680);
        ctx.lineTo(860, 1040);
        ctx.closePath();
        ctx.fill();

        // Soft vignette
        const vig = ctx.createRadialGradient(W/2, H/2, 420, W/2, H/2, 920);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(1, 'rgba(1, 4, 12, 0.78)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# Shot 7: Dosti & Eating Laddoos (48:00 - 1:00:00, 12.0s)
shot7_code = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.min(1.0, Math.max(0.0, t / DURATION));
        // Warm gentle zoom out revealing the cute friendship
        const scale = 1.04 - progress * 0.035;

        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (compImg.complete && compImg.naturalWidth > 0) {
          ctx.drawImage(compImg, 0, 0, W, H);
        }
        ctx.restore();

        // Warm golden kitchen ambient light (happy feeling)
        const warmGlow = ctx.createRadialGradient(680, 880, 50, 680, 880, 450);
        const glowPulse = 0.25 + 0.08 * Math.sin(t * 3);
        warmGlow.addColorStop(0, `rgba(251, 191, 36, ${glowPulse * 1.5})`);
        warmGlow.addColorStop(0.5, `rgba(245, 158, 11, ${glowPulse * 0.6})`);
        warmGlow.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = warmGlow;
        ctx.fillRect(350, 550, 680, 700);

        // Bholu floating happily while eating his laddoo
        const bholuBounce = Math.sin(t * 4.0) * 8;
        const bholuAura = ctx.createRadialGradient(780, 820 + bholuBounce, 30, 780, 820 + bholuBounce, 220);
        bholuAura.addColorStop(0, 'rgba(125, 211, 252, 0.4)');
        bholuAura.addColorStop(0.7, 'rgba(56, 189, 248, 0.12)');
        bholuAura.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = bholuAura;
        ctx.beginPath();
        ctx.arc(780, 820 + bholuBounce, 220, 0, Math.PI * 2);
        ctx.fill();

        // Golden sparkles on the besan laddoo plate (around x: 710, y: 980)
        for (let i = 0; i < 10; i++) {
          const lX = 660 + (i * 14);
          const lY = 960 + Math.sin(t * 3 + i) * 6;
          const sAlpha = 0.4 + 0.5 * Math.sin(t * 6 + i * 2);
          ctx.fillStyle = `rgba(254, 240, 138, ${sAlpha})`;
          ctx.beginPath();
          ctx.arc(lX, lY, 2.5, 0, Math.PI * 2);
          ctx.fill();
        }

        // Floating happy heart particles rising around Bholu & Aarav
        for (let h_idx = 0; h_idx < 6; h_idx++) {
          const h_time = (t * 0.7 + h_idx * 0.8) % 4.0;
          const hY = 880 - (h_time * 80);
          const hX = 620 + Math.sin(h_time * 2.5 + h_idx) * 60;
          const hAlpha = Math.sin(h_time / 4.0 * Math.PI) * 0.85;

          ctx.save();
          ctx.fillStyle = `rgba(244, 114, 182, ${hAlpha})`;
          ctx.translate(hX, hY);
          ctx.scale(0.85, 0.85);
          // Draw mini heart shape
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.bezierCurveTo(-10, -12, -22, 6, 0, 20);
          ctx.bezierCurveTo(22, 6, 10, -12, 0, 0);
          ctx.fill();
          ctx.restore();
        }

        // Gentle vignette
        const vig = ctx.createRadialGradient(W/2, H/2, 450, W/2, H/2, 950);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(1, 'rgba(2, 6, 23, 0.72)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
"""

# Write all shots
write_shot(1, 5.0, "Shot 1: Midnight Bedroom", shot1_code)
write_shot(2, 5.0, "Shot 2: Sudden Knock", shot2_code)
write_shot(3, 6.0, "Shot 3: Hallway Tiptoe", shot3_code)
write_shot(4, 6.0, "Shot 4: Looming Shadow", shot4_code)
write_shot(5, 13.0, "Shot 5: Kitchen Glowing Eyes", shot5_code)
write_shot(6, 13.0, "Shot 6: Bholu Ki Mushkil", shot6_code)
write_shot(7, 12.0, "Shot 7: Dosti Ki Shuruaat", shot7_code)

# Root film.html
film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>Aarav Aur Aadhi Raat Ka Bhoot</title>
</head>
<body>
  <section>
    <iframe src="shots/shot1.html#t=0,5.0" at="0.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot2.html#t=0,5.0" at="5.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot3.html#t=0,6.0" at="10.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot4.html#t=0,6.0" at="16.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot5.html#t=0,13.0" at="22.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot6.html#t=0,13.0" at="35.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot7.html#t=0,12.0" at="48.0"></iframe>
  </section>
  <section>
    <audio src="assets/audio/aarav_bholu_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""

film_path = os.path.join(BASE, "film.html")
with open(film_path, "w", encoding="utf-8") as f:
    f.write(film_html)

print("OpenFilm project fully built at", BASE)
