import os

SHOTS_DIR = 'openfilm_nightguard_map/shots'
os.makedirs(SHOTS_DIR, exist_ok=True)

def make_shot_file(shot_num, title, style_name, canvas_js, subtitle_text):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Shot {shot_num}: {title} ({style_name})</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px;
      height: 1080px;
      overflow: hidden;
      background: #0c0a09;
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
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
    .hud-meta {{
      position: absolute;
      top: 40px;
      left: 60px;
      right: 60px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      z-index: 20;
      pointer-events: none;
      font-family: 'Courier New', Courier, monospace;
      font-size: 14px;
      letter-spacing: 2px;
      color: rgba(234, 88, 12, 0.85);
      border-bottom: 1px solid rgba(234, 88, 12, 0.3);
      padding-bottom: 12px;
    }}
    .subtitle-overlay {{
      position: absolute;
      bottom: 60px;
      left: 0;
      right: 0;
      display: flex;
      justify-content: center;
      z-index: 20;
      pointer-events: none;
    }}
    .subtitle-box {{
      background: rgba(12, 10, 9, 0.92);
      border-left: 4px solid #ea580c;
      padding: 16px 38px;
      border-radius: 4px;
      backdrop-filter: blur(10px);
      box-shadow: 0 16px 36px rgba(0,0,0,0.9);
      max-width: 1450px;
    }}
    .subtitle-text {{
      color: #f8fafc;
      font-size: 26px;
      font-weight: 500;
      letter-spacing: 0.5px;
      line-height: 1.4;
      text-align: center;
    }}
  </style>
