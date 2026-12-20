import os

SHOTS_DIR = 'openfilm_nightguard/shots'
os.makedirs(SHOTS_DIR, exist_ok=True)

# Helper to generate consistent true-crime HTML container for 1920x1080
def make_tc_shot(shot_num, title, canvas_js, subtitle_text=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Shot {shot_num}: {title}</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px;
      height: 1080px;
      overflow: hidden;
      background: #030508;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      position: relative;
    }}
    canvas {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1920px;
      height: 1080px;
      z-index: 1;
    }}
    .subtitle-overlay {{
      position: absolute;
      bottom: 80px;
      left: 0;
      right: 0;
      display: flex;
      justify-content: center;
      z-index: 20;
      pointer-events: none;
    }}
    .subtitle-box {{
      background: rgba(3, 5, 8, 0.85);
      border-left: 4px solid #ea580c;
      padding: 16px 36px;
      border-radius: 4px;
      backdrop-filter: blur(8px);
      box-shadow: 0 12px 32px rgba(0,0,0,0.8);
      max-width: 1400px;
    }}
    .subtitle-text {{
      color: #f1f5f9;
      font-size: 26px;
      font-weight: 500;
      letter-spacing: 0.5px;
      line-height: 1.4;
      text-align: center;
    }}
  </style>
</head>
<body>
  <canvas id="c" width="1920" height="1080"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div class="subtitle-text">{subtitle_text}</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;

    {canvas_js}

    // Auto-preview loop for browser debugging
    let st = null;
    function loop(now) {{
      if (!st) st = now;
      const t = ((now - st) / 1000);
      if (window.film && window.film.frame) {{
        window.film.frame(t);
      }}
      requestAnimationFrame(loop);
    }}
    requestAnimationFrame(loop);
  </script>
