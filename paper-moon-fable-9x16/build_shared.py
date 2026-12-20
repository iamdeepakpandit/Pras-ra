import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "beats.json"), "r", encoding="utf-8") as f:
    beats = json.load(f)

shared_js = f"""// Auto-generated shared 2D ink-and-cel animation engine & beat-synced captions
window.BEATS = {json.dumps(beats, indent=2)};

window.Fable = (() => {{
  const W = 1080, H = 1920;

  function clamp(v, a = 0, b = 1) {{ return v < a ? a : (v > b ? b : v); }}
  function lerp(a, b, t) {{ return a + (b - a) * t; }}
  function easeInOut(t) {{
    t = clamp(t);
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }}
  function easeOutCubic(t) {{
    t = clamp(t);
    return 1 - Math.pow(1 - t, 3);
  }}
  function easeInCubic(t) {{
    t = clamp(t);
    return t * t * t;
  }}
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

  function drawCoverPlate(ctx, img, zoom = 1, panX = 0, panY = 0, rot = 0, shakeX = 0, shakeY = 0) {{
    if (!img || !img.complete || img.naturalWidth === 0) return;
    const scale = Math.max(W / img.naturalWidth, H / img.naturalHeight);
    const dw = img.naturalWidth * scale;
    const dh = img.naturalHeight * scale;
    ctx.save();
    ctx.translate(W / 2 + panX + shakeX, H / 2 + panY + shakeY);
    if (rot !== 0) ctx.rotate(rot);
    ctx.scale(zoom, zoom);
    ctx.drawImage(img, -dw / 2, -dh / 2, dw, dh);
    ctx.restore();
  }}

  function drawBlink(ctx, cx, cy, rx, ry, t, skinColor = '#E66B8B', inkColor = '#181218') {{
    // Blink once every ~3.4s for 0.16s
    const cycle = t % 3.4;
    if (cycle < 3.22) return;
    const p = Math.sin(((cycle - 3.22) / 0.18) * Math.PI);
    const lidH = ry * 2 * clamp(p, 0, 1);
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(cx, cy, rx + 2, ry + 2, 0, 0, Math.PI * 2);
    ctx.clip();
    ctx.fillStyle = skinColor;
    ctx.fillRect(cx - rx - 4, cy - ry - 4, (rx + 4) * 2, lidH + 2);
    ctx.strokeStyle = inkColor;
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(cx - rx - 2, cy - ry + lidH);
    ctx.quadraticCurveTo(cx, cy - ry + lidH + 4, cx + rx + 2, cy - ry + lidH);
    ctx.stroke();
    ctx.restore();
  }}

  function drawSparkle(ctx, x, y, size, alpha = 1, color = '#FFF9D6') {{
    if (alpha <= 0.01) return;
    ctx.save();
    ctx.translate(x, y);
    ctx.globalAlpha = clamp(alpha);
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.moveTo(0, -size);
    ctx.quadraticCurveTo(size * 0.18, -size * 0.18, size, 0);
    ctx.quadraticCurveTo(size * 0.18, size * 0.18, 0, size);
    ctx.quadraticCurveTo(-size * 0.18, size * 0.18, -size, 0);
    ctx.quadraticCurveTo(-size * 0.18, -size * 0.18, 0, -size);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }}

  function drawDustMotes(ctx, t, count = 24, color = 'rgba(255,232,175,0.45)') {{
    ctx.save();
    for (let i = 0; i < count; i++) {{
      const sx = ((i * 197.3 + t * (12 + (i % 5) * 6)) % (W + 40)) - 20;
      const sy = ((i * 313.7 - t * (14 + (i % 4) * 5)) % (H + 40) + (H + 40)) % (H + 40) - 20;
      const r = 2 + (i % 4) * 1.4;
      const pulse = 0.45 + 0.55 * Math.sin(t * 2.2 + i * 1.7);
      ctx.globalAlpha = pulse * 0.65;
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();
    }}
    ctx.restore();
  }}

  // Crisp 2D hand-drawn ink-and-cel sheet of paper with perspective fold animation
  function drawFoldingPaper(ctx, cx, cy, w, h, foldFrac, thicknessPx = 8, angle = -0.06) {{
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(angle);

    const skew = w * 0.14;
    // Drop shadow
    ctx.fillStyle = 'rgba(14, 8, 18, 0.38)';
    ctx.beginPath();
    ctx.moveTo(-w * 0.5 + 16, -h * 0.35 + 22);
    ctx.lineTo(w * 0.5 + skew + 16, -h * 0.35 + 22);
    ctx.lineTo(w * 0.5 - skew + 16, h * 0.35 + thicknessPx + 22);
    ctx.lineTo(-w * 0.5 - skew + 16, h * 0.35 + thicknessPx + 22);
    ctx.closePath();
    ctx.fill();

    // Thickness block (layered stacked edge)
    if (thicknessPx > 2) {{
      ctx.fillStyle = '#C9C6D2';
      ctx.strokeStyle = '#181218';
      ctx.lineWidth = 4;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(-w * 0.5 - skew, h * 0.35);
      ctx.lineTo(w * 0.5 - skew, h * 0.35);
      ctx.lineTo(w * 0.5 + skew, -h * 0.35);
      ctx.lineTo(w * 0.5 + skew, -h * 0.35 + thicknessPx);
      ctx.lineTo(w * 0.5 - skew, h * 0.35 + thicknessPx);
      ctx.lineTo(-w * 0.5 - skew, h * 0.35 + thicknessPx);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Horizontal layer lines on edge
      const stripes = Math.min(18, Math.max(2, Math.floor(thicknessPx / 6)));
      ctx.strokeStyle = 'rgba(24,18,24,0.35)';
      ctx.lineWidth = 1.6;
      for (let s = 1; s < stripes; s++) {{
        const dy = (thicknessPx * s) / stripes;
        ctx.beginPath();
        ctx.moveTo(-w * 0.5 - skew + 2, h * 0.35 + dy);
        ctx.lineTo(w * 0.5 - skew - 1, h * 0.35 + dy);
        ctx.stroke();
      }}
    }}

    // Base static half (right or bottom half)
    ctx.fillStyle = '#F7F4EC';
    ctx.strokeStyle = '#181218';
    ctx.lineWidth = 4.5;
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(-w * 0.5 + skew, -h * 0.35);
    ctx.lineTo(w * 0.5 + skew, -h * 0.35);
    ctx.lineTo(w * 0.5 - skew, h * 0.35);
    ctx.lineTo(-w * 0.5 - skew, h * 0.35);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Subtle cel crease shading
    ctx.fillStyle = 'rgba(182, 186, 206, 0.25)';
    ctx.beginPath();
    ctx.moveTo(0, -h * 0.35 + 2);
    ctx.lineTo(w * 0.5 + skew - 2, -h * 0.35 + 2);
    ctx.lineTo(w * 0.5 - skew - 2, h * 0.35 - 2);
    ctx.lineTo(-skew * 0.0, h * 0.35 - 2);
    ctx.closePath();
    ctx.fill();

    // Animated folding flap (left half hinges over center crease onto right half)
    if (foldFrac > 0.001 && foldFrac < 0.999) {{
      const theta = foldFrac * Math.PI;
      const cosT = Math.cos(theta);
      const lift = Math.sin(theta) * (w * 0.24);
      const xOuterTop = cosT * (-w * 0.5 + skew);
      const xOuterBot = cosT * (-w * 0.5 - skew);
      const yLift = -lift;

      // Shadow cast onto right side
      ctx.fillStyle = `rgba(20, 14, 28, ${{0.22 * Math.sin(theta)}})`;
      ctx.beginPath();
      ctx.moveTo(0, -h * 0.35);
      ctx.lineTo(Math.max(0, xOuterTop + 30), -h * 0.35);
      ctx.lineTo(Math.max(0, xOuterBot + 30), h * 0.35);
      ctx.lineTo(0, h * 0.35);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = cosT >= 0 ? '#FAF8F2' : '#E8E6EE';
      ctx.strokeStyle = '#181218';
      ctx.lineWidth = 4.5;
      ctx.beginPath();
      ctx.moveTo(0, -h * 0.35);
      ctx.lineTo(xOuterTop, -h * 0.35 + yLift);
      ctx.lineTo(xOuterBot, h * 0.35 + yLift);
      ctx.lineTo(0, h * 0.35);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }}

    ctx.restore();
  }}

  function drawWhiteWash(ctx, alpha) {{
    if (alpha <= 0.001) return;
    ctx.save();
    ctx.fillStyle = `rgba(250, 248, 242, ${{clamp(alpha)}})`;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }}

  function drawVignette(ctx, strength = 0.28) {{
    ctx.save();
    const g = ctx.createRadialGradient(W / 2, H / 2, W * 0.32, W / 2, H / 2, H * 0.68);
    g.addColorStop(0, 'rgba(0,0,0,0)');
    g.addColorStop(1, `rgba(6,4,14,${{strength}})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }}

  // Crisp pill badge that auto-sizes to text width so it never overflows
  function drawPillBadge(ctx, cx, cy, label, scale = 1) {{
    if (scale <= 0.01) return;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);
    ctx.font = "800 38px 'Jost', 'Segoe UI', Arial, sans-serif";
    const tw = ctx.measureText(label).width;
    const pw = Math.max(270, Math.ceil(tw + 76));
    const ph = 84;
    ctx.fillStyle = 'rgba(20, 26, 56, 0.94)';
    ctx.strokeStyle = '#F7C631';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 22);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#FFE054';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(label, 0, 2);
    ctx.restore();
  }}

  // Exact reference caption styling: bold warm golden-yellow with crisp dark outline
  function drawCaption(ctx, absT) {{
    let active = null;
    for (const c of window.BEATS.captions) {{
      if (absT >= c.start && absT <= c.end) {{
        active = c;
        break;
      }}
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

    const x = W / 2;
    const y = 1525;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;

    // Soft dark drop shadow
    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.88)';
    ctx.shadowBlur = 12;
    ctx.shadowOffsetY = 5;
    ctx.strokeStyle = '#121014';
    ctx.lineWidth = Math.max(10, fontSize * 0.22);
    ctx.strokeText(text, x, y);
    ctx.restore();

    // Crisp inner black stroke + warm golden-yellow gradient fill
    ctx.strokeStyle = '#121014';
    ctx.lineWidth = Math.max(9, fontSize * 0.20);
    ctx.strokeText(text, x, y);

    const grad = ctx.createLinearGradient(0, y - fontSize * 0.5, 0, y + fontSize * 0.5);
    grad.addColorStop(0, '#FFE359');
    grad.addColorStop(1, '#EFAB1A');
    ctx.fillStyle = grad;
    ctx.fillText(text, x, y);
    ctx.restore();
  }}

  return {{
    W, H, clamp, lerp, easeInOut, easeOutCubic, easeInCubic, easeOutBack,
    isTalking, drawCoverPlate, drawBlink, drawSparkle, drawDustMotes,
    drawFoldingPaper, drawWhiteWash, drawVignette, drawPillBadge, drawCaption
  }};
}})();
"""

with open(os.path.join(BASE_DIR, "assets", "shared.js"), "w", encoding="utf-8") as f:
    f.write(shared_js)

print("Generated assets/shared.js successfully")