</head>
<body>
  <div class="hud-meta">
    <span>THE NIGHT GUARD ARCHIVES // SHOT_0{shot_num}</span>
    <span>STYLE: {style_name.upper()} // CARTOGRAPHIC BLUEPRINT</span>
  </div>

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

    let st = null;
    function loop(now) {{
      if (!st) st = now;
      const t = (now - st) / 1000;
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
# SHOT 1: Control Room Clock & Radio (CHARACTER_EVOLUTION, 6s)
# =========================================================================
s1_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 6.0, 1.0);
    // Archival parchment slate background
    ctx.fillStyle = '#141210';
    ctx.fillRect(0, 0, W, H);

    // Weathered paper texture & vignette
    const vig = ctx.createRadialGradient(W / 2, H / 2, 200, W / 2, H / 2, 850);
    vig.addColorStop(0, '#1c1917');
    vig.addColorStop(1, '#0c0a09');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);

    // Calligraphic Ink Character Morphing: Ancient Night Watch Glyph -> Digital 03:14:00 AM
    ctx.save();
    ctx.translate(W / 2, H / 2 - 40);

    // Ancient Seal Box
    ctx.strokeStyle = 'rgba(234, 88, 12, 0.5)';
    ctx.lineWidth = 3;
    ctx.strokeRect(-280, -140, 560, 280);

    // Calligraphic Ink brush strokes forming the time
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    // Morph transition from traditional ink seal to glowing LED digits
    if (t < 2.5) {
      const morphP = t / 2.5;
      ctx.fillStyle = `rgba(245, 158, 11, ${1 - morphP * 0.5})`;
      ctx.font = '900 110px "Courier New", monospace';
      ctx.fillText('夜更 // 03:14', 0, -20);
      ctx.font = '700 24px "Courier New", monospace';
      ctx.fillStyle = '#ea580c';
      ctx.fillText('ANCIENT WATCHMAN SIGIL', 0, 70);
    } else {
      ctx.fillStyle = '#ef4444';
      ctx.shadowColor = '#ef4444';
      ctx.shadowBlur = 30;
      ctx.font = '900 130px "Courier New", monospace';
      ctx.fillText('03:14:00', 0, -20);
      ctx.shadowBlur = 0;
      ctx.font = '700 24px "Courier New", monospace';
      ctx.fillStyle = '#f97316';
      ctx.fillText('TRANSMISSION KEYED // RADIO TRANSCEIVER ON', 0, 70);
    }

    // Acoustic Radio Waves expanding outward like ink ripples
    for (let r = 1; r <= 4; r++) {
      const rad = 240 + r * 60 + (t * 80) % 60;
      const alpha = Math.max(0, 1 - rad / 550);
      ctx.strokeStyle = `rgba(234, 88, 12, ${alpha * 0.4})`;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(0, 0, rad, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 2: Marcus at the Monitors (MAP_ANIMATION, 5s)
# =========================================================================
s2_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 5.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // Facility Overview Blueprint Grid
    ctx.strokeStyle = 'rgba(234, 88, 12, 0.15)';
    ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 60) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 0; y < H; y += 60) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // Floorplan Architecture lines
    ctx.strokeStyle = '#f59e0b';
    ctx.lineWidth = 3;
    // Central Facility Perimeter
    ctx.strokeRect(300, 180, 1320, 720);
    // Corridors & Wings
    ctx.strokeRect(300, 180, 380, 320); // West Wing
    ctx.strokeRect(1240, 180, 380, 320); // East Wing
    ctx.strokeRect(680, 180, 560, 420); // Central Atrium

    // Security Control Room highlighted (zoom focus)
    const crX = 720, crY = 240, crW = 280, crH = 200;
    ctx.fillStyle = 'rgba(234, 88, 12, 0.25)';
    ctx.fillRect(crX, crY, crW, crH);
    ctx.strokeStyle = '#ef4444';
    ctx.lineWidth = 4;
    ctx.strokeRect(crX, crY, crW, crH);

    // Pulsing Red Target Node on Control Room (Marcus Position)
    const pulseR = 15 + Math.sin(t * 8.0) * 6;
    ctx.fillStyle = '#ef4444';
    ctx.shadowColor = '#ef4444';
    ctx.shadowBlur = 20;
    ctx.beginPath(); ctx.arc(crX + crW / 2, crY + crH / 2, pulseR, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    // Tactical Blueprint Callout
    ctx.fillStyle = '#ffffff';
    ctx.font = '800 28px "Inter", sans-serif';
    ctx.fillText('SECURITY CONTROL ROOM // MARCUS STATION', crX + 320, crY + 90);
    ctx.font = '600 20px "Courier New", monospace';
    ctx.fillStyle = '#ea580c';
    ctx.fillText("COORDINATES: N 42° 18' 04\\" | AUDIO COMM: ACTIVE", crX + 320, crY + 130);
  }
};
"""

# =========================================================================
# SHOT 3: Sector 4 Glass Doors (MAP_ANIMATION, 10s)
# =========================================================================
s3_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 10.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // East Wing Tactical Floorplan
    ctx.strokeStyle = 'rgba(245, 158, 11, 0.2)';
    ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 80) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 0; y < H; y += 80) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // Long Corridor walls
    const cTop = H * 0.35, cBot = H * 0.65;
    ctx.strokeStyle = '#78716c';
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(100, cTop); ctx.lineTo(W - 100, cTop); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(100, cBot); ctx.lineTo(W - 100, cBot); ctx.stroke();

    // Sector 4 Glass Barrier in center
    const glassX = W * 0.65;
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 8;
    ctx.beginPath(); ctx.moveTo(glassX, cTop); ctx.lineTo(glassX, cBot); ctx.stroke();
    ctx.fillStyle = '#38bdf8';
    ctx.font = '800 24px "Inter", sans-serif';
    ctx.fillText('SECTOR 4 // GLASS BARRIER', glassX - 180, cTop - 25);

    // Progressive Dashed Trajectory Line (Night Guard walking)
    const guardX = 200 + (glassX - 280) * Math.min(t / 7.0, 1.0);
    const guardY = (cTop + cBot) / 2;

    ctx.strokeStyle = '#ea580c';
    ctx.lineWidth = 4;
    ctx.setLineDash([12, 10]);
    ctx.beginPath(); ctx.moveTo(200, guardY); ctx.lineTo(guardX, guardY); ctx.stroke();
    ctx.setLineDash([]);

    // Guard waypoint marker
    ctx.fillStyle = '#ea580c';
    ctx.shadowColor = '#ea580c';
    ctx.shadowBlur = 15;
    ctx.beginPath(); ctx.arc(guardX, guardY, 14, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    // Flashlight Conical Beam sweeping toward glass barrier
    ctx.save();
    const beamGrad = ctx.createRadialGradient(guardX, guardY, 10, glassX, guardY, 600);
    beamGrad.addColorStop(0, 'rgba(255, 255, 255, 0.45)');
    beamGrad.addColorStop(0.5, 'rgba(245, 158, 11, 0.15)');
    beamGrad.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = beamGrad;
    ctx.beginPath();
    ctx.moveTo(guardX, guardY);
    ctx.lineTo(glassX + 150, cTop - 40);
    ctx.lineTo(glassX + 150, cBot + 40);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    ctx.fillStyle = '#f8fafc';
    ctx.font = '700 22px "Courier New", monospace';
    ctx.fillText('NARRATOR PATROL POSITION: 10 FT FROM GLASS', 200, cBot + 60);
  }
};
"""

