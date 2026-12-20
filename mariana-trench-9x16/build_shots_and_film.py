import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, "beats.json"), "r", encoding="utf-8") as f:
    BEATS = json.load(f)

SHOTS_DIR = os.path.join(ROOT, "shots")
os.makedirs(SHOTS_DIR, exist_ok=True)

ALL_URLS = {
    "s1a": "../assets/images/shot1a_everest_abyss.jpg",
    "s2a": "../assets/images/shot2a_midnight_descent.jpg",
    "s2b": "../assets/images/shot2b_stamp_cars.jpg",
    "s3a": "../assets/images/shot3a_snailfish.jpg",
    "s3b": "../assets/images/shot3b_matsya6000.jpg",
    "s4a": "../assets/images/shot4a_everest_crowd.jpg",
    "s4b": "../assets/images/shot4b_lone_sub.jpg",
}


def shot_html(shot_id, title, keys, body_js):
    needed = json.dumps({k: ALL_URLS[k] for k in keys})
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<title>{title}</title>
<style>
  @font-face {{
    font-family: 'Jost';
    src: url('../assets/fonts/Jost.ttf') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #010308; }}
  canvas {{ display: block; width: 1080px; height: 1920px; }}
</style>
<script src="shared.js"></script>
</head>
<body>
<canvas id="c" width="1080" height="1920"></canvas>
<script>
(() => {{
  const A = window.ABYSS;
  const {{ W, H, BEATS, clamp, lerp, invlerp, smoothstep, easeOutCubic, easeInOutCubic }} = A;
  const SHOT_START = BEATS.shots["{shot_id}"].start;
  const SHOT_DUR = BEATS.shots["{shot_id}"].end - BEATS.shots["{shot_id}"].start;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');

  const NEEDED = {needed};
  const IMG = {{}};
  for (const [k, u] of Object.entries(NEEDED)) {{
    const im = new Image();
    im.src = u;
    IMG[k] = im;
  }}

  window.film = {{
    ready: false,
    async init() {{
      await Promise.all(Object.values(IMG).map(im => new Promise(res => {{
        if (im.complete) return res();
        im.onload = res;
        im.onerror = res;
      }})));
      await Promise.all(Object.values(IMG).map(im => (im.decode ? im.decode().catch(() => {{}}) : Promise.resolve())));
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
      this.ready = true;
    }},
    frame(t) {{
      const absT = SHOT_START + t;
{body_js}
    }}
  }};
}})();
</script>
</body>
</html>
"""


SHOT1_BODY = """      // Shot 1 [0:00 - 8.529s]: Scroll-Stopping Hook -> Swallows Everest Whole -> 2 KM UNDERWATER
      const sinkEase = easeOutCubic(invlerp(0.0, 4.6, t));
      const panY = lerp(-125, -45, sinkEase) - Math.max(0, t - 4.6) * 14;
      A.drawAbyssBg(ctx, IMG.s1a, t, { scale: lerp(1.18, 1.08, sinkEase) + t * 0.010, panY, vig: 0.78 });
      A.drawMarineSnow(ctx, t, { speedY: -95, alpha: 0.60 });

      const depthVal = lerp(0, 10935, easeInOutCubic(invlerp(0.2, 5.2, t)));
      A.drawDepthHUD(ctx, depthVal, 'TRENCH DEPTH', smoothstep(0.15, 0.7, t), '#22D3EE');
      A.drawEverestDatum(ctx, t, invlerp(0.8, 4.4, t), smoothstep(0.30, 0.9, t) * (1 - smoothstep(7.4, 8.3, t)));

      const hookA = smoothstep(1.3, 1.8, t) * (1 - smoothstep(4.2, 4.7, t));
      if (hookA > 0.01) {
        A.drawHeroCallout(ctx, 'MARIANA TRENCH', 'SWALLOWS EVEREST', '8,848 m Mountain Drops Beneath the Surface', 1290, hookA, '#F59E0B', { size: 74 });
      }
      const pop = smoothstep(4.6, 5.1, t) * (1 - smoothstep(7.8, 8.4, t));
      if (pop > 0.01) {
        A.drawHeroCallout(ctx, 'EVEREST PEAK STOPS', '2 KM UNDERWATER', '10,935 m Trench vs 8,848 m Everest Peak', 1290, pop, '#22D3EE', { size: 78 });
      }

      const fOut = 1 - smoothstep(SHOT_DUR - 0.28, SHOT_DUR, t);
      if (fOut < 0.99) {
        ctx.fillStyle = `rgba(1,3,8,${(1 - fOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      A.drawGradeAndGrain(ctx, absT, 0.022);
      A.drawVerticalCaption(ctx, absT, { accent: t < 4.5 ? '#F59E0B' : '#22D3EE' });"""


SHOT2_BODY = """      // Shot 2 [8.529 - 25.970s]: 10 km Black Void -> 5 Cars Crushing a Postage Stamp
      const splitT = 8.70;
      const aPlunge = 1 - smoothstep(splitT - 0.35, splitT + 0.15, t);
      if (aPlunge > 0.01) {
        ctx.save();
        ctx.globalAlpha = aPlunge;
        A.drawAbyssBg(ctx, IMG.s2a, t, { scale: 1.05 + t * 0.028, panY: -t * 12, vig: 0.85 });
        const darkFloor = smoothstep(2.0, 5.8, t) * 0.52;
        ctx.fillStyle = `rgba(0, 2, 6, ${darkFloor.toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
        A.drawMarineSnow(ctx, t, { speedY: -460, streak: 38, alpha: 0.85 });

        const dDepth = lerp(1000, 10935, easeInOutCubic(invlerp(0.2, 7.4, t)));
        A.drawDepthHUD(ctx, dDepth, 'CHALLENGER DEEP', 0.95, '#38BDF8');
        A.drawHeroCallout(ctx, 'SUNLIGHT DIES AT 1 KM', '10 KM VOID', 'Total Perpetual Darkness • 1°C Abyss', 1260, smoothstep(2.0, 2.7, t) * (1 - smoothstep(7.9, 8.5, t)), '#38BDF8', { size: 84 });
        ctx.restore();
      }

      const aCrush = smoothstep(splitT - 0.15, splitT + 0.25, t);
      if (aCrush > 0.01) {
        const lt = t - splitT;
        const impact = smoothstep(3.6, 4.1, lt) * (1 - smoothstep(4.6, 5.8, lt));
        const shakeX = impact * Math.sin(lt * 55) * 9;
        const shakeY = impact * Math.cos(lt * 48) * 11;

        ctx.save();
        ctx.globalAlpha = aCrush;
        A.drawAbyssBg(ctx, IMG.s2b, lt, {
          scale: lerp(1.03, 1.14, easeOutCubic(invlerp(0.0, 7.8, lt))),
          panX: shakeX, panY: shakeY, vig: 0.78
        });
        const spk = (0.35 + 0.65 * smoothstep(3.4, 4.6, lt)) * (0.65 + 0.35 * Math.sin(lt * 16));
        const sg = ctx.createRadialGradient(W * 0.5, H * 0.78, 10, W * 0.5, H * 0.78, 320);
        sg.addColorStop(0.0, `rgba(255, 165, 45, ${(0.36 * spk).toFixed(3)})`);
        sg.addColorStop(1.0, 'rgba(0,0,0,0)');
        ctx.globalCompositeOperation = 'screen';
        ctx.fillStyle = sg;
        ctx.fillRect(0, H * 0.55, W, H * 0.45);
        ctx.globalCompositeOperation = 'source-over';

        A.drawHeroCallout(ctx, '1,000x SEA LEVEL', '5 CARS / 1 STAMP', '108 Megapascals of Crushing Weight', 195, smoothstep(0.6, 1.2, lt) * (1 - smoothstep(7.9, 8.5, lt)), '#F59E0B', { size: 74 });
        ctx.restore();
      }

      const fOut = 1 - smoothstep(SHOT_DUR - 0.28, SHOT_DUR, t);
      if (fOut < 0.99) {
        ctx.fillStyle = `rgba(1,3,8,${(1 - fOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      A.drawGradeAndGrain(ctx, absT, 0.022);
      A.drawVerticalCaption(ctx, absT, { accent: t > splitT ? '#F59E0B' : '#38BDF8' });"""


SHOT3_BODY = """      // Shot 3 [25.970 - 39.731s]: Mariana Snailfish (8,200 m) -> India's Matsya 6000 Submersible
      const splitS = 6.10;
      const aFish = 1 - smoothstep(splitS - 0.35, splitS + 0.15, t);
      if (aFish > 0.01) {
        ctx.save();
        ctx.globalAlpha = aFish;
        const fadeAbyss = 1.0 - smoothstep(4.5, 6.0, t) * 0.45;
        A.drawAbyssBg(ctx, IMG.s3a, t, {
          alpha: fadeAbyss,
          scale: 1.04 + t * 0.018,
          panX: lerp(-22, 24, invlerp(0, splitS, t)),
          vig: 0.80
        });
        A.drawSonarSweep(ctx, t, -60, 320, 0.90);
        A.drawMarineSnow(ctx, t, { speedY: -45, alpha: 0.42 });
        A.drawDepthHUD(ctx, 8200, 'BIOLOGICAL LIMIT', 0.92, '#22D3EE');
        A.drawHeroCallout(ctx, 'MARIANA SNAILFISH', '8,200 METERS', 'Maximum Depth Any Fish Can Survive', 1295, smoothstep(0.5, 1.1, t) * (1 - smoothstep(5.4, 5.95, t)), '#22D3EE', { size: 78 });
        ctx.restore();
      }

      const aMat = smoothstep(splitS - 0.15, splitS + 0.30, t);
      if (aMat > 0.01) {
        const lt = t - splitS;
        ctx.save();
        ctx.globalAlpha = aMat;
        A.drawAbyssBg(ctx, IMG.s3b, lt, {
          scale: lerp(1.03, 1.13, easeOutCubic(invlerp(0.0, 7.6, lt))),
          panY: lerp(-28, 22, invlerp(0.0, 7.6, lt)),
          vig: 0.78
        });
        A.drawSubFloodlights(ctx, lt, 0.92);
        A.drawMarineSnow(ctx, lt, { speedY: -95, alpha: 0.65 });
        A.drawDepthHUD(ctx, lerp(4800, 6000, easeOutCubic(invlerp(0.5, 5.8, lt))), 'SAMUDRAYAAN MISSION', 0.95, '#FACC15');
        A.drawHeroCallout(ctx, "INDIA'S DEEP-SEA TITAN", 'MATSYA 6000', '6 KM Target Depth • Launching December 2027', 1295, smoothstep(0.6, 1.2, lt) * (1 - smoothstep(6.9, 7.5, lt)), '#FACC15', { size: 80 });
        ctx.restore();
      }

      const fOut = 1 - smoothstep(SHOT_DUR - 0.28, SHOT_DUR, t);
      if (fOut < 0.99) {
        ctx.fillStyle = `rgba(1,3,8,${(1 - fOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      A.drawGradeAndGrain(ctx, absT, 0.022);
      A.drawVerticalCaption(ctx, absT, { accent: t > splitS ? '#FACC15' : '#22D3EE' });"""


SHOT4_BODY = """      // Shot 4 [32.665 - 43.274s]: Vertical Split-Screen -> Crowded Everest (1,000+ / YR) vs Lone Sub (< 30 EVER)
      const halfH = H * 0.5;
      const gap = 8;

      // TOP PANEL: Mount Everest Crowded Summit Ridge
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, W, halfH - gap * 0.5);
      ctx.clip();
      {
        const iw = IMG.s4a.naturalWidth || 1080, ih = IMG.s4a.naturalHeight || 1920;
        const sc = Math.max(W / iw, halfH / (ih * 0.55)) * (1.03 + t * 0.008);
        const dw = iw * sc, dh = ih * sc;
        const panX = lerp(-24, 24, invlerp(0, SHOT_DUR, t));
        ctx.drawImage(IMG.s4a, (W - dw) * 0.5 + panX, (halfH - dh) * 0.55, dw, dh);
        const tg = ctx.createLinearGradient(0, 0, 0, halfH);
        tg.addColorStop(0.0, 'rgba(1,4,10,0.68)');
        tg.addColorStop(0.45, 'rgba(1,4,10,0.12)');
        tg.addColorStop(1.0, 'rgba(1,4,10,0.82)');
        ctx.fillStyle = tg;
        ctx.fillRect(0, 0, W, halfH);

        const cTop = Math.round(lerp(0, 1000, easeOutCubic(invlerp(0.6, 3.0, t))));
        const topAlpha = smoothstep(0.2, 0.8, t);
        ctx.globalAlpha = topAlpha;
        ctx.textAlign = 'center';
        ctx.font = '700 22px Jost, sans-serif';
        ctx.fillStyle = '#FDBA74';
        ctx.fillText('MOUNT EVEREST SUMMIT', W * 0.5, 165);
        ctx.font = '900 94px Jost, sans-serif';
        ctx.shadowColor = 'rgba(0,0,0,0.95)';
        ctx.shadowBlur = 24;
        ctx.fillStyle = '#FFFFFF';
        ctx.fillText(cTop >= 1000 ? '1,000+ / YEAR' : `${cTop} / YEAR`, W * 0.5, 260);
      }
      ctx.restore();

      // BOTTOM PANEL: Lone Submersible on Empty Mariana Trench Floor
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, halfH + gap * 0.5, W, halfH - gap * 0.5);
      ctx.clip();
      {
        const iw = IMG.s4b.naturalWidth || 1080, ih = IMG.s4b.naturalHeight || 1920;
        const sc = Math.max(W / iw, halfH / (ih * 0.56)) * (1.03 + t * 0.008);
        const dw = iw * sc, dh = ih * sc;
        // Anchor sub silhouette cleanly near middle-lower area of bottom panel
        ctx.drawImage(IMG.s4b, (W - dw) * 0.5, halfH + halfH * 0.56 - dh * 0.68, dw, dh);

        const bg = ctx.createLinearGradient(0, halfH, 0, H);
        bg.addColorStop(0.0, 'rgba(1,4,10,0.84)');
        bg.addColorStop(0.45, 'rgba(1,4,10,0.18)');
        bg.addColorStop(1.0, 'rgba(1,4,10,0.92)');
        ctx.fillStyle = bg;
        ctx.fillRect(0, halfH, W, halfH);

        // Pulsing eerie floor light beam around lone submersible
        const pulse = 0.72 + 0.28 * Math.sin(t * 2.8);
        const lg = ctx.createRadialGradient(W * 0.58, halfH + 610, 10, W * 0.58, halfH + 610, 320);
        lg.addColorStop(0.0, `rgba(224,242,254,${(0.25 * pulse).toFixed(3)})`);
        lg.addColorStop(1.0, 'rgba(0,0,0,0)');
        ctx.globalCompositeOperation = 'screen';
        ctx.fillStyle = lg;
        ctx.fillRect(0, halfH, W, halfH);
        ctx.globalCompositeOperation = 'source-over';

        const botAlpha = smoothstep(3.4, 4.0, t);
        ctx.globalAlpha = botAlpha;
        ctx.textAlign = 'center';
        ctx.font = '700 22px Jost, sans-serif';
        ctx.fillStyle = '#22D3EE';
        ctx.fillText('CHALLENGER DEEP FLOOR', W * 0.5, halfH + 165);
        ctx.font = '900 94px Jost, sans-serif';
        ctx.shadowColor = 'rgba(0,0,0,0.95)';
        ctx.shadowBlur = 24;
        ctx.fillStyle = '#FFFFFF';
        ctx.fillText('< 30 EVER', W * 0.5, halfH + 260);
      }
      ctx.restore();

      // Razor cyan neon split-screen horizon line across middle
      ctx.save();
      ctx.fillStyle = '#010308';
      ctx.fillRect(0, halfH - gap * 0.5, W, gap);
      ctx.strokeStyle = '#22D3EE';
      ctx.shadowColor = '#22D3EE';
      ctx.shadowBlur = 18;
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(0, halfH); ctx.lineTo(W, halfH); ctx.stroke();
      ctx.restore();

      // Payoff theme punch across split border at closing line
      const endTitle = smoothstep(6.8, 7.4, t) * (1 - smoothstep(SHOT_DUR - 0.75, SHOT_DUR - 0.1, t));
      if (endTitle > 0.02) {
        ctx.save();
        ctx.globalAlpha = endTitle;
        const sg = ctx.createRadialGradient(W * 0.5, halfH, 40, W * 0.5, halfH, 520);
        sg.addColorStop(0.0, 'rgba(1,4,10,0.94)');
        sg.addColorStop(1.0, 'rgba(1,4,10,0)');
        ctx.fillStyle = sg;
        ctx.fillRect(0, halfH - 130, W, 260);

        ctx.textAlign = 'center';
        ctx.font = '800 40px Jost, sans-serif';
        ctx.fillStyle = '#E0F2FE';
        ctx.fillText('TOUCHING THE SKY IS EASIER', W * 0.5, halfH - 22);
        ctx.fillStyle = '#22D3EE';
        ctx.fillText('THAN EXPLORING OUR OWN OCEAN.', W * 0.5, halfH + 34);
        ctx.restore();
      }

      const fOut = 1 - smoothstep(SHOT_DUR - 0.85, SHOT_DUR, t);
      if (fOut < 0.99) {
        ctx.fillStyle = `rgba(1,3,8,${(1 - fOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      A.drawGradeAndGrain(ctx, absT, 0.020);
      A.drawVerticalCaption(ctx, absT, { y: 1755, accent: '#22D3EE' });"""


SHOTS = [
    ("s01", "shot1.html", "Scene 1 - Everest Submerged", ["s1a"], SHOT1_BODY),
    ("s02", "shot2.html", "Scene 2 - Darkness & Crushing Pressure", ["s2a", "s2b"], SHOT2_BODY),
    ("s03", "shot3.html", "Scene 3 - 8200m Limit & Matsya 6000", ["s3a", "s3b"], SHOT3_BODY),
    ("s04", "shot4.html", "Scene 4 - Everest Crowds vs Trench Floor", ["s4a", "s4b"], SHOT4_BODY),
]

sections = []
for sid, fname, title, keys, body in SHOTS:
    with open(os.path.join(SHOTS_DIR, fname), "w", encoding="utf-8") as f:
        f.write(shot_html(sid, title, keys, body))
    st = BEATS["shots"][sid]["start"]
    dur = BEATS["shots"][sid]["end"] - st
    sections.append(f'  <section><iframe src="shots/{fname}#t=0,{dur:.3f}" at="{st:.3f}"></iframe></section>')
    print(f"Wrote shots/{fname} ({len(keys)} plates, at={st:.3f}s dur={dur:.3f}s)")

sections.append('  <section><audio src="assets/audio/soundtrack_master.mp3" at="0"></audio></section>')

FILM_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<title>The Deadliest Place on Earth</title>
</head>
<body style="margin:0;background:#010308;">
{chr(10).join(sections)}
</body>
</html>
"""

with open(os.path.join(ROOT, "film.html"), "w", encoding="utf-8") as f:
    f.write(FILM_HTML)
print(f"Wrote declarative 9:16 film.html (total {BEATS['total_duration']:.3f}s)")
