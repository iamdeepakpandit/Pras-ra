import os
import shutil

BASE = "openfilm_blackhole"
SHOTS_DIR = os.path.join(BASE, "shots")
FRAMES_DST = os.path.join(BASE, "assets", "falling_frames")
os.makedirs(FRAMES_DST, exist_ok=True)

# Copy falling frames (frame_0001.jpg .. frame_0240.jpg)
src_frames_dir = "assets/blackhole/falling_frames"
files = [f for f in os.listdir(src_frames_dir) if f.endswith(".jpg")]
for f in files:
    shutil.copyfile(os.path.join(src_frames_dir, f), os.path.join(FRAMES_DST, f))
print(f"Copied {len(files)} photorealistic falling frames to {FRAMES_DST}")

def write_shot_file(shot_num, duration, title, start_frame_idx, end_frame_idx, hud_title, hud_sub, custom_overlay_js, accent_col="#f59e0b", zoom_mode="fit"):
    # Generate frame image elements so browser preloads them
    img_tags = []
    for idx in range(start_frame_idx, end_frame_idx + 1):
        f_name = f"frame_{idx:04d}.jpg"
        img_tags.append(f'<img id="f_{idx}" class="hidden-img" src="../assets/falling_frames/{f_name}" alt="{idx}" />')
    img_html = "\n  ".join(img_tags)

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
      background: #000000;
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
  {img_html}
  <canvas id="c" width="1080" height="1920"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1080, H = 1920;
    const DURATION = {duration:.2f};
    const START_F = {start_frame_idx};
    const END_F = {end_frame_idx};
    const TOTAL_F = END_F - START_F + 1;
    const ZOOM_MODE = "{zoom_mode}";

    function drawCartoonHUD(text, subtext, x, y, accentColor) {{
      ctx.save();
      ctx.translate(x, y);

      const pillW = 720, pillH = 130;
      ctx.fillStyle = 'rgba(10, 15, 30, 0.88)';
      ctx.strokeStyle = accentColor || '{accent_col}';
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
        ctx.fillStyle = accentColor || '{accent_col}';
        ctx.font = 'bold 24px sans-serif';
        ctx.fillText(subtext, 0, 38);
      }}

      ctx.restore();
    }}

    window.film = {{
      frame(t) {{
        ctx.clearRect(0, 0, W, H);
        ctx.fillStyle = '#000000';
        ctx.fillRect(0, 0, W, H);

        // Determine current frame index smoothly
        const progress = Math.min(0.999, Math.max(0, t / DURATION));
        const frameOffset = Math.floor(progress * TOTAL_F);
        const curFrameNum = START_F + frameOffset;

        const imgEl = document.getElementById('f_' + curFrameNum);
        if (imgEl && imgEl.complete && imgEl.naturalWidth > 0) {{
          ctx.save();
          if (ZOOM_MODE === "crop") {{
            // Center crop zoom (focusing closely on the falling astronaut)
            const srcAspect = 1280 / 720;
            const destAspect = W / H;
            // Crop central 500x720 window
            const cropW = 600;
            const cropH = 720;
            const cropX = (1280 - cropW) / 2;
            const cropY = 0;
            ctx.drawImage(imgEl, cropX, cropY, cropW, cropH, 0, 0, W, H);
          }} else {{
            // Full width fit: 1080 width x 608 height, centered at y = 656
            const fitW = 1080;
            const fitH = 608;
            const fitY = 656;
            ctx.drawImage(imgEl, 0, fitY, fitW, fitH);

            // Add deep space starfield top and bottom for vertical immersion
            ctx.fillStyle = 'rgba(255, 255, 255, 0.7)';
            // Stars top
            for (let i = 0; i < 40; i++) {{
              const sx = (i * 97) % W;
              const sy = (i * 43) % fitY;
              ctx.fillRect(sx, sy, 2, 2);
            }}
            // Stars bottom
            for (let i = 0; i < 40; i++) {{
              const sx = (i * 83) % W;
              const sy = fitY + fitH + ((i * 53) % (H - fitY - fitH));
              ctx.fillRect(sx, sy, 2, 2);
            }}
          }}
          ctx.restore();
        }}

        // Custom shot overlays & telemetry HUD
        {custom_overlay_js}

        // Master Top Banner
        drawCartoonHUD("{hud_title}", "{hud_sub}", W / 2, 220, "{accent_col}");
      }}
    }};
  </script>