# =========================================================================
# SHOT 4: Narrator's Radio (CHARACTER_EVOLUTION, 7s)
# =========================================================================
s4_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 7.0, 1.0);
    ctx.fillStyle = '#141210';
    ctx.fillRect(0, 0, W, H);

    // Parchment texture
    const bg = ctx.createRadialGradient(W / 2, H / 2, 100, W / 2, H / 2, 750);
    bg.addColorStop(0, '#1c1917');
    bg.addColorStop(1, '#0c0a09');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    ctx.save();
    ctx.translate(W / 2, H / 2);

    // Ancient Seal Stamp "LOCK / DEADBOLT" (锁)
    ctx.strokeStyle = '#ea580c';
    ctx.lineWidth = 4;
    ctx.strokeRect(-240, -180, 480, 360);

    // Calligraphic glyph morphing into radio frequency waves
    ctx.font = '900 90px "Courier New", monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#f59e0b';
    ctx.fillText('金石之固 // DEADBOLT', 0, -40);

    // Frequency Spectrum waveform lines emerging from seal
    for (let i = -10; i <= 10; i++) {
      const bh = Math.abs(Math.sin(t * 8 + i * 0.4)) * 70 + 10;
      ctx.fillStyle = '#22c55e';
      ctx.fillRect(i * 18, 50 - bh / 2, 8, bh);
    }

    // Transmit LED indicator
    ctx.fillStyle = '#22c55e';
    ctx.shadowColor = '#22c55e';
    ctx.shadowBlur = 20;
    ctx.beginPath(); ctx.arc(0, 120, 10, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    ctx.font = '700 22px "Courier New", monospace';
    ctx.fillStyle = '#ffffff';
    ctx.fillText('ALL PERIMETER EXITS CONFIRMED DEADBOLTED', 0, 160);
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 5: The Chair Scrape (MAP_ANIMATION, 6s)
# =========================================================================
s5_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 6.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // Control Room Blueprint Detail
    const cx = W / 2, cy = H / 2;
    ctx.strokeStyle = 'rgba(234, 88, 12, 0.3)';
    ctx.lineWidth = 2;
    ctx.strokeRect(cx - 450, cy - 300, 900, 600);

    // Desk and console layout
    ctx.fillStyle = '#1c1917';
    ctx.fillRect(cx - 350, cy - 200, 700, 140);
    ctx.strokeStyle = '#f59e0b';
    ctx.strokeRect(cx - 350, cy - 200, 700, 140);

    // Chair jerk vector offset at t > 1.0
    const jerk = t > 1.0 ? Math.min((t - 1.0) / 0.4, 1.0) * 180 : 0;
    const chairY = cy + 40 + jerk;

    // Chair node on blueprint
    ctx.fillStyle = '#ef4444';
    ctx.beginPath(); ctx.arc(cx, chairY, 24, 0, Math.PI * 2); ctx.fill();

    // Shockwave ripple circles exploding from chair coordinates
    if (t > 1.0) {
      for (let r = 1; r <= 5; r++) {
        const rad = r * 60 + ((t - 1.0) * 200) % 200;
        const alpha = Math.max(0, 1 - rad / 450);
        ctx.strokeStyle = `rgba(239, 68, 68, ${alpha * 0.8})`;
        ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(cx, chairY, rad, 0, Math.PI * 2); ctx.stroke();
      }
    }

    ctx.fillStyle = '#ffffff';
    ctx.font = '800 28px "Inter", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('ACOUSTIC IMPACT DETECTED // CHAIR CASTER DISPLACEMENT', cx, cy + 260);
  }
};
"""

# =========================================================================
# SHOT 6: Camera 4 POV / The Reveal (CHARACTER_EVOLUTION, 11s)
# =========================================================================
s6_js = """
window.film = {
  frame(t) {
    // Hard cut to black at t > 10.7s
    if (t > 10.7) {
      ctx.fillStyle = '#000000';
      ctx.fillRect(0, 0, W, H);
      return;
    }

    // High-contrast archival ink & CCTV texture
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    ctx.save();
    ctx.translate(W / 2, H / 2);

    // Ancient Spectral Entity Glyph morphing into terrifying woman silhouette
    const morphP = Math.min(t / 4.0, 1.0);

    // Glass dividing pane in center
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(0, -380); ctx.lineTo(0, 380); ctx.stroke();

    // Narrator on left (in ink)
    ctx.fillStyle = '#475569';
    ctx.beginPath(); ctx.arc(-140, -40, 50, 0, Math.PI * 2); ctx.fill();
    ctx.fillRect(-180, 20, 80, 180);

    // THE HORROR: Pale Entity pressed against the other side of glass (right side)
    ctx.save();
    ctx.fillStyle = '#f8fafc';
    ctx.shadowColor = '#ffffff';
    ctx.shadowBlur = 25;
    ctx.beginPath(); ctx.arc(60, -40, 48, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    // Dark unblinking hollow eye sockets
    ctx.fillStyle = '#000000';
    ctx.beginPath(); ctx.arc(48, -45, 9, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(72, -45, 9, 0, Math.PI * 2); ctx.fill();

    // Entity body silhouette
    ctx.fillStyle = '#1c1917';
    ctx.fillRect(25, 10, 80, 220);
    ctx.restore();

    ctx.restore();

    // CCTV Telemetry HUD
    ctx.fillStyle = '#ea580c';
    ctx.font = '700 24px "Courier New", monospace';
    ctx.fillText('CAM 04 - EAST WING // OPTICAL TARGET ACQUIRED', 100, 100);
    const secs = (14 + Math.floor(t)).toString().padStart(2, '0');
    ctx.fillText(`2023-10-18 03:14:${secs} AM // PROXIMITY: 2 INCHES`, 100, 140);
  }
};
"""

# =========================================================================
# SHOT 7: Facility Exterior (MAP_ANIMATION, 13s)
# =========================================================================
s7_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 13.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // Regional Satellite / Topographic Contour Map
    ctx.strokeStyle = 'rgba(234, 88, 12, 0.2)';
    ctx.lineWidth = 1.5;
    for (let r = 1; r <= 8; r++) {
      ctx.beginPath();
      ctx.ellipse(W / 2, H / 2, 200 + r * 100, 120 + r * 60, 0.2, 0, Math.PI * 2);
      ctx.stroke();
    }

    // Chain-link Perimeter Fence boundary drawn progressively
    ctx.strokeStyle = '#ea580c';
    ctx.lineWidth = 4;
    ctx.setLineDash([14, 8]);
    const fw = 1100 * p, fh = 650 * p;
    ctx.strokeRect(W / 2 - fw / 2, H / 2 - fh / 2, fw, fh);
    ctx.setLineDash([]);

    // 4-Story Concrete Facility footprint
    ctx.fillStyle = '#292524';
    ctx.fillRect(W / 2 - 160, H / 2 - 120, 320, 240);
    ctx.strokeStyle = '#f59e0b';
    ctx.lineWidth = 4;
    ctx.strokeRect(W / 2 - 160, H / 2 - 120, 320, 240);

    ctx.fillStyle = '#ffffff';
    ctx.font = '800 24px "Inter", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('ISOLATED 4-STORY CONCRETE FACILITY', W / 2, H / 2 - 150);
    ctx.font = '600 18px "Courier New", monospace';
    ctx.fillStyle = '#ea580c';
    ctx.fillText('AUTUMN WOODS PERIMETER // 100 ACRE BUFFER', W / 2, H / 2 + 160);
  }
};
"""

# =========================================================================
# SHOT 8: Interior Montage (MAP_ANIMATION, 12s)
# =========================================================================
s8_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 12.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // Multi-Tier Architectural Section Blueprint
    ctx.strokeStyle = '#78716c';
    ctx.lineWidth = 4;
    const startY = 180, floorH = 180, bW = 1200, bX = 360;

    const floors = [
      "LEVEL 04: RESTRICTED ARCHIVES (DO NOT CHECK)",
      "LEVEL 03: CLERICAL STORAGE & STEEL CABINET LANES",
      "LEVEL 02: ADMINISTRATIVE CORRIDORS",
      "LEVEL 01: LOGISTICS LOADING DOCK (ABANDONED 1994)"
    ];

    floors.forEach((name, i) => {
      const fy = startY + i * floorH;
      ctx.strokeRect(bX, fy, bW, floorH);

      // Floor label
      ctx.fillStyle = i === 0 ? '#ef4444' : '#f59e0b';
      ctx.font = '800 22px "Inter", sans-serif';
      ctx.fillText(name, bX + 40, fy + 45);

      // Filing cabinet lanes or loading bay door
      if (i === 1) {
        for (let c = 0; c < 14; c++) {
          ctx.fillStyle = '#334155';
          ctx.fillRect(bX + 40 + c * 80, fy + 70, 55, 80);
        }
      } else if (i === 3) {
        ctx.fillStyle = '#b45309';
        ctx.fillRect(bX + 40, fy + 70, 280, 80);
        ctx.font = '700 16px "Courier New", monospace';
        ctx.fillStyle = '#ffffff';
        ctx.fillText('BAY 02 // CHAINED & RUSTED', bX + 60, fy + 115);
      }
    });
  }
};
"""

# =========================================================================
# SHOT 9: The Routine (MAP_ANIMATION, 12s)
# =========================================================================
s9_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 12.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // Security Patrol Route Map
    const cx = W / 2, cy = H / 2;
    ctx.strokeStyle = 'rgba(234, 88, 12, 0.25)';
    ctx.lineWidth = 2;
    ctx.strokeRect(cx - 500, cy - 300, 1000, 600);

    // Front Desk Station
    ctx.fillStyle = '#f59e0b';
    ctx.fillRect(cx - 80, cy + 180, 160, 60);
    ctx.fillStyle = '#000000';
    ctx.font = '700 18px "Inter", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('FRONT DESK', cx, cy + 215);

    // Patrol Route Loop drawing around perimeter doors
    const routeProg = (t * 0.25) % 1.0;
    ctx.strokeStyle = '#ea580c';
    ctx.lineWidth = 4;
    ctx.setLineDash([12, 8]);
    ctx.strokeRect(cx - 420, cy - 240, 840, 480);
    ctx.setLineDash([]);

    // Checkpoint interval timestamps
    const checkpoints = [
      { time: '10:00 PM', x: cx, y: cy + 250 },
      { time: '12:00 AM', x: cx + 430, y: cy },
      { time: '02:00 AM', x: cx, y: cy - 250 },
      { time: '04:00 AM', x: cx - 430, y: cy },
      { time: '06:00 AM', x: cx, y: cy + 250 }
    ];

    checkpoints.forEach((cp, idx) => {
      ctx.fillStyle = '#ea580c';
      ctx.beginPath(); ctx.arc(cp.x, cp.y, 10, 0, Math.PI * 2); ctx.fill();
      ctx.font = '700 18px "Courier New", monospace';
      ctx.fillStyle = '#ffffff';
      ctx.fillText(cp.time, cp.x, cp.y - 20);
    });
  }
};
"""

