import os, shutil

def setup_4k_project():
    base = "openfilm_nightguard_part1_4k"
    img_dir = os.path.join(base, "assets", "images")
    audio_dir = os.path.join(base, "assets", "audio")
    shots_dir = os.path.join(base, "shots")

    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(shots_dir, exist_ok=True)

    # Copy 4K plates
    for i in range(1, 9):
        src = f"assets/part1_plates_4k/panel_{i}_4k.png"
        dst = os.path.join(img_dir, f"panel_{i}.png")
        shutil.copyfile(src, dst)
        print(f"Copied 4K plate {i} -> {dst}")

    # Copy soundtrack
    shutil.copyfile("assets/part1_audio/part1_soundtrack.mp3", os.path.join(audio_dir, "part1_soundtrack.mp3"))

    # 1. Shot 1: Clip 1A (0:00 - 0:10, 10s)
    shot1_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 1A: The 3:14 AM Question (4K)</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 3840px; height: 2160px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 3840px; height: 2160px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 160px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 8px solid #ea580c; padding: 32px 76px; border-radius: 8px; backdrop-filter: blur(20px); box-shadow: 0 32px 80px rgba(0,0,0,0.95); max-width: 2880px; }
    .subtitle-text { color: #f8fafc; font-size: 52px; font-weight: 500; letter-spacing: 1.2px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_1.png" alt="Panel 1" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
    const DURATION = 10.0;
    const bgImg = document.getElementById('bgImg');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        if (t < 5.5) {
          subText.textContent = "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.";
        } else {
          subText.textContent = 'MARCUS (Radio): "Are you sure nobody else has a key to the East Wing?"';
        }

        const progress = Math.max(0, Math.min(1, t / DURATION));
        ctx.save();

        const scale = 1.0 + progress * 0.06;
        const shakeX = Math.sin(t * 8) * 3.0;
        const shakeY = Math.cos(t * 10) * 2.4;
        ctx.translate(W / 2 + shakeX, H / 2 + shakeY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // 4K Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 8, 14, 0.4)');
        vig.addColorStop(1, 'rgba(0, 2, 6, 0.85)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // Volumetric dust motes
        for (let i = 0; i < 45; i++) {
          const px = ((i * 254.6 + t * 40) % (W * 0.5)) + W * 0.3;
          const py = ((i * 166.2 + Math.sin(t + i) * 40) % (H * 0.6)) + H * 0.2;
          const sz = 2.4 + (i % 3) * 1.5;
          ctx.fillStyle = 'rgba(240, 249, 255, 0.32)';
          ctx.beginPath();
          ctx.arc(px, py, sz, 0, Math.PI * 2);
          ctx.fill();
        }

        // 4K CCTV OSD
        ctx.fillStyle = 'rgba(241, 245, 249, 0.85)';
        ctx.font = '600 44px "Courier New", monospace';
        ctx.fillText('CAM-04', W - 360, 160);

        const recBlink = (Math.floor(t * 2) % 2 === 0);
        ctx.fillStyle = recBlink ? '#ef4444' : 'rgba(239, 68, 68, 0.2)';
        ctx.beginPath();
        ctx.arc(200, 144, 16, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = 'rgba(241, 245, 249, 0.9)';
        ctx.fillText('REC', 240, 160);

        // 4K 35mm grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 240; i++) {
          const gx = (Math.sin(t * 40 + i * 17) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 30 + i * 31) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 3, 3);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot1.html"), "w", encoding="utf-8") as f:
        f.write(shot1_html)

    # 2. Shot 2: Clip 1B (0:10 - 0:22, 12s)
    shot2_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 1B: Empty Beyond the Glass (4K)</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 3840px; height: 2160px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 3840px; height: 2160px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 160px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 8px solid #ea580c; padding: 32px 76px; border-radius: 8px; backdrop-filter: blur(20px); box-shadow: 0 32px 80px rgba(0,0,0,0.95); max-width: 2880px; }
    .subtitle-text { color: #f8fafc; font-size: 52px; font-weight: 500; letter-spacing: 1.2px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_2.png" alt="Panel 2" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">I was standing ten feet from the double glass doors of Sector 4, shining a thousand-lumen flashlight straight through the pane...</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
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

        const scale = 1.0 + progress * 0.08;
        ctx.translate(W / 2, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // 4K Volumetric motes
        for (let i = 0; i < 55; i++) {
          const px = ((i * 219.4 + t * 50) % (W * 0.6)) + W * 0.2;
          const py = ((i * 142.6 + Math.sin(t * 1.5 + i) * 50) % (H * 0.7)) + H * 0.15;
          const sz = 2.0 + (i % 4) * 1.5;
          ctx.fillStyle = 'rgba(240, 249, 255, 0.35)';
          ctx.beginPath();
          ctx.arc(px, py, sz, 0, Math.PI * 2);
          ctx.fill();
        }

        // 4K Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 4, 10, 0.45)');
        vig.addColorStop(1, 'rgba(0, 1, 4, 0.9)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // 4K grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 240; i++) {
          const gx = (Math.sin(t * 45 + i * 19) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 35 + i * 29) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 3, 3);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot2.html"), "w", encoding="utf-8") as f:
        f.write(shot2_html)

    # 3. Shot 3: Clip 1C (0:22 - 0:34, 12s)
    shot3_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 1C: Chair Scrape in the Control Room (4K)</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 3840px; height: 2160px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 3840px; height: 2160px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 160px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 8px solid #ea580c; padding: 32px 76px; border-radius: 8px; backdrop-filter: blur(20px); box-shadow: 0 32px 80px rgba(0,0,0,0.95); max-width: 2880px; }
    .subtitle-text { color: #f8fafc; font-size: 52px; font-weight: 500; letter-spacing: 1.2px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_3.png" alt="Panel 3" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div class="subtitle-text">Over the radio, I heard Marcus’s chair scrape backward in the control room. When he spoke again, his voice was shaking.</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
    const DURATION = 12.0;
    const bgImg = document.getElementById('bgImg');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.max(0, Math.min(1, t / DURATION));
        ctx.save();

        let joltX = 0, joltY = 0;
        if (t >= 0.1 && t <= 1.4) {
          const j_t = t - 0.1;
          joltX = (Math.sin(j_t * 28) + Math.cos(j_t * 36)) * 8.0 * Math.exp(-j_t * 2);
          joltY = (Math.cos(j_t * 32)) * 6.0 * Math.exp(-j_t * 2);
        }

        const scale = 1.0 + progress * 0.07;
        ctx.translate(W / 2 + joltX, H / 2 + joltY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // 4K CRT glare
        const glow = ctx.createRadialGradient(W * 0.45, H * 0.4, 160, W * 0.45, H * 0.4, 1200);
        glow.addColorStop(0, 'rgba(34, 197, 94, 0.09)');
        glow.addColorStop(0.5, 'rgba(6, 182, 212, 0.06)');
        glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, W, H);

        // 4K Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 6, 12, 0.45)');
        vig.addColorStop(1, 'rgba(0, 2, 5, 0.88)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // 4K grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 240; i++) {
          const gx = (Math.sin(t * 40 + i * 23) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 35 + i * 19) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 3, 3);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot3.html"), "w", encoding="utf-8") as f:
        f.write(shot3_html)

    # 4. Shot 4: Clip 1D (0:34 - 0:45, 11s)
    shot4_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 1D: The Cold Open Reveal (4K)</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 3840px; height: 2160px; overflow: hidden; background: #000; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 3840px; height: 2160px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 160px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.92); border-left: 8px solid #ef4444; padding: 32px 76px; border-radius: 8px; backdrop-filter: blur(20px); box-shadow: 0 32px 80px rgba(0,0,0,0.95); max-width: 2880px; }
    .subtitle-text { color: #f8fafc; font-size: 52px; font-weight: 500; letter-spacing: 1.2px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="bgImg" class="hidden-img" src="../assets/images/panel_4.png" alt="Panel 4" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div id="subOverlay" class="subtitle-overlay">
    <div class="subtitle-box">
      <div class="subtitle-text">MARCUS (Radio): "Because I’m looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face."</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
    const DURATION = 11.0;
    const bgImg = document.getElementById('bgImg');
    const subOverlay = document.getElementById('subOverlay');

    window.film = {
      frame(t) {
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
        const jitterX = (Math.random() - 0.5) * 3.6;
        const jitterY = (Math.random() - 0.5) * 3.6;
        const scale = 1.02;
        ctx.translate(W / 2 + jitterX, H / 2 + jitterY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (bgImg && bgImg.complete) {
          ctx.drawImage(bgImg, 0, 0, W, H);
        }
        ctx.restore();

        // 4K Raster Scanlines
        ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
        for (let y = 0; y < H; y += 8) {
          ctx.fillRect(0, y, W, 3.6);
        }

        // 4K Glitch tearing
        if (t > 5.0 && ((Math.sin(t * 22) > 0.85) || (Math.cos(t * 31) > 0.9))) {
          const gy = (Math.sin(t * 47) * 0.5 + 0.5) * H;
          ctx.fillStyle = 'rgba(255, 255, 255, 0.22)';
          ctx.fillRect(0, gy, W, 12);
        }

        // 4K CCTV OSD
        ctx.fillStyle = 'rgba(241, 245, 249, 0.85)';
        ctx.font = '600 44px "Courier New", monospace';
        ctx.fillText('CAM-04', W - 360, 160);

        const recBlink = (Math.floor(t * 2) % 2 === 0);
        ctx.fillStyle = recBlink ? '#ef4444' : 'rgba(239, 68, 68, 0.2)';
        ctx.beginPath();
        ctx.arc(200, 144, 16, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = 'rgba(241, 245, 249, 0.9)';
        ctx.fillText('REC', 240, 160);

        const sec = Math.floor(t + 2);
        const secStr = sec < 10 ? '0' + sec : '' + sec;
        ctx.fillText('03:14:' + secStr + ' AM', W - 640, H - 140);

        // 4K Vignette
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
    shot5_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 1E: The Decommissioned Facility (4K)</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 3840px; height: 2160px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 3840px; height: 2160px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 160px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.88); border-left: 8px solid #ea580c; padding: 32px 76px; border-radius: 8px; backdrop-filter: blur(20px); box-shadow: 0 32px 80px rgba(0,0,0,0.95); max-width: 2880px; }
    .subtitle-text { color: #f8fafc; font-size: 52px; font-weight: 500; letter-spacing: 1.2px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="img5" class="hidden-img" src="../assets/images/panel_5.png" alt="Panel 5" />
  <img id="img6" class="hidden-img" src="../assets/images/panel_6.png" alt="Panel 6" />
  <img id="img7" class="hidden-img" src="../assets/images/panel_7.png" alt="Panel 7" />
  <img id="img8" class="hidden-img" src="../assets/images/panel_8.png" alt="Panel 8" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">Before we get to what happened next, you need to understand how this building worked...</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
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

        if (t < 5.0) {
          subText.textContent = "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023, I took a temporary night-shift security contract at a decommissioned medical records and logistics facility outside town.";
        } else if (t < 9.0) {
          subText.textContent = "Four floors of concrete corridors, rows of steel filing cabinets...";
        } else if (t < 12.0) {
          subText.textContent = "...sit at the front desk from 10:00 PM to 6:00 AM...";
        } else {
          subText.textContent = "...check the perimeter doors every two hours, and keep vandals out.";
        }

        let activeImg = img5;
        let pStart = 0.0, pDur = 5.0;
        let moveType = 'drone_pan';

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
          panX = (localProg - 0.5) * 80;
        } else if (moveType === 'tracking_push') {
          scale = 1.0 + localProg * 0.08;
        } else if (moveType === 'desk_pan') {
          scale = 1.04;
          panX = (0.5 - localProg) * 50;
        } else if (moveType === 'bay_tilt') {
          scale = 1.06;
          panY = (localProg - 0.5) * 70;
        }

        ctx.translate(W / 2 + panX, H / 2 + panY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (activeImg && activeImg.complete) {
          ctx.drawImage(activeImg, 0, 0, W, H);
        }
        ctx.restore();

        // 4K Crossfade dissolve
        const cutPoints = [5.0, 9.0, 12.0];
        for (const cp of cutPoints) {
          if (t >= cp && t <= cp + 0.35) {
            const alpha = 1.0 - (t - cp) / 0.35;
            ctx.fillStyle = 'rgba(0, 0, 0, ' + (alpha * 0.85) + ')';
            ctx.fillRect(0, 0, W, H);
          }
        }

        // 4K Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 6, 12, 0.45)');
        vig.addColorStop(1, 'rgba(0, 2, 5, 0.88)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // 4K grain
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 240; i++) {
          const gx = (Math.sin(t * 35 + i * 29) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 25 + i * 41) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 3, 3);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot5.html"), "w", encoding="utf-8") as f:
        f.write(shot5_html)

    # Master film.html (4K)
    film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>The Night Guard Who Never Checked Camera 4 (Part 1 - 4K Edition)</title>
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
    print("4K Project scaffolded successfully!")

if __name__ == "__main__":
    setup_4k_project()
