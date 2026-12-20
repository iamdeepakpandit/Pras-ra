import os, shutil

BASE = "openfilm_aarav_bholu"
SHOTS_DIR = os.path.join(BASE, "shots")
IMG_DIR = os.path.join(BASE, "assets", "images")

# Copy pristine clean art plates
for i in range(1, 8):
    if i == 6:
        src = "assets/aarav_bholu/clean_plates/frame_6_perfect.png"
    else:
        src = f"assets/aarav_bholu/clean_plates/frame_{i}_art.png"
    dst = os.path.join(IMG_DIR, f"shot_{i}_art.png")
    shutil.copyfile(src, dst)
    print(f"Copied {src} -> {dst}")

def make_shot(shot_idx, duration, title, draw_logic):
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
  <img id="art" class="hidden-img" src="../assets/images/shot_{shot_idx}_art.png" alt="Art" />
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = {duration:.2f};
    const art = document.getElementById('art');

    // Deterministic particle system
    const particles = [];
    for (let i = 0; i < 45; i++) {{
      particles.push({{
        x: ((i * 137.5) % W),
        y: ((i * 223.7) % H),
        r: 1.5 + (i % 5) * 1.0,
        speed: 18 + (i % 7) * 9,
        alpha: 0.25 + (i % 6) * 0.12
      }});
    }}

    {draw_logic}
  </script>
</body>
</html>
"""
    shot_path = os.path.join(SHOTS_DIR, f"shot{shot_idx}.html")
    with open(shot_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Written shot {shot_idx}: {shot_path}")

# Shot 1: Midnight Bedroom (0:00 - 0:05, 5.0s)
# Starts on the wall clock (right), dollies left to Aarav sleeping in bed
shot1_draw = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        if (art.complete && art.naturalWidth > 0) {
          const scale = H / art.naturalHeight;
          const scaledW = art.naturalWidth * scale;

          // Camera pan: start at clock (x: 2000), pan to Aarav (x: 850)
          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          // Smooth cubic ease
          const ease = prog < 0.5 ? 4 * prog * prog * prog : 1 - Math.pow(-2 * prog + 2, 3) / 2;
          const camX = 1900 - ease * 1050;

          // Gentle breathing zoom
          const zoom = 1.0 + 0.02 * Math.sin(t * 1.5);

          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(zoom, zoom);
          ctx.translate(-W / 2, -H / 2);
          ctx.drawImage(art, -camX, 0, scaledW, H);
          ctx.restore();

          // Dynamic rotating clock hand (when clock is in view)
          // Clock in source is at (x: 430, y: 120) -> in scaled: (430 * scale - camX, 120 * scale)
          const clockScreenX = (428 * scale) - camX;
          const clockScreenY = 120 * scale;
          if (clockScreenX > -50 && clockScreenX < W + 50) {
            const tickAngle = (t * 6.0) * Math.PI / 180;
            ctx.save();
            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 4;
            ctx.beginPath();
            ctx.moveTo(clockScreenX, clockScreenY);
            ctx.lineTo(clockScreenX + Math.sin(tickAngle) * 35, clockScreenY - Math.cos(tickAngle) * 35);
            ctx.stroke();
            ctx.restore();
          }

          // Volumetric moonlight beam
          const moonAlpha = 0.14 + 0.04 * Math.sin(t * 2.5);
          const moonGrad = ctx.createLinearGradient(0, 0, W, H);
          moonGrad.addColorStop(0, `rgba(186, 230, 253, ${moonAlpha * 1.4})`);
          moonGrad.addColorStop(0.5, `rgba(56, 189, 248, ${moonAlpha * 0.6})`);
          moonGrad.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.fillStyle = moonGrad;
          ctx.fillRect(0, 0, W, H);

          // Drifting dream dust particles
          for (let p of particles) {
            const py = (p.y - t * p.speed + H) % H;
            const px = (p.x + Math.sin(t + p.r) * 16) % W;
            ctx.fillStyle = `rgba(224, 242, 254, ${p.alpha * 0.75})`;
            ctx.beginPath();
            ctx.arc(px, py, p.r * 1.5, 0, Math.PI * 2);
            ctx.fill();
          }
        }
      }
    };
"""