# =========================================================================
# SHOT 10: Morning Relief (CHARACTER_EVOLUTION, 13s)
# =========================================================================
s10_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 13.0, 1.0);
    ctx.fillStyle = '#141210';
    ctx.fillRect(0, 0, W, H);

    ctx.save();
    ctx.translate(W / 2, H / 2);

    // Shift Handover Seal: Traditional Daybreak Sigil morphing into Walt's 11-Year Guard Badge
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 4;
    ctx.strokeRect(-260, -180, 520, 360);

    ctx.font = '900 80px "Courier New", monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#38bdf8';
    ctx.fillText('平明 // 05:55 AM', 0, -40);

    ctx.font = '700 26px "Inter", sans-serif';
    ctx.fillStyle = '#f8fafc';
    ctx.fillText('RELIEF GUARD // WALT (11 YEARS SERVICE)', 0, 40);

    ctx.font = '600 20px "Courier New", monospace';
    ctx.fillStyle = '#ea580c';
    ctx.fillText('OUTDOOR TEMPERATURE: 38°F // THERMOS IN HAND', 0, 90);
    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 11: The Refusal (CHARACTER_EVOLUTION, 11s)
# =========================================================================
s11_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 11.0, 1.0);
    ctx.fillStyle = '#141210';
    ctx.fillRect(0, 0, W, H);

    // Heavy division line splitting canvas: Interior vs Exterior
    ctx.strokeStyle = '#ea580c';
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(W / 2, 100); ctx.lineTo(W / 2, H - 100); ctx.stroke();

    // Left side: Interior confinement glyph
    ctx.fillStyle = '#94a3b8';
    ctx.font = '800 36px "Inter", sans-serif';
    ctx.fillText('INTERIOR LOBBY', W / 2 - 380, H / 2 - 100);
    ctx.font = '700 24px "Courier New", monospace';
    ctx.fillText('KEYS SURRENDERED', W / 2 - 380, H / 2 - 40);

    // Right side: Exterior steps refusal
    ctx.fillStyle = '#f59e0b';
    ctx.font = '800 36px "Inter", sans-serif';
    ctx.fillText('EXTERIOR STEPS', W / 2 + 100, H / 2 - 100);
    ctx.font = '700 24px "Courier New", monospace';
    ctx.fillText('PORTAL PULLED SHUT', W / 2 + 100, H / 2 - 40);

    // Brass key symbol in center
    ctx.strokeStyle = '#fbbf24';
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.arc(W / 2, H / 2 + 60, 30, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#fbbf24';
    ctx.fillRect(W / 2 - 8, H / 2 + 90, 16, 70);
  }
};
"""

# =========================================================================
# SHOT 12: Through the Glass (MAP_ANIMATION, 12s)
# =========================================================================
s12_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 12.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // Glass Entrance Vector Blueprint
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 6;
    ctx.strokeRect(W * 0.25, H * 0.15, W * 0.5, H * 0.7);

    // Walt outside marker
    const waltX = W * 0.70, waltY = H * 0.5;
    ctx.fillStyle = '#f59e0b';
    ctx.beginPath(); ctx.arc(waltX, waltY, 18, 0, Math.PI * 2); ctx.fill();
    ctx.font = '700 20px "Courier New", monospace';
    ctx.fillStyle = '#ffffff';
    ctx.fillText('WALT (OUTSIDE)', waltX - 70, waltY + 45);

    // Narrator inside marker
    const narrX = W * 0.35, narrY = H * 0.5;
    ctx.fillStyle = '#38bdf8';
    ctx.beginPath(); ctx.arc(narrX, narrY, 18, 0, Math.PI * 2); ctx.fill();
    ctx.fillText('NARRATOR (INSIDE)', narrX - 80, narrY + 45);

    // Walt's Gaze Trajectory vector bypassing narrator into deep dark lobby
    ctx.strokeStyle = '#ef4444';
    ctx.lineWidth = 3;
    ctx.setLineDash([10, 6]);
    ctx.beginPath();
    ctx.moveTo(waltX, waltY);
    ctx.lineTo(W * 0.1, H * 0.85); // deep into lobby darkness
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = '#ef4444';
    ctx.font = '800 24px "Inter", sans-serif';
    ctx.fillText('LINE OF SIGHT: PENETRATING DEEP LOBBY RECESSES', 200, 120);
  }
};
"""

