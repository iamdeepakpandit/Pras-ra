import os

shots_data = [
    {
        "index": 1,
        "name": "shot1",
        "duration": 6.0,
        "title": "Control Room Clock & Radio",
        "primary_img": "../assets/images/scene1_control_room.jpg",
        "plate_img": "../assets/images/plate_1.png",
        "subtitle": "At 3:14 in the morning, Marcus keyed his walkie-talkie and asked a question that still makes my stomach drop.",
        "effect": "control_room_ecu",
        "cam_move": "slow_push"
    },
    {
        "index": 2,
        "name": "shot2",
        "duration": 5.0,
        "title": "Marcus at the Monitors",
        "primary_img": "../assets/images/scene1_control_room.jpg",
        "plate_img": "../assets/images/plate_1.png",
        "subtitle": "Are you sure nobody else has a key to the East Wing?",
        "effect": "crt_glow",
        "cam_move": "subtle_drift"
    },
    {
        "index": 3,
        "name": "shot3",
        "duration": 10.0,
        "title": "Sector 4 Glass Doors",
        "primary_img": "../assets/images/scene5_east_wing_doors.jpg",
        "plate_img": "../assets/images/plate_5.png",
        "subtitle": "I was standing ten feet from the double glass doors of Sector 4... Dust motes floating in the beam. Dead silent.",
        "effect": "flashlight_beam",
        "cam_move": "creeping_push"
    },
    {
        "index": 4,
        "name": "shot4",
        "duration": 7.0,
        "title": "Narrator's Radio",
        "primary_img": "../assets/images/scene5_east_wing_doors.jpg",
        "plate_img": "../assets/images/plate_5.png",
        "subtitle": "I pressed my mic button. 'Positive, man. All exits are deadbolted from the inside. Why?'",
        "effect": "flashlight_beam_subtle",
        "cam_move": "slow_push"
    },
    {
        "index": 5,
        "name": "shot5",
        "duration": 6.0,
        "title": "The Chair Scrape & Panic",
        "primary_img": "../assets/images/scene6_cctv_panic.jpg",
        "plate_img": "../assets/images/plate_6.png",
        "subtitle": "Over the radio, I heard Marcus's chair scrape backward in the control room. When he spoke again, his voice was shaking.",
        "effect": "cctv_panic_flicker",
        "cam_move": "handheld_shake"
    },
    {
        "index": 6,
        "name": "shot6",
        "duration": 11.0,
        "title": "Camera 4 POV (The Reveal)",
        "primary_img": "../assets/images/scene7_camera4_reveal.jpg",
        "plate_img": "../assets/images/plate_7.png",
        "subtitle": "Because I'm looking at Camera 4 right now... and there is a woman standing two inches on the other side of that glass, staring directly at your face.",
        "effect": "cctv_glitch_reveal",
        "cam_move": "cctv_static"
    },
    {
        "index": 7,
        "name": "shot7",
        "duration": 13.0,
        "title": "Facility Exterior",
        "primary_img": "../assets/images/scene2_facility_exterior.jpg",
        "plate_img": "../assets/images/plate_2.png",
        "subtitle": "Before we get to what happened next, you need to understand how this building worked. In the autumn of 2023...",
        "effect": "overcast_fog",
        "cam_move": "lateral_drift"
    },
    {
        "index": 8,
        "name": "shot8",
        "duration": 12.0,
        "title": "Interior Warehouse & Loading Bay",
        "primary_img": "../assets/images/scene4_corridor_pov.jpg",
        "plate_img": "../assets/images/plate_4.png",
        "subtitle": "Four floors of concrete corridors, rows of steel filing cabinets, and a loading bay that hadn't seen a truck since the late nineties.",
        "effect": "industrial_darkness",
        "cam_move": "slow_push"
    },
    {
        "index": 9,
        "name": "shot9",
        "duration": 12.0,
        "title": "The Routine & Perimeter Check",
        "primary_img": "../assets/images/scene4_corridor_pov.jpg",
        "plate_img": "../assets/images/plate_4.png",
        "subtitle": "The pay was decent, and the job was simple: sit at the front desk from 10:00 PM to 6:00 AM, check the perimeter doors every two hours, and keep vandals out.",
        "effect": "flashlight_corridor",
        "cam_move": "prowl_push"
    },
    {
        "index": 10,
        "name": "shot10",
        "duration": 13.0,
        "title": "Morning Relief: Walt Arrives",
        "primary_img": "../assets/images/scene3_entrance_dawn.jpg",
        "plate_img": "../assets/images/plate_3.png",
        "subtitle": "On my very first morning, right at 5:55 AM, my relief guard arrived—a guy in his late fifties named Walt who had worked the day shift there for eleven years.",
        "effect": "dawn_mist",
        "cam_move": "slow_push"
    },
    {
        "index": 11,
        "name": "shot11",
        "duration": 11.0,
        "title": "The Refusal: Keyring Handover",
        "primary_img": "../assets/images/scene3_entrance_dawn.jpg",
        "plate_img": "../assets/images/plate_3.png",
        "subtitle": "Instead, Walt stood on the concrete steps, took the keyring from my hand, and pulled the door shut from the outside.",
        "effect": "dawn_mist",
        "cam_move": "tight_focus"
    },
    {
        "index": 12,
        "name": "shot12",
        "duration": 12.0,
        "title": "Through the Glass",
        "primary_img": "../assets/images/scene3_entrance_dawn.jpg",
        "plate_img": "../assets/images/plate_3.png",
        "subtitle": "I stared at him through the glass. 'You're not coming in?' Walt glanced past my shoulder down the dimly lit lobby. 'I don't go inside until the morning clerical crew arrives at seven...'",
        "effect": "glass_reflection",
        "cam_move": "slow_push"
    },
    {
        "index": 13,
        "name": "shot13",
        "duration": 10.0,
        "title": "Walt's Warning",
        "primary_img": "../assets/images/scene3_entrance_dawn.jpg",
        "plate_img": "../assets/images/plate_3.png",
        "subtitle": "Walt didn't smile. He just looked at me and said, 'Do your rounds fast, keep your radio on, and if you ever hear footsteps on the fourth floor... don't go up to check.'",
        "effect": "chilling_warning",
        "cam_move": "creeping_push"
    },
    {
        "index": 14,
        "name": "shot14",
        "duration": 7.0,
        "title": "The Headlights & Vigil",
        "primary_img": "../assets/images/scene8_corridor_panic.jpg",
        "plate_img": "../assets/images/plate_8.png",
        "subtitle": "Then he walked back to his sedan, turned on his headlights, and sat there watching the front doors.",
        "effect": "headlight_flare",
        "cam_move": "slow_zoom_out"
    }
]

