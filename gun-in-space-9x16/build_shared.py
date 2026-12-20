import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "beats.json"), "r", encoding="utf-8") as f:
    beats = json.load(f)

shared_js = f"""// Auto-generated Flat 2D Vector Space Animation Library & Beat Captions
window.BEATS = {json.dumps(beats, indent=2)};

window.FlatSpace = (() => {{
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

  // Deterministic star coordinates
  const STARS = [];
  for (let i = 0; i < 110; i++) {{
    STARS.push({{
      x: ((i * 197 + 41) % 1080),
      y: ((i * 313 + 79) % 1920),
      r: (i % 5 === 0) ? 4.2 : ((i % 2 === 0) ? 2.6 : 1.6),
      phase: (i * 1.37) % (Math.PI * 2),
      color: (i % 7 === 0) ? '#FFE066' : ((i % 5 === 0) ? '#74E3FF' : '#E8F2FF'),
    }});
  }}

  function drawSpaceBg(ctx, t, palette = 'deep') {{
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    if (palette === 'violet') {{
      bg.addColorStop(0, '#0D0824');
      bg.addColorStop(0.55, '#1B1142');
      bg.addColorStop(1, '#09071A');
    }} else if (palette === 'crimson') {{
      bg.addColorStop(0, '#1A081C');
      bg.addColorStop(0.55, '#261036');
      bg.addColorStop(1, '#0A0718');
    }} else {{
      bg.addColorStop(0, '#060B1E');
      bg.addColorStop(0.55, '#0F183B');
      bg.addColorStop(1, '#060A19');
    }}
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle flat vector nebula clouds
    ctx.save();
    ctx.globalAlpha = 0.14;
    ctx.fillStyle = palette === 'violet' ? '#A855F7' : (palette === 'crimson' ? '#F43F5E' : '#38BDF8');
    ctx.beginPath();
    ctx.ellipse(260 + Math.sin(t * 0.4) * 18, 520, 420, 210, -0.35, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#6366F1';
    ctx.beginPath();
    ctx.ellipse(840 - Math.cos(t * 0.3) * 20, 1280, 380, 240, 0.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Twinkling deterministic flat stars
    for (const s of STARS) {{
      const tw = 0.45 + 0.55 * Math.abs(Math.sin(t * 2.2 + s.phase));
      ctx.save();
      ctx.globalAlpha = tw;
      ctx.fillStyle = s.color;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r * (0.7 + tw * 0.4), 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }}
  }}

  function drawFlatPlanet(ctx, cx, cy, r, kind = 'moon', t = 0) {{
    ctx.save();
    ctx.translate(cx, cy);

    // Soft atmospheric halo
    const haloColor = kind === 'moon' ? '148,163,184' : (kind === 'saturn' ? '251,191,36' : (kind === 'galaxy' ? '192,132,252' : '56,189,248'));
    const halo = ctx.createRadialGradient(0, 0, r * 0.85, 0, 0, r * 1.45);
    halo.addColorStop(0, `rgba(${{haloColor}}, 0.28)`);
    halo.addColorStop(1, `rgba(${{haloColor}}, 0)`);
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, r * 1.45, 0, Math.PI * 2);
    ctx.fill();

    // Saturn back rings
    if (kind === 'saturn') {{
      ctx.save();
      ctx.rotate(-0.32);
      ctx.strokeStyle = '#FCD34D';
      ctx.lineWidth = r * 0.22;
      ctx.beginPath();
      ctx.ellipse(0, 0, r * 1.85, r * 0.46, 0, Math.PI, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }}

    // Flat sphere body with layered shadow crescent
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.fillStyle = kind === 'moon' ? '#CBD5E1' : (kind === 'saturn' ? '#F59E0B' : (kind === 'mars' ? '#EF4444' : '#0EA5E9'));
    ctx.fill();

    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.clip();

    if (kind === 'earth') {{
      ctx.fillStyle = '#22C55E';
      ctx.beginPath(); ctx.ellipse(-r * 0.28 + Math.sin(t * 0.4) * 8, -r * 0.15, r * 0.35, r * 0.26, 0.3, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(r * 0.32, r * 0.25, r * 0.4, r * 0.22, -0.2, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.6)';
      ctx.beginPath(); ctx.roundRect(-r * 0.5, -r * 0.48, r * 0.7, r * 0.12, 14); ctx.fill();
      ctx.beginPath(); ctx.roundRect(0, r * 0.05, r * 0.65, r * 0.11, 14); ctx.fill();
    }} else if (kind === 'moon') {{
      ctx.fillStyle = '#94A3B8';
      const craters = [[-0.35, -0.25, 0.18], [0.25, -0.35, 0.12], [0.18, 0.28, 0.22], [-0.28, 0.35, 0.11], [0.45, 0.0, 0.10]];
      for (const [ox, oy, cr] of craters) {{
        ctx.beginPath(); ctx.arc(ox * r, oy * r, cr * r, 0, Math.PI * 2); ctx.fill();
      }}
    }} else if (kind === 'saturn') {{
      ctx.fillStyle = '#D97706';
      ctx.fillRect(-r, -r * 0.38, r * 2, r * 0.18);
      ctx.fillStyle = '#FBBF24';
      ctx.fillRect(-r, r * 0.08, r * 2, r * 0.20);
    }}

    // Crisp flat-vector terminator shadow crescent
    ctx.fillStyle = 'rgba(7, 11, 30, 0.28)';
    ctx.beginPath();
    ctx.arc(r * 0.26, r * 0.22, r * 1.05, 0, Math.PI * 2);
    ctx.lineTo(-r * 1.2, r * 1.2);
    ctx.lineTo(r * 1.2, r * 1.2);
    ctx.fill();
    ctx.restore();

    // Crisp bold flat outline
    ctx.strokeStyle = '#0B0E20';
    ctx.lineWidth = Math.max(4, r * 0.045);
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.stroke();

    // Saturn front rings
    if (kind === 'saturn') {{
      ctx.save();
      ctx.rotate(-0.32);
      ctx.strokeStyle = '#FDE68A';
      ctx.lineWidth = r * 0.22;
      ctx.beginPath();
      ctx.ellipse(0, 0, r * 1.85, r * 0.46, 0, 0, Math.PI);
      ctx.stroke();
      ctx.strokeStyle = '#0B0E20';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(0, 0, r * 1.96, r * 0.56, 0, 0, Math.PI);
      ctx.stroke();
      ctx.restore();
    }}
    ctx.restore();
  }}

  function drawFlatAstronaut(ctx, cx, cy, scale = 1, rot = 0, opts = {{}}) {{
    const {{
      t = 0,
      holdGun = false,
      recoil = 0,
      dizzy = false,
      mood = 'normal', // 'normal' | 'shock' | 'wink' | 'dizzy'
      flipX = false,
      wave = false,
    }} = opts;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(rot);
    ctx.scale(scale * (flipX ? -1 : 1), scale);
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';

    const outline = '#0D1024';

    // 1. Puffy PLSS Backpack behind left edge
    ctx.fillStyle = '#E2E8F0';
    ctx.strokeStyle = outline;
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.roundRect(-78, -56, 52, 118, 18);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#F97316';
    ctx.fillRect(-74, -22, 44, 14);

    // 2. Legs (wiggle or float)
    const kick = dizzy ? Math.sin(t * 16) * 16 : Math.sin(t * 3) * 5;
    for (const [lx, off] of [[-26, kick], [14, -kick]]) {{
      ctx.save();
      ctx.translate(lx, 58);
      ctx.rotate(off * 0.015);
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath(); ctx.roundRect(-16, 0, 32, 68, 14); ctx.fill(); ctx.stroke();
      // Chunky boot
      ctx.fillStyle = '#334155';
      ctx.beginPath(); ctx.roundRect(-18, 52, 42, 24, 10); ctx.fill(); ctx.stroke();
      ctx.restore();
    }}

    // 3. Torso + NASA coral stripes + Chest DCM
    ctx.fillStyle = '#F8FAFC';
    ctx.beginPath();
    ctx.roundRect(-48, -46, 96, 114, 34);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#F97316';
    ctx.beginPath(); ctx.roundRect(-45, 42, 90, 14, 6); ctx.fill();

    // Chest Control Box
    ctx.fillStyle = '#CBD5E1';
    ctx.beginPath(); ctx.roundRect(-24, -18, 48, 36, 8); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#EF4444'; ctx.beginPath(); ctx.arc(-9, -2, 5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#22C55E'; ctx.beginPath(); ctx.arc(9, -2, 5, 0, Math.PI * 2); ctx.fill();

    // 4. Flat Bubble Helmet & Visor Face
    ctx.fillStyle = '#F8FAFC';
    ctx.beginPath(); ctx.arc(0, -88, 62, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Tinted glass visor
    const vGrad = ctx.createLinearGradient(-44, -130, 44, -46);
    vGrad.addColorStop(0, '#1E293B');
    vGrad.addColorStop(1, '#334155');
    ctx.fillStyle = vGrad;
    ctx.beginPath(); ctx.ellipse(4, -88, 46, 40, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Cute expressive cartoon face inside visor
    if (mood === 'shock') {{
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.arc(-10, -92, 11, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(20, -92, 11, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#0F172A';
      ctx.beginPath(); ctx.arc(-8, -92, 5, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(22, -92, 5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#F43F5E';
      ctx.beginPath(); ctx.ellipse(6, -68, 9, 11, 0, 0, Math.PI * 2); ctx.fill();
    }} else if (mood === 'dizzy') {{
      ctx.strokeStyle = '#74E3FF';
      ctx.lineWidth = 4;
      for (const ex of [-10, 20]) {{
        ctx.beginPath();
        ctx.moveTo(ex - 7, -98); ctx.lineTo(ex + 7, -86);
        ctx.moveTo(ex + 7, -98); ctx.lineTo(ex - 7, -86);
        ctx.stroke();
      }}
      ctx.strokeStyle = '#FFFFFF';
      ctx.beginPath(); ctx.arc(6, -68, 9, 0, Math.PI); ctx.stroke();
    }} else if (mood === 'wink') {{
      ctx.fillStyle = '#38BDF8';
      ctx.beginPath(); ctx.arc(-8, -92, 7, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#38BDF8'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(20, -90, 7, Math.PI, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(6, -74, 11, 0.15, Math.PI - 0.15); ctx.stroke();
    }} else {{
      ctx.fillStyle = '#38BDF8';
      ctx.beginPath(); ctx.arc(-9, -92, 7, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(19, -92, 7, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(5, -72, 9, 0.2, Math.PI - 0.2); ctx.stroke();
    }}

    // Visor glossy arc glint
    ctx.strokeStyle = 'rgba(255,255,255,0.45)';
    ctx.lineWidth = 5;
    ctx.beginPath(); ctx.arc(0, -88, 36, -2.5, -1.7); ctx.stroke();

    // 5. Arms & Stylized Space Pistol
    ctx.strokeStyle = outline;
    ctx.lineWidth = 6;
    if (holdGun) {{
      ctx.save();
      ctx.translate(22, -24);
      ctx.rotate(-recoil * 0.45);
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath(); ctx.roundRect(0, -12, 66, 24, 12); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#F97316';
      ctx.beginPath(); ctx.arc(64, 0, 13, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      // Stylized sci-fi space pistol
      ctx.fillStyle = '#94A3B8';
      ctx.beginPath(); ctx.roundRect(62, -24, 46, 18, 5); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#334155';
      ctx.beginPath(); ctx.roundRect(62, -10, 16, 22, 4); ctx.fill(); ctx.stroke();
      ctx.restore();
    }} else {{
      // Left arm
      ctx.save();
      ctx.translate(-44, -24);
      ctx.rotate(wave ? -2.2 + Math.sin(t * 10) * 0.35 : 0.45);
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath(); ctx.roundRect(-12, 0, 24, 54, 12); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#F97316';
      ctx.beginPath(); ctx.arc(0, 56, 12, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
      // Right arm
      ctx.save();
      ctx.translate(44, -24);
      ctx.rotate(wave ? -2.4 + Math.cos(t * 10) * 0.35 : -0.45);
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath(); ctx.roundRect(-12, 0, 24, 54, 12); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#F97316';
      ctx.beginPath(); ctx.arc(0, 56, 12, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
    }}

    ctx.restore();
  }}

  function drawFlatBullet(ctx, x, y, rot = 0, scale = 1, trailLen = 220) {{
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(rot);
    ctx.scale(scale, scale);

    if (trailLen > 10) {{
      const tg = ctx.createLinearGradient(-trailLen, 0, 0, 0);
      tg.addColorStop(0, 'rgba(56, 189, 248, 0)');
      tg.addColorStop(0.6, 'rgba(250, 204, 21, 0.55)');
      tg.addColorStop(1, 'rgba(255, 255, 255, 0.95)');
      ctx.fillStyle = tg;
      ctx.beginPath();
      ctx.moveTo(-trailLen, -3);
      ctx.lineTo(0, -14);
      ctx.lineTo(0, 14);
      ctx.lineTo(-trailLen, 3);
      ctx.closePath();
      ctx.fill();
    }}

    // Flat geometric golden copper bullet
    ctx.fillStyle = '#FBBF24';
    ctx.strokeStyle = '#0D1024';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-26, -13);
    ctx.lineTo(10, -13);
    ctx.quadraticCurveTo(38, 0, 10, 13);
    ctx.lineTo(-26, 13);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Specular highlight stripe
    ctx.fillStyle = '#FEF08A';
    ctx.beginPath(); ctx.roundRect(-18, -8, 28, 5, 3); ctx.fill();
    ctx.restore();
  }}

  function drawVectorArrow(ctx, x1, y1, x2, y2, color = '#38BDF8', label = '', thickness = 14) {{
    const dx = x2 - x1, dy = y2 - y1;
    const len = Math.hypot(dx, dy);
    if (len < 20) return;
    const ang = Math.atan2(dy, dx);
    ctx.save();
    ctx.translate(x1, y1);
    ctx.rotate(ang);
    ctx.fillStyle = color;
    ctx.strokeStyle = '#0B0E20';
    ctx.lineWidth = 4;
    const hw = thickness * 0.5;
    const headL = Math.min(36, len * 0.35);
    const bodyL = len - headL;
    ctx.beginPath();
    ctx.moveTo(0, -hw);
    ctx.lineTo(bodyL, -hw);
    ctx.lineTo(bodyL, -hw * 2.1);
    ctx.lineTo(len, 0);
    ctx.lineTo(bodyL, hw * 2.1);
    ctx.lineTo(bodyL, hw);
    ctx.lineTo(0, hw);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    if (label) {{
      drawPillBadge(ctx, (x1 + x2) / 2, Math.min(y1, y2) - 48, label, 0.85, color, '#FFFFFF');
    }}
  }}

  function drawPillBadge(ctx, cx, cy, label, scale = 1, border = '#F7C631', fg = '#FFE054') {{
    if (scale <= 0.01) return;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);
    ctx.font = "800 36px 'Jost', 'Segoe UI', Arial, sans-serif";
    const tw = ctx.measureText(label).width;
    const pw = Math.max(260, Math.ceil(tw + 72));
    const ph = 80;
    ctx.fillStyle = 'rgba(11, 15, 38, 0.94)';
    ctx.strokeStyle = border;
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 22);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = fg;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(label, 0, 2);
    ctx.restore();
  }}

  function drawVignette(ctx, strength = 0.25) {{
    ctx.save();
    const g = ctx.createRadialGradient(W / 2, H / 2, W * 0.34, W / 2, H / 2, H * 0.70);
    g.addColorStop(0, 'rgba(0,0,0,0)');
    g.addColorStop(1, `rgba(4,6,18,${{strength}})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }}

  function drawCaption(ctx, absT) {{
    let active = null;
    for (const c of window.BEATS.captions) {{
      if (absT >= c.start && absT <= c.end) {{ active = c; break; }}
    }}
    if (!active) return;

    const text = active.text;
    ctx.save();
    let fontSize = 62;
    ctx.font = `800 ${{fontSize}}px 'Jost', 'Segoe UI', Arial, sans-serif`;
    let metrics = ctx.measureText(text);
    const maxW = 880;
    if (metrics.width > maxW) {{
      fontSize = Math.floor(fontSize * (maxW / metrics.width));
      ctx.font = `800 ${{fontSize}}px 'Jost', 'Segoe UI', Arial, sans-serif`;
    }}

    const x = W / 2, y = 1525;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;

    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.88)';
    ctx.shadowBlur = 12;
    ctx.shadowOffsetY = 5;
    ctx.strokeStyle = '#0B0E20';
    ctx.lineWidth = Math.max(10, fontSize * 0.22);
    ctx.strokeText(text, x, y);
    ctx.restore();

    ctx.strokeStyle = '#0B0E20';
    ctx.lineWidth = Math.max(9, fontSize * 0.20);
    ctx.strokeText(text, x, y);

    const grad = ctx.createLinearGradient(0, y - fontSize * 0.5, 0, y + fontSize * 0.5);
    grad.addColorStop(0, '#FFE359');
    grad.addColorStop(1, '#F59E0B');
    ctx.fillStyle = grad;
    ctx.fillText(text, x, y);
    ctx.restore();
  }}

  return {{
    W, H, clamp, lerp, easeInOut, easeOutCubic, easeOutBack, isTalking,
    drawSpaceBg, drawFlatPlanet, drawFlatAstronaut, drawFlatBullet, drawVectorArrow,
    drawPillBadge, drawVignette, drawCaption
  }};
}})();
"""

with open(os.path.join(BASE_DIR, "assets", "shared.js"), "w", encoding="utf-8") as f:
    f.write(shared_js)
print("Generated flat-space assets/shared.js")