# Shot 2: Sudden Knock & Blanket Pull (5:00 - 10:00, 5.0s)
# Close up on Aarav with screen shake at 0.2s
shot2_draw = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        if (art.complete && art.naturalWidth > 0) {
          const scale = H / art.naturalHeight;
          const scaledW = art.naturalWidth * scale;

          // Screen shake on knock (0.2s - 0.7s)
          let shakeX = 0, shakeY = 0;
          if (t >= 0.2 && t <= 0.7) {
            const mag = (0.7 - t) * 26;
            shakeX = Math.sin(t * 90) * mag;
            shakeY = Math.cos(t * 105) * mag;
          }

          // Centered close up on Aarav (x around 0.44 of plate)
          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          const zoom = 1.0 + prog * 0.06;
          const camX = (scaledW * 0.44) - (W / 2) + shakeX;

          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(zoom, zoom);
          ctx.translate(-W / 2, -H / 2 + shakeY);
          ctx.drawImage(art, -camX, 0, scaledW, H);
          ctx.restore();

          // Shock lighting flash on knock
          if (t >= 0.2 && t <= 0.6) {
            const flashAlpha = (0.6 - t) * 0.45;
            ctx.fillStyle = `rgba(255, 247, 237, ${flashAlpha})`;
            ctx.fillRect(0, 0, W, H);
          }

          // Pulsing vignette
          const vig = ctx.createRadialGradient(W/2, H/2, 400, W/2, H/2, 950);
          vig.addColorStop(0, 'rgba(0,0,0,0)');
          vig.addColorStop(1, 'rgba(2, 6, 23, 0.75)');
          ctx.fillStyle = vig;
          ctx.fillRect(0, 0, W, H);
        }
      }
    };
"""

# Shot 3: Hallway Tiptoeing (10:00 - 16:00, 6.0s)
# Aarav walking with blue flashlight beam sweeping
shot3_draw = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        if (art.complete && art.naturalWidth > 0) {
          const scale = H / art.naturalHeight;
          const scaledW = art.naturalWidth * scale;

          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          // Tiptoe cadence bobbing
          const bob = Math.sin(t * 4.2) * 8.0;
          // Smooth forward tracking camera
          const camX = (scaledW * 0.42) - (W / 2) + Math.sin(t * 1.5) * 40;

          ctx.save();
          ctx.translate(0, bob);
          ctx.drawImage(art, -camX, 0, scaledW, H);
          ctx.restore();

          // Sweeping blue flashlight cone from Aarav's hand
          const torchX = 420;
          const torchY = 1180 + bob;
          const sweep = Math.sin(t * 2.0) * 80;
          const targetX = 920;
          const targetY = 1100 + sweep + bob;

          ctx.save();
          const beam = ctx.createRadialGradient(torchX, torchY, 40, targetX, targetY, 550);
          beam.addColorStop(0, 'rgba(147, 197, 253, 0.85)');
          beam.addColorStop(0.35, 'rgba(56, 189, 248, 0.45)');
          beam.addColorStop(0.75, 'rgba(14, 165, 233, 0.12)');
          beam.addColorStop(1, 'rgba(0,0,0,0)');

          ctx.fillStyle = beam;
          ctx.beginPath();
          ctx.moveTo(torchX, torchY);
          ctx.lineTo(targetX + 240, targetY - 200);
          ctx.lineTo(targetX + 260, targetY + 220);
          ctx.closePath();
          ctx.fill();
          ctx.restore();

          // Floating dust motes inside flashlight beam
          for (let p of particles) {
            const px = (p.x + t * 24) % W;
            const py = (p.y - t * p.speed + H) % H;
            if (px > 350 && px < 1050 && py > 850 && py < 1550) {
              ctx.fillStyle = `rgba(224, 242, 254, ${p.alpha * 1.3})`;
              ctx.beginPath();
              ctx.arc(px, py, p.r * 1.4, 0, Math.PI * 2);
              ctx.fill();
            }
          }

          // Vignette
          const vig = ctx.createRadialGradient(W/2, H/2, 450, W/2, H/2, 950);
          vig.addColorStop(0, 'rgba(0,0,0,0)');
          vig.addColorStop(1, 'rgba(2, 6, 23, 0.7)');
          ctx.fillStyle = vig;
          ctx.fillRect(0, 0, W, H);
        }
      }
    };
"""

