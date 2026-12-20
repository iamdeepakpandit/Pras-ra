// 9:16 Vertical Abyssal Documentary Engine: "The Deadliest Place on Earth"
window.ABYSS = (() => {
  const W = 1080;
  const H = 1920;
  const BEATS = {
  "voice": "en-US-AndrewMultilingualNeural",
  "total_duration": 51.007,
  "shots": {
    "s01": {
      "start": 0.0,
      "end": 8.529
    },
    "s02": {
      "start": 8.529,
      "end": 25.97
    },
    "s03": {
      "start": 25.97,
      "end": 39.731
    },
    "s04": {
      "start": 39.731,
      "end": 51.007
    }
  },
  "lines": [
    {
      "idx": 0,
      "shot": "s01",
      "text": "This pitch-black trench is so impossibly deep, it swallows Mount Everest whole\u2014and still leaves two kilometers of ocean above its peak.",
      "caption": "This pitch-black trench swallows Everest whole\u2014with 2 km of ocean above its peak.",
      "start": 0.2,
      "end": 8.429,
      "duration": 8.229
    },
    {
      "idx": 1,
      "shot": "s02",
      "text": "At Challenger Deep, eleven thousand meters down, sunlight dies completely after one kilometer, leaving ten kilometers of freezing black void.",
      "caption": "11,000 m down, sunlight dies at 1 km\u2014leaving 10 km of black void.",
      "start": 8.649,
      "end": 17.143,
      "duration": 8.495
    },
    {
      "idx": 2,
      "shot": "s02",
      "text": "Here, water pressure explodes to a thousand times sea level. Imagine five heavy cars stacked vertically, crushing one tiny postage stamp.",
      "caption": "Pressure hits 1,000x sea level: 5 heavy cars crushing 1 postage stamp.",
      "start": 17.343,
      "end": 25.85,
      "duration": 8.507
    },
    {
      "idx": 3,
      "shot": "s03",
      "text": "Even deep-sea life taps out. Scientists say no fish can survive past eight thousand two hundred meters.",
      "caption": "No fish can survive deeper than 8,200 meters.",
      "start": 26.09,
      "end": 31.97,
      "duration": 5.88
    },
    {
      "idx": 4,
      "shot": "s03",
      "text": "Yet India's Matsya six-thousand submersible is gearing up right now to plunge six kilometers down in December 2027.",
      "caption": "India's Matsya 6000 is gearing up to dive 6 km deep in December 2027.",
      "start": 32.17,
      "end": 39.611,
      "duration": 7.441
    },
    {
      "idx": 5,
      "shot": "s04",
      "text": "Over a thousand people summit Everest every single year, while fewer than thirty humans have ever touched this trench floor.",
      "caption": "1,000+ summit Everest every year\u2014fewer than 30 have touched this floor.",
      "start": 39.851,
      "end": 46.428,
      "duration": 6.577
    },
    {
      "idx": 6,
      "shot": "s04",
      "text": "Turns out, touching the sky is easier than exploring our own ocean.",
      "caption": "Touching the sky is easier than exploring our own ocean.",
      "start": 46.668,
      "end": 50.357,
      "duration": 3.688
    }
  ],
  "captions": [
    {
      "start": 0.2,
      "end": 4.315,
      "text": "This pitch-black trench swallows Everest"
    },
    {
      "start": 4.315,
      "end": 8.429,
      "text": "whole\u2014with 2 km of ocean above its peak."
    },
    {
      "start": 8.649,
      "end": 12.763,
      "text": "11,000 m down, sunlight dies at"
    },
    {
      "start": 12.763,
      "end": 17.143,
      "text": "1 km\u2014leaving 10 km of black void."
    },
    {
      "start": 17.343,
      "end": 21.412,
      "text": "Pressure hits 1,000x sea level: 5"
    },
    {
      "start": 21.412,
      "end": 25.85,
      "text": "heavy cars crushing 1 postage stamp."
    },
    {
      "start": 26.09,
      "end": 28.629,
      "text": "No fish can survive"
    },
    {
      "start": 28.629,
      "end": 31.97,
      "text": "deeper than 8,200 meters."
    },
    {
      "start": 32.17,
      "end": 35.781,
      "text": "India's Matsya 6000 is gearing up"
    },
    {
      "start": 35.781,
      "end": 39.611,
      "text": "to dive 6 km deep in December 2027."
    },
    {
      "start": 39.851,
      "end": 43.421,
      "text": "1,000+ summit Everest every year\u2014fewer"
    },
    {
      "start": 43.421,
      "end": 46.428,
      "text": "than 30 have touched this floor."
    },
    {
      "start": 46.668,
      "end": 48.412,
      "text": "Touching the sky is easier"
    },
    {
      "start": 48.412,
      "end": 50.357,
      "text": "than exploring our own ocean."
    }
  ]
};

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const invlerp = (a, b, v) => clamp((v - a) / Math.max(1e-6, b - a));
  const smoothstep = (e0, e1, x) => {
    const t = clamp((x - e0) / Math.max(1e-6, e1 - e0));
    return t * t * (3 - 2 * t);
  };
  const easeOutCubic = x => 1 - Math.pow(1 - clamp(x), 3);
  const easeInOutCubic = x => {
    const t = clamp(x);
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  };

  function hash(n) {
    const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return s - Math.floor(s);
  }

  // Marine snow particles drifting upward during vertical descents
  const SNOW = Array.from({ length: 95 }, (_, i) => ({
    x: hash(i * 2.13 + 4.1) * W,
    y: hash(i * 5.71 + 1.3) * H,
    z: 0.25 + hash(i * 7.89) * 0.75,
    r: 1.0 + Math.pow(hash(i * 11.4), 2.2) * 3.8,
    bio: hash(i * 19.7) > 0.78,
  }));

  function drawAbyssBg(ctx, imgEl, t, opts = {}) {
    ctx.fillStyle = '#010308';
    ctx.fillRect(0, 0, W, H);
    if (!imgEl || !imgEl.complete || !imgEl.naturalWidth) return;

    const scale = opts.scale ?? (1.03 + clamp(t * 0.012, 0, 0.14));
    const iw = imgEl.naturalWidth;
    const ih = imgEl.naturalHeight;
    const fit = Math.max(W / iw, H / ih) * scale;
    const dw = iw * fit;
    const dh = ih * fit;
    const ox = (W - dw) * 0.5 + (opts.panX ?? 0);
    const oy = (H - dh) * 0.5 + (opts.panY ?? 0);

    ctx.save();
    ctx.globalAlpha = opts.alpha ?? 1.0;
    ctx.drawImage(imgEl, ox, oy, dw, dh);

    if (opts.tint) {
      ctx.globalCompositeOperation = opts.tintBlend ?? 'multiply';
      ctx.fillStyle = opts.tint;
      ctx.fillRect(0, 0, W, H);
    }

    ctx.globalCompositeOperation = 'source-over';
    const vig = ctx.createRadialGradient(W * 0.5, H * 0.45, W * 0.22, W * 0.5, H * 0.5, H * 0.62);
    vig.addColorStop(0.0, 'rgba(0,0,0,0)');
    vig.addColorStop(1.0, `rgba(1,3,8,${opts.vig ?? 0.82})`);
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }

  function drawMarineSnow(ctx, t, opts = {}) {
    const speedY = opts.speedY ?? -90;
    const streak = opts.streak ?? 0;
    const alpha = opts.alpha ?? 0.55;
    if (alpha <= 0.01) return;

    ctx.save();
    for (const p of SNOW) {
      const px = ((p.x + Math.sin(t * 0.9 + p.y * 0.01) * 14) % W + W) % W;
      const py = ((p.y + speedY * p.z * t) % H + H) % H;
      ctx.globalAlpha = alpha * p.z * (0.65 + 0.35 * Math.sin(t * 2.5 + p.x));
      ctx.strokeStyle = p.bio ? '#22D3EE' : '#CBD5E1';
      ctx.fillStyle = p.bio ? '#22D3EE' : '#E2E8F0';
      if (streak > 1) {
        ctx.lineWidth = p.r * 0.7;
        ctx.beginPath();
        ctx.moveTo(px, py);
        ctx.lineTo(px, py + streak * p.z);
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.arc(px, py, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.restore();
  }

  // Sleek Right-Rail Vertical Bathymetry Depth HUD
  function drawDepthHUD(ctx, depthMeters, label = 'DEPTH', alpha = 1.0, accent = '#38BDF8') {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    const rx = W - 46;
    const topY = 175, botY = 740;

    // Fine vertical depth rail ticks
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.30)';
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(rx, topY); ctx.lineTo(rx, botY); ctx.stroke();

    for (let k = 0; k <= 11; k++) {
      const ty = lerp(topY, botY, k / 11);
      ctx.beginPath();
      ctx.moveTo(rx - (k % 2 === 0 ? 14 : 7), ty);
      ctx.lineTo(rx, ty);
      ctx.stroke();
    }

    // Moving active depth cursor
    const frac = clamp(depthMeters / 11000);
    const cy = lerp(topY, botY, frac);
    ctx.fillStyle = accent;
    ctx.shadowColor = accent;
    ctx.shadowBlur = 12;
    ctx.beginPath();
    ctx.moveTo(rx - 22, cy);
    ctx.lineTo(rx - 6, cy - 6);
    ctx.lineTo(rx - 6, cy + 6);
    ctx.closePath();
    ctx.fill();
    ctx.shadowColor = 'transparent';

    // Numeric telemetry at top right
    ctx.textAlign = 'right';
    ctx.font = '700 16px Jost, sans-serif';
    ctx.fillStyle = accent;
    ctx.fillText(label, rx - 14, topY - 46);
    ctx.font = '800 34px Jost, sans-serif';
    ctx.fillStyle = '#F8FAFC';
    ctx.fillText(`-${Math.round(depthMeters).toLocaleString()} m`, rx - 14, topY - 12);
    ctx.restore();
  }

  // Scene 1: Underwater Everest Datum Bracket (0m surface -> 2km submerged gap -> 8,848m base)
  function drawEverestDatum(ctx, t, prog, alpha = 1.0) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;

    // Ocean surface ripple datum line
    const surfY = 195;
    const peakY = 420;
    const bx = 135;

    ctx.strokeStyle = 'rgba(56, 189, 248, 0.72)';
    ctx.setLineDash([8, 8]);
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(60, surfY); ctx.lineTo(W - 60, surfY); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(60, peakY); ctx.lineTo(W - 60, peakY); ctx.stroke();
    ctx.setLineDash([]);

    // Bracket connecting Surface (0m) down to Everest Peak (-2,000m)
    const animH = lerp(surfY, peakY, easeOutCubic(clamp(prog)));
    ctx.strokeStyle = '#22D3EE';
    ctx.lineWidth = 3;
    ctx.shadowColor = '#22D3EE';
    ctx.shadowBlur = 14;
    ctx.beginPath();
    ctx.moveTo(bx - 12, surfY); ctx.lineTo(bx + 12, surfY);
    ctx.moveTo(bx, surfY); ctx.lineTo(bx, animH);
    ctx.moveTo(bx - 12, animH); ctx.lineTo(bx + 12, animH);
    ctx.stroke();
    ctx.shadowColor = 'transparent';

    ctx.textAlign = 'left';
    ctx.font = '700 18px Jost, sans-serif';
    ctx.fillStyle = '#7DD3FC';
    ctx.fillText('OCEAN SURFACE (0 m)', 72, surfY - 14);
    ctx.fillStyle = '#22D3EE';
    ctx.fillText('EVEREST SUMMIT (-2,087 m)', 72, peakY + 26);

    ctx.restore();
  }

  // Clean Bold Vertical Hero Callout (Never collides with captions below y=1480)
  function drawHeroCallout(ctx, kicker, bigVal, sub, y, alpha = 1.0, accent = '#22D3EE', opts = {}) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    const align = opts.align ?? 'center';
    const x = opts.x ?? W * 0.5;
    const size = opts.size ?? 84;

    // Soft feathered dark scrim backing for 100% crisp readability
    const bg = ctx.createRadialGradient(x, y - 10, 30, x, y - 10, 480);
    bg.addColorStop(0.0, 'rgba(1, 4, 10, 0.84)');
    bg.addColorStop(0.65, 'rgba(1, 4, 10, 0.42)');
    bg.addColorStop(1.0, 'rgba(1, 4, 10, 0)');
    ctx.fillStyle = bg;
    ctx.fillRect(0, y - 160, W, 300);

    ctx.textAlign = align;
    ctx.textBaseline = 'alphabetic';
    if (kicker) {
      ctx.font = '700 20px Jost, sans-serif';
      ctx.fillStyle = accent;
      ctx.fillText(kicker.toUpperCase(), x, y - size * 0.88);
    }
    ctx.font = `900 ${size}px Jost, sans-serif`;
    ctx.shadowColor = 'rgba(0,0,0,0.95)';
    ctx.shadowBlur = 26;
    ctx.fillStyle = '#FFFFFF';
    ctx.fillText(bigVal, x, y);
    ctx.shadowColor = 'transparent';

    // Crisp neon accent bar
    const bw = opts.barW ?? 140;
    const bx = align === 'center' ? x - bw * 0.5 : (align === 'right' ? x - bw : x);
    ctx.fillStyle = accent;
    ctx.fillRect(bx, y + 14, bw, 3.5);

    if (sub) {
      ctx.font = '600 24px Jost, sans-serif';
      ctx.fillStyle = 'rgba(226, 232, 240, 0.90)';
      ctx.fillText(sub, x, y + 52);
    }
    ctx.restore();
  }

  // Scene 3A: Volumetric Sweeping Cyan Sonar Cone across Mariana Snailfish
  function drawSonarSweep(ctx, t, ox = -80, oy = 340, alpha = 1.0) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.globalCompositeOperation = 'screen';

    const ang = 0.62 + Math.sin(t * 1.1) * 0.14;
    const len = 1480;
    const spread = 0.24;
    const x1 = ox + Math.cos(ang - spread) * len;
    const y1 = oy + Math.sin(ang - spread) * len;
    const x2 = ox + Math.cos(ang + spread) * len;
    const y2 = oy + Math.sin(ang + spread) * len;

    const sg = ctx.createRadialGradient(ox, oy, 20, ox, oy, len * 0.9);
    sg.addColorStop(0.0, 'rgba(34, 211, 238, 0.42)');
    sg.addColorStop(0.45, 'rgba(56, 189, 248, 0.16)');
    sg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = sg;
    ctx.beginPath();
    ctx.moveTo(ox, oy); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2); ctx.closePath();
    ctx.fill();

    // Expanding circular sonar ping rings
    ctx.globalCompositeOperation = 'source-over';
    for (let r = 0; r < 2; r++) {
      const p = ((t * 0.48 + r * 0.5) % 1);
      const rr = p * 980;
      ctx.strokeStyle = `rgba(34, 211, 238, ${(0.42 * (1 - p)).toFixed(3)})`;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.arc(W * 0.5, H * 0.46, rr, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.restore();
  }

  // Scene 3B: Dynamic Matsya 6000 Floodlight Cones
  function drawSubFloodlights(ctx, t, alpha = 1.0) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha * (0.85 + 0.15 * Math.sin(t * 3.1));
    ctx.globalCompositeOperation = 'screen';
    const lamps = [
      { x: 465, y: 1215, ang: 0.72, len: 920 },
      { x: 745, y: 1185, ang: 0.65, len: 920 },
    ];
    for (const L of lamps) {
      const g = ctx.createRadialGradient(L.x, L.y, 10, L.x, L.y, L.len);
      g.addColorStop(0.0, 'rgba(224, 242, 254, 0.36)');
      g.addColorStop(0.45, 'rgba(56, 189, 248, 0.12)');
      g.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(L.x, L.y);
      ctx.lineTo(L.x + Math.cos(L.ang - 0.18) * L.len, L.y + Math.sin(L.ang - 0.18) * L.len);
      ctx.lineTo(L.x + Math.cos(L.ang + 0.18) * L.len, L.y + Math.sin(L.ang + 0.18) * L.len);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }

  function drawGradeAndGrain(ctx, t, alpha = 0.022) {
    // Cold Abyssal Cyan-Obsidian grade wash + subtle cinema letterbox edge
    ctx.save();
    ctx.globalCompositeOperation = 'soft-light';
    ctx.globalAlpha = 0.24;
    const gr = ctx.createLinearGradient(0, 0, 0, H);
    gr.addColorStop(0.0, 'rgba(14, 116, 144, 0.45)');
    gr.addColorStop(0.55, 'rgba(2, 16, 32, 0.65)');
    gr.addColorStop(1.0, 'rgba(0, 2, 6, 0.96)');
    ctx.fillStyle = gr;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();

    if (alpha <= 0.002) return;
    ctx.save();
    const seed = Math.floor(t * 24);
    for (let i = 0; i < 60; i++) {
      const x = hash(i * 17.1 + seed) * W;
      const y = hash(i * 29.7 + seed) * H;
      ctx.fillStyle = i % 2 === 0 ? `rgba(255,255,255,${alpha})` : `rgba(0,0,0,${alpha * 1.4})`;
      ctx.fillRect(x, y, 2, 2);
    }
    ctx.restore();
  }

  // 9:16 Safe-Zone Documentary Subtitles (Clean Dark Scrim Whisper at y = 1585)
  function drawVerticalCaption(ctx, absTime, opts = {}) {
    const caps = BEATS.captions || [];
    let active = null;
    for (let i = 0; i < caps.length; i++) {
      if (absTime >= caps[i].start - 0.03 && absTime <= caps[i].end + 0.09) {
        active = caps[i];
        break;
      }
    }
    if (!active) return;

    const fadeIn = smoothstep(active.start - 0.03, active.start + 0.07, absTime);
    const fadeOut = 1.0 - smoothstep(active.end - 0.04, active.end + 0.09, absTime);
    const alpha = Math.min(fadeIn, fadeOut);
    if (alpha <= 0.02) return;

    const text = active.text;
    const cy = opts.y ?? 1575;
    const accent = opts.accent ?? 'rgba(34, 211, 238, 0.55)';

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.font = '700 36px Jost, sans-serif';
    const tw = Math.min(920, ctx.measureText(text).width);

    const g = ctx.createRadialGradient(W * 0.5, cy, tw * 0.16, W * 0.5, cy, Math.max(360, tw * 0.65));
    g.addColorStop(0.0, 'rgba(1, 4, 10, 0.88)');
    g.addColorStop(0.75, 'rgba(1, 4, 10, 0.50)');
    g.addColorStop(1.0, 'rgba(1, 4, 10, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(W * 0.5 - tw * 0.72, cy - 42, tw * 1.44, 84);

    ctx.shadowColor = 'rgba(0, 0, 0, 0.98)';
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 3;
    ctx.fillStyle = '#F8FAFC';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, W * 0.5, cy, 940);
    ctx.shadowColor = 'transparent';

    ctx.fillStyle = accent;
    ctx.fillRect(W * 0.5 - Math.min(140, tw * 0.24), cy + 28, Math.min(280, tw * 0.48), 2);
    ctx.restore();
  }

  return {
    W, H, BEATS, clamp, lerp, invlerp, smoothstep,
    easeOutCubic, easeInOutCubic, hash,
    drawAbyssBg, drawMarineSnow, drawDepthHUD, drawEverestDatum,
    drawHeroCallout, drawSonarSweep, drawSubFloodlights,
    drawGradeAndGrain, drawVerticalCaption
  };
})();
