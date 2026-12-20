import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "beats.json"), "r", encoding="utf-8") as f:
    beats = json.load(f)

shared_js = f"""// Auto-generated Flat Vector + Mars-Style Glass UI Space Comedy Library
window.BEATS = {json.dumps(beats, indent=2)};

window.SpaceWater = (() => {{
  const W = 1080, H = 1920;
  function clamp(v, a = 0, b = 1) {{ return v < a ? a : (v > b ? b : v); }}
  function lerp(a, b, t) {{ return a + (b - a) * t; }}
  function easeInOut(t) {{ t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }}
  function easeOutCubic(t) {{ t = clamp(t); return 1 - Math.pow(1 - t, 3); }}
  function easeOutBack(t) {{
    t = clamp(t);
    const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  }}

  function isTalking(absT) {{
    for (const ln of window.BEATS.lines) {{
      if (absT >= ln.start && absT <= ln.end) return true;
    }}
    return false;
  }}

  function drawVignette(ctx, strength = 0.22) {{
    ctx.save();
    const g = ctx.createRadialGradient(W / 2, H / 2, W * 0.34, W / 2, H / 2, H * 0.70);
    g.addColorStop(0, 'rgba(0,0,0,0)');
    g.addColorStop(1, `rgba(4,6,13,${{strength}})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }}

  const STARS = [];
  for (let i = 0; i < 100; i++) {{
    STARS.push({{
      x: (i * 197 + 37) % 1080,
      y: (i * 313 + 73) % 1920,
      r: (i % 6 === 0) ? 3.5 : ((i % 2 === 0) ? 2.2 : 1.4),
      phase: (i * 1.41) % (Math.PI * 2),
      color: (i % 7 === 0) ? '#74E3FF' : '#E2E8F0',
    }});
  }}

  function drawSpaceBg(ctx, t, glowColor = '#0EA5E9') {{
    ctx.fillStyle = '#04060D';
    ctx.fillRect(0, 0, W, H);

    // Subtle glowing orb horizon behind cards (matching mars_food_delivery dark cosmic aesthetic)
    const g = ctx.createRadialGradient(640, 1020, 60, 640, 1020, 680);
    g.addColorStop(0, glowColor === '#EF4444' ? 'rgba(220, 38, 38, 0.42)' : 'rgba(14, 165, 233, 0.36)');
    g.addColorStop(0.55, glowColor === '#EF4444' ? 'rgba(127, 29, 29, 0.16)' : 'rgba(12, 74, 110, 0.14)');
    g.addColorStop(1, 'rgba(4, 6, 13, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    for (const s of STARS) {{
      const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * 2.1 + s.phase));
      ctx.save();
      ctx.globalAlpha = tw;
      ctx.fillStyle = s.color;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }}
  }}

  // Mars-Food-Delivery-style dark frosted Glass Notification / Header Card
  function drawGlassCard(ctx, x, y, w, h, borderColor = 'rgba(255,255,255,0.16)', scale = 1) {{
    if (scale <= 0.01) return;
    ctx.save();
    ctx.translate(x + w / 2, y + h / 2);
    ctx.scale(scale, scale);
    ctx.translate(-w / 2, -h / 2);

    ctx.shadowColor = 'rgba(0, 0, 0, 0.65)';
    ctx.shadowBlur = 28;
    ctx.shadowOffsetY = 10;
    ctx.fillStyle = 'rgba(14, 18, 28, 0.90)';
    ctx.strokeStyle = borderColor;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(0, 0, w, h, 26);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }}

  function drawAlertPill(ctx, cx, cy, label, fill = '#0EA5E9', fg = '#FFFFFF', scale = 1) {{
    if (scale <= 0.01) return;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);
    ctx.font = "800 32px 'Jost', 'Segoe UI', Arial, sans-serif";
    const tw = ctx.measureText(label).width;
    const pw = Math.max(220, Math.ceil(tw + 64));
    const ph = 66;
    ctx.shadowColor = 'rgba(0,0,0,0.55)';
    ctx.shadowBlur = 16;
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 16);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.fillStyle = fg;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(label, 0, 2);
    ctx.restore();
  }}

  function drawDisplayHeadline(ctx, cx, cy, line1, line2 = '', accentColor = '#38BDF8', scale = 1) {{
    if (scale <= 0.01) return;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = "900 72px 'Jost', 'Segoe UI', Arial, sans-serif";
    ctx.shadowColor = 'rgba(0,0,0,0.75)';
    ctx.shadowBlur = 18;
    ctx.fillStyle = '#FFFFFF';
    ctx.fillText(line1, 0, line2 ? -42 : 0);
    if (line2) {{
      ctx.fillStyle = accentColor;
      ctx.fillText(line2, 0, 42);
    }}
    ctx.restore();
  }}

  // Sharp Flat-Vector Eye with Expanding Wobbling Cyan Tear Dome!
  function drawEyeTearDome(ctx, cx, cy, scale, blobP, t, showArrows = false) {{
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);

    // Soft curved face patch behind eye
    ctx.fillStyle = '#FDBA74';
    ctx.strokeStyle = '#090D16';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.roundRect(-210, -140, 420, 280, 75);
    ctx.fill();
    ctx.stroke();

    // Eyebrow angled with comedic alarm
    ctx.strokeStyle = '#1E293B';
    ctx.lineWidth = 18;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(-110, -82 - blobP * 14);
    ctx.quadraticCurveTo(0, -110 - blobP * 16, 110, -76);
    ctx.stroke();

    // Stylized Almond Eye
    ctx.fillStyle = '#FFFFFF';
    ctx.strokeStyle = '#090D16';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(-135, 0);
    ctx.quadraticCurveTo(0, -78, 135, 0);
    ctx.quadraticCurveTo(0, 78, -135, 0);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Crisp flat iris & pupil
    ctx.fillStyle = '#0284C7';
    ctx.beginPath(); ctx.arc(0, 0, 48, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#0F172A';
    ctx.beginPath(); ctx.arc(0, 0, 22, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(16, -16, 10, 0, Math.PI * 2); ctx.fill();

    // Expanding wobbling cyan Tear Dome hugging the eyeball!
    if (blobP > 0.02) {{
      const rx = 52 + blobP * 135 + Math.sin(t * 9) * 8 * blobP;
      const ry = 38 + blobP * 105 + Math.cos(t * 8) * 7 * blobP;
      const tg = ctx.createRadialGradient(-rx * 0.25, -ry * 0.25, 10, 0, 0, rx);
      tg.addColorStop(0, 'rgba(186, 230, 253, 0.78)');
      tg.addColorStop(0.55, 'rgba(56, 189, 248, 0.65)');
      tg.addColorStop(1, 'rgba(2, 132, 199, 0.85)');
      ctx.fillStyle = tg;
      ctx.strokeStyle = '#7DD3FC';
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.ellipse(0, 12, rx, ry, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Specular liquid gloss bean
      ctx.fillStyle = 'rgba(255,255,255,0.68)';
      ctx.beginPath();
      ctx.ellipse(-rx * 0.42, -ry * 0.36 + 10, rx * 0.22, ry * 0.14, -0.4, 0, Math.PI * 2);
      ctx.fill();

      // Surface tension inward force arrows!
      if (showArrows) {{
        const angles = [0, 0.78, 1.57, 2.35, 3.14, 3.92, 4.71, 5.5];
        for (const a of angles) {{
          const rOut = rx + 65;
          const rIn = rx + 14;
          const ax1 = Math.cos(a) * rOut;
          const ay1 = 12 + Math.sin(a) * (ry + 62);
          const ax2 = Math.cos(a) * rIn;
          const ay2 = 12 + Math.sin(a) * (ry + 12);
          ctx.strokeStyle = '#FACC15';
          ctx.fillStyle = '#FACC15';
          ctx.lineWidth = 5;
          ctx.beginPath(); ctx.moveTo(ax1, ay1); ctx.lineTo(ax2, ay2); ctx.stroke();
          // Arrowhead pointing inward toward liquid dome!
          const ha = Math.atan2(ay2 - ay1, ax2 - ax1);
          ctx.beginPath();
          ctx.moveTo(ax2, ay2);
          ctx.lineTo(ax2 - Math.cos(ha - 0.5) * 14, ay2 - Math.sin(ha - 0.5) * 14);
          ctx.lineTo(ax2 - Math.cos(ha + 0.5) * 14, ay2 - Math.sin(ha + 0.5) * 14);
          ctx.closePath(); ctx.fill();
        }}
      }}
    }}
    ctx.restore();
  }}

  // Flat-Vector Cartoon Astronaut for Sweat Sponge & Fan Scenes
  function drawFlatAstronaut(ctx, cx, cy, scale = 1, rot = 0, opts = {{}}) {{
    const {{ t = 0, sweatLevel = 0, jog = false, happy = false, windBlow = false }} = opts;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(rot);
    ctx.scale(scale, scale);
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    const outline = '#090D16';
    ctx.lineWidth = 6;
    ctx.strokeStyle = outline;

    const legSwing = jog ? Math.sin(t * 16) * 28 : Math.sin(t * 2.5) * 6;
    for (const [lx, off] of [[-24, legSwing], [16, -legSwing]]) {{
      ctx.save();
      ctx.translate(lx, 56);
      ctx.rotate(off * 0.02);
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath(); ctx.roundRect(-15, 0, 30, 64, 12); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#334155';
      ctx.beginPath(); ctx.roundRect(-16, 48, 38, 22, 9); ctx.fill(); ctx.stroke();
      ctx.restore();
    }}

    // Suit torso
    ctx.fillStyle = '#F8FAFC';
    ctx.beginPath(); ctx.roundRect(-48, -46, 96, 112, 32); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#F97316';
    ctx.beginPath(); ctx.roundRect(-44, 38, 88, 13, 6); ctx.fill();

    // Head/Face (with growing cyan sweat-sponge water halo!)
    ctx.fillStyle = '#F8FAFC';
    ctx.beginPath(); ctx.arc(0, -86, 60, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    ctx.fillStyle = '#1E293B';
    ctx.beginPath(); ctx.ellipse(0, -86, 44, 38, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Glowing cyan sweat blob ring stuck around face!
    if (sweatLevel > 0.05) {{
      ctx.fillStyle = `rgba(56, 189, 248, ${{0.42 + sweatLevel * 0.35}})`;
      ctx.strokeStyle = '#7DD3FC';
      ctx.lineWidth = 4;
      const sr = 28 + sweatLevel * 32 + Math.sin(t * 10) * 3;
      ctx.beginPath(); ctx.arc(0, -84, sr, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    }}

    // Eyes & Mouth
    ctx.fillStyle = '#38BDF8';
    ctx.beginPath(); ctx.arc(-14, -90, 7, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(14, -90, 7, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 4;
    if (happy) {{
      ctx.beginPath(); ctx.arc(0, -72, 12, 0.15, Math.PI - 0.15); ctx.stroke();
    }} else {{
      ctx.beginPath(); ctx.ellipse(0, -68, 9, 10, 0, 0, Math.PI * 2); ctx.stroke();
    }}

    // Arms
    ctx.strokeStyle = outline; ctx.lineWidth = 6;
    const armAng = jog ? Math.sin(t * 16) * 0.65 : (windBlow ? -0.9 : 0.35);
    for (const [ax, s] of [[-44, 1], [44, -1]]) {{
      ctx.save();
      ctx.translate(ax, -24);
      ctx.rotate(s * armAng);
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath(); ctx.roundRect(-11, 0, 22, 50, 11); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#F97316';
      ctx.beginPath(); ctx.arc(0, 52, 11, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
    }}
    ctx.restore();
  }}

  // Mars-Food-Delivery-style Pill Caption Bar (dark frosted pill + white text + orange keyword pop!)
  function drawCaption(ctx, absT) {{
    let active = null;
    for (const c of window.BEATS.captions) {{
      if (absT >= c.start && absT <= c.end) {{ active = c; break; }}
    }}
    if (!active) return;

    const text = active.text;
    ctx.save();
    let fontSize = 44;
    ctx.font = `800 ${{fontSize}}px 'Jost', 'Segoe UI', Arial, sans-serif`;
    const maxW = 860;
    let tw = ctx.measureText(text).width;
    if (tw > maxW) {{
      fontSize = Math.floor(fontSize * (maxW / tw));
      ctx.font = `800 ${{fontSize}}px 'Jost', 'Segoe UI', Arial, sans-serif`;
      tw = ctx.measureText(text).width;
    }}

    const x = W / 2, y = 1495;
    const padX = 34, padY = 20;
    const pw = tw + padX * 2;
    const ph = fontSize + padY * 2;

    ctx.shadowColor = 'rgba(0, 0, 0, 0.75)';
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 6;
    ctx.fillStyle = 'rgba(13, 16, 24, 0.90)';
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.14)';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.roundRect(x - pw / 2, y - ph / 2, pw, ph, 18);
    ctx.fill();
    ctx.stroke();

    ctx.shadowBlur = 0;
    ctx.fillStyle = '#F8FAFC';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, x, y + 1);
    ctx.restore();
  }}

  return {{
    W, H, clamp, lerp, easeInOut, easeOutCubic, easeOutBack, isTalking, drawVignette,
    drawSpaceBg, drawGlassCard, drawAlertPill, drawDisplayHeadline,
    drawEyeTearDome, drawFlatAstronaut, drawCaption
  }};
}})();
"""

with open(os.path.join(BASE_DIR, "assets", "shared.js"), "w", encoding="utf-8") as f:
    f.write(shared_js)
print("Generated sweat-tears assets/shared.js")