# Shot 4: Looming Shadow on the Wall (16:00 - 22:00, 6.0s)
# Pan from Aarav up the giant spooky clawed wall shadow
shot4_draw = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        if (art.complete && art.naturalWidth > 0) {
          const scale = H / art.naturalHeight;
          const scaledW = art.naturalWidth * scale;

          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          // Pan from Aarav (left) towards the giant shadow (right)
          const ease = prog < 0.5 ? 2 * prog * prog : -1 + (4 - 2 * prog) * prog;
          const camX = (scaledW * 0.38) + ease * (scaledW * 0.18) - (W / 2);

          ctx.save();
          ctx.drawImage(art, -camX, 0, scaledW, H);
          ctx.restore();

          // Spooky cyan glowing eyes on the shadow wall
          const eyeScreenX = (scaledW * 0.72) - camX;
          const eyeScreenY = 780 + Math.sin(t * 3) * 6;
          const eyePulse = 0.65 + 0.35 * Math.sin(t * 4);

          ctx.save();
          ctx.shadowColor = '#38bdf8';
          ctx.shadowBlur = 24 * eyePulse;
          ctx.fillStyle = `rgba(224, 242, 254, ${eyePulse})`;
          ctx.beginPath();
          ctx.arc(eyeScreenX - 25, eyeScreenY, 9, 0, Math.PI * 2);
          ctx.arc(eyeScreenX + 25, eyeScreenY, 9, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();

          // Warm kitchen doorway light spill on right
          const warmGrad = ctx.createRadialGradient(W - 80, 1100, 50, W - 80, 1100, 480);
          const warmPulse = 0.3 + 0.08 * Math.sin(t * 5.5);
          warmGrad.addColorStop(0, `rgba(251, 191, 36, ${warmPulse * 1.4})`);
          warmGrad.addColorStop(0.6, `rgba(245, 158, 11, ${warmPulse * 0.5})`);
          warmGrad.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.fillStyle = warmGrad;
          ctx.fillRect(W - 400, 700, 400, 900);

          // Vignette
          const vig = ctx.createRadialGradient(W/2, H/2, 420, W/2, H/2, 950);
          vig.addColorStop(0, 'rgba(0,0,0,0)');
          vig.addColorStop(1, 'rgba(2, 6, 23, 0.75)');
          ctx.fillStyle = vig;
          ctx.fillRect(0, 0, W, H);
        }
      }
    };
"""

# Shot 5: Kitchen Glowing Eyes (22:00 - 35:00, 13.0s)
# Wide panorama pan towards two blinking glowing ghost eyes
shot5_draw = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#010308';
        ctx.fillRect(0, 0, W, H);

        if (art.complete && art.naturalWidth > 0) {
          const scale = H / art.naturalHeight;
          const scaledW = art.naturalWidth * scale;

          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          // Camera pan from Aarav (x around 0.3) to the glowing eyes (x around 0.65)
          const camX = (scaledW * 0.32) + prog * (scaledW * 0.34) - (W / 2);

          // Heartbeat pulse
          let hbPulse = 0;
          if (t >= 1.5 && t <= 12.0) {
            const phase = ((t - 1.5) % 1.3);
            if (phase < 0.25) {
              hbPulse = Math.sin(phase / 0.25 * Math.PI) * 0.02;
            }
          }

          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(1.0 + hbPulse, 1.0 + hbPulse);
          ctx.translate(-W / 2, -H / 2);
          ctx.drawImage(art, -camX, 0, scaledW, H);
          ctx.restore();

          // Two bright glowing spherical eyes in the dark
          const eyeScreenX = (scaledW * 0.68) - camX;
          const eyeScreenY = 820 + Math.sin(t * 2.2) * 12;

          // Blinking at 3.5s and 8.5s
          let eyeScaleY = 1.0;
          if ((t > 3.4 && t < 3.65) || (t > 8.4 && t < 8.65)) {
            eyeScaleY = 0.1;
          }

          const eyeGlow = 0.85 + 0.15 * Math.sin(t * 4);
          ctx.save();
          ctx.shadowColor = '#fef08a';
          ctx.shadowBlur = 40 * eyeGlow;

          // Left eye
          const g1 = ctx.createRadialGradient(eyeScreenX - 35, eyeScreenY, 3, eyeScreenX - 35, eyeScreenY, 26);
          g1.addColorStop(0, '#ffffff');
          g1.addColorStop(0.4, '#fef08a');
          g1.addColorStop(0.85, '#f59e0b');
          g1.addColorStop(1, 'rgba(245, 158, 11, 0)');
          ctx.fillStyle = g1;
          ctx.beginPath();
          ctx.ellipse(eyeScreenX - 35, eyeScreenY, 24, 24 * eyeScaleY, 0, 0, Math.PI * 2);
          ctx.fill();

          // Right eye
          const g2 = ctx.createRadialGradient(eyeScreenX + 35, eyeScreenY, 3, eyeScreenX + 35, eyeScreenY, 26);
          g2.addColorStop(0, '#ffffff');
          g2.addColorStop(0.4, '#fef08a');
          g2.addColorStop(0.85, '#f59e0b');
          g2.addColorStop(1, 'rgba(245, 158, 11, 0)');
          ctx.fillStyle = g2;
          ctx.beginPath();
          ctx.ellipse(eyeScreenX + 35, eyeScreenY, 24, 24 * eyeScaleY, 0, 0, Math.PI * 2);
          ctx.fill();

          ctx.restore();

          // Vignette
          const vig = ctx.createRadialGradient(W/2, H/2, 380, W/2, H/2, 950);
          vig.addColorStop(0, 'rgba(0,0,0,0)');
          vig.addColorStop(1, 'rgba(1, 3, 8, 0.85)');
          ctx.fillStyle = vig;
          ctx.fillRect(0, 0, W, H);
        }
      }
    };
"""