def generate_shot_html(shot):
    dur = shot['duration']
    effect = shot['effect']
    cam_move = shot['cam_move']
    sub = shot['subtitle'].replace("'", "\\'")
    primary = shot['primary_img']
    plate = shot['plate_img']

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>Shot {shot['index']}: {shot['title']}</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px;
      height: 1080px;
      overflow: hidden;
      background: #010204;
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
      background: rgba(3, 6, 12, 0.88);
      border-left: 4px solid #ea580c;
      padding: 16px 36px;
      border-radius: 4px;
      backdrop-filter: blur(10px);
      box-shadow: 0 16px 40px rgba(0,0,0,0.9);
      max-width: 1440px;
    }}
    .subtitle-text {{
      color: #f1f5f9;
      font-size: 26px;
      font-weight: 500;
      letter-spacing: 0.6px;
      line-height: 1.45;
      text-align: center;
    }}
    .hidden-img {{
      display: none;
    }}
  </style>
</head>
<body>
  <img id="primaryImg" class="hidden-img" src="{primary}" alt="Primary Plate" />
  <img id="plateImg" class="hidden-img" src="{plate}" alt="Storyboard Plate" />
  <canvas id="c" width="1920" height="1080"></canvas>
  
  <div class="subtitle-overlay">
    <div class="subtitle-box">
      <div class="subtitle-text">{shot['subtitle']}</div>
    </div>
  </div>

  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;
    const DURATION = {dur};
    const primaryImg = document.getElementById('primaryImg');
    const plateImg = document.getElementById('plateImg');

    window.film = {{
      frame(t) {{
        ctx.fillStyle = '#010204';
        ctx.fillRect(0, 0, W, H);

        const progress = Math.max(0, Math.min(1, t / DURATION));
        ctx.save();

        // 1. Camera Movement
        let scale = 1.0;
        let panX = 0;
        let panY = 0;
        let shakeX = 0, shakeY = 0;

        if ("{cam_move}" === "slow_push") {{
          scale = 1.0 + progress * 0.05;
        }} else if ("{cam_move}" === "creeping_push") {{
          scale = 1.0 + progress * 0.07;
        }} else if ("{cam_move}" === "tight_focus") {{
          scale = 1.03 + progress * 0.05;
        }} else if ("{cam_move}" === "lateral_drift") {{
          scale = 1.04;
          panX = (progress - 0.5) * 35;
        }} else if ("{cam_move}" === "prowl_push") {{
          scale = 1.0 + progress * 0.08;
          panY = Math.sin(t * 1.5) * 3;
        }} else if ("{cam_move}" === "handheld_shake") {{
          scale = 1.05;
          shakeX = (Math.sin(t * 14) + Math.cos(t * 22)) * 2.5;
          shakeY = (Math.cos(t * 16) + Math.sin(t * 25)) * 2.0;
        }} else if ("{cam_move}" === "cctv_static") {{
          scale = 1.02;
          shakeX = (Math.random() - 0.5) * 1.5;
          shakeY = (Math.random() - 0.5) * 1.5;
        }} else if ("{cam_move}" === "slow_zoom_out") {{
          scale = 1.06 - progress * 0.04;
        }}

        ctx.translate(W / 2 + panX + shakeX, H / 2 + panY + shakeY);
        ctx.scale(scale, scale);
        ctx.translate(-W / 2, -H / 2);

        // 2. Render Image Source
        const activeImg = (primaryImg && primaryImg.complete && primaryImg.naturalWidth > 0) ? primaryImg : plateImg;
        if (activeImg && activeImg.complete && activeImg.naturalWidth > 0) {{
          // Draw image to fill 1920x1080 maintaining aspect ratio
          const imgAspect = activeImg.naturalWidth / activeImg.naturalHeight;
          const targetAspect = W / H;
          let sWidth = activeImg.naturalWidth;
          let sHeight = activeImg.naturalHeight;
          let sx = 0, sy = 0;

          if (imgAspect > targetAspect) {{
            sWidth = activeImg.naturalHeight * targetAspect;
            sx = (activeImg.naturalWidth - sWidth) / 2;
          }} else {{
            sHeight = activeImg.naturalWidth / targetAspect;
            sy = (activeImg.naturalHeight - sHeight) / 2;
          }}

          ctx.drawImage(activeImg, sx, sy, sWidth, sHeight, 0, 0, W, H);
        }}

        ctx.restore();

        // 3. Cinematic Color Grade & Vignette
        const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.65);
        vig.addColorStop(0, 'rgba(0, 0, 0, 0)');
        vig.addColorStop(0.7, 'rgba(1, 3, 7, 0.45)');
        vig.addColorStop(1, 'rgba(0, 1, 3, 0.88)');
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, W, H);

        // Cold Cyan Shadow Overlay
        ctx.fillStyle = 'rgba(6, 26, 40, 0.08)';
        ctx.fillRect(0, 0, W, H);

        // 4. Atmospheric & Scene Effects
        if ("{effect}" === "control_room_ecu") {{
          // Subtle red LED pulse in bottom corner
          const ledAlpha = 0.85 + Math.sin(t * 4) * 0.15;
          ctx.fillStyle = 'rgba(239, 68, 68, ' + (0.12 * ledAlpha) + ')';
          ctx.beginPath();
          ctx.arc(380, 520, 180, 0, Math.PI * 2);
          ctx.fill();
        }} else if ("{effect}" === "flashlight_beam" || "{effect}" === "flashlight_beam_subtle" || "{effect}" === "flashlight_corridor") {{
          // Dynamic dust motes floating in beam
          ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
          for (let i = 0; i < 40; i++) {{
            const px = ((i * 123.45 + t * 25) % (W * 0.7)) + W * 0.15;
            const py = ((i * 78.91 + Math.sin(t + i) * 30) % (H * 0.8)) + H * 0.1;
            const sz = 1.2 + (i % 3) * 0.8;
            const alpha = 0.2 + Math.sin(t * 2 + i) * 0.2;
            ctx.fillStyle = 'rgba(226, 232, 240, ' + alpha + ')';
            ctx.beginPath();
            ctx.arc(px, py, sz, 0, Math.PI * 2);
            ctx.fill();
          }}
        }} else if ("{effect}" === "cctv_glitch_reveal" || "{effect}" === "cctv_panic_flicker") {{
          // CCTV Raster Scanlines
          ctx.fillStyle = 'rgba(0, 0, 0, 0.32)';
          for (let y = 0; y < H; y += 4) {{
            ctx.fillRect(0, y, W, 1.5);
          }}

          // Glitch tear lines on tension beats
          if ((Math.sin(t * 18) > 0.85) || (Math.cos(t * 25) > 0.9)) {{
            const gy = (Math.sin(t * 43) * 0.5 + 0.5) * H;
            ctx.fillStyle = 'rgba(255, 255, 255, 0.15)';
            ctx.fillRect(0, gy, W, 8);
          }}

          // CCTV OSD Overlay
          ctx.fillStyle = 'rgba(241, 245, 249, 0.85)';
          ctx.font = '600 22px "Courier New", monospace';
          ctx.fillText('CAM 04 - EAST WING', 70, 75);
          
          const recDotColor = (Math.floor(t * 2.5) % 2 === 0) ? '#ef4444' : 'rgba(239, 68, 68, 0.2)';
          ctx.fillStyle = recDotColor;
          ctx.beginPath();
          ctx.arc(50, 68, 8, 0, Math.PI * 2);
          ctx.fill();

          ctx.fillStyle = 'rgba(241, 245, 249, 0.85)';
          const seconds = Math.floor(t);
          const millis = Math.floor((t % 1) * 100);
          const secStr = seconds < 10 ? '0' + seconds : '' + seconds;
          const milStr = millis < 10 ? '0' + millis : '' + millis;
          ctx.fillText('03:14:' + secStr + '.' + milStr, W - 280, 75);
        }} else if ("{effect}" === "headlight_flare") {{
          // Headlight white volumetric glare across lower third
          const flareGrad = ctx.createLinearGradient(0, H * 0.4, 0, H);
          flareGrad.addColorStop(0, 'rgba(255, 255, 255, 0)');
          flareGrad.addColorStop(0.5, 'rgba(255, 255, 255, ' + (0.08 + Math.sin(t * 3) * 0.02) + ')');
          flareGrad.addColorStop(1, 'rgba(255, 255, 255, 0.15)');
          ctx.fillStyle = flareGrad;
          ctx.fillRect(0, H * 0.4, W, H * 0.6);
        }}

        // Subtle 35mm grain noise
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let i = 0; i < 200; i++) {{
          const gx = (Math.sin(t * 50 + i * 19.3) * 0.5 + 0.5) * W;
          const gy = (Math.cos(t * 40 + i * 37.1) * 0.5 + 0.5) * H;
          ctx.fillRect(gx, gy, 2, 2);
        }}
      }}
    }};
  </script>
