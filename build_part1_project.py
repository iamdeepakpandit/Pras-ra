import os, shutil

def setup_project():
    base = "openfilm_nightguard_part1"
    img_dir = os.path.join(base, "assets", "images")
    audio_dir = os.path.join(base, "assets", "audio")
    shots_dir = os.path.join(base, "shots")

    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(shots_dir, exist_ok=True)

    # Copy the 8 upscaled plates from the new storyboard
    for i in range(1, 9):
        src = f"assets/part1_plates/panel_{i}_1080p.png"
        dst = os.path.join(img_dir, f"panel_{i}.png")
        shutil.copyfile(src, dst)
        print(f"Copied plate {i} -> {dst}")

    # Copy master soundtrack
    shutil.copyfile("assets/part1_audio/part1_soundtrack.mp3", os.path.join(audio_dir, "part1_soundtrack.mp3"))
    print("Copied soundtrack!")

    # 1. Shot 1: Clip 1A (0:00 - 0:10, 10s)
    # Storyboard: Panel 1/8 (INT. SECTOR 4 HALLWAY - NIGHT - HIGH ANGLE)
    shot1_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Clip 1A: The 3:14 AM Question</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 1920px; height: 1080px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 1920px; height: 1080px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 80px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 4px solid #ea580c; padding: 16px 38px; border-radius: 4px; backdrop-filter: blur(10px); box-shadow: 0 16px 40px rgba(0,0,0,0.9); max-width: 1440px; }
    .subtitle-text { color: #f8fafc; font-size: 26px; font-weight: 500; letter-spacing: 0.6px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_1.png" alt="Panel 1" />
  <canvas id="c" width="1920" height="1080"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;
    const DURATION = 10.0;
    const bgImg = document.getElementById('bgImg');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        // Subtitle switch
        if (t < 5.5) {
          subText.textContent = "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.";
        } else {
          subText.textContent = 'MARCUS (Radio): "Are you sure nobody else has a key to the East Wing?"';
        }

        const progress = Math.max(0, Math.min(1, t / DURATION));
        ctx.save();

        // Slow camera push-in with subtle handheld breath
        const scale = 1.0 + progress * 0.06;
        const shakeX = Math.sin(t * 8) * 1.5;
        const shakeY = Math.cos(t * 10) * 1.2;
        ctx.translate(W / 2 + shakeX, H / 2 + shakeY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // Cold teal chiaroscuro vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 8, 14, 0.4)');
        vig.addColorStop(1, 'rgba(0, 2, 6, 0.85)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // Volumetric dust motes floating in flashlight beam
        for (let i = 0; i < 35; i++) {
          const px = ((i * 127.3 + t * 20) % (W * 0.5)) + W * 0.3;
          const py = ((i * 83.1 + Math.sin(t + i) * 20) % (H * 0.6)) + H * 0.2;
          const sz = 1.2 + (i % 3) * 0.7;
          ctx.fillStyle = 'rgba(240, 249, 255, 0.3)';
          ctx.beginPath();
          ctx.arc(px, py, sz, 0, Math.PI * 2);
          ctx.fill();
        }

        // CCTV OSD Overlay
        ctx.fillStyle = 'rgba(241, 245, 249, 0.85)';
        ctx.font = '600 22px "Courier New", monospace';
        ctx.fillText('CAM-04', W - 180, 80);

        const recBlink = (Math.floor(t * 2) % 2 === 0);
        ctx.fillStyle = recBlink ? '#ef4444' : 'rgba(239, 68, 68, 0.2)';
        ctx.beginPath();
        ctx.arc(100, 72, 8, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = 'rgba(241, 245, 249, 0.9)';
        ctx.fillText('REC', 120, 80);

        // Subtle 35mm grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 180; i++) {
          const gx = (Math.sin(t * 40 + i * 17) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 30 + i * 31) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 2, 2);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot1.html"), "w", encoding="utf-8") as f:
        f.write(shot1_html)

    # 2. Shot 2: Clip 1B (0:10 - 0:22, 12s)
    # Storyboard: Panel 2/8 (INT. EAST WING GLASS DOORS - POV CLOSE-UP)
    shot2_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Clip 1B: Empty Beyond the Glass</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 1920px; height: 1080px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 1920px; height: 1080px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 80px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 4px solid #ea580c; padding: 16px 38px; border-radius: 4px; backdrop-filter: blur(10px); box-shadow: 0 16px 40px rgba(0,0,0,0.9); max-width: 1440px; }
    .subtitle-text { color: #f8fafc; font-size: 26px; font-weight: 500; letter-spacing: 0.6px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_2.png" alt="Panel 2" />
  <canvas id="c" width="1920" height="1080"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">I was standing ten feet from the double glass doors of Sector 4, shining a thousand-lumen flashlight straight through the pane...</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;
    const DURATION = 12.0;
    const bgImg = document.getElementById('bgImg');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        if (t < 8.5) {
          subText.textContent = "I was standing ten feet from the double glass doors of Sector 4, shining a thousand-lumen flashlight straight through the pane. The hallway on the other side was completely empty. Dust motes floating in the beam. Dead silent. I pressed my mic button.";
        } else {
          subText.textContent = 'NARRATOR (Into Mic): "Positive, man. All exits are deadbolted from the inside. Why?"';
        }

        const progress = Math.max(0, Math.min(1, t / DURATION));
        ctx.save();

        // Slow creeping push-in toward the glass doors
        const scale = 1.0 + progress * 0.08;
        ctx.translate(W / 2, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // Volumetric flashlight light cone & floating dust motes
        for (let i = 0; i < 45; i++) {
          const px = ((i * 109.7 + t * 25) % (W * 0.6)) + W * 0.2;
          const py = ((i * 71.3 + Math.sin(t * 1.5 + i) * 25) % (H * 0.7)) + H * 0.15;
          const sz = 1.0 + (i % 4) * 0.8;
          ctx.fillStyle = 'rgba(240, 249, 255, 0.35)';
          ctx.beginPath();
          ctx.arc(px, py, sz, 0, Math.PI * 2);
          ctx.fill();
        }

        // Heavy chiaroscuro vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 4, 10, 0.45)');
        vig.addColorStop(1, 'rgba(0, 1, 4, 0.9)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // 35mm grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 180; i++) {
          const gx = (Math.sin(t * 45 + i * 19) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 35 + i * 29) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 2, 2);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot2.html"), "w", encoding="utf-8") as f:
        f.write(shot2_html)

    # 3. Shot 3: Clip 1C (0:22 - 0:34, 12s)
    # Storyboard: Panel 3/8 (INT. CONTROL ROOM - HIGH ANGLE ZOOM IN)
    shot3_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Clip 1C: Chair Scrape in the Control Room</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 1920px; height: 1080px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 1920px; height: 1080px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 80px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 4px solid #ea580c; padding: 16px 38px; border-radius: 4px; backdrop-filter: blur(10px); box-shadow: 0 16px 40px rgba(0,0,0,0.9); max-width: 1440px; }
    .subtitle-text { color: #f8fafc; font-size: 26px; font-weight: 500; letter-spacing: 0.6px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_3.png" alt="Panel 3" />
  <canvas id="c" width="1920" height="1080"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div class="subtitle-text">Over the radio, I heard Marcus’s chair scrape backward in the control room. When he spoke again, his voice was shaking.</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;
    const DURATION = 12.0;
    const bgImg = document.getElementById('bgImg');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.max(0, Math.min(1, t / DURATION));
        ctx.save();

        // Camera push-in + jolt at chair scrape (t ~ 0.2 to 1.5)
        let joltX = 0, joltY = 0;
        if (t >= 0.1 && t <= 1.4) {
          const j_t = t - 0.1;
          joltX = (Math.sin(j_t * 28) + Math.cos(j_t * 36)) * 4.0 * Math.exp(-j_t * 2);
          joltY = (Math.cos(j_t * 32)) * 3.0 * Math.exp(-j_t * 2);
        }

        const scale = 1.0 + progress * 0.07;
        ctx.translate(W / 2 + joltX, H / 2 + joltY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // Cold cyan & green CRT monitor glare overlay
        const glow = ctx.createRadialGradient(W * 0.45, H * 0.4, 80, W * 0.45, H * 0.4, 600);
        glow.addColorStop(0, 'rgba(34, 197, 94, 0.09)');
        glow.addColorStop(0.5, 'rgba(6, 182, 212, 0.06)');
        glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, W, H);

        // Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 6, 12, 0.45)');
        vig.addColorStop(1, 'rgba(0, 2, 5, 0.88)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // 35mm grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 180; i++) {
          const gx = (Math.sin(t * 40 + i * 23) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 35 + i * 19) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 2, 2);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot3.html"), "w", encoding="utf-8") as f:
        f.write(shot3_html)

    # 4. Shot 4: Clip 1D (0:34 - 0:45, 11s)
    # Storyboard: Panel 4/8 (INT. CONTROL ROOM - MONITOR POV - The Climax Reveal!)
    shot4_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Clip 1D: The Cold Open Reveal</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 1920px; height: 1080px; overflow: hidden; background: #000; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 1920px; height: 1080px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 80px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.92); border-left: 4px solid #ef4444; padding: 16px 38px; border-radius: 4px; backdrop-filter: blur(10px); box-shadow: 0 16px 40px rgba(0,0,0,0.95); max-width: 1440px; }
    .subtitle-text { color: #f8fafc; font-size: 26px; font-weight: 500; letter-spacing: 0.6px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_4.png" alt="Panel 4" />
  <canvas id="c" width="1920" height="1080"></canvas>
  <div id="subOverlay" class="subtitle-overlay">
    <div class="subtitle-box">
      <div class="subtitle-text">MARCUS (Radio): "Because I’m looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face."</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;
    const DURATION = 11.0;
    const bgImg = document.getElementById('bgImg');
    const subOverlay = document.getElementById('subOverlay');

    window.film = {
      frame(t) {
        // Sudden cut to black for final 1.5 seconds of dead silence (t >= 9.5)
        if (t >= 9.5) {
          ctx.fillStyle = '#000000';
          ctx.fillRect(0, 0, W, H);
          subOverlay.style.display = 'none';
          return;
        }

        subOverlay.style.display = 'flex';
        ctx.fillStyle = '#020202';
        ctx.fillRect(0, 0, W, H);

        ctx.save();
        // Subtle CCTV monitor jitter
        const jitterX = (Math.random() - 0.5) * 1.8;
        const jitterY = (Math.random() - 0.5) * 1.8;
        const scale = 1.02;
        ctx.translate(W / 2 + jitterX, H / 2 + jitterY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // Authentic CRT Raster Scanlines
        ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
        for (let y = 0; y < H; y += 4) {
          ctx.fillRect(0, y, W, 1.8);
        }

        // Glitch bar tears on high tension (t > 5.0)
        if (t > 5.0 && ((Math.sin(t * 22) > 0.85) || (Math.cos(t * 31) > 0.9))) {
          const gy = (Math.sin(t * 47) * 0.5 + 0.5) * H;
          ctx.fillStyle = 'rgba(255, 255, 255, 0.22)';
          ctx.fillRect(0, gy, W, 6);
        }

        // CCTV OSD Overlay
        ctx.fillStyle = 'rgba(241, 245, 249, 0.85)';
        ctx.font = '600 22px "Courier New", monospace';
        ctx.fillText('CAM-04', W - 180, 80);

        const recBlink = (Math.floor(t * 2) % 2 === 0);
        ctx.fillStyle = recBlink ? '#ef4444' : 'rgba(239, 68, 68, 0.2)';
        ctx.beginPath();
        ctx.arc(100, 72, 8, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = 'rgba(241, 245, 249, 0.9)';
        ctx.fillText('REC', 120, 80);

        // Timecode: 03:14:02 AM
        const sec = Math.floor(t + 2);
        const secStr = sec < 10 ? '0' + sec : '' + sec;
        ctx.fillText('03:14:' + secStr + ' AM', W - 320, H - 70);

        // Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(0, 0, 0, 0.4)');
        vig.addColorStop(1, 'rgba(0, 0, 0, 0.85)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot4.html"), "w", encoding="utf-8") as f:
        f.write(shot4_html)

    # 5. Shot 5: Clip 1E (0:45 - 1:00, 15s)
    # Storyboard: Transitions through Panel 5/8 (0:45-0:50), Panel 6/8 (0:50-0:54), Panel 7/8 (0:54-0:57), Panel 8/8 (0:57-1:00)
    shot5_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Clip 1E: The Decommissioned Facility</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 1920px; height: 1080px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 1920px; height: 1080px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 80px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 4px solid #ea580c; padding: 16px 38px; border-radius: 4px; backdrop-filter: blur(10px); box-shadow: 0 16px 40px rgba(0,0,0,0.9); max-width: 1440px; }
    .subtitle-text { color: #f8fafc; font-size: 26px; font-weight: 500; letter-spacing: 0.6px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="img5" class="hidden-img" src="../assets/images/panel_5.png" alt="Panel 5" />
  <img id="img6" class="hidden-img" src="../assets/images/panel_6.png" alt="Panel 6" />
  <img id="img7" class="hidden-img" src="../assets/images/panel_7.png" alt="Panel 7" />
  <img id="img8" class="hidden-img" src="../assets/images/panel_8.png" alt="Panel 8" />
  <canvas id="c" width="1920" height="1080"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">Before we get to what happened next, you need to understand how this building worked...</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;
    const DURATION = 15.0;
    const img5 = document.getElementById('img5');
    const img6 = document.getElementById('img6');
    const img7 = document.getElementById('img7');
    const img8 = document.getElementById('img8');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        // Subtitle text transitions
        if (t < 5.0) {
          subText.textContent = "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023, I took a temporary night-shift security contract at a decommissioned medical records and logistics facility outside town.";
        } else if (t < 9.0) {
          subText.textContent = "Four floors of concrete corridors, rows of steel filing cabinets...";
        } else if (t < 12.0) {
          subText.textContent = "...sit at the front desk from 10:00 PM to 6:00 AM...";
        } else {
          subText.textContent = "...check the perimeter doors every two hours, and keep vandals out.";
        }

        // Active panel selection based on time in Clip 1E:
        // 0.0 - 5.0 (t=0..5): Panel 5 (Exterior brutalist building, drone pan)
        // 5.0 - 9.0 (t=5..9): Panel 6 (Corridors & filing cabinets, tracking push)
        // 9.0 - 12.0 (t=9..12): Panel 7 (Front desk & logbook, subtle pan)
        // 12.0 - 15.0 (t=12..15): Panel 8 (Cavernous loading bay, tilt up)

        let activeImg = img5;
        let pStart = 0.0, pDur = 5.0;
        let moveType = 'pan';

        if (t < 5.0) {
          activeImg = img5; pStart = 0.0; pDur = 5.0; moveType = 'drone_pan';
        } else if (t < 9.0) {
          activeImg = img6; pStart = 5.0; pDur = 4.0; moveType = 'tracking_push';
        } else if (t < 12.0) {
          activeImg = img7; pStart = 9.0; pDur = 3.0; moveType = 'desk_pan';
        } else {
          activeImg = img8; pStart = 12.0; pDur = 3.0; moveType = 'bay_tilt';
        }

        const localProg = (t - pStart) / pDur;
        ctx.save();

        let scale = 1.0;
        let panX = 0, panY = 0;

        if (moveType === 'drone_pan') {
          scale = 1.05;
          panX = (localProg - 0.5) * 40;
        } else if (moveType === 'tracking_push') {
          scale = 1.0 + localProg * 0.08;
        } else if (moveType === 'desk_pan') {
          scale = 1.04;
          panX = (0.5 - localProg) * 25;
        } else if (moveType === 'bay_tilt') {
          scale = 1.06;
          panY = (localProg - 0.5) * 35;
        }

        ctx.translate(W / 2 + panX, H / 2 + panY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (activeImg && activeImg.complete) {
          ctx.drawImage(activeImg, 0, 0, W, H);
        }
        ctx.restore();

        // Dissolve crossfade between cuts (0.35s fade)
        const cutPoints = [5.0, 9.0, 12.0];
        for (const cp of cutPoints) {
          if (t >= cp && t <= cp + 0.35) {
            const alpha = 1.0 - (t - cp) / 0.35;
            ctx.fillStyle = 'rgba(0, 0, 0, ' + (alpha * 0.85) + ')';
            ctx.fillRect(0, 0, W, H);
          }
        }

        // Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 6, 12, 0.45)');
        vig.addColorStop(1, 'rgba(0, 2, 5, 0.88)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // 35mm grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 180; i++) {
          const gx = (Math.sin(t * 35 + i * 29) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 25 + i * 41) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 2, 2);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot5.html"), "w", encoding="utf-8") as f:
        f.write(shot5_html)

    # Master film.html
    film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>The Night Guard Who Never Checked Camera 4 (Part 1 - 0:00-1:00)</title>
</head>
<body>
  <section>
    <iframe src="shots/shot1.html#t=0,10.0" at="0.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot2.html#t=0,12.0" at="10.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot3.html#t=0,12.0" at="22.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot4.html#t=0,11.0" at="34.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot5.html#t=0,15.0" at="45.0"></iframe>
  </section>
  <section>
    <audio src="assets/audio/part1_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""
    with open(os.path.join(base, "film.html"), "w", encoding="utf-8") as f:
        f.write(film_html)
    print("Project scaffolded successfully!")

if __name__ == "__main__":
    setup_project()