</body>
</html>"""
    path = os.path.join(SHOTS_DIR, f"shot{shot_num}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Written shot {shot_num}: {path}")

# ================= SHOT 1: Approach & Orbit (Frames 1 - 50) =================
s1_overlay = """
        // Subtle accretion glow
        ctx.save();
        ctx.fillStyle = 'rgba(245, 158, 11, 0.08)';
        ctx.beginPath();
        ctx.arc(W / 2, 960, 480, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
"""
write_shot_file(
    shot_num=1,
    duration=9.0,
    title="Shot 1: Black Hole Approach",
    start_frame_idx=1,
    end_frame_idx=50,
    hud_title="FALLING INTO A BLACK HOLE",
    hud_sub="GRAVITATIONAL LENSING & WARPED LIGHT",
    custom_overlay_js=s1_overlay,
    accent_col="#f59e0b",
    zoom_mode="fit"
)

# ================= SHOT 2: Time Dilation Close-Up (Frames 51 - 105) =================
s2_overlay = """
        // Gravitational Time Dilation HUD Display
        ctx.save();
        const hudY = 1520;
        ctx.fillStyle = 'rgba(10, 15, 30, 0.92)';
        ctx.strokeStyle = '#ef4444';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(W / 2 - 340, hudY, 680, 200, 24);
        ctx.fill();
        ctx.stroke();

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
        ctx.fillText(`ASTRONAUT TIME: +${shipSeconds} SECONDS`, W / 2, hudY + 140);

        ctx.fillStyle = '#22c55e';
        ctx.font = 'bold 24px monospace';
        ctx.fillText(`♥ ASTRONAUT TELEMETRY: NORMAL`, W / 2, hudY + 180);
        ctx.restore();
"""
write_shot_file(
    shot_num=2,
    duration=10.0,
    title="Shot 2: Gravitational Time Dilation",
    start_frame_idx=51,
    end_frame_idx=105,
    hud_title="TIME WARPS TO A FREEZE!",
    hud_sub="TO OUTSIDERS, YOU NEVER CROSS THE HORIZON",
    custom_overlay_js=s2_overlay,
    accent_col="#ef4444",
    zoom_mode="crop"
)

# ================= SHOT 3: Event Horizon Crossing (Frames 106 - 160) =================
s3_overlay = """
        // Event Horizon HUD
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
"""
write_shot_file(
    shot_num=3,
    duration=10.0,
    title="Shot 3: Event Horizon Crossing",
    start_frame_idx=106,
    end_frame_idx=160,
    hud_title="CROSSING THE EVENT HORIZON",
    hud_sub="THE ABSOLUTE POINT OF NO RETURN",
    custom_overlay_js=s3_overlay,
    accent_col="#38bdf8",
    zoom_mode="fit"
)

# ================= SHOT 4: Spaghettification & Tidal Forces (Frames 161 - 215) =================
s4_overlay = """
        // Tidal force lines
        ctx.save();
        ctx.strokeStyle = 'rgba(239, 68, 68, 0.6)';
        ctx.lineWidth = 3;
        ctx.setLineDash([12, 10]);
        for (let xOff of [-220, -110, 110, 220]) {
          ctx.beginPath();
          ctx.moveTo(W / 2 + xOff, 400);
          ctx.lineTo(W / 2 + xOff * 0.4, 1400);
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
"""
write_shot_file(
    shot_num=4,
    duration=10.0,
    title="Shot 4: Spaghettification",
    start_frame_idx=161,
    end_frame_idx=215,
    hud_title="SPAGHETTIFICATION!",
    hud_sub="GRAVITY STRETCHES MATTER INTO STRINGS",
    custom_overlay_js=s4_overlay,
    accent_col="#ef4444",
    zoom_mode="crop"
)

# ================= SHOT 5: The Singularity (Frames 200 - 240 + portal collapse) =================
s5_overlay = """
        // Singularity Hyperspace Rings
        ctx.save();
        ctx.translate(W / 2, 960);
        ctx.rotate(t * 0.5);

        for (let i = 0; i < 8; i++) {
          ctx.save();
          ctx.rotate((i * Math.PI) / 4);
          ctx.strokeStyle = 'rgba(147, 197, 253, 0.45)';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.ellipse(0, 0, 340, 120, 0, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }
        ctx.restore();

        // Pulsating singularity core
        const pulse = 1.0 + 0.3 * Math.sin(t * 12);
        ctx.save();
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = '#60a5fa';
        ctx.shadowBlur = 50;
        ctx.beginPath();
        ctx.arc(W / 2, 960, 28 * pulse, 0, Math.PI * 2);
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
"""
write_shot_file(
    shot_num=5,
    duration=9.0,
    title="Shot 5: The Singularity",
    start_frame_idx=200,
    end_frame_idx=240,
    hud_title="THE CENTRAL SINGULARITY ✦",
    hud_sub="WHERE KNOWN PHYSICS ENDS",
    custom_overlay_js=s5_overlay,
    accent_col="#818cf8",
    zoom_mode="fit"
)

print("Seamless falling astronaut project built successfully!")
