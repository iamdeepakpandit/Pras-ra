import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
BEATS_PATH = os.path.join(ROOT, "beats.json")
OUT_DIR = os.path.join(ROOT, "shots")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "shared.js")

with open(BEATS_PATH, "r", encoding="utf-8") as f:
    beats_json = json.dumps(json.load(f), indent=2)

JS = f"""// Shared deterministic runtime for 9:16 Titan Methane Rainstorm
export const W = 1080;
export const H = 1920;
export const BEATS = {beats_json};

export const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
export const lerp = (a, b, t) => a + (b - a) * clamp(t);
export const smoothstep = (e0, e1, x) => {{
  const t = clamp((x - e0) / Math.max(1e-6, e1 - e0));
  return t * t * (3 - 2 * t);
}};
export const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
export const easeInOutCubic = (t) => {{
  const x = clamp(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}};
export const hash = (n) => {{
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}};

export function drawCover(ctx, src, sw, sh, zoom = 1.0, dx = 0, dy = 0, alpha = 1.0) {{
  if (!src || !sw || !sh || alpha <= 0.01) return;
  const sc = Math.max(W / sw, H / sh) * zoom;
  const dw = sw * sc;
  const dh = sh * sc;
  ctx.save();
  ctx.globalAlpha = clamp(alpha);
  ctx.drawImage(src, (W - dw) * 0.5 + dx, (H - dh) * 0.5 + dy, dw, dh);
  ctx.restore();
}}

export async function seekVideoSafe(vid, targetT) {{
  if (!vid || vid.readyState < 1) return;
  const dur = Number.isFinite(vid.duration) && vid.duration > 0 ? vid.duration : 6.0;
  const t = Math.max(0.02, Math.min(dur - 0.05, targetT % dur));
  if (Math.abs(vid.currentTime - t) < 0.016) return;
  await new Promise((res) => {{
    let done = false;
    const fin = () => {{ if (!done) {{ done = true; vid.removeEventListener('seeked', fin); res(); }} }};
    vid.addEventListener('seeked', fin, {{ once: true }});
    vid.currentTime = t;
    setTimeout(fin, 120);
  }});
}}

export function drawBadge(ctx, text, cx, cy, accent = '#F59E0B') {{
  ctx.save();
  ctx.font = '800 24px Jost, sans-serif';
  const tw = ctx.measureText(text).width;
  const pw = tw + 38;
  const ph = 44;
  ctx.fillStyle = 'rgba(5, 9, 18, 0.86)';
  ctx.strokeStyle = accent;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.roundRect(cx - pw * 0.5, cy - ph * 0.5, pw, ph, 10);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = accent;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, cx, cy + 1);
  ctx.restore();
}}

export function drawHUD(ctx, absT, callout = null, opts = {{}}) {{
  ctx.clearRect(0, 0, W, H);

  // Subtle f/1.8 edge vignette + top/bottom cinema washes
  const vig = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.28, W * 0.5, H * 0.48, H * 0.62);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(2,4,10,0.52)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);

  const topG = ctx.createLinearGradient(0, 0, 0, 340);
  topG.addColorStop(0, 'rgba(2,4,10,0.82)');
  topG.addColorStop(1, 'rgba(2,4,10,0)');
  ctx.fillStyle = topG;
  ctx.fillRect(0, 0, W, 340);

  const botG = ctx.createLinearGradient(0, H - 460, 0, H);
  botG.addColorStop(0, 'rgba(2,4,10,0)');
  botG.addColorStop(1, 'rgba(2,4,10,0.90)');
  ctx.fillStyle = botG;
  ctx.fillRect(0, H - 460, W, 460);

  if (typeof opts.customDraw === 'function') opts.customDraw(ctx);

  // Top Callout / Authority Header (safe below Shorts notch at y = 215..330)
  if (callout && (callout.alpha === undefined || callout.alpha > 0.02)) {{
    const alpha = clamp(callout.alpha ?? 1);
    const accent = callout.accent ?? '#F59E0B';
    const y = callout.y ?? 250;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';

    if (callout.kicker) {{
      ctx.font = '800 22px Jost, sans-serif';
      ctx.fillStyle = accent;
      ctx.fillText(String(callout.kicker).toUpperCase(), W * 0.5, y - 56);
    }}
    if (callout.title) {{
      ctx.font = `900 ${{callout.size ?? 54}}px Jost, sans-serif`;
      ctx.shadowColor = 'rgba(0,0,0,0.92)';
      ctx.shadowBlur = 22;
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText(String(callout.title), W * 0.5, y);
      ctx.shadowColor = 'transparent';
    }}
    if (callout.tag) {{
      drawBadge(ctx, String(callout.tag), W * 0.5, y + 48, accent);
    }}
    ctx.restore();
  }}

  // Mandatory Cinematic White Documentary Subtitles (y = 1610 in 9:16 safe zone)
  const caps = BEATS.captions || [];
  let active = null;
  let activeIdx = -1;
  for (let i = 0; i < caps.length; i++) {{
    const nextStart = (i + 1 < caps.length) ? caps[i + 1].start : Infinity;
    const w0 = caps[i].start - 0.03;
    const w1 = Math.min(caps[i].end + 0.08, nextStart - 0.01);
    if (absT >= w0 && absT <= w1) {{
      active = caps[i];
      activeIdx = i;
      break;
    }}
  }}

  if (active) {{
    const nextStart = (activeIdx + 1 < caps.length) ? caps[activeIdx + 1].start : Infinity;
    const w0 = active.start - 0.03;
    const w1 = Math.min(active.end + 0.08, nextStart - 0.01);
    const fi = smoothstep(w0, active.start + 0.06, absT);
    const fo = 1.0 - smoothstep(Math.max(active.end - 0.04, w1 - 0.06), w1, absT);
    const a = Math.min(fi, fo);
    if (a > 0.02) {{
      const cy = opts.capY ?? 1610;
      const text = String(active.text || '');
      ctx.save();
      ctx.globalAlpha = a;
      ctx.font = '600 32px Jost, sans-serif';
      const tw = ctx.measureText(text).width;
      const maxTw = 910;
      const sc = tw > maxTw ? (maxTw / tw) : 1.0;
      const bw = Math.min(980, tw * sc + 56);
      const bh = 56;
      ctx.shadowColor = 'rgba(0,0,0,0.85)';
      ctx.shadowBlur = 22;
      ctx.shadowOffsetY = 5;
      ctx.beginPath();
      ctx.roundRect((W - bw) * 0.5, cy - bh * 0.5, bw, bh, 10);
      ctx.fillStyle = 'rgba(3, 7, 14, 0.84)';
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.shadowOffsetY = 0;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.14)';
      ctx.lineWidth = 1.2;
      ctx.stroke();

      ctx.translate(W * 0.5, cy + 1);
      if (sc < 1.0) ctx.scale(sc, sc);
      ctx.shadowColor = 'rgba(0,0,0,0.96)';
      ctx.shadowBlur = 12;
      ctx.shadowOffsetY = 2;
      ctx.fillStyle = '#F8FAFC';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, 0, 0);
      ctx.restore();
    }}
  }}
}}
"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(JS)
print("Generated shared.js:", OUT_PATH, "bytes:", os.path.getsize(OUT_PATH))