</body>
</html>
"""

def main():
    base_dir = "openfilm_nightguard_cinematic"
    shots_dir = os.path.join(base_dir, "shots")
    os.makedirs(shots_dir, exist_ok=True)

    for shot in shots_data:
        html_content = generate_shot_html(shot)
        file_path = os.path.join(shots_dir, f"{shot['name']}.html")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Generated {file_path}")

    # Generate master film.html in exact OpenFilm track format
    film_html_path = os.path.join(base_dir, "film.html")
    sections = []
    current_time = 0.0
    for s in shots_data:
        dur = s["duration"]
        sections.append(f'  <section>\n    <iframe src="shots/{s["name"]}.html#t=0,{dur}" at="{current_time:.1f}"></iframe>\n  </section>')
        current_time += dur

    sections.append('  <section>\n    <audio src="assets/audio/nightguard_cinematic_soundtrack.mp3" at="0"></audio>\n  </section>')
    tracks_str = "\n".join(sections)

    film_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920, height=1080">
  <title>The Night Guard Who Never Checked Camera 4 (Cinematic Storyboard Edition)</title>
</head>
<body>
{tracks_str}
</body>
</html>
"""
    with open(film_html_path, "w", encoding="utf-8") as f:
        f.write(film_content)
    print(f"Generated master film at {film_html_path}")

if __name__ == "__main__":
    main()
