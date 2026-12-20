import os, shutil

def setup_part2_4k_project():
    base = "openfilm_nightguard_part2_4k"
    img_dir = os.path.join(base, "assets", "images")
    audio_dir = os.path.join(base, "assets", "audio")
    shots_dir = os.path.join(base, "shots")

    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(shots_dir, exist_ok=True)

    # Copy the 8 4K plates
    for i in range(1, 9):
        src = f"assets/part2_plates_4k/panel_{i}_4k.png"
        dst = os.path.join(img_dir, f"panel_{i}.png")
        if os.path.exists(src):
            shutil.copyfile(src, dst)
            print(f"Copied plate {i} -> {dst}")

    # Copy soundtrack if ready
    soundtrack_src = "assets/part2_audio/part2_soundtrack.mp3"
    if os.path.exists(soundtrack_src):
        shutil.copyfile(soundtrack_src, os.path.join(audio_dir, "part2_soundtrack.mp3"))
        print("Copied part2 soundtrack!")

    # 1. Shot 1: Clip 2A (0:00 - 0:18, 18s) - Panels 1 & 2
    shot1_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 2A: Inside the Empty Facility (4K)</title>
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
  <img id="img1" class="hidden-img" src="../assets/images/panel_1.png" alt="Panel 1" />
  <img id="img2" class="hidden-img" src="../assets/images/panel_2.png" alt="Panel 2" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties.</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
    const DURATION = 18.0;
    const img1 = document.getElementById('img1');
    const img2 = document.getElementById('img2');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        if (t < 9.0) {
          subText.textContent = "Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties.";
        } else {
          subText.textContent = "The pay was decent, and the job was simple: sit at the front desk from 10:00 PM to 6:00 AM, check the perimeter doors every two hours, and keep vandals out.";
        }

        const isFirst = (t < 9.5);
        const activeImg = isFirst ? img1 : img2;
        const localProg = isFirst ? (t / 9.5) : ((t - 9.5) / 8.5);

        ctx.save();
        let scale = 1.0;
        let panX = 0, panY = 0;

        if (isFirst) {
          scale = 1.0 + localProg * 0.08;
          panY = Math.sin(t * 1.5) * 6;
        } else {
          scale = 1.05;
          panX = (localProg - 0.5) * 60;
        }

        ctx.translate(W / 2 + panX, H / 2 + panY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (activeImg && activeImg.complete) {
          ctx.drawImage(activeImg, 0, 0, W, H);
        }
        ctx.restore();

        // Crossfade between Panel 1 and Panel 2
        if (t >= 9.5 && t <= 9.9) {
          const alpha = 1.0 - (t - 9.5) / 0.4;
          ctx.fillStyle = 'rgba(0, 0, 0, ' + (alpha * 0.8) + ')';
          ctx.fillRect(0, 0, W, H);
        }

        // Volumetric dust particles in corridor beam
        if (isFirst) {
          for (let i = 0; i < 40; i++) {
            const px = ((i * 241.3 + t * 40) % (W * 0.6)) + W * 0.2;
            const py = ((i * 153.7 + Math.sin(t + i) * 35) % (H * 0.7)) + H * 0.15;
            const sz = 2.0 + (i % 3) * 1.5;
            ctx.fillStyle = 'rgba(240, 249, 255, 0.3)';
            ctx.beginPath();
            ctx.arc(px, py, sz, 0, Math.PI * 2);
            ctx.fill();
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
    with open(os.path.join(shots_dir, "shot1.html"), "w", encoding="utf-8") as f:
        f.write(shot1_html)

    # 2. Shot 2: Clip 2B (0:18 - 0:35, 17s) - Panels 3 & 4
    shot2_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 2B: 5:55 AM Shift Change (4K)</title>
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
  <img id="img3" class="hidden-img" src="../assets/images/panel_3.png" alt="Panel 3" />
  <img id="img4" class="hidden-img" src="../assets/images/panel_4.png" alt="Panel 4" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years.</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
    const DURATION = 17.0;
    const img3 = document.getElementById('img3');
    const img4 = document.getElementById('img4');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        if (t < 8.5) {
          subText.textContent = "On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years.";
        } else {
          subText.textContent = "I walked out to the front entrance, unlocked the deadbolt, and held the heavy metal door open for him... Instead, Walt stood on the concrete steps, took the keyring from my hand, and pulled the door shut from the outside.";
        }

        const isFirst = (t < 8.5);
        const activeImg = isFirst ? img3 : img4;
        const localProg = isFirst ? (t / 8.5) : ((t - 8.5) / 8.5);

        ctx.save();
        let scale = 1.0;
        let panX = 0;

        if (isFirst) {
          scale = 1.0 + localProg * 0.05;
        } else {
          scale = 1.02 + localProg * 0.06;
          panX = (localProg - 0.5) * 30;
        }

        ctx.translate(W / 2 + panX, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (activeImg && activeImg.complete) {
          ctx.drawImage(activeImg, 0, 0, W, H);
        }
        ctx.restore();

        if (t >= 8.5 && t <= 8.9) {
          const alpha = 1.0 - (t - 8.5) / 0.4;
          ctx.fillStyle = 'rgba(0, 0, 0, ' + (alpha * 0.8) + ')';
          ctx.fillRect(0, 0, W, H);
        }

        // 4K Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0,0,0,0)');
        vig.addColorStop(0.7, 'rgba(1, 8, 14, 0.4)');
        vig.addColorStop(1, 'rgba(0, 2, 6, 0.85)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // Cold blue dawn mist overlay
        ctx.fillStyle = 'rgba(14, 116, 144, 0.04)';
        ctx.fillRect(0, 0, W, H);

        // 4K grain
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
    with open(os.path.join(shots_dir, "shot2.html"), "w", encoding="utf-8") as f:
        f.write(shot2_html)

    # 3. Shot 3: Clip 2C (0:35 - 0:48, 13s) - Panels 5 & 6
    shot3_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 2C: I Wait in My Car (4K)</title>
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
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">I stared at him through the glass. "You're not coming in?"</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
    const DURATION = 13.0;
    const img5 = document.getElementById('img5');
    const img6 = document.getElementById('img6');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        if (t < 3.5) {
          subText.textContent = 'I stared at him through the glass. "You\\'re not coming in?"';
        } else if (t < 6.5) {
          subText.textContent = "Walt glanced past my shoulder down the dimly lit lobby.";
        } else {
          subText.textContent = 'WALT: "I don\\'t go inside until the morning clerical crew arrives at seven. I wait in my car."';
        }

        const isFirst = (t < 6.5);
        const activeImg = isFirst ? img5 : img6;
        const localProg = isFirst ? (t / 6.5) : ((t - 6.5) / 6.5);

        ctx.save();
        let scale = 1.0;
        let panX = 0;

        if (isFirst) {
          scale = 1.0 + localProg * 0.05;
        } else {
          scale = 1.03 + localProg * 0.06;
          panX = (localProg - 0.5) * 30;
        }

        ctx.translate(W / 2 + panX, H / 2);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (activeImg && activeImg.complete) {
          ctx.drawImage(activeImg, 0, 0, W, H);
        }
        ctx.restore();

        if (t >= 6.5 && t <= 6.9) {
          const alpha = 1.0 - (t - 6.5) / 0.4;
          ctx.fillStyle = 'rgba(0, 0, 0, ' + (alpha * 0.8) + ')';
          ctx.fillRect(0, 0, W, H);
        }

        // Glass reflection sheen
        const sheen = ctx.createLinearGradient(0, 0, W, H);
        sheen.addColorStop(0, 'rgba(255, 255, 255, 0)');
        sheen.addColorStop(0.5, 'rgba(255, 255, 255, 0.03)');
        sheen.addColorStop(1, 'rgba(255, 255, 255, 0)');
        ctx.fillStyle = sheen;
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
          const gx = (Math.sin(t * 35 + i * 29) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 25 + i * 41) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 3, 3);
        }
      }
    };
  </script>
</body>
</html>"""
    with open(os.path.join(shots_dir, "shot3.html"), "w", encoding="utf-8") as f:
        f.write(shot3_html)

    # 4. Shot 4: Clip 2D (0:48 - 1:00, 12s) - Panels 7 & 8
    shot4_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>Clip 2D: Walt's Fourth-Floor Warning (4K)</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 3840px; height: 2160px; overflow: hidden; background: #010306; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; position: relative; }
    canvas { position: absolute; top: 0; left: 0; width: 3840px; height: 2160px; z-index: 1; }
    .subtitle-overlay { position: absolute; bottom: 160px; left: 0; right: 0; display: flex; justify-content: center; z-index: 20; pointer-events: none; }
    .subtitle-box { background: rgba(2, 6, 14, 0.9); border-left: 8px solid #ea580c; padding: 32px 76px; border-radius: 8px; backdrop-filter: blur(20px); box-shadow: 0 32px 80px rgba(0,0,0,0.95); max-width: 2880px; }
    .subtitle-text { color: #f8fafc; font-size: 52px; font-weight: 500; letter-spacing: 1.2px; line-height: 1.45; text-align: center; }
    .hidden-img { display: none; }
  </style>
</head>
<body>
  <img id="img7" class="hidden-img" src="../assets/images/panel_7.png" alt="Panel 7" />
  <img id="img8" class="hidden-img" src="../assets/images/panel_8.png" alt="Panel 8" />
  <canvas id="c" width="3840" height="2160"></canvas>
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div id="subText" class="subtitle-text">I laughed, thinking he was messing with the new guy. "Right. What, is the coffee that bad?"</div>
    </div>
  </div>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 3840, H = 2160;
    const DURATION = 12.0;
    const img7 = document.getElementById('img7');
    const img8 = document.getElementById('img8');
    const subText = document.getElementById('subText');

    window.film = {
      frame(t) {
        ctx.fillStyle = '#010306';
        ctx.fillRect(0, 0, W, H);

        if (t < 3.5) {
          subText.textContent = 'I laughed, thinking he was messing with the new guy. "Right. What, is the coffee that bad?"';
        } else if (t < 7.5) {
          subText.textContent = 'WALT: "Do your rounds fast, keep your radio on, and if you ever hear footsteps on the fourth floor... don\\'t go up to check."';
        } else {
          subText.textContent = "Then he walked back to his sedan, turned on his headlights, and sat there watching the front doors.";
        }

        const isFirst = (t < 7.5);
        const activeImg = isFirst ? img7 : img8;
        const localProg = isFirst ? (t / 7.5) : ((t - 7.5) / 4.5);

        ctx.save();
        let scale = 1.0;
        let panY = 0;

        if (isFirst) {
          scale = 1.0 + localProg * 0.06;
        } else {
          scale = 1.06 - localProg * 0.04;
          panY = (localProg - 0.5) * 40;
        }

        ctx.translate(W / 2, H / 2 + panY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        if (activeImg && activeImg.complete) {
          ctx.drawImage(activeImg, 0, 0, W, H);
        }
        ctx.restore();

        if (t >= 7.5 && t <= 7.9) {
          const alpha = 1.0 - (t - 7.5) / 0.4;
          ctx.fillStyle = 'rgba(0, 0, 0, ' + (alpha * 0.8) + ')';
          ctx.fillRect(0, 0, W, H);
        }

        // Headlight flare on Panel 8
        if (!isFirst) {
          const flare = ctx.createRadialGradient(W * 0.45, H * 0.65, 80, W * 0.45, H * 0.65, 900);
          flare.addColorStop(0, 'rgba(255, 255, 255, 0.25)');
          flare.addColorStop(0.4, 'rgba(254, 240, 138, 0.12)');
          flare.addColorStop(1, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = flare;
          ctx.fillRect(0, 0, W, H);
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
    with open(os.path.join(shots_dir, "shot4.html"), "w", encoding="utf-8") as f:
        f.write(shot4_html)

    # Master film.html (4K)
    film_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=3840, height=2160">
  <title>The Night Guard Who Never Checked Camera 4 (Part 2 - 4K Edition)</title>
</head>
<body>
  <section>
    <iframe src="shots/shot1.html#t=0,18.0" at="0.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot2.html#t=0,17.0" at="18.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot3.html#t=0,13.0" at="35.0"></iframe>
  </section>
  <section>
    <iframe src="shots/shot4.html#t=0,12.0" at="48.0"></iframe>
  </section>
  <section>
    <audio src="assets/audio/part2_soundtrack.mp3" at="0"></audio>
  </section>
</body>
</html>
"""
    with open(os.path.join(base, "film.html"), "w", encoding="utf-8") as f:
        f.write(film_html)
    print("Part 2 4K project scaffolded successfully!")

if __name__ == "__main__":
    setup_part2_4k_project()
