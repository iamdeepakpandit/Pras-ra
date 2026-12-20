import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "beats.json"), "r", encoding="utf-8") as f:
    beats = json.load(f)

shared_js = f"""// Auto-generated shared 2D HUD, Comedy Telemetry & Beat-Synced Captions
window.BEATS = {json.dumps(beats, indent=2)};

window.Fable = (() => {{
  const W = 1080, H = 1920;
  function clamp(v, a = 0, b = 1) {{ return v < a ? a : (v > b ? b : v); }}
  function lerp(a, b, t) {{ return a + (b - a) * t; }}
  function easeInOut(t) {{ t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }}
  function easeOutCubic(t) {{ t = clamp(t); return 1 - Math.pow(1 - t, 3); }}
  function easeInCubic(t) {{ t = clamp(t); return t * t * t; }}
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

  function drawWhiteWash(ctx, alpha, color = '250, 248, 242') {{
    if (alpha <= 0.001) return;
    ctx.save();
    ctx.fillStyle = `rgba(${{color}}, ${{clamp(alpha)}})`;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }}

  function drawVignette(ctx, strength = 0.25) {{
    ctx.save();
    const g = ctx.createRadialGradient(W / 2, H / 2, W * 0.32, W / 2, H / 2, H * 0.68);
    g.addColorStop(0, 'rgba(0,0,0,0)');
    g.addColorStop(1, `rgba(4,6,18,${{strength}})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }}

  function drawPillBadge(ctx, cx, cy, label, scale = 1, border = '#F7C631', fg = '#FFE054') {{
    if (scale <= 0.01) return;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);
    ctx.font = "800 38px 'Jost', 'Segoe UI', Arial, sans-serif";
    const tw = ctx.measureText(label).width;
    const pw = Math.max(270, Math.ceil(tw + 76));
    const ph = 84;
    ctx.fillStyle = 'rgba(14, 18, 42, 0.94)';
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

  function drawStinkMeter(ctx, cx, cy, level, label = 'SUIT STINK LEVEL', danger = false) {{
    ctx.save();
    ctx.translate(cx, cy);
    const pw = 560, ph = 92;
    ctx.fillStyle = 'rgba(12, 16, 36, 0.92)';
    ctx.strokeStyle = danger ? '#FF4757' : '#58F76F';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 18);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#FFFFFF';
    ctx.font = "800 22px 'Jost', sans-serif";
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(label, -pw / 2 + 24, -18);

    ctx.fillStyle = danger ? '#FF6B7B' : '#58F76F';
    ctx.textAlign = 'right';
    ctx.fillText(`${{Math.round(clamp(level) * 100)}}%`, pw / 2 - 24, -18);

    const barW = pw - 48;
    ctx.fillStyle = '#1E2548';
    ctx.beginPath();
    ctx.roundRect(-barW / 2, 10, barW, 20, 10);
    ctx.fill();

    const fillW = Math.max(12, barW * clamp(level));
    const g = ctx.createLinearGradient(-barW / 2, 0, barW / 2, 0);
    g.addColorStop(0, '#58F76F');
    g.addColorStop(0.6, '#FFE054');
    g.addColorStop(1, '#FF3E55');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.roundRect(-barW / 2, 10, fillW, 20, 10);
    ctx.fill();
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
    ctx.strokeStyle = '#121014';
    ctx.lineWidth = Math.max(10, fontSize * 0.22);
    ctx.strokeText(text, x, y);
    ctx.restore();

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
    isTalking, drawWhiteWash, drawVignette, drawPillBadge, drawStinkMeter, drawSparkle, drawCaption
  }};
}})();
"""

with open(os.path.join(BASE_DIR, "assets", "shared.js"), "w", encoding="utf-8") as f:
    f.write(shared_js)
print("Generated assets/shared.js")