# Shot 6: Bholu Struggling with Laddoo Box (35:00 - 48:00, 13.0s)
# Aarav shines flashlight on cute chubby ghost Bholu
shot6_draw = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        if (art.complete && art.naturalWidth > 0) {
          const scale = H / art.naturalHeight;
          const scaledW = art.naturalWidth * scale;

          // Camera comfortably frames both Aarav (left) and Bholu (right)
          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          const camX = (scaledW * 0.45) - (W / 2) + Math.sin(t * 1.2) * 30;

          // Gentle floating levitation on Bholu
          const ghostBob = Math.sin(t * 3.4) * 12;

          ctx.save();
          ctx.drawImage(art, -camX, 0, scaledW, H);
          ctx.restore();

          // Ethereal translucent sky-blue aura around Bholu
          const bholuScreenX = (scaledW * 0.70) - camX;
          const bholuScreenY = 880 + ghostBob;
          const auraPulse = 0.7 + 0.3 * Math.sin(t * 3.5);

          ctx.save();
          const aura = ctx.createRadialGradient(bholuScreenX, bholuScreenY, 60, bholuScreenX, bholuScreenY, 320);
          aura.addColorStop(0, `rgba(56, 189, 248, ${0.45 * auraPulse})`);
          aura.addColorStop(0.6, `rgba(14, 165, 233, ${0.18 * auraPulse})`);
          aura.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.fillStyle = aura;
          ctx.beginPath();
          ctx.arc(bholuScreenX, bholuScreenY, 320, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();

          // Golden metallic gleam on the brass laddoo container
          const boxScreenX = (scaledW * 0.55) - camX;
          const boxScreenY = 960 + ghostBob * 0.5;
          const gleamMove = Math.sin(t * 3.5) * 50;

          ctx.save();
          ctx.translate(boxScreenX, boxScreenY);
          const gleam = ctx.createLinearGradient(-60 + gleamMove, -20, 60 + gleamMove, 30);
          gleam.addColorStop(0, 'rgba(254, 240, 138, 0)');
          gleam.addColorStop(0.5, 'rgba(254, 240, 138, 0.5)');
          gleam.addColorStop(1, 'rgba(254, 240, 138, 0)');
          ctx.fillStyle = gleam;
          ctx.fillRect(-80, -30, 160, 60);
          ctx.restore();

          // Cute glowing ghost sparkles around Bholu
          for (let i = 0; i < 14; i++) {
            const spX = bholuScreenX + Math.sin(t * 2.5 + i * 1.3) * (90 + i * 9);
            const spY = bholuScreenY + Math.cos(t * 2.8 + i * 1.5) * (80 + i * 8);
            const spAlpha = 0.4 + 0.5 * Math.sin(t * 5 + i);
            ctx.fillStyle = `rgba(186, 230, 253, ${spAlpha})`;
            ctx.beginPath();
            ctx.arc(spX, spY, 3.2, 0, Math.PI * 2);
            ctx.fill();
          }

          // Vignette
          const vig = ctx.createRadialGradient(W/2, H/2, 450, W/2, H/2, 950);
          vig.addColorStop(0, 'rgba(0,0,0,0)');
          vig.addColorStop(1, 'rgba(2, 6, 23, 0.7)');
          ctx.fillStyle = vig;
          ctx.fillRect(0, 0, W, H);
        }
      }
    };