</body>
</html>
"""

# =========================================================================
# SHOT 1: Control Room Clock & Radio (0:00 - 0:06, 6s)
# =========================================================================
s1_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#020306';
    ctx.fillRect(0, 0, W, H);

    // Faint ambient blue monitor glow in background
    const bg = ctx.createRadialGradient(W * 0.7, H * 0.4, 40, W * 0.7, H * 0.4, 700);
    bg.addColorStop(0, 'rgba(14, 116, 144, 0.15)');
    bg.addColorStop(1, 'rgba(2, 3, 6, 0)');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Desk surface
    ctx.fillStyle = '#0a0d14';
    ctx.fillRect(0, H * 0.65, W, H * 0.35);
    ctx.strokeStyle = '#1e293b';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, H * 0.65); ctx.lineTo(W, H * 0.65); ctx.stroke();

    // Red Digital LED Clock (03:14:00)
    ctx.save();
    ctx.fillStyle = '#0f111a';
    ctx.fillRect(W * 0.18, H * 0.38, 480, 200);
    ctx.strokeStyle = '#1e2230';
    ctx.lineWidth = 4;
    ctx.strokeRect(W * 0.18, H * 0.38, 480, 200);

    // Glowing Red LED numbers
    ctx.font = '700 105px "Courier New", monospace';
    ctx.fillStyle = '#ef4444';
    ctx.shadowColor = '#ef4444';
    ctx.shadowBlur = 24;
    ctx.fillText('03:14:00', W * 0.21, H * 0.52);
    ctx.shadowBlur = 0;
    ctx.restore();

    // Two-Way Radio in foreground (ECU)
    ctx.save();
    ctx.translate(W * 0.68, H * 0.45);
    // Radio Body
    ctx.fillStyle = '#1c1f26';
    ctx.fillRect(-120, -160, 240, 380);
    // Beveled edges
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 3;
    ctx.strokeRect(-120, -160, 240, 380);

    // Push-to-talk button
    const pttPressed = t > 1.2;
    ctx.fillStyle = pttPressed ? '#991b1b' : '#334155';
    ctx.fillRect(-145, -80, pttPressed ? 20 : 25, 120);

    // Speaker grill slits
    ctx.fillStyle = '#090a0f';
    for (let i = 0; i < 6; i++) {
      ctx.fillRect(-80, -20 + i * 22, 160, 8);
    }

    // Thumb depressing PTT button (silhouette chiaroscuro)
    ctx.fillStyle = '#0f172a';
    ctx.beginPath();
    ctx.ellipse(-135, -20, 45, 90, 0.2, 0, Math.PI * 2);
    ctx.fill();

    // Red LED indicator
    ctx.fillStyle = pttPressed ? '#ef4444' : '#475569';
    ctx.shadowColor = pttPressed ? '#ef4444' : 'transparent';
    ctx.shadowBlur = 15;
    ctx.beginPath(); ctx.arc(80, -120, 8, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 2: Marcus at the Monitors (0:06 - 0:11, 5s)
# =========================================================================
s2_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#020306';
    ctx.fillRect(0, 0, W, H);

    // Bank of Monochrome Security Screens on Wall
    const cols = 3, rows = 2;
    const startX = 480, startY = 120;
    const sw = 380, sh = 260, gap = 40;

    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const sx = startX + c * (sw + gap);
        const sy = startY + r * (sh + gap);

        // CRT Screen Bezel
        ctx.fillStyle = '#0a0d14';
        ctx.fillRect(sx - 10, sy - 10, sw + 20, sh + 20);
        ctx.strokeStyle = '#1e293b';
        ctx.lineWidth = 2;
        ctx.strokeRect(sx - 10, sy - 10, sw + 20, sh + 20);

        // Monochrome CCTV Feed
        const feedGrad = ctx.createLinearGradient(sx, sy, sx + sw, sy + sh);
        feedGrad.addColorStop(0, '#0f172a');
        feedGrad.addColorStop(1, '#020617');
        ctx.fillStyle = feedGrad;
        ctx.fillRect(sx, sy, sw, sh);

        // Scanlines
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.04)';
        ctx.lineWidth = 1;
        for (let y = sy; y < sy + sh; y += 6) {
          ctx.beginPath(); ctx.moveTo(sx, y); ctx.lineTo(sx + sw, y); ctx.stroke();
        }

        // Camera Label
        ctx.fillStyle = 'rgba(255,255,255,0.7)';
        ctx.font = '700 13px "Courier New", monospace';
        const camNum = r * cols + c + 1;
        ctx.fillText(`CAM 0${camNum} // REC`, sx + 15, sy + 25);
      }
    }

    // Cold blue light spill across control room
    const blueSpill = ctx.createRadialGradient(W * 0.6, H * 0.4, 200, W * 0.6, H * 0.4, 900);
    blueSpill.addColorStop(0, 'rgba(56, 189, 248, 0.12)');
    blueSpill.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = blueSpill;
    ctx.fillRect(0, 0, W, H);

    // Over-The-Shoulder Silhouette of Marcus in swivel chair
    ctx.save();
    // Head and shoulders hunched forward
    ctx.fillStyle = '#05070a';
    ctx.beginPath();
    ctx.ellipse(320, H * 0.82, 180, 240, -0.15, 0, Math.PI * 2);
    ctx.fill();

    // Head
    ctx.beginPath();
    ctx.ellipse(340, H * 0.52, 95, 120, -0.1, 0, Math.PI * 2);
    ctx.fill();

    // Edge rim light on Marcus's profile from monitor glow
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.45)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(340, H * 0.52, 95, -Math.PI * 0.4, Math.PI * 0.2);
    ctx.stroke();

    // Hand gripping walkie-talkie
    ctx.fillStyle = '#080c14';
    ctx.fillRect(380, H * 0.68, 60, 110);
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 3: Sector 4 Glass Doors (0:11 - 0:21, 10s)
# =========================================================================
s3_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 10.0, 1.0);
    // Slow creeping camera push-in
    const zoom = 1.0 + p * 0.12;

    ctx.save();
    ctx.translate(W / 2, H / 2);
    ctx.scale(zoom, zoom);
    ctx.translate(-W / 2, -H / 2);

    ctx.fillStyle = '#020305';
    ctx.fillRect(0, 0, W, H);

    // Concrete hallway walls (perspective lines)
    ctx.strokeStyle = '#0f172a';
    ctx.lineWidth = 2;
    // Floor perspective
    ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(W * 0.3, H * 0.72); ctx.lineTo(W * 0.7, H * 0.72); ctx.lineTo(W, H); ctx.stroke();
    // Ceiling perspective
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W * 0.3, H * 0.2); ctx.lineTo(W * 0.7, H * 0.2); ctx.lineTo(W, 0); ctx.stroke();

    // Double Glass Doors in center
    const dx = W * 0.32, dy = H * 0.22, dw = W * 0.36, dh = H * 0.50;
    ctx.fillStyle = 'rgba(15, 23, 42, 0.6)';
    ctx.fillRect(dx, dy, dw, dh);
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 5;
    ctx.strokeRect(dx, dy, dw, dh);

    // Center divider
    ctx.beginPath(); ctx.moveTo(W / 2, dy); ctx.lineTo(W / 2, dy + dh); ctx.stroke();

    // Stenciled text "SECTOR 4" on glass
    ctx.fillStyle = 'rgba(255, 255, 255, 0.65)';
    ctx.font = '900 48px "Arial Black", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('SECTOR 4', W / 2, H * 0.44);

    // High-contrast 1000-Lumen White Flashlight Beam cutting across frame
    const beamGrad = ctx.createRadialGradient(W * 0.1, H * 0.9, 20, W * 0.55, H * 0.45, 650);
    beamGrad.addColorStop(0, 'rgba(255, 255, 255, 0.75)');
    beamGrad.addColorStop(0.3, 'rgba(241, 245, 249, 0.35)');
    beamGrad.addColorStop(0.7, 'rgba(203, 213, 225, 0.08)');
    beamGrad.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = beamGrad;
    ctx.beginPath();
    ctx.moveTo(W * 0.05, H * 0.95);
    ctx.lineTo(W * 0.35, H * 0.15);
    ctx.lineTo(W * 0.75, H * 0.65);
    ctx.closePath();
    ctx.fill();

    // Floating dust motes in the flashlight beam
    ctx.fillStyle = 'rgba(255, 255, 255, 0.85)';
    for (let i = 0; i < 45; i++) {
      const mx = (W * 0.3 + (i * 73.1 + t * 15 * (i % 2 === 0 ? 1 : -1))) % (W * 0.4) + W * 0.25;
      const my = (H * 0.3 + (i * 47.9 + Math.sin(t * 1.5 + i) * 20)) % (H * 0.4) + H * 0.25;
      const rad = 1.5 + (i % 3);
      ctx.beginPath(); ctx.arc(mx, my, rad, 0, Math.PI * 2); ctx.fill();
    }

    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 4: Narrator's Radio (0:21 - 0:28, 7s)
# =========================================================================
s4_js = """
window.film = {
  frame(t) {
    // Micro handheld camera shake
    const shakeX = Math.sin(t * 8.0) * 2.5;
    const shakeY = Math.cos(t * 6.5) * 2.0;

    ctx.save();
    ctx.translate(shakeX, shakeY);
    ctx.fillStyle = '#020306';
    ctx.fillRect(0, 0, W, H);

    // Flashlight spill bounce on background glass
    const bgSpill = ctx.createRadialGradient(W * 0.5, H * 0.3, 50, W * 0.5, H * 0.3, 600);
    bgSpill.addColorStop(0, 'rgba(241, 245, 249, 0.18)');
    bgSpill.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = bgSpill;
    ctx.fillRect(0, 0, W, H);

    // Uniformed chest silhouette
    ctx.fillStyle = '#070a12';
    ctx.fillRect(0, H * 0.3, W, H * 0.7);

    // Security badge on uniform
    ctx.fillStyle = '#94a3b8';
    ctx.fillRect(W * 0.25, H * 0.55, 120, 160);
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 3;
    ctx.strokeRect(W * 0.25, H * 0.55, 120, 160);
    ctx.fillStyle = '#0f172a';
    ctx.font = '700 16px "Courier New", monospace';
    ctx.fillText('SECURITY', W * 0.26, H * 0.62);

    // Raised Gloved Hand holding Walkie-Talkie in CU
    ctx.save();
    ctx.translate(W * 0.60, H * 0.40);
    // Radio unit
    ctx.fillStyle = '#1e293b';
    ctx.fillRect(-80, -180, 160, 320);
    ctx.strokeStyle = '#475569';
    ctx.lineWidth = 3;
    ctx.strokeRect(-80, -180, 160, 320);

    // Antenna
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(-70, -280, 16, 100);

    // Green Transmit LED (illuminated)
    ctx.fillStyle = '#22c55e';
    ctx.shadowColor = '#22c55e';
    ctx.shadowBlur = 20;
    ctx.beginPath(); ctx.arc(45, -150, 7, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    // Gloved thumb holding side PTT switch
    ctx.fillStyle = '#020617';
    ctx.beginPath();
    ctx.ellipse(-90, -40, 35, 75, 0.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 5: The Chair Scrape (0:28 - 0:34, 6s)
# =========================================================================
s5_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#020306';
    ctx.fillRect(0, 0, W, H);

    // First half (0.0s - 2.8s): Low-Angle CU on Chair Casters on Scuffed Linoleum
    if (t < 2.8) {
      // Scuffed floor tiles
      ctx.fillStyle = '#0f172a';
      ctx.fillRect(0, H * 0.4, W, H * 0.6);
      ctx.strokeStyle = '#1e293b';
      ctx.lineWidth = 2;
      for (let x = 0; x < W; x += 180) {
        ctx.beginPath(); ctx.moveTo(x, H * 0.4); ctx.lineTo(x, H); ctx.stroke();
      }

      // Chair movement: jerks violently backward at t = 0.5s
      const jerk = t > 0.5 ? Math.min((t - 0.5) / 0.3, 1.0) * 160 : 0;
      const cx = W * 0.5 - jerk;

      // Cast metal chair leg & caster wheel
      ctx.fillStyle = '#334155';
      ctx.fillRect(cx - 20, H * 0.45, 40, 180);
      // Dual caster wheel
      ctx.fillStyle = '#020617';
      ctx.beginPath(); ctx.arc(cx - 30, H * 0.65, 35, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(cx + 30, H * 0.65, 35, 0, Math.PI * 2); ctx.fill();

      // Scuff skid mark on linoleum
      if (t > 0.6) {
        ctx.strokeStyle = 'rgba(0, 0, 0, 0.8)';
        ctx.lineWidth = 8;
        ctx.beginPath(); ctx.moveTo(W * 0.5, H * 0.68); ctx.lineTo(cx, H * 0.68); ctx.stroke();
      }
    } 
    // Second half (2.8s - 6.0s): Whip-cut to ECU on Marcus's Wide Eyes
    else {
      ctx.fillStyle = '#05070a';
      ctx.fillRect(0, 0, W, H);

      // Harsh white screen glare illuminating eyes
      const eyeGlow = ctx.createRadialGradient(W / 2, H / 2, 80, W / 2, H / 2, 500);
      eyeGlow.addColorStop(0, 'rgba(255, 255, 255, 0.35)');
      eyeGlow.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = eyeGlow;
      ctx.fillRect(0, 0, W, H);

      // Eye sockets & brow
      ctx.fillStyle = '#1e293b';
      // Left eye
      ctx.fillRect(W * 0.28, H * 0.40, 240, 110);
      // Right eye
      ctx.fillRect(W * 0.58, H * 0.40, 240, 110);

      // Unblinking eyeballs reflecting glowing monitor square
      function drawEye(ex) {
        ctx.fillStyle = '#f8fafc';
        ctx.beginPath(); ctx.arc(ex, H * 0.45, 55, 0, Math.PI * 2); ctx.fill();
        // Pupil dilated
        ctx.fillStyle = '#020617';
        ctx.beginPath(); ctx.arc(ex, H * 0.45, 28, 0, Math.PI * 2); ctx.fill();
        // Bright white screen reflection in pupil
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(ex - 12, H * 0.42, 24, 20);
      }
      drawEye(W * 0.40);
      drawEye(W * 0.70);
    }
  }
};
"""

# =========================================================================
# SHOT 6: Camera 4 POV / The Reveal (0:34 - 0:45, 11s)
# =========================================================================
s6_js = """
window.film = {
  frame(t) {
    // Hard cut to black at t > 10.7
    if (t > 10.7) {
      ctx.fillStyle = '#000000';
      ctx.fillRect(0, 0, W, H);
      return;
    }

    // High-Angle Monochrome CCTV Feed (CAM 04 - EAST WING)
    ctx.fillStyle = '#080c10';
    ctx.fillRect(0, 0, W, H);

    // High CCTV angle hallway perspective
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(W * 0.15, H); ctx.lineTo(W * 0.4, H * 0.2); ctx.lineTo(W * 0.6, H * 0.2); ctx.lineTo(W * 0.85, H); ctx.stroke();

    // Double Glass doors in midground
    const gx = W * 0.38, gy = H * 0.22, gw = W * 0.24, gh = H * 0.42;
    ctx.fillStyle = 'rgba(255,255,255,0.06)';
    ctx.fillRect(gx, gy, gw, gh);
    ctx.strokeStyle = '#475569';
    ctx.lineWidth = 3;
    ctx.strokeRect(gx, gy, gw, gh);

    // Narrator silhouette standing on near side
    ctx.fillStyle = '#020408';
    ctx.beginPath();
    ctx.ellipse(W * 0.46, H * 0.58, 45, 120, 0, 0, Math.PI * 2);
    ctx.fill();

    // THE HORROR REVEAL: Pale, motionless woman pressed 2 inches from the glass
    ctx.save();
    // Pale white face pressed against pane
    ctx.fillStyle = '#e2e8f0';
    ctx.shadowColor = '#ffffff';
    ctx.shadowBlur = 10;
    ctx.beginPath();
    ctx.ellipse(W * 0.52, H * 0.36, 32, 44, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;

    // Dark sunken hollow eyes staring directly forward
    ctx.fillStyle = '#020617';
    ctx.beginPath(); ctx.arc(W * 0.51, H * 0.34, 6, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(W * 0.53, H * 0.34, 6, 0, Math.PI * 2); ctx.fill();

    // Dark unmoving hair framing face
    ctx.fillStyle = '#000000';
    ctx.fillRect(W * 0.49, H * 0.30, 6, 80);
    ctx.fillRect(W * 0.55, H * 0.30, 6, 80);
    ctx.restore();

    // CCTV CRT Scanlines & Grain
    ctx.fillStyle = 'rgba(255, 255, 255, 0.04)';
    for (let y = 0; y < H; y += 4) {
      ctx.fillRect(0, y, W, 2);
    }

    // CCTV Telemetry HUD
    ctx.fillStyle = '#ffffff';
    ctx.font = '700 24px "Courier New", monospace';
    ctx.fillText('CAM 04 - EAST WING', 100, 100);
    const secs = (14 + Math.floor(t)).toString().padStart(2, '0');
    ctx.fillText(`2023-10-18 03:14:${secs} AM // FPS: 12`, 100, 140);
    ctx.fillStyle = '#ef4444';
    ctx.beginPath(); ctx.arc(70, 92, 10, 0, Math.PI * 2); ctx.fill();
  }
};
"""

# =========================================================================
# SHOT 7: Facility Exterior (0:45 - 0:58, 13s)
# =========================================================================
s7_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 13.0, 1.0);
    // Slow lateral drone drift
    const driftX = p * 60;

    ctx.save();
    ctx.translate(driftX, 0);

    // Overcast twilight slate-grey sky
    const sky = ctx.createLinearGradient(0, 0, 0, H * 0.6);
    sky.addColorStop(0, '#1e293b');
    sky.addColorStop(1, '#334155');
    ctx.fillStyle = sky;
    ctx.fillRect(-100, 0, W + 200, H * 0.6);

    // Muted autumn forest silhouette
    ctx.fillStyle = '#0f172a';
    for (let i = 0; i < 35; i++) {
      const tx = i * 65 - 80;
      ctx.beginPath();
      ctx.moveTo(tx, H * 0.55);
      ctx.lineTo(tx + 40, H * 0.28);
      ctx.lineTo(tx + 80, H * 0.55);
      ctx.fill();
    }

    // 4-Story Brutalist Concrete Facility
    const fx = W * 0.35, fy = H * 0.25, fw = 520, fh = 420;
    ctx.fillStyle = '#475569';
    ctx.fillRect(fx, fy, fw, fh);
    ctx.strokeStyle = '#1e293b';
    ctx.lineWidth = 4;
    ctx.strokeRect(fx, fy, fw, fh);

    // Concrete architectural ribs & small slit windows
    ctx.fillStyle = '#090d16';
    for (let floor = 0; floor < 4; floor++) {
      for (let win = 0; win < 6; win++) {
        ctx.fillRect(fx + 40 + win * 75, fy + 40 + floor * 95, 45, 30);
      }
    }

    // Asphalt ground & chain-link fence
    ctx.fillStyle = '#0b0f19';
    ctx.fillRect(-100, H * 0.65, W + 200, H * 0.35);

    // Chain-link diamond mesh fence in foreground
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
    ctx.lineWidth = 1;
    for (let x = -80; x < W + 100; x += 30) {
      ctx.beginPath(); ctx.moveTo(x, H * 0.60); ctx.lineTo(x + 20, H); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x + 20, H * 0.60); ctx.lineTo(x, H); ctx.stroke();
    }
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 8: Interior Montage (0:58 - 1:10, 12s)
# =========================================================================
s8_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#020306';
    ctx.fillRect(0, 0, W, H);

    // Part A (0.0s - 6.0s): Rows of steel filing cabinets in narrow concrete corridor
    if (t < 6.0) {
      // Perspective corridor
      ctx.fillStyle = '#0f172a';
      ctx.beginPath();
      ctx.moveTo(0, H); ctx.lineTo(W * 0.35, H * 0.4); ctx.lineTo(W * 0.65, H * 0.4); ctx.lineTo(W, H);
      ctx.fill();

      // Steel filing cabinets on left and right
      for (let i = 0; i < 6; i++) {
        const cz = 1.0 - i * 0.15;
        ctx.fillStyle = '#334155';
        ctx.fillRect(80 + i * 40, H * 0.35 + i * 20, 140 * cz, 380 * cz);
        ctx.strokeStyle = '#1e293b';
        ctx.strokeRect(80 + i * 40, H * 0.35 + i * 20, 140 * cz, 380 * cz);
      }

      // Flickering overhead fluorescent tube
      const flick = (Math.sin(t * 40) > 0.8) ? 0.3 : 0.85;
      ctx.fillStyle = `rgba(45, 212, 191, ${flick * 0.25})`;
      ctx.fillRect(W * 0.45, 40, 180, 20);
    } 
    // Part B (6.0s - 12.0s): Rusted Chained Loading Bay Door with 1990s Stencil
    else {
      // Corrugated metal industrial door
      ctx.fillStyle = '#1c1917';
      ctx.fillRect(W * 0.2, H * 0.15, W * 0.6, H * 0.85);

      // Corrugation ridges
      ctx.strokeStyle = '#292524';
      ctx.lineWidth = 4;
      for (let y = H * 0.15; y < H; y += 35) {
        ctx.beginPath(); ctx.moveTo(W * 0.2, y); ctx.lineTo(W * 0.8, y); ctx.stroke();
      }

      // Heavy rust stains
      ctx.fillStyle = 'rgba(180, 83, 9, 0.45)';
      ctx.fillRect(W * 0.3, H * 0.4, 280, 180);

      // Heavy iron chain wrapped around latch
      ctx.strokeStyle = '#78716c';
      ctx.lineWidth = 14;
      ctx.beginPath();
      ctx.moveTo(W * 0.42, H * 0.55);
      ctx.lineTo(W * 0.58, H * 0.62);
      ctx.stroke();

      // Faded Stencil: "BAY 02 // LOGISTICS 1994"
      ctx.fillStyle = 'rgba(254, 243, 199, 0.3)';
      ctx.font = '900 36px "Courier New", monospace';
      ctx.fillText('BAY 02 // LOGISTICS 1994', W * 0.32, H * 0.35);
    }
  }
};
"""

# =========================================================================
# SHOT 9: The Routine (1:10 - 1:22, 12s)
# =========================================================================
s9_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#030508';
    ctx.fillRect(0, 0, W, H);

    // 3-Part progression
    if (t < 4.0) {
      // (A) Empty lobby desk under single pool of lamplight
      const lamp = ctx.createRadialGradient(W / 2, H * 0.55, 30, W / 2, H * 0.55, 450);
      lamp.addColorStop(0, 'rgba(254, 243, 199, 0.45)');
      lamp.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = lamp;
      ctx.fillRect(0, 0, W, H);

      ctx.fillStyle = '#1e293b';
      ctx.fillRect(W * 0.25, H * 0.65, W * 0.5, 180);
      ctx.fillStyle = '#0f172a';
      ctx.fillRect(W * 0.46, H * 0.48, 140, 120);
    } else if (t < 8.0) {
      // (B) Wall Clock Timelapse sweeping 10:00 to 06:00
      ctx.fillStyle = '#0f172a';
      ctx.beginPath(); ctx.arc(W / 2, H / 2, 220, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#475569';
      ctx.lineWidth = 12;
      ctx.stroke();

      // Hour hand sweeping
      const hourAngle = (t - 4.0) * 1.5 - Math.PI * 0.5;
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 8;
      ctx.beginPath(); ctx.moveTo(W / 2, H / 2);
      ctx.lineTo(W / 2 + Math.cos(hourAngle) * 120, H / 2 + Math.sin(hourAngle) * 120);
      ctx.stroke();

      ctx.font = '700 28px "Courier New", monospace';
      ctx.fillStyle = '#ea580c';
      ctx.fillText('NIGHT SHIFT ROUTINE', W / 2 - 160, H / 2 + 290);
    } else {
      // (C) Testing heavy steel fire-exit deadbolt
      ctx.fillStyle = '#1e293b';
      ctx.fillRect(W * 0.3, H * 0.2, W * 0.4, H * 0.65);

      // Deadbolt lock cylinder & handle
      ctx.fillStyle = '#64748b';
      ctx.fillRect(W * 0.52, H * 0.45, 120, 80);
      ctx.fillStyle = '#020617';
      ctx.beginPath(); ctx.arc(W * 0.58, H * 0.49, 14, 0, Math.PI * 2); ctx.fill();

      // Gloved hand grasping handle
      ctx.fillStyle = '#0a0f1d';
      ctx.fillRect(W * 0.46, H * 0.42, 90, 120);
    }
  }
};
"""

# =========================================================================
# SHOT 10: Morning Relief (1:22 - 1:35, 13s)
# =========================================================================
s10_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#040711';
    ctx.fillRect(0, 0, W, H);

    // Pre-dawn 5:55 AM blue light flooding from outside glass entrance
    const dawn = ctx.createLinearGradient(W * 0.6, 0, W * 0.2, H);
    dawn.addColorStop(0, 'rgba(56, 189, 248, 0.35)');
    dawn.addColorStop(1, 'rgba(4, 7, 17, 0)');
    ctx.fillStyle = dawn;
    ctx.fillRect(0, 0, W, H);

    // Glass entrance door frame
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 8;
    ctx.strokeRect(W * 0.45, H * 0.15, 480, H * 0.85);

    // Walt standing outside in dawn light holding thermos
    ctx.save();
    ctx.translate(W * 0.65, H * 0.5);

    // Walt silhouette / jacket
    ctx.fillStyle = '#1e293b';
    ctx.fillRect(-60, -100, 120, 240);
    // Weathered face profile
    ctx.fillStyle = '#94a3b8';
    ctx.beginPath(); ctx.arc(0, -140, 42, 0, Math.PI * 2); ctx.fill();

    // Metallic Thermos in hand
    ctx.fillStyle = '#cbd5e1';
    ctx.fillRect(50, -20, 30, 80);
    ctx.restore();

    // Clock HUD: 05:55 AM
    ctx.fillStyle = '#38bdf8';
    ctx.font = '700 24px "Courier New", monospace';
    ctx.fillText('SHIFT HANDOVER // 05:55 AM', 100, 120);
  }
};
"""

# =========================================================================
# SHOT 11: The Refusal (1:35 - 1:46, 11s)
# =========================================================================
s11_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#030509';
    ctx.fillRect(0, 0, W, H);

    // Concrete exterior steps
    ctx.fillStyle = '#334155';
    for (let s = 0; s < 4; s++) {
      ctx.fillRect(W * 0.4, H * 0.65 + s * 45, W * 0.6, 45);
    }

    // Heavy metal door in frame
    // Door swings shut at t = 2.5s
    const doorClosed = t > 2.5;
    const doorW = doorClosed ? 540 : 380;
    ctx.fillStyle = '#1e293b';
    ctx.fillRect(W * 0.15, H * 0.1, doorW, H * 0.85);
    ctx.strokeStyle = '#475569';
    ctx.lineWidth = 6;
    ctx.strokeRect(W * 0.15, H * 0.1, doorW, H * 0.85);

    // Keyring exchange
    ctx.save();
    ctx.translate(W * 0.48, H * 0.55);
    // Brass Keyring
    ctx.strokeStyle = '#f59e0b';
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.arc(0, 0, 28, 0, Math.PI * 2); ctx.stroke();
    // Brass Keys dangling
    ctx.fillStyle = '#fbbf24';
    ctx.fillRect(-10, 28, 20, 60);
    ctx.fillRect(8, 28, 16, 50);
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 12: Through the Glass (1:46 - 1:58, 12s)
# =========================================================================
s12_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#020408';
    ctx.fillRect(0, 0, W, H);

    // Glass pane border & reflections
    ctx.strokeStyle = 'rgba(255,255,255,0.15)';
    ctx.lineWidth = 4;
    ctx.strokeRect(W * 0.2, H * 0.1, W * 0.6, H * 0.8);

    // Parking lot reflections rippling across glass
    const refGrad = ctx.createLinearGradient(W * 0.2, H * 0.1, W * 0.8, H * 0.9);
    refGrad.addColorStop(0, 'rgba(56, 189, 248, 0.15)');
    refGrad.addColorStop(0.5, 'rgba(251, 191, 36, 0.08)');
    refGrad.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = refGrad;
    ctx.fillRect(W * 0.2, H * 0.1, W * 0.6, H * 0.8);

    // Walt seen through glass (CU)
    ctx.save();
    ctx.translate(W * 0.52, H * 0.48);
    ctx.fillStyle = '#334155';
    ctx.beginPath(); ctx.ellipse(0, 0, 140, 190, 0, 0, Math.PI * 2); ctx.fill();

    // Eyes shifting past narrator's shoulder into dark lobby
    ctx.fillStyle = '#f8fafc';
    ctx.beginPath(); ctx.arc(-45, -20, 16, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(45, -20, 16, 0, Math.PI * 2); ctx.fill();
    // Pupils aimed hard to the side (toward dark lobby depths)
    ctx.fillStyle = '#020617';
    ctx.beginPath(); ctx.arc(-55, -20, 9, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(35, -20, 9, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 13: Walt's Warning (1:58 - 2:08, 10s)
# =========================================================================
s13_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 10.0, 1.0);
    // Imperceptible slow dolly-in to heighten psychological dread
    const push = 1.0 + p * 0.18;

    ctx.save();
    ctx.translate(W / 2, H / 2);
    ctx.scale(push, push);
    ctx.translate(-W / 2, -H / 2);

    ctx.fillStyle = '#010204';
    ctx.fillRect(0, 0, W, H);

    // High chiaroscuro lighting on Walt's stone-cold face
    const faceLight = ctx.createRadialGradient(W * 0.48, H * 0.45, 40, W * 0.5, H * 0.5, 380);
    faceLight.addColorStop(0, '#64748b');
    faceLight.addColorStop(0.6, '#1e293b');
    faceLight.addColorStop(1, '#020617');
    ctx.fillStyle = faceLight;
    ctx.beginPath();
    ctx.ellipse(W / 2, H * 0.48, 180, 240, 0, 0, Math.PI * 2);
    ctx.fill();

    // Deep shadowed eye sockets
    ctx.fillStyle = '#020617';
    ctx.beginPath(); ctx.ellipse(W / 2 - 60, H * 0.42, 40, 25, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(W / 2 + 60, H * 0.42, 40, 25, 0, 0, Math.PI * 2); ctx.fill();

    // Intense pale gaze locking onto viewer
    ctx.fillStyle = '#f8fafc';
    ctx.beginPath(); ctx.arc(W / 2 - 60, H * 0.42, 10, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(W / 2 + 60, H * 0.42, 10, 0, Math.PI * 2); ctx.fill();

    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 14: The Headlights (2:08 - 2:15, 7s)
# =========================================================================
s14_js = """
window.film = {
  frame(t) {
    ctx.fillStyle = '#010204';
    ctx.fillRect(0, 0, W, H);

    // Wide shot from deep inside the dark lobby looking out through glass
    ctx.strokeStyle = '#1e293b';
    ctx.lineWidth = 6;
    ctx.strokeRect(W * 0.15, H * 0.15, W * 0.7, H * 0.7);

    // Car sedan parked across asphalt
    const carX = W * 0.52, carY = H * 0.48;
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(carX - 160, carY - 40, 320, 90);

    // Blinding white headlights flicking on at t = 1.2s
    if (t > 1.2) {
      const beamL = ctx.createRadialGradient(carX - 80, carY + 15, 10, carX - 180, H * 0.8, 650);
      beamL.addColorStop(0, '#ffffff');
      beamL.addColorStop(0.25, 'rgba(255, 255, 255, 0.75)');
      beamL.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = beamL;
      ctx.beginPath(); ctx.moveTo(carX - 80, carY + 15); ctx.lineTo(0, H); ctx.lineTo(W * 0.45, H); ctx.fill();

      const beamR = ctx.createRadialGradient(carX + 80, carY + 15, 10, carX + 180, H * 0.8, 650);
      beamR.addColorStop(0, '#ffffff');
      beamR.addColorStop(0.25, 'rgba(255, 255, 255, 0.75)');
      beamR.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = beamR;
      ctx.beginPath(); ctx.moveTo(carX + 80, carY + 15); ctx.lineTo(W * 0.55, H); ctx.lineTo(W, H); ctx.fill();

      // Glare flares across the lobby glass pane
      ctx.fillStyle = 'rgba(255, 255, 255, 0.35)';
      ctx.fillRect(W * 0.15, H * 0.15, W * 0.7, H * 0.7);
    }
  }
};
"""

shots_data = [
    (1, "Control Room Clock & Radio", s1_js, "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop."),
    (2, "Marcus at the Monitors", s2_js, "Are you sure nobody else has a key to the East Wing?"),
    (3, "Sector 4 Glass Doors", s3_js, "I was standing ten feet from the double glass doors of Sector 4... Dust motes floating in the beam. Dead silent."),
    (4, "Narrator's Radio", s4_js, "I pressed my mic button. 'Positive, man. All exits are deadbolted from the inside. Why?'"),
    (5, "The Chair Scrape", s5_js, "Over the radio, I heard Marcus’s chair scrape backward in the control room. When he spoke again, his voice was shaking."),
    (6, "Camera 4 POV (The Reveal)", s6_js, "Because I’m looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face."),
    (7, "Facility Exterior", s7_js, "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023..."),
    (8, "Interior Montage", s8_js, "Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties."),
    (9, "The Routine", s9_js, "The pay was decent, and the job was simple: sit at the front desk from 10:00 PM to 6:00 AM, check the perimeter doors every two hours, and keep vandals out."),
    (10, "Morning Relief", s10_js, "On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years."),
    (11, "The Refusal", s11_js, "Instead, Walt stood on the concrete steps, took the keyring from my hand, and pulled the door shut from the outside."),
    (12, "Through the Glass", s12_js, "I stared at him through the glass. 'You're not coming in?' Walt glanced past my shoulder down the dimly lit lobby..."),
    (13, "Walt's Warning", s13_js, "Walt didn't smile. He just looked at me and said, 'Do your rounds fast, keep your radio on, and if you ever hear footsteps on the fourth floor... don't go up to check.'"),
    (14, "The Headlights", s14_js, "Then he walked back to his sedan, turned on his headlights, and sat there watching the front doors.")
]

durations = [6.0, 5.0, 10.0, 7.0, 6.0, 11.0, 13.0, 12.0, 12.0, 13.0, 11.0, 12.0, 10.0, 7.0]

for (num, title, js, sub) in shots_data:
    content = make_tc_shot(num, title, js, sub)
    path = f"{SHOTS_DIR}/shot{num}.html"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Wrote {path}")

# Build openfilm_nightguard/film.html
sections = []
current_t = 0.0
for i, dur in enumerate(durations):
    shot_num = i + 1
    sections.append(f'  <section>\n    <iframe src="shots/shot{shot_num}.html#t=0,{dur}" at="{current_t}"></iframe>\n  </section>')
    current_t += dur

sections.append('  <section>\n    <audio src="assets/audio/nightguard_soundtrack.mp3" at="0"></audio>\n  </section>')

film_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>The Night Guard Who Never Checked Camera 4</title>
</head>
<body>
{chr(10).join(sections)}
</body>
</html>
"""

with open("openfilm_nightguard/film.html", "w", encoding="utf-8") as f:
    f.write(film_html)
print("Wrote openfilm_nightguard/film.html successfully.")