# =========================================================================
# SHOT 13: Walt's Warning (CHARACTER_EVOLUTION, 10s)
# =========================================================================
s13_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 10.0, 1.0);
    ctx.fillStyle = '#141210';
    ctx.fillRect(0, 0, W, H);

    ctx.save();
    ctx.translate(W / 2, H / 2);

    // The Warning Runes & Burning Calligraphic Typography
    ctx.font = '900 64px "Inter", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ffffff';
    ctx.fillText('THE THREE RULES OF THE NIGHT SHIFT', 0, -140);

    const rules = [
      "1. DO YOUR ROUNDS FAST.",
      "2. KEEP YOUR RADIO ON.",
      "3. IF YOU HEAR FOOTSTEPS ON THE 4TH FLOOR..."
    ];

    rules.forEach((r, i) => {
      ctx.fillStyle = '#f59e0b';
      ctx.font = '800 32px "Courier New", monospace';
      ctx.fillText(r, 0, -50 + i * 65);
    });

    // The Ultimate prohibition in burning vermilion
    if (t > 3.0) {
      ctx.fillStyle = '#ef4444';
      ctx.shadowColor = '#ef4444';
      ctx.shadowBlur = 25;
      ctx.font = '900 52px "Arial Black", sans-serif';
      ctx.fillText('DO NOT GO UP TO CHECK.', 0, 160);
      ctx.shadowBlur = 0;
    }

    ctx.restore();
  }
};
"""

# =========================================================================
# SHOT 14: The Headlights (MAP_ANIMATION, 7s)
# =========================================================================
s14_js = """
window.film = {
  frame(t) {
    const p = Math.min(t / 7.0, 1.0);
    ctx.fillStyle = '#0c0a09';
    ctx.fillRect(0, 0, W, H);

    // Parking Lot Blueprint Overview
    const carX = W * 0.5, carY = H * 0.72;

    // Sedan footprint
    ctx.fillStyle = '#292524';
    ctx.fillRect(carX - 120, carY - 50, 240, 100);
    ctx.strokeStyle = '#ea580c';
    ctx.lineWidth = 3;
    ctx.strokeRect(carX - 120, carY - 50, 240, 100);

    // Dual Headlight Beams illuminating Entrance Doors at t > 1.0
    if (t > 1.0) {
      const beamGrad = ctx.createLinearGradient(carX, carY, carX, 100);
      beamGrad.addColorStop(0, 'rgba(255, 255, 255, 0.75)');
      beamGrad.addColorStop(0.7, 'rgba(245, 158, 11, 0.25)');
      beamGrad.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = beamGrad;

      // Left beam
      ctx.beginPath(); ctx.moveTo(carX - 70, carY - 50); ctx.lineTo(100, 100); ctx.lineTo(W * 0.45, 100); ctx.fill();
      // Right beam
      ctx.beginPath(); ctx.moveTo(carX + 70, carY - 50); ctx.lineTo(W * 0.55, 100); ctx.lineTo(W - 100, 100); ctx.fill();
    }

    // Facility Entrance line at top
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 8;
    ctx.beginPath(); ctx.moveTo(200, 100); ctx.lineTo(W - 200, 100); ctx.stroke();

    ctx.fillStyle = '#ffffff';
    ctx.font = '800 24px "Inter", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('FACILITY MAIN ENTRANCE // FLOODED BY HEADLIGHT GLARE', W / 2, 60);
    ctx.font = '600 18px "Courier New", monospace';
    ctx.fillStyle = '#ea580c';
    ctx.fillText('WALT STATIONARY SURVEILLANCE // HOLDING POST UNTIL 07:00 AM', W / 2, H - 50);
  }
};
"""

shots_data = [
    (1, "Control Room Clock & Radio", "character_evolution", s1_js, "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop."),
    (2, "Marcus at the Monitors", "map_animation", s2_js, "Are you sure nobody else has a key to the East Wing?"),
    (3, "Sector 4 Glass Doors", "map_animation", s3_js, "I was standing ten feet from the double glass doors of Sector 4. Dust motes floating in the beam. Dead silent."),
    (4, "Narrator's Radio", "character_evolution", s4_js, "I pressed my mic button. 'Positive, man. All exits are deadbolted from the inside. Why?'"),
    (5, "The Chair Scrape", "map_animation", s5_js, "Over the radio, I heard Marcus’s chair scrape backward in the control room. When he spoke again, his voice was shaking."),
    (6, "Camera 4 POV (The Reveal)", "character_evolution", s6_js, "Because I’m looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face."),
    (7, "Facility Exterior", "map_animation", s7_js, "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023..."),
    (8, "Interior Montage", "map_animation", s8_js, "Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties."),
    (9, "The Routine", "map_animation", s9_js, "The pay was decent, and the job was simple: sit at the front desk from 10:00 PM to 6:00 AM, check the perimeter doors every two hours, and keep vandals out."),
    (10, "Morning Relief", "character_evolution", s10_js, "On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years."),
    (11, "The Refusal", "character_evolution", s11_js, "Instead, Walt stood on the concrete steps, took the keyring from my hand, and pulled the door shut from the outside."),
    (12, "Through the Glass", "map_animation", s12_js, "I stared at him through the glass. 'You're not coming in?' Walt glanced past my shoulder down the dimly lit lobby..."),
    (13, "Walt's Warning", "character_evolution", s13_js, "Walt didn't smile. He just looked at me and said, 'Do your rounds fast, keep your radio on, and if you ever hear footsteps on the fourth floor... don't go up to check.'"),
    (14, "The Headlights", "map_animation", s14_js, "Then he walked back to his sedan, turned on his headlights, and sat there watching the front doors.")
]

durations = [6.0, 5.0, 10.0, 7.0, 6.0, 11.0, 13.0, 12.0, 12.0, 13.0, 11.0, 12.0, 10.0, 7.0]

for (num, title, style, js, sub) in shots_data:
    content = make_shot_file(num, title, style, js, sub)
    path = f"{SHOTS_DIR}/shot{num}.html"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Wrote {path}")

# Build openfilm_nightguard_map/film.html
sections = []
current_t = 0.0
for i, dur in enumerate(durations):
    shot_num = i + 1
    sections.append(f'  <section>\n    <iframe src="shots/shot{shot_num}.html#t=0,{dur}" at="{current_t}"></iframe>\n  </section>')
    current_t += dur

sections.append('  <section>\n    <audio src="assets/audio/nightguard_deep_soundtrack.mp3" at="0"></audio>\n  </section>')

film_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>The Night Guard Who Never Checked Camera 4 (Map & Character Evolution Edition)</title>
</head>
<body>
{chr(10).join(sections)}
</body>
</html>
"""

with open("openfilm_nightguard_map/film.html", "w", encoding="utf-8") as f:
    f.write(film_html)
print("Wrote openfilm_nightguard_map/film.html successfully.")