"""

# Shot 7: Dosti & Eating Laddoos (48:00 - 1:00:00, 12.0s)
# Warm golden kitchen, Aarav and Bholu eating laddoos together
shot7_draw = """
    window.film = {
      frame(t) {
        ctx.fillStyle = '#02040a';
        ctx.fillRect(0, 0, W, H);

        if (art.complete && art.naturalWidth > 0) {
          const scale = H / art.naturalHeight;
          const scaledW = art.naturalWidth * scale;

          // Camera frames both characters warmly
          const prog = Math.min(1.0, Math.max(0.0, t / DURATION));
          const zoom = 1.03 - prog * 0.03;
          const camX = (scaledW * 0.46) - (W / 2);

          ctx.save();
          ctx.translate(W / 2, H / 2);
          ctx.scale(zoom, zoom);
          ctx.translate(-W / 2, -H / 2);
          ctx.drawImage(art, -camX, 0, scaledW, H);
          ctx.restore();

          // Warm golden ambient light glow
          const warmGrad = ctx.createRadialGradient(W/2, H/2, 100, W/2, H/2, 600);
          const warmGlow = 0.22 + 0.06 * Math.sin(t * 3);
          warmGrad.addColorStop(0, `rgba(251, 191, 36, ${warmGlow * 1.5})`);
          warmGrad.addColorStop(0.6, `rgba(245, 158, 11, ${warmGlow * 0.5})`);
          warmGrad.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.fillStyle = warmGrad;
          ctx.fillRect(0, 0, W, H);

          // Bholu floating happy aura
          const bholuScreenX = (scaledW * 0.72) - camX;
          const bholuScreenY = 920 + Math.sin(t * 3.5) * 8;
          ctx.save();
          const aura = ctx.createRadialGradient(bholuScreenX, bholuScreenY, 50, bholuScreenX, bholuScreenY, 260);
          aura.addColorStop(0, 'rgba(125, 211, 252, 0.35)');
          aura.addColorStop(0.7, 'rgba(56, 189, 248, 0.1)');
          aura.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.fillStyle = aura;
          ctx.beginPath();
          ctx.arc(bholuScreenX, bholuScreenY, 260, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();

          // Floating sweet pink hearts rising around Bholu & Aarav
          for (let h_idx = 0; h_idx < 7; h_idx++) {
            const h_time = (t * 0.75 + h_idx * 0.75) % 4.0;
            const hY = 1100 - (h_time * 110);
            const hX = (W * 0.52) + Math.sin(h_time * 2.2 + h_idx) * 90;
            const hAlpha = Math.sin(h_time / 4.0 * Math.PI) * 0.85;

            ctx.save();
            ctx.fillStyle = `rgba(244, 114, 182, ${hAlpha})`;
            ctx.translate(hX, hY);
            ctx.scale(0.9, 0.9);
            ctx.beginPath();
            ctx.moveTo(0, 0);
            ctx.bezierCurveTo(-12, -14, -26, 7, 0, 24);
            ctx.bezierCurveTo(26, 7, 12, -14, 0, 0);
            ctx.fill();
            ctx.restore();
          }

          // Vignette
          const vig = ctx.createRadialGradient(W/2, H/2, 480, W/2, H/2, 980);
          vig.addColorStop(0, 'rgba(0,0,0,0)');
          vig.addColorStop(1, 'rgba(2, 6, 23, 0.65)');
          ctx.fillStyle = vig;
          ctx.fillRect(0, 0, W, H);
        }
      }
    };
"""

make_shot(1, 5.0, "Shot 1: Midnight Bedroom", shot1_draw)
make_shot(2, 5.0, "Shot 2: Sudden Knock", shot2_draw)
make_shot(3, 6.0, "Shot 3: Hallway Tiptoe", shot3_draw)
make_shot(4, 6.0, "Shot 4: Looming Shadow", shot4_draw)
make_shot(5, 13.0, "Shot 5: Kitchen Glowing Eyes", shot5_draw)
make_shot(6, 13.0, "Shot 6: Bholu Ki Mushkil", shot6_draw)
make_shot(7, 12.0, "Shot 7: Dosti Ki Shuruaat", shot7_draw)

print("Full-bleed master shots successfully built in openfilm_aarav_bholu!")
