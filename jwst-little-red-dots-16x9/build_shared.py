import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
BEATS_PATH = os.path.join(ROOT, "beats.json")
OUT_DIR = os.path.join(ROOT, "shots")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "shared.js")

with open(BEATS_PATH, "r", encoding="utf-8") as f:
    beats_json = json.dumps(json.load(f), indent=2)

JS = f"""// Shared deterministic runtime for 16:9 JWST Little Red Dots
export const W = 1920;
export const H = 1080;
export const BEATS = {beats_json};

export const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
export const lerp = (a, b, t) => a + (b - a) * clamp(t);
export const smoothstep = (e0, e1, x) => {{
  const t = clamp((x - e0) / Math.max(1e-6, e1 - e0));
  return t * t * (3 - 2 * t);
}};
export const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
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

export async function seekVideoSafe(vid, targetT, lo = 0.02, hi = null) {{
  if (!vid || vid.readyState < 1) return;
  const dur = Number.isFinite(vid.duration) && vid.duration > 0 ? vid.duration : 6.0;
  const maxT = hi ? Math.min(dur - 0.05, hi) : (dur - 0.05);
  const span = Math.max(0.2, maxT - lo);
  const t = lo + (Math.max(0, targetT) % span);
  if (Math.abs(vid.currentTime - t) < 0.016) return;
  await new Promise((res) => {{
    let done = false;
    const fin = () => {{ if (!done) {{ done = true; vid.removeEventListener('seeked', fin); res(); }} }};
    vid.addEventListener('seeked', fin, {{ once: true }});
    vid.currentTime = t;
    setTimeout(fin, 120);
  }});
}}

export function loadVid(src) {{
  return new Promise((res) => {{
    const v = document.createElement('video');
    v.muted = true; v.playsInline = true; v.preload = 'metadata'; v.src = src;
    let done = false;
    const ok = () => {{ if (!done) {{ done = true; res(v); }} }};
    v.addEventListener('loadeddata', ok, {{ once: true }});
    v.addEventListener('error', () => ok(), {{ once: true }});
    setTimeout(ok, 2500);
  }});
}}

export function loadImg(src) {{
  return new Promise((res) => {{
    const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = src;
  }});
}}

export function drawBadge(ctx, text, cx, cy, accent = '#EF4444') {{
  ctx.save();
  ctx.font = '800 22px Jost, sans-serif';
  const tw = ctx.measureText(text).width;
  const pw = tw + 36;
  const ph = 40;
  ctx.fillStyle = 'rgba(5, 9, 18, 0.88)';
  ctx.strokeStyle = accent;
  ctx.lineWidth = 1.8;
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

  const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.30, W * 0.5, H * 0.5, W * 0.64);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(2,4,10,0.48)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);

  const topG = ctx.createLinearGradient(0, 0, 0, 175);
  topG.addColorStop(0, 'rgba(2,4,10,0.78)');
  topG.addColorStop(1, 'rgba(2,4,10,0)');
  ctx.fillStyle = topG;
  ctx.fillRect(0, 0, W, 175);

  const botG = ctx.createLinearGradient(0, H - 250, 0, H);
  botG.addColorStop(0, 'rgba(2,4,10,0)');
  botG.addColorStop(1, 'rgba(2,4,10,0.86)');
  ctx.fillStyle = botG;
  ctx.fillRect(0, H - 250, W, 250);

  if (typeof opts.customDraw === 'function') opts.customDraw(ctx);

  if (callout && (callout.alpha === undefined || callout.alpha > 0.02)) {{
    const alpha = clamp(callout.alpha ?? 1);
    const accent = callout.accent ?? '#EF4444';
    const align = callout.align ?? 'left';
    const x = callout.x ?? (align === 'left' ? 96 : (align === 'right' ? W - 96 : W * 0.5));
    const y = callout.y ?? 126;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.textAlign = align;
    ctx.textBaseline = 'alphabetic';

    if (callout.kicker) {{
      ctx.font = '800 18px Jost, sans-serif';
      ctx.fillStyle = accent;
      ctx.fillText(String(callout.kicker).toUpperCase(), x, y - 54);
    }}
    if (callout.title) {{
      ctx.font = `900 ${{callout.size ?? 56}}px Jost, sans-serif`;
      ctx.shadowColor = 'rgba(0,0,0,0.94)';
      ctx.shadowBlur = 22;
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText(String(callout.title), x, y);
      ctx.shadowColor = 'transparent';
    }}
    const rx = align === 'center' ? x - 64 : (align === 'right' ? x - 128 : x);
    ctx.fillStyle = accent;
    ctx.fillRect(rx, y + 12, 128, 3.5);

    if (callout.tag) {{
      ctx.font = '800 22px Jost, sans-serif';
      const tw = ctx.measureText(String(callout.tag)).width + 36;
      const cx = align === 'center' ? x : (align === 'left' ? x + tw * 0.5 : x - tw * 0.5);
      drawBadge(ctx, String(callout.tag), cx, y + 52, accent);
    }}
    ctx.restore();
  }}

  // Mandatory Cinematic White Documentary Subtitles (y = 988)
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
      const cy = opts.capY ?? 988;
      const text = String(active.text || '');
      ctx.save();
      ctx.globalAlpha = a;
      ctx.font = '600 28px Jost, sans-serif';
      const tw = ctx.measureText(text).width;
      const maxTw = 1480;
      const sc = tw > maxTw ? (maxTw / tw) : 1.0;
      const bw = Math.min(1560, tw * sc + 56);
      const bh = 50;
      ctx.shadowColor = 'rgba(0,0,0,0.85)';
      ctx.shadowBlur = 22;
      ctx.shadowOffsetY = 5;
      ctx.beginPath();
      ctx.roundRect((W - bw) * 0.5, cy - bh * 0.5, bw, bh, 10);
      ctx.fillStyle = 'rgba(3, 7, 14, 0.82)';
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.shadowOffsetY = 0;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.14)';
      ctx.lineWidth = 1.15;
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
print("Generated shared.js:", OUT_PATH)
