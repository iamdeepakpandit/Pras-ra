// Shared Scale Comparison Rendering Engine (1920x1080 widescreen, pure black space backdrop)
window.SCALE = (() => {
  const W = 1920;
  const H = 1080;
  const BEATS = {
  "voice": "en-US-AndrewMultilingualNeural",
  "total_duration": 136.014,
  "shots": {
    "s01": {
      "start": 0.0,
      "end": 10.4
    },
    "s02": {
      "start": 10.4,
      "end": 27.419
    },
    "s03": {
      "start": 27.419,
      "end": 56.5
    },
    "s04": {
      "start": 56.5,
      "end": 71.838
    },
    "s05": {
      "start": 71.838,
      "end": 87.725
    },
    "s06": {
      "start": 87.725,
      "end": 113.413
    },
    "s07": {
      "start": 113.413,
      "end": 123.073
    },
    "s08": {
      "start": 123.073,
      "end": 136.014
    }
  },
  "lines": [
    {
      "idx": 0,
      "shot": "s01",
      "text": "Everything you've ever known, every person, every city, every ocean, lives on this one small dot.",
      "start": 0.45,
      "end": 7.415,
      "duration": 6.965
    },
    {
      "idx": 1,
      "shot": "s01",
      "text": "Now watch how small it really is.",
      "start": 7.765,
      "end": 9.55,
      "duration": 1.785
    },
    {
      "idx": 2,
      "shot": "s02",
      "text": "Earth is about 12,700 kilometers wide. Big enough for us.",
      "start": 10.4,
      "end": 15.213,
      "duration": 4.813
    },
    {
      "idx": 3,
      "shot": "s02",
      "text": "But the Sun is 109 times wider, and you could fit around 1 million Earths inside it.",
      "start": 15.563,
      "end": 20.91,
      "duration": 5.347
    },
    {
      "idx": 4,
      "shot": "s02",
      "text": "That Sun holds 99.8% of all the mass in our solar system.",
      "start": 21.29,
      "end": 26.699,
      "duration": 5.409
    },
    {
      "idx": 5,
      "shot": "s03",
      "text": "But the Sun is just an average star. Meet VY Canis Majoris, a red hypergiant about 3,000 light-years away.",
      "start": 27.419,
      "end": 36.338,
      "duration": 8.919
    },
    {
      "idx": 6,
      "shot": "s03",
      "text": "Estimates vary, but it's roughly 1,400 times wider than our Sun.",
      "start": 36.688,
      "end": 41.253,
      "duration": 4.564
    },
    {
      "idx": 7,
      "shot": "s03",
      "text": "If you put it at the center of our solar system, it would swallow everything out to the orbit of Saturn.",
      "start": 41.573,
      "end": 47.125,
      "duration": 5.553
    },
    {
      "idx": 8,
      "shot": "s03",
      "text": "Light, the fastest thing in the universe, circles our Sun in 15 seconds.",
      "start": 47.505,
      "end": 52.635,
      "duration": 5.13
    },
    {
      "idx": 9,
      "shot": "s03",
      "text": "Around this star, it would take about 6 hours.",
      "start": 52.935,
      "end": 55.72,
      "duration": 2.785
    },
    {
      "idx": 10,
      "shot": "s04",
      "text": "And that giant star? It's one speck in our galaxy, the Milky Way, which holds hundreds of billions of stars and stretches 100,000 light-years across.",
      "start": 56.5,
      "end": 66.244,
      "duration": 9.745
    },
    {
      "idx": 11,
      "shot": "s04",
      "text": "Even at the speed of light, crossing it would take you 100,000 years.",
      "start": 66.664,
      "end": 71.058,
      "duration": 4.393
    },
    {
      "idx": 12,
      "shot": "s05",
      "text": "Yet our galaxy is tiny too.",
      "start": 71.838,
      "end": 73.892,
      "duration": 2.054
    },
    {
      "idx": 13,
      "shot": "s05",
      "text": "IC 1101, a giant galaxy about a billion light-years away, may be around 4 million light-years wide\u2014dozens of times wider than the Milky Way, and holds trillions of stars.",
      "start": 74.192,
      "end": 86.945,
      "duration": 12.753
    },
    {
      "idx": 14,
      "shot": "s06",
      "text": "Galaxies gather into clusters, and clusters into superclusters.",
      "start": 87.725,
      "end": 92.747,
      "duration": 5.022
    },
    {
      "idx": 15,
      "shot": "s06",
      "text": "Our home, the Laniakea Supercluster, is over 500 million light-years across and holds about 100,000 galaxies.",
      "start": 93.067,
      "end": 101.823,
      "duration": 8.755
    },
    {
      "idx": 16,
      "shot": "s06",
      "text": "Between these giant structures are cosmic voids, like the Bo\u00f6tes Void, a hole 330 million light-years wide with almost nothing in it.",
      "start": 102.243,
      "end": 111.863,
      "duration": 9.621
    },
    {
      "idx": 17,
      "shot": "s07",
      "text": "And all of that sits inside the observable universe, about 93 billion light-years wide.",
      "start": 113.413,
      "end": 120.337,
      "duration": 6.924
    },
    {
      "idx": 18,
      "shot": "s07",
      "text": "Which is only the part we can see.",
      "start": 120.687,
      "end": 122.223,
      "duration": 1.536
    },
    {
      "idx": 19,
      "shot": "s08",
      "text": "Beyond it, the universe may go on far further, maybe forever.",
      "start": 123.073,
      "end": 127.489,
      "duration": 4.417
    },
    {
      "idx": 20,
      "shot": "s08",
      "text": "So next time your problems feel huge, remember this dot.",
      "start": 127.839,
      "end": 131.101,
      "duration": 3.262
    },
    {
      "idx": 21,
      "shot": "s08",
      "text": "What part of this blew your mind most? Tell me in the comments.",
      "start": 131.581,
      "end": 134.864,
      "duration": 3.284
    }
  ],
  "captions": [
    {
      "line": 0,
      "shot": "s01",
      "start": 0.45,
      "end": 2.576,
      "text": "Everything you've ever known,"
    },
    {
      "line": 0,
      "shot": "s01",
      "start": 2.576,
      "end": 5.362,
      "text": "every person, every city, every ocean,"
    },
    {
      "line": 0,
      "shot": "s01",
      "start": 5.362,
      "end": 7.415,
      "text": "lives on this one small dot."
    },
    {
      "line": 1,
      "shot": "s01",
      "start": 7.765,
      "end": 9.55,
      "text": "Now watch how small it really is."
    },
    {
      "line": 2,
      "shot": "s02",
      "start": 10.4,
      "end": 13.666,
      "text": "Earth is about 12,700 kilometers wide."
    },
    {
      "line": 2,
      "shot": "s02",
      "start": 13.666,
      "end": 15.213,
      "text": "Big enough for us."
    },
    {
      "line": 3,
      "shot": "s02",
      "start": 15.563,
      "end": 17.56,
      "text": "But the Sun is 109 times wider,"
    },
    {
      "line": 3,
      "shot": "s02",
      "start": 17.56,
      "end": 20.91,
      "text": "and you could fit around 1 million Earths inside it."
    },
    {
      "line": 4,
      "shot": "s02",
      "start": 21.29,
      "end": 26.699,
      "text": "That Sun holds 99.8% of all the mass in our solar system."
    },
    {
      "line": 5,
      "shot": "s03",
      "start": 27.419,
      "end": 30.477,
      "text": "But the Sun is just an average star."
    },
    {
      "line": 5,
      "shot": "s03",
      "start": 30.477,
      "end": 36.338,
      "text": "Meet VY Canis Majoris, a red hypergiant about 3,000 light-years away."
    },
    {
      "line": 6,
      "shot": "s03",
      "start": 36.688,
      "end": 40.311,
      "text": "Estimates vary, but it's roughly 1,400 times wider"
    },
    {
      "line": 6,
      "shot": "s03",
      "start": 40.311,
      "end": 41.253,
      "text": "than our Sun."
    },
    {
      "line": 7,
      "shot": "s03",
      "start": 41.573,
      "end": 44.16,
      "text": "If you put it at the center of our solar system,"
    },
    {
      "line": 7,
      "shot": "s03",
      "start": 44.16,
      "end": 47.125,
      "text": "it would swallow everything out to the orbit of Saturn."
    },
    {
      "line": 8,
      "shot": "s03",
      "start": 47.505,
      "end": 50.467,
      "text": "Light, the fastest thing in the universe,"
    },
    {
      "line": 8,
      "shot": "s03",
      "start": 50.467,
      "end": 52.635,
      "text": "circles our Sun in 15 seconds."
    },
    {
      "line": 9,
      "shot": "s03",
      "start": 52.935,
      "end": 55.72,
      "text": "Around this star, it would take about 6 hours."
    },
    {
      "line": 10,
      "shot": "s04",
      "start": 56.5,
      "end": 59.814,
      "text": "And that giant star? It's one speck in our galaxy,"
    },
    {
      "line": 10,
      "shot": "s04",
      "start": 59.814,
      "end": 63.129,
      "text": "the Milky Way, which holds hundreds of billions of"
    },
    {
      "line": 10,
      "shot": "s04",
      "start": 63.129,
      "end": 66.244,
      "text": "stars and stretches 100,000 light-years across."
    },
    {
      "line": 11,
      "shot": "s04",
      "start": 66.664,
      "end": 68.409,
      "text": "Even at the speed of light,"
    },
    {
      "line": 11,
      "shot": "s04",
      "start": 68.409,
      "end": 71.058,
      "text": "crossing it would take you 100,000 years."
    },
    {
      "line": 12,
      "shot": "s05",
      "start": 71.838,
      "end": 73.892,
      "text": "Yet our galaxy is tiny too."
    },
    {
      "line": 13,
      "shot": "s05",
      "start": 74.192,
      "end": 78.087,
      "text": "IC 1101, a giant galaxy about a billion light-years"
    },
    {
      "line": 13,
      "shot": "s05",
      "start": 78.087,
      "end": 82.134,
      "text": "away, may be around 4 million light-years wide\u2014dozens"
    },
    {
      "line": 13,
      "shot": "s05",
      "start": 82.134,
      "end": 84.731,
      "text": "of times wider than the Milky Way,"
    },
    {
      "line": 13,
      "shot": "s05",
      "start": 84.731,
      "end": 86.945,
      "text": "and holds trillions of stars."
    },
    {
      "line": 14,
      "shot": "s06",
      "start": 87.725,
      "end": 90.155,
      "text": "Galaxies gather into clusters,"
    },
    {
      "line": 14,
      "shot": "s06",
      "start": 90.155,
      "end": 92.747,
      "text": "and clusters into superclusters."
    },
    {
      "line": 15,
      "shot": "s06",
      "start": 93.067,
      "end": 95.986,
      "text": "Our home, the Laniakea Supercluster,"
    },
    {
      "line": 15,
      "shot": "s06",
      "start": 95.986,
      "end": 101.823,
      "text": "is over 500 million light-years across and holds about 100,000 galaxies."
    },
    {
      "line": 16,
      "shot": "s06",
      "start": 102.243,
      "end": 105.768,
      "text": "Between these giant structures are cosmic voids,"
    },
    {
      "line": 16,
      "shot": "s06",
      "start": 105.768,
      "end": 109.587,
      "text": "like the Bo\u00f6tes Void, a hole 330 million light-years"
    },
    {
      "line": 16,
      "shot": "s06",
      "start": 109.587,
      "end": 111.863,
      "text": "wide with almost nothing in it."
    },
    {
      "line": 17,
      "shot": "s07",
      "start": 113.413,
      "end": 117.6,
      "text": "And all of that sits inside the observable universe,"
    },
    {
      "line": 17,
      "shot": "s07",
      "start": 117.6,
      "end": 120.337,
      "text": "about 93 billion light-years wide."
    },
    {
      "line": 18,
      "shot": "s07",
      "start": 120.687,
      "end": 122.223,
      "text": "Which is only the part we can see."
    },
    {
      "line": 19,
      "shot": "s08",
      "start": 123.073,
      "end": 127.489,
      "text": "Beyond it, the universe may go on far further, maybe forever."
    },
    {
      "line": 20,
      "shot": "s08",
      "start": 127.839,
      "end": 130.033,
      "text": "So next time your problems feel huge,"
    },
    {
      "line": 20,
      "shot": "s08",
      "start": 130.033,
      "end": 131.101,
      "text": "remember this dot."
    },
    {
      "line": 21,
      "shot": "s08",
      "start": 131.581,
      "end": 133.593,
      "text": "What part of this blew your mind most?"
    },
    {
      "line": 21,
      "shot": "s08",
      "start": 133.593,
      "end": 134.864,
      "text": "Tell me in the comments."
    }
  ]
};

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const invlerp = (a, b, v) => clamp((v - a) / (b - a));
  const smoothstep = (e0, e1, x) => {
    const t = clamp((x - e0) / (e1 - e0));
    return t * t * (3 - 2 * t);
  };
  const easeOutCubic = x => 1 - Math.pow(1 - clamp(x), 3);
  const easeInOutCubic = x => {
    const t = clamp(x);
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  };
  const easeOutExpo = x => {
    const t = clamp(x);
    return t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
  };

  function hash(n) {
    const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return s - Math.floor(s);
  }
  function hash3(x, y, z) {
    const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453123;
    return s - Math.floor(s);
  }
  function noise3(x, y, z) {
    const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z);
    const fx = x - ix, fy = y - iy, fz = z - iz;
    const ux = fx * fx * (3 - 2 * fx);
    const uy = fy * fy * (3 - 2 * fy);
    const uz = fz * fz * (3 - 2 * fz);
    const c000 = hash3(ix, iy, iz), c100 = hash3(ix + 1, iy, iz);
    const c010 = hash3(ix, iy + 1, iz), c110 = hash3(ix + 1, iy + 1, iz);
    const c001 = hash3(ix, iy, iz + 1), c101 = hash3(ix + 1, iy, iz + 1);
    const c011 = hash3(ix, iy + 1, iz + 1), c111 = hash3(ix + 1, iy + 1, iz + 1);
    const x00 = c000 + (c100 - c000) * ux;
    const x10 = c010 + (c110 - c010) * ux;
    const x01 = c001 + (c101 - c001) * ux;
    const x11 = c011 + (c111 - c011) * ux;
    return lerp(lerp(x00, x10, uy), lerp(x01, x11, uy), uz);
  }
  function fbm3(x, y, z, octaves = 4) {
    let sum = 0, amp = 0.5, freq = 1.0, norm = 0;
    for (let i = 0; i < octaves; i++) {
      sum += amp * noise3(x * freq, y * freq, z * freq);
      norm += amp; amp *= 0.5; freq *= 2.04;
    }
    return sum / norm;
  }

  function roundRectPath(ctx, x, y, w, h, r) {
    const rr = Math.min(r, w * 0.5, h * 0.5);
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.lineTo(x + w - rr, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
    ctx.lineTo(x + w, y + h - rr);
    ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
    ctx.lineTo(x + rr, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
    ctx.lineTo(x, y + rr);
    ctx.quadraticCurveTo(x, y, x + rr, y);
    ctx.closePath();
  }

  // Clean pitch-black starfield with depth bokeh for continuous zoom-out parallax
  const STARS = Array.from({ length: 340 }, (_, i) => ({
    x: hash(i * 1.13 + 3.1) * W,
    y: hash(i * 2.71 + 7.4) * H,
    z: 0.14 + hash(i * 4.19 + 1.9) * 0.86,
    size: 0.45 + Math.pow(hash(i * 5.83 + 2.2), 2.8) * 2.2,
    twPhase: hash(i * 7.07) * Math.PI * 2,
    twSpeed: 0.7 + hash(i * 9.31) * 1.6,
    tint: i % 9 === 0 ? '#FDE68A' : (i % 5 === 0 ? '#93C5FD' : '#F8FAFC')
  }));

  function drawCleanBlackBg(ctx, t, opts = {}) {
    const zoom = opts.zoom ?? 1.0;
    const starAlpha = opts.stars ?? 0.82;
    const voidRadius = opts.voidRadius ?? 0; // dark cavity center cutout if needed

    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, W, H);

    if (starAlpha > 0.01) {
      ctx.save();
      for (let i = 0; i < STARS.length; i++) {
        const s = STARS[i];
        let px = s.x + (opts.driftX ?? 0) * s.z;
        let py = s.y + (opts.driftY ?? 0) * s.z;
        if (zoom !== 1.0) {
          px = W * 0.5 + (px - W * 0.5) * (1 + (zoom - 1) * s.z);
          py = H * 0.5 + (py - H * 0.5) * (1 + (zoom - 1) * s.z);
        }
        px = ((px % W) + W) % W;
        py = ((py % H) + H) % H;

        if (voidRadius > 10) {
          const vd = Math.hypot(px - (opts.voidX ?? W * 0.5), py - (opts.voidY ?? H * 0.5));
          if (vd < voidRadius) continue;
        }
        const tw = 0.45 + 0.55 * Math.sin(t * s.twSpeed + s.twPhase);
        ctx.globalAlpha = tw * (0.28 + 0.72 * s.z) * starAlpha;
        ctx.fillStyle = s.tint;
        ctx.beginPath();
        ctx.arc(px, py, s.size, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  // Deterministic Real-Time Video Sprite Sheet Player
  function drawVideoSprite(ctx, imgEl, cols, rows, maxFrames, prog, dx, dy, dw, dh, opts = {}) {
    if (!imgEl || !imgEl.complete || !imgEl.naturalWidth) return false;
    const alpha = opts.alpha ?? 1.0;
    if (alpha <= 0.01) return false;

    const total = Math.max(1, maxFrames || cols * rows);
    const fIdx = Math.min(total - 1, Math.max(0, Math.floor(clamp(prog) * total)));
    const c = fIdx % cols;
    const r = Math.floor(fIdx / cols);
    const cellW = imgEl.naturalWidth / cols;
    const cellH = imgEl.naturalHeight / rows;

    ctx.save();
    ctx.globalAlpha = alpha;
    if (opts.blend) ctx.globalCompositeOperation = opts.blend;
    if (opts.radius) {
      roundRectPath(ctx, dx, dy, dw, dh, opts.radius);
      ctx.clip();
    }
    if (opts.circle) {
      ctx.beginPath();
      ctx.arc(dx + dw * 0.5, dy + dh * 0.5, Math.min(dw, dh) * 0.495, 0, Math.PI * 2);
      ctx.clip();
    }

    const fitScale = opts.zoom ?? 1.0;
    const drawW = dw * fitScale;
    const drawH = dh * fitScale;
    const sx = c * cellW + 1;
    const sy = r * cellH + 1;
    ctx.drawImage(
      imgEl,
      sx, sy, cellW - 2, cellH - 2,
      dx + (dw - drawW) * 0.5, dy + (dh - drawH) * 0.5, drawW, drawH
    );

    if (opts.vignette) {
      const vg = ctx.createRadialGradient(
        dx + dw * 0.5, dy + dh * 0.5, Math.min(dw, dh) * 0.25,
        dx + dw * 0.5, dy + dh * 0.5, Math.max(dw, dh) * 0.62
      );
      vg.addColorStop(0.0, 'rgba(0,0,0,0)');
      vg.addColorStop(1.0, 'rgba(0,0,0,0.94)');
      ctx.fillStyle = vg;
      ctx.fillRect(dx, dy, dw, dh);
    }
    ctx.restore();
    return true;
  }

  function drawRealSceneBg(ctx, imgEl, t, opts = {}) {
    if (!imgEl || !imgEl.complete || !imgEl.naturalWidth) return false;
    const alpha = opts.alpha ?? 0.72;
    if (alpha <= 0.01) return false;

    const scale = opts.scale ?? (1.02 + Math.min(0.08, Math.max(0, t) * 0.004));
    const iw = imgEl.naturalWidth;
    const ih = imgEl.naturalHeight;
    const fit = Math.max(W / iw, H / ih) * scale;
    const dw = iw * fit;
    const dh = ih * fit;

    ctx.save();
    ctx.globalAlpha = alpha;
    if (opts.blend) ctx.globalCompositeOperation = opts.blend;
    ctx.drawImage(imgEl, (W - dw) * 0.5 + (opts.panX ?? 0), (H - dh) * 0.5 + (opts.panY ?? 0), dw, dh);
    if (opts.vignette !== false) {
      ctx.globalCompositeOperation = 'source-over';
      const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.24, W * 0.5, H * 0.5, W * 0.68);
      vig.addColorStop(0, 'rgba(0,0,0,0)');
      vig.addColorStop(1, 'rgba(0,0,0,0.92)');
      ctx.fillStyle = vig;
      ctx.fillRect(0, 0, W, H);
    }
    ctx.restore();
    return true;
  }

  // Clean Floating Documentary Clip Picture-in-Picture / Evidence Window (HUD Telemetry Aesthetic)
  function drawRealClipCard(ctx, x, y, w, h, imgEl, tagText, accent, alpha, spriteCfg = null, prog = 0) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.shadowColor = 'rgba(0, 0, 0, 0.85)';
    ctx.shadowBlur = 28;
    ctx.shadowOffsetY = 10;

    roundRectPath(ctx, x, y, w, h, 14);
    ctx.fillStyle = '#03060E';
    ctx.fill();
    ctx.shadowColor = 'transparent';

    ctx.save();
    roundRectPath(ctx, x, y, w, h, 14);
    ctx.clip();
    if (spriteCfg) {
      drawVideoSprite(ctx, imgEl, spriteCfg.cols, spriteCfg.rows, spriteCfg.frames, prog, x, y, w, h, { zoom: spriteCfg.zoom ?? 1.03 });
    } else if (imgEl && imgEl.complete && imgEl.naturalWidth) {
      const scale = Math.max(w / imgEl.naturalWidth, h / imgEl.naturalHeight) * 1.05;
      const dw = imgEl.naturalWidth * scale;
      const dh = imgEl.naturalHeight * scale;
      ctx.drawImage(imgEl, x + (w - dw) * 0.5, y + (h - dh) * 0.5, dw, dh);
    }
    // Subtle dark gradient bottom strip for tag readability
    const fg = ctx.createLinearGradient(0, y + h - 46, 0, y + h);
    fg.addColorStop(0, 'rgba(0,0,0,0)');
    fg.addColorStop(1, 'rgba(0,0,0,0.88)');
    ctx.fillStyle = fg;
    ctx.fillRect(x, y + h - 46, w, 46);
    ctx.restore();

    roundRectPath(ctx, x, y, w, h, 14);
    ctx.strokeStyle = accent ?? 'rgba(56, 189, 248, 0.45)';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    if (tagText) {
      ctx.font = '700 13px Jost, sans-serif';
      ctx.fillStyle = accent ?? '#38BDF8';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.beginPath();
      ctx.arc(x + 16, y + h - 18, 4, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#E2E8F0';
      ctx.fillText(tagText.toUpperCase(), x + 28, y + h - 18);
    }
    ctx.restore();
  }

  // Prominent Screenshot-Able Scale Numbers Badge ("109x", "1,400x", "100,000 LIGHT-YEARS", etc.)
  function drawScaleStamp(ctx, x, y, bigNumber, titleText, subText, accent = '#38BDF8', alpha = 1.0, align = 'left') {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;

    ctx.textAlign = align;
    ctx.textBaseline = 'alphabetic';

    // Top tiny category label
    if (titleText) {
      ctx.font = '700 17px Jost, sans-serif';
      ctx.fillStyle = accent;
      ctx.fillText(titleText.toUpperCase(), x, y - 62);
    }

    // Giant shareable figure
    ctx.font = '800 68px Jost, sans-serif';
    ctx.shadowColor = 'rgba(0, 0, 0, 0.90)';
    ctx.shadowBlur = 24;
    ctx.fillStyle = '#FFFFFF';
    ctx.fillText(bigNumber, x, y);
    ctx.shadowColor = 'transparent';

    // Crisp accent rule + sub metric
    if (subText) {
      ctx.font = '600 22px Jost, sans-serif';
      ctx.fillStyle = 'rgba(226, 232, 240, 0.88)';
      ctx.fillText(subText, x, y + 32);
    }
    ctx.restore();
  }

  // Clean Scale Comparison Bracket Connecting Small Object (x1,r1) -> Huge Object (x2,r2)
  function drawScaleBracket(ctx, x1, y1, r1, x2, y2, r2, label, color = '#38BDF8', alpha = 1.0) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.8;
    ctx.setLineDash([6, 6]);
    const mx = (x1 + x2) * 0.5;
    const my = Math.min(y1 - r1, y2 - r2) - 42;
    ctx.beginPath();
    ctx.moveTo(x1, y1 - r1 - 12);
    ctx.lineTo(x1, my);
    ctx.lineTo(x2, my);
    ctx.lineTo(x2, y2 - r2 - 14);
    ctx.stroke();
    ctx.setLineDash([]);

    if (label) {
      ctx.font = '700 18px Jost, sans-serif';
      const tw = ctx.measureText(label).width + 32;
      roundRectPath(ctx, mx - tw * 0.5, my - 16, tw, 32, 16);
      ctx.fillStyle = 'rgba(2, 6, 16, 0.92)';
      ctx.fill();
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.4;
      ctx.stroke();

      ctx.fillStyle = '#F8FAFC';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(label, mx, my + 1);
    }
    ctx.restore();
  }

  // Procedural 3D Earth (High-Resolution Sphere + Optional Galileo Overlay)
  const TEX_W = 512;
  const TEX_H = 256;
  let earthCache = null;
  let offCanvas = null;
  let offCtx = null;
  let offImgData = null;

  function lobe(lon, lat, clon, clat, rx, ry, rot = 0) {
    let dlon = lon - clon;
    if (dlon > Math.PI) dlon -= Math.PI * 2;
    if (dlon < -Math.PI) dlon += Math.PI * 2;
    const dlat = lat - clat;
    const c = Math.cos(rot), s = Math.sin(rot);
    const x = (dlon * c - dlat * s) / rx;
    const y = (dlon * s + dlat * c) / ry;
    const d2 = x * x + y * y;
    return d2 < 2.2 ? Math.exp(-d2 * 1.85) : 0;
  }

  function ensureEarthTextures() {
    if (earthCache) return earthCache;
    const N = TEX_W * TEX_H;
    const colR = new Uint8Array(N);
    const colG = new Uint8Array(N);
    const colB = new Uint8Array(N);
    const waterMask = new Uint8Array(N);
    const cloudVal = new Uint8Array(N);

    for (let y = 0; y < TEX_H; y++) {
      const v = (y + 0.5) / TEX_H;
      const lat = (0.5 - v) * Math.PI;
      const cosLat = Math.cos(lat), sinLat = Math.sin(lat);
      for (let x = 0; x < TEX_W; x++) {
        const u = (x + 0.5) / TEX_W;
        const lon = (u - 0.5) * Math.PI * 2;
        const ux = cosLat * Math.cos(lon);
        const uy = sinLat;
        const uz = cosLat * Math.sin(lon);

        let landMass = 0;
        landMass += lobe(lon, lat, -1.78, 0.76, 0.52, 0.34, -0.25) * 0.95;
        landMass += lobe(lon, lat, -1.55, 0.36, 0.18, 0.16, -0.55) * 0.72;
        landMass += lobe(lon, lat, -1.04, -0.28, 0.25, 0.42, -0.22) * 0.95;
        landMass += lobe(lon, lat, -0.72, 1.24, 0.28, 0.14, 0.2) * 0.85;
        landMass += lobe(lon, lat, 0.32, 0.08, 0.36, 0.38, -0.1) * 0.92;
        landMass += lobe(lon, lat, 0.42, -0.32, 0.20, 0.28, 0.1) * 0.85;
        landMass += lobe(lon, lat, 0.30, 0.86, 0.32, 0.22, 0.15) * 0.86;
        landMass += lobe(lon, lat, 1.48, 0.84, 0.88, 0.34, 0.06) * 0.96;
        landMass += lobe(lon, lat, 1.38, 0.36, 0.18, 0.22, 0.0) * 0.80;
        landMass += lobe(lon, lat, 1.88, 0.18, 0.24, 0.18, -0.3) * 0.68;
        landMass += lobe(lon, lat, 2.34, -0.44, 0.28, 0.19, 0.12) * 0.92;
        if (lat < -1.16) landMass += (-(lat + 1.16) * 3.2);

        const nMacro = fbm3(ux * 3.4 + 2.1, uy * 3.4 + 1.3, uz * 3.4 + 0.7, 5);
        const nDetail = fbm3(ux * 11.0 + 5.2, uy * 11.0 - 3.1, uz * 11.0 + 1.9, 3);
        const h = landMass * 0.72 + nMacro * 0.48 + nDetail * 0.16;
        const idx = y * TEX_W + x;

        const seaLevel = 0.62;
        if (h <= seaLevel) {
          waterMask[idx] = 1;
          const shelf = clamp((h - (seaLevel - 0.16)) / 0.16);
          const deep = clamp((seaLevel - h) / 0.45);
          colR[idx] = (lerp(6, 28, Math.pow(shelf, 2.4)) * (1 - deep * 0.25)) | 0;
          colG[idx] = (lerp(42, 188, Math.pow(shelf, 1.9)) * (1 - deep * 0.2)) | 0;
          colB[idx] = (lerp(116, 232, Math.pow(shelf, 1.45)) * (1 - deep * 0.18)) | 0;
        } else {
          waterMask[idx] = 0;
          const alt = clamp((h - seaLevel) / 0.55);
          const polar = clamp((Math.abs(lat) + alt * 0.22 - 1.12) / 0.18);
          const desertBand = Math.exp(-Math.pow((Math.abs(lat) - 0.40) / 0.24, 2));
          const aridity = clamp((nMacro * 1.15 - 0.42) * 2.1) * desertBand;

          let rC = lerp(24, 58, nDetail);
          let gC = lerp(116, 172, nMacro);
          let bC = lerp(48, 66, nDetail);
          rC = lerp(rC, 214, aridity * 0.85);
          gC = lerp(gC, 172, aridity * 0.82);
          bC = lerp(bC, 108, aridity * 0.82);

          const mtn = clamp((alt - 0.46) / 0.36);
          rC = lerp(rC, 142, mtn * 0.72);
          gC = lerp(gC, 134, mtn * 0.72);
          bC = lerp(bC, 124, mtn * 0.72);

          const snow = clamp(Math.max(polar, (alt - 0.74) * 3.2));
          rC = lerp(rC, 242, snow);
          gC = lerp(gC, 248, snow);
          bC = lerp(bC, 255, snow);

          colR[idx] = clamp(rC, 0, 255) | 0;
          colG[idx] = clamp(gC, 0, 255) | 0;
          colB[idx] = clamp(bC, 0, 255) | 0;
        }

        const swirl = fbm3(ux * 3.1 + 4.4, uy * 3.8 + 1.2, uz * 3.1 - 2.3, 4);
        const wisp = fbm3(ux * 7.6 + swirl * 1.4, uy * 9.2, uz * 7.6 - swirl * 1.4, 3);
        cloudVal[idx] = clamp((wisp - 0.48) * 3.6) * 255 | 0;
      }
    }
    earthCache = { colR, colG, colB, waterMask, cloudVal };
    return earthCache;
  }

  function renderEarth3DBuffer(radius, t, opts = {}) {
    const tex = ensureEarthTextures();
    const bufSize = clamp(Math.round(radius * 2), 96, 440);
    if (!offCanvas || offCanvas.width !== bufSize) {
      offCanvas = document.createElement('canvas');
      offCanvas.width = bufSize;
      offCanvas.height = bufSize;
      offCtx = offCanvas.getContext('2d');
      offImgData = offCtx.createImageData(bufSize, bufSize);
    }
    const data = offImgData.data;
    const invR = 1.0 / (bufSize * 0.5);
    const spin = (opts.spin ?? t * 0.16);
    const cloudSpin = spin + t * 0.036;
    const tilt = 0.28;
    const cosT = Math.cos(tilt), sinT = Math.sin(tilt);

    let lx = opts.lx ?? -0.66, ly = opts.ly ?? -0.26, lz = opts.lz ?? 0.69;
    const lLen = Math.hypot(lx, ly, lz);
    lx /= lLen; ly /= lLen; lz /= lLen;

    const { colR, colG, colB, waterMask, cloudVal } = tex;
    const hx = lx, hy = ly, hz = lz + 1.0;
    const hLen = Math.hypot(hx, hy, hz);
    const nhx = hx / hLen, nhy = hy / hLen, nhz = hz / hLen;

    for (let py = 0; py < bufSize; py++) {
      const ny = (py + 0.5) * invR - 1.0;
      const ny2 = ny * ny;
      for (let px = 0; px < bufSize; px++) {
        const nx = (px + 0.5) * invR - 1.0;
        const r2 = nx * nx + ny2;
        const pIdx = (py * bufSize + px) * 4;
        if (r2 >= 1.0) {
          data[pIdx + 3] = 0;
          continue;
        }
        const nz = Math.sqrt(1.0 - r2);
        const edgeA = r2 > 0.96 ? clamp((1.0 - r2) / 0.04) : 1.0;

        const wy = ny * cosT - nz * sinT;
        const wz = ny * sinT + nz * cosT;
        const wx = nx;

        const phi = Math.atan2(wx, wz);
        const lat = Math.asin(clamp(wy, -1, 1));
        const vCoord = 0.5 - lat / Math.PI;
        const ty = clamp((vCoord * TEX_H) | 0, 0, TEX_H - 1);

        let uLon = (phi + spin) / (Math.PI * 2);
        uLon = uLon - Math.floor(uLon);
        const tx = clamp((uLon * TEX_W) | 0, 0, TEX_W - 1);
        const idx = ty * TEX_W + tx;

        let uCLon = (phi + cloudSpin) / (Math.PI * 2);
        uCLon = uCLon - Math.floor(uCLon);
        const tcx = clamp((uCLon * TEX_W) | 0, 0, TEX_W - 1);
        const cAlpha = cloudVal[ty * TEX_W + tcx] / 255.0;

        const ndl = nx * lx + ny * ly + nz * lz;
        const diff = ndl > 0 ? Math.pow(ndl, 0.85) * 1.18 : 0.05;
        const shDark = cAlpha * 0.22 * clamp(ndl);

        const isWater = waterMask[idx] === 1;
        const specDot = Math.max(0.0, nx * nhx + ny * nhy + nz * nhz);
        const spec = isWater ? Math.pow(specDot, 36.0) * 0.55 * (1.0 - cAlpha) * clamp(ndl * 3.0) : 0.0;

        let rOut = colR[idx] * diff * (1.0 - shDark) + spec * 245;
        let gOut = colG[idx] * diff * (1.0 - shDark) + spec * 250;
        let bOut = colB[idx] * diff * (1.0 - shDark) + spec * 255;

        const cloudLit = clamp(ndl + 0.16, 0.08, 1.0);
        rOut = lerp(rOut, 245 * cloudLit + 12, cAlpha * 0.86);
        gOut = lerp(gOut, 250 * cloudLit + 18, cAlpha * 0.86);
        bOut = lerp(bOut, 255 * cloudLit + 28, cAlpha * 0.86);

        const fresnel = Math.pow(1.0 - nz, 3.0);
        const sunSide = clamp(ndl + 0.42, 0.0, 1.0);
        rOut += fresnel * 48 * sunSide;
        gOut += fresnel * (175 * sunSide + 28);
        bOut += fresnel * (255 * sunSide + 58);

        data[pIdx]     = rOut > 255 ? 255 : (rOut < 0 ? 0 : rOut | 0);
        data[pIdx + 1] = gOut > 255 ? 255 : (gOut < 0 ? 0 : gOut | 0);
        data[pIdx + 2] = bOut > 255 ? 255 : (bOut < 0 ? 0 : bOut | 0);
        data[pIdx + 3] = Math.round(edgeA * 255);
      }
    }
    offCtx.putImageData(offImgData, 0, 0);
    return offCanvas;
  }

  function drawEarth3D(ctx, cx, cy, r, t, opts = {}) {
    if (r <= 0.4) return;
    ctx.save();
    ctx.translate(cx, cy);

    const haloR = Math.max(8, r * 2.2);
    const halo = ctx.createRadialGradient(0, 0, r * 0.5, 0, 0, haloR);
    halo.addColorStop(0.0, 'rgba(56, 189, 248, 0.55)');
    halo.addColorStop(0.42, 'rgba(14, 165, 233, 0.22)');
    halo.addColorStop(1.0, 'rgba(14, 165, 233, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(0, 0, haloR, 0, Math.PI * 2); ctx.fill();

    if (r < 5.5) {
      // Tiny glowing Pale Blue Dot representation (Crisp pinpoint dot on pure black!)
      const dotR = Math.max(2.0, r);
      const dg = ctx.createRadialGradient(-dotR * 0.25, -dotR * 0.25, 0, 0, 0, dotR);
      dg.addColorStop(0.0, '#E0F2FE');
      dg.addColorStop(0.45, '#38BDF8');
      dg.addColorStop(1.0, '#0284C7');
      ctx.fillStyle = dg;
      ctx.beginPath(); ctx.arc(0, 0, dotR, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      return;
    }

    const sphereBuf = renderEarth3DBuffer(r, t, opts);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(sphereBuf, -r, -r, r * 2, r * 2);
    ctx.restore();
  }

  // High-Res Procedural Star Photosphere Buffer (crisp granulation & flaring plasma cells for Sun & Hypergiants)
  let starCanvas = null, starCtx = null, starImgData = null;
  function renderStarSurfaceBuffer(radius, t, isHyper) {
    const sz = clamp(Math.round(radius * 2), 96, 420);
    if (!starCanvas || starCanvas.width !== sz) {
      starCanvas = document.createElement('canvas');
      starCanvas.width = sz;
      starCanvas.height = sz;
      starCtx = starCanvas.getContext('2d');
      starImgData = starCtx.createImageData(sz, sz);
    }
    const data = starImgData.data;
    const invR = 1.0 / (sz * 0.5);
    const freq = isHyper ? 4.2 : 6.8;
    const spin = t * (isHyper ? 0.035 : 0.08);
    const cosS = Math.cos(spin), sinS = Math.sin(spin);

    for (let py = 0; py < sz; py++) {
      const ny = (py + 0.5) * invR - 1.0;
      const ny2 = ny * ny;
      for (let px = 0; px < sz; px++) {
        const nx = (px + 0.5) * invR - 1.0;
        const r2 = nx * nx + ny2;
        const pIdx = (py * sz + px) * 4;
        if (r2 >= 1.0) {
          data[pIdx + 3] = 0;
          continue;
        }
        const nz = Math.sqrt(1.0 - r2);
        const rx = nx * cosS - nz * sinS;
        const rz = nx * sinS + nz * cosS;

        const macro = fbm3(rx * freq + 1.4, ny * freq - 0.8, rz * freq + 2.1, 4);
        const fine = fbm3(rx * freq * 2.7 + 4.1, ny * freq * 2.7 + 1.2, rz * freq * 2.7, 3);
        const ridge = 1.0 - Math.abs(fine - 0.5) * 2.0;
        const lum = clamp(macro * 0.78 + Math.pow(ridge, 2.2) * 0.42);
        const limb = Math.pow(nz, isHyper ? 0.42 : 0.50);
        const edgeA = r2 > 0.96 ? clamp((1.0 - r2) / 0.04) : 1.0;

        let rC, gC, bC;
        if (isHyper) {
          // Deep Incandescent Crimson / Blazing Amber / White-Hot Hypergiant Convection Cells
          rC = lerp(95, 255, Math.pow(lum, 0.65)) * (0.38 + 0.62 * limb);
          gC = lerp(12, 195, Math.pow(lum, 1.38)) * (0.24 + 0.76 * limb);
          bC = lerp(6, 92, Math.pow(lum, 2.3)) * (0.16 + 0.84 * limb);
        } else {
          // High-Contrast Incandescent Solar Photosphere with dark sunspot pores & bright white-gold filigree
          const hot = Math.pow(lum, 0.82);
          rC = lerp(155, 255, hot) * (0.42 + 0.58 * limb);
          gC = lerp(48, 232, Math.pow(lum, 1.15)) * (0.30 + 0.70 * limb);
          bC = lerp(8, 138, Math.pow(lum, 2.15)) * (0.18 + 0.82 * limb);
        }

        data[pIdx]     = clamp(rC, 0, 255) | 0;
        data[pIdx + 1] = clamp(gC, 0, 255) | 0;
        data[pIdx + 2] = clamp(bC, 0, 255) | 0;
        data[pIdx + 3] = Math.round(edgeA * 255);
      }
    }
    starCtx.putImageData(starImgData, 0, 0);
    return starCanvas;
  }

  // Blazing Procedural + Real NASA SDO Sun / Hypergiant Star Renderer with Corona Edge Flames & Prominence Loops
  function drawStarSphere(ctx, cx, cy, r, t, opts = {}) {
    if (r < 0.8) return;
    const isHyper = !!opts.isHypergiant;
    const sdoImg = opts.sdoImg ?? null;
    const sdoProg = opts.sdoProg ?? ((t * 0.08) % 1.0);
    const alpha = opts.alpha ?? 1.0;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx, cy);

    // 1. Deep Atmospheric Outer Corona + Volumetric Solar Wind Rays
    const coronaScale = isHyper ? 1.72 : 1.62;
    const corona = ctx.createRadialGradient(0, 0, r * 0.84, 0, 0, r * coronaScale);
    if (isHyper) {
      corona.addColorStop(0.0, 'rgba(255, 135, 45, 0.72)');
      corona.addColorStop(0.28, 'rgba(234, 48, 22, 0.34)');
      corona.addColorStop(0.65, 'rgba(136, 19, 19, 0.12)');
      corona.addColorStop(1.0, 'rgba(69, 10, 10, 0)');
    } else {
      corona.addColorStop(0.0, 'rgba(255, 245, 150, 0.78)');
      corona.addColorStop(0.26, 'rgba(251, 146, 20, 0.40)');
      corona.addColorStop(0.62, 'rgba(220, 38, 38, 0.14)');
      corona.addColorStop(1.0, 'rgba(154, 52, 18, 0)');
    }
    ctx.fillStyle = corona;
    ctx.beginPath(); ctx.arc(0, 0, r * coronaScale, 0, Math.PI * 2); ctx.fill();

    // 2. Fiery Additive Solar Flames, Magnetic Prominence Arches & Erupting Limb Plumes
    if (r > 20) {
      ctx.save();
      ctx.globalCompositeOperation = 'screen';

      // Continuous jagged flickering chromosphere fire ring around edge
      const numFlames = isHyper ? 42 : 48;
      for (let i = 0; i < numFlames; i++) {
        const baseA = (i / numFlames) * Math.PI * 2;
        const wobble = Math.sin(t * (1.2 + (i % 5) * 0.35) + i * 1.9) * 0.04;
        const ang = baseA + wobble;
        const flicker = 0.5 + 0.5 * Math.sin(t * (2.4 + (i % 4) * 0.7) + i * 3.1);
        const flameLen = r * (0.048 + flicker * (isHyper ? 0.095 : 0.115));
        const flameW = r * (0.045 + (i % 3) * 0.018);

        ctx.save();
        ctx.rotate(ang);
        const fx = r * 0.965;
        const tipX = r * 0.965 + flameLen;
        const fg = ctx.createLinearGradient(fx, 0, tipX, 0);
        if (isHyper) {
          fg.addColorStop(0.0, 'rgba(255, 220, 140, 0.85)');
          fg.addColorStop(0.45, 'rgba(249, 115, 22, 0.65)');
          fg.addColorStop(1.0, 'rgba(220, 38, 38, 0)');
        } else {
          fg.addColorStop(0.0, 'rgba(255, 252, 210, 0.92)');
          fg.addColorStop(0.42, 'rgba(251, 146, 15, 0.72)');
          fg.addColorStop(1.0, 'rgba(234, 88, 12, 0)');
        }
        ctx.fillStyle = fg;
        ctx.beginPath();
        ctx.moveTo(fx - 2, -flameW);
        ctx.quadraticCurveTo(fx + flameLen * 0.45, -flameW * 0.45, tipX, Math.sin(t * 3 + i) * flameW * 0.35);
        ctx.quadraticCurveTo(fx + flameLen * 0.45, flameW * 0.45, fx - 2, flameW);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }

      // Arched Magnetic Solar Prominence Loops erupting from active regions!
      const numLoops = isHyper ? 8 : 10;
      for (let k = 0; k < numLoops; k++) {
        const a0 = (k / numLoops) * Math.PI * 2 + 0.28 + Math.sin(t * 0.12 + k) * 0.08;
        const span = 0.14 + (k % 3) * 0.05;
        const lift = 1.08 + 0.10 * (0.5 + 0.5 * Math.sin(t * 1.1 + k * 2.4));
        const p1x = Math.cos(a0 - span) * (r * 0.97);
        const p1y = Math.sin(a0 - span) * (r * 0.97);
        const p2x = Math.cos(a0 + span) * (r * 0.97);
        const p2y = Math.sin(a0 + span) * (r * 0.97);
        const cxm = Math.cos(a0) * (r * lift);
        const cym = Math.sin(a0) * (r * lift);

        ctx.strokeStyle = isHyper ? 'rgba(255, 125, 45, 0.62)' : 'rgba(253, 210, 95, 0.75)';
        ctx.lineWidth = Math.max(1.8, r * 0.015);
        ctx.beginPath();
        ctx.moveTo(p1x, p1y);
        ctx.quadraticCurveTo(cxm, cym, p2x, p2y);
        ctx.stroke();

        // Hot inner core filament inside arch
        ctx.strokeStyle = 'rgba(255, 250, 220, 0.55)';
        ctx.lineWidth = Math.max(1.0, r * 0.006);
        ctx.stroke();
      }
      ctx.restore();
    }

    // 3. Crisp Spherical Body Clip + Living Convection Surface
    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.clip();

    if (r > 14) {
      const buf = renderStarSurfaceBuffer(r, t, isHyper);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(buf, -r, -r, r * 2, r * 2);
    } else {
      const gSmall = ctx.createRadialGradient(-r * 0.25, -r * 0.25, 0, 0, 0, r);
      gSmall.addColorStop(0, isHyper ? '#FFEDD5' : '#FEF9C3');
      gSmall.addColorStop(0.5, isHyper ? '#EF4444' : '#FACC15');
      gSmall.addColorStop(1, isHyper ? '#7F1D1D' : '#EA580C');
      ctx.fillStyle = gSmall;
      ctx.fillRect(-r, -r, r * 2, r * 2);
    }

    // Blend real NASA SDO solar plasma filament texture onto star disk!
    if (sdoImg && sdoImg.complete && sdoImg.naturalWidth && r > 22) {
      drawVideoSprite(ctx, sdoImg, 6, 4, 24, sdoProg, -r * 1.15, -r * 1.15, r * 2.30, r * 2.30, {
        alpha: isHyper ? 0.42 : 0.76,
        blend: 'screen'
      });
    }

    // Glowing Chromosphere Inner Rim Fire Highlight (makes edge flames join organically!)
    const rimFire = ctx.createRadialGradient(0, 0, r * 0.78, 0, 0, r);
    rimFire.addColorStop(0.0, 'rgba(0,0,0,0)');
    rimFire.addColorStop(0.75, isHyper ? 'rgba(120, 15, 10, 0.32)' : 'rgba(180, 50, 5, 0.22)');
    rimFire.addColorStop(0.95, isHyper ? 'rgba(255, 120, 40, 0.45)' : 'rgba(255, 225, 120, 0.55)');
    rimFire.addColorStop(1.0, 'rgba(255, 245, 200, 0.72)');
    ctx.fillStyle = rimFire;
    ctx.fillRect(-r, -r, r * 2, r * 2);
    ctx.restore();

    ctx.restore();
  }

  // Swirl of glowing tiny blue Earth dots filling the inside of the Sun ("1,000,000 Earths")
  function drawMillionEarthDotFill(ctx, cx, cy, sunR, revealProg, t) {
    if (revealProg <= 0.02 || sunR < 40) return;
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, sunR * 0.94, 0, Math.PI * 2);
    ctx.clip();

    // Subtle dark glass cavity cutaway inside half the Sun so tiny cyan Earths dazzle
    const count = Math.floor(420 * easeOutCubic(revealProg));
    for (let i = 0; i < count; i++) {
      const u = hash(i * 1.91 + 0.3);
      const ang = hash(i * 5.17 + 1.2) * Math.PI * 2 + t * 0.06;
      const dist = Math.sqrt(u) * sunR * 0.90;
      const ex = cx + Math.cos(ang) * dist;
      const ey = cy + Math.sin(ang) * dist;
      const tw = 0.65 + 0.35 * Math.sin(t * 3.0 + i);
      ctx.globalAlpha = revealProg * tw * 0.92;
      ctx.fillStyle = i % 5 === 0 ? '#E0F2FE' : '#38BDF8';
      ctx.beginPath();
      ctx.arc(ex, ey, clamp(sunR * 0.011, 1.4, 3.2), 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  // Saturn's Orbit Ring & Mini Ringed Planet inside VY Canis Majoris Comparison
  function drawSaturnOrbit(ctx, cx, cy, orbitRx, orbitRy, satAngle, alpha = 1.0) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx, cy);

    // Crisp dashed elliptical orbit trace
    ctx.strokeStyle = 'rgba(253, 224, 71, 0.72)';
    ctx.lineWidth = 2.2;
    ctx.setLineDash([10, 8]);
    ctx.beginPath();
    ctx.ellipse(0, 0, orbitRx, orbitRy, -0.06, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);

    // Miniature ringed Saturn orbiting along the rim
    const sx = Math.cos(satAngle) * orbitRx;
    const sy = Math.sin(satAngle) * orbitRy;
    ctx.save();
    ctx.translate(sx, sy);
    ctx.rotate(-0.28);

    // Planet glow
    const sg = ctx.createRadialGradient(0, 0, 2, 0, 0, 26);
    sg.addColorStop(0, 'rgba(253, 230, 138, 0.55)');
    sg.addColorStop(1, 'rgba(253, 230, 138, 0)');
    ctx.fillStyle = sg;
    ctx.beginPath(); ctx.arc(0, 0, 26, 0, Math.PI * 2); ctx.fill();

    // Saturn rings
    ctx.strokeStyle = '#FDE68A';
    ctx.lineWidth = 3.2;
    ctx.beginPath(); ctx.ellipse(0, 0, 22, 6.5, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.strokeStyle = 'rgba(251, 191, 36, 0.55)';
    ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.ellipse(0, 0, 27, 8, 0, 0, Math.PI * 2); ctx.stroke();

    // Saturn globe
    const pb = ctx.createRadialGradient(-3, -3, 1, 0, 0, 10);
    pb.addColorStop(0, '#FEF3C7');
    pb.addColorStop(1, '#B45309');
    ctx.fillStyle = pb;
    ctx.beginPath(); ctx.arc(0, 0, 10, 0, Math.PI * 2); ctx.fill();

    ctx.font = '700 15px Jost, sans-serif';
    ctx.fillStyle = '#FDE68A';
    ctx.textAlign = 'center';
    ctx.fillText('SATURN ORBIT (9.5 AU)', 0, -28);
    ctx.restore();

    ctx.restore();
  }

  // Glowing Photon Comet Racing Around a Star's Circumference
  function drawPhotonRace(ctx, cx, cy, r, angle, label, color = '#67E8F9', alpha = 1.0) {
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    const orbitR = r + 10;
    const tailArc = 0.65;

    // Fading plasma arc trail behind photon
    for (let i = 0; i < 18; i++) {
      const f = i / 18;
      const a0 = angle - f * tailArc;
      const a1 = angle - (f + 1 / 18) * tailArc;
      ctx.strokeStyle = color;
      ctx.globalAlpha = alpha * (1 - f) * 0.85;
      ctx.lineWidth = lerp(5.5, 1.0, f);
      ctx.beginPath();
      ctx.arc(cx, cy, orbitR, a1, a0);
      ctx.stroke();
    }

    // Blazing photon head
    ctx.globalAlpha = alpha;
    const px = cx + Math.cos(angle) * orbitR;
    const py = cy + Math.sin(angle) * orbitR;
    const pg = ctx.createRadialGradient(px, py, 0, px, py, 24);
    pg.addColorStop(0, '#FFFFFF');
    pg.addColorStop(0.35, color);
    pg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = pg;
    ctx.beginPath(); ctx.arc(px, py, 24, 0, Math.PI * 2); ctx.fill();

    if (label) {
      ctx.font = '700 18px Jost, sans-serif';
      ctx.fillStyle = color;
      ctx.textAlign = 'center';
      ctx.fillText(label, cx, cy + r + 42);
    }
    ctx.restore();
  }

  // Procedural 3D Barred Spiral Galaxy (Milky Way)
  function drawSpiralGalaxy(ctx, cx, cy, rx, ry, rot, t, opts = {}) {
    if (rx < 2) return;
    const alpha = opts.alpha ?? 1.0;
    const spin = rot + t * (opts.spinSpeed ?? 0.08);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx, cy);
    ctx.rotate(spin * 0.15);
    ctx.scale(1, ry / rx);

    // Outer faint blue halo
    const halo = ctx.createRadialGradient(0, 0, rx * 0.1, 0, 0, rx * 1.12);
    halo.addColorStop(0.0, 'rgba(254, 240, 199, 0.85)');
    halo.addColorStop(0.22, 'rgba(251, 191, 36, 0.35)');
    halo.addColorStop(0.55, 'rgba(56, 189, 248, 0.18)');
    halo.addColorStop(1.0, 'rgba(30, 58, 138, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(0, 0, rx * 1.12, 0, Math.PI * 2); ctx.fill();

    // 4 Logarithmic Spiral Arms packed with luminous knots
    if (rx > 12) {
      for (let arm = 0; arm < 4; arm++) {
        const armBase = (arm / 4) * Math.PI * 2 + spin;
        const knots = arm % 2 === 0 ? 78 : 52;
        for (let k = 0; k < knots; k++) {
          const u = (k + 2) / knots;
          const dist = Math.pow(u, 0.82) * rx * 0.94;
          const theta = armBase + u * 3.15 + (hash(k * 3.1 + arm) - 0.5) * 0.24;
          const kx = Math.cos(theta) * dist;
          const ky = Math.sin(theta) * dist;
          const kr = rx * (0.014 + 0.048 * (1 - u)) * (0.6 + hash(k * 7.3 + arm) * 0.8);
          ctx.fillStyle = (k % 7 === 0)
            ? 'rgba(244, 114, 182, 0.42)'
            : (u < 0.35 ? 'rgba(253, 230, 138, 0.46)' : 'rgba(125, 211, 252, 0.34)');
          ctx.beginPath(); ctx.arc(kx, ky, kr, 0, Math.PI * 2); ctx.fill();
        }
      }
    }

    // Luminous barred galactic nucleus
    const core = ctx.createRadialGradient(0, 0, 0, 0, 0, rx * 0.28);
    core.addColorStop(0.0, '#FFFFFF');
    core.addColorStop(0.35, 'rgba(254, 243, 199, 0.92)');
    core.addColorStop(1.0, 'rgba(251, 191, 36, 0)');
    ctx.fillStyle = core;
    ctx.save();
    ctx.rotate(spin * 0.2);
    ctx.beginPath(); ctx.ellipse(0, 0, rx * 0.28, rx * 0.16, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    ctx.restore();
  }

  // IC 1101 Colossal Elliptical Supergiant Galaxy
  function drawEllipticalGalaxy(ctx, cx, cy, rx, ry, rot, realImg = null, alpha = 1.0) {
    if (rx < 4) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx, cy);
    ctx.rotate(rot);

    // Massive diffuse golden trillion-star halo
    const halo = ctx.createRadialGradient(0, 0, 0, 0, 0, Math.max(rx, ry) * 1.15);
    halo.addColorStop(0.0, 'rgba(255, 251, 235, 0.96)');
    halo.addColorStop(0.18, 'rgba(253, 224, 130, 0.72)');
    halo.addColorStop(0.46, 'rgba(217, 119, 6, 0.32)');
    halo.addColorStop(0.78, 'rgba(120, 53, 15, 0.10)');
    halo.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
    ctx.save();
    ctx.scale(1, ry / rx);
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(0, 0, rx * 1.15, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    // Softly blend real Hubble IC 1101 imagery inside center core!
    if (realImg && realImg.complete && realImg.naturalWidth) {
      ctx.save();
      ctx.globalCompositeOperation = 'screen';
      ctx.globalAlpha = alpha * 0.72;
      const rad = Math.min(rx, ry) * 0.95;
      ctx.beginPath(); ctx.ellipse(0, 0, rx * 0.95, ry * 0.95, 0, 0, Math.PI * 2); ctx.clip();
      const s = Math.max((rx * 2) / realImg.naturalWidth, (ry * 2) / realImg.naturalHeight) * 1.1;
      ctx.drawImage(realImg, -realImg.naturalWidth * s * 0.5, -realImg.naturalHeight * s * 0.5, realImg.naturalWidth * s, realImg.naturalHeight * s);
      ctx.restore();
    }

    ctx.restore();
  }

  function drawFilmGrain(ctx, t, alpha = 0.018) {
    // Filmic Teal-Shadow / Gold-Highlight Cosmic Split-Tone & Soft Contrast Grade
    ctx.save();
    ctx.globalCompositeOperation = 'soft-light';
    ctx.globalAlpha = 0.26;
    const gr = ctx.createRadialGradient(W * 0.5, H * 0.48, 80, W * 0.5, H * 0.5, W * 0.72);
    gr.addColorStop(0.0, 'rgba(255, 214, 150, 0.55)'); // crisp warm highlight richness in center subjects
    gr.addColorStop(0.55, 'rgba(18, 52, 86, 0.45)');   // deep sapphire cosmic midtone contrast
    gr.addColorStop(1.0, 'rgba(2, 6, 16, 0.90)');      // velvet obsidian outer edge
    ctx.fillStyle = gr;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();

    if (alpha <= 0.002) return;
    ctx.save();
    const seed = Math.floor(t * 24);
    for (let i = 0; i < 55; i++) {
      const x = hash(i * 19.3 + seed) * W;
      const y = hash(i * 37.7 + seed) * H;
      ctx.fillStyle = i % 2 === 0 ? `rgba(255,255,255,${alpha})` : `rgba(0,0,0,${alpha * 1.4})`;
      ctx.fillRect(x, y, 2, 2);
    }
    ctx.restore();
  }

  // Clean High-Contrast Widescreen Documentary Captions (y = 994)
  function drawDocCaption(ctx, absTime, opts = {}) {
    const caps = BEATS.captions || [];
    let active = null;
    for (let i = 0; i < caps.length; i++) {
      if (absTime >= caps[i].start - 0.03 && absTime <= caps[i].end + 0.10) {
        active = caps[i];
        break;
      }
    }
    if (!active) return;

    const fadeIn = smoothstep(active.start - 0.03, active.start + 0.09, absTime);
    const fadeOut = 1.0 - smoothstep(active.end - 0.05, active.end + 0.10, absTime);
    const alpha = Math.min(fadeIn, fadeOut);
    if (alpha <= 0.02) return;

    const text = active.text;
    const cy = opts.y ?? 994;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.font = '600 28px Jost, sans-serif';
    const tw = ctx.measureText(text).width;
    const bw = Math.min(1580, tw + 56);
    const bh = 50;
    const bx = (W - bw) * 0.5;
    const by = cy - bh * 0.5;

    ctx.shadowColor = 'rgba(0, 0, 0, 0.85)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 6;

    roundRectPath(ctx, bx, by, bw, bh, 12);
    ctx.fillStyle = 'rgba(3, 7, 14, 0.86)';
    ctx.fill();
    ctx.shadowColor = 'transparent';

    ctx.strokeStyle = 'rgba(56, 189, 248, 0.34)';
    ctx.lineWidth = 1.25;
    ctx.stroke();

    ctx.fillStyle = '#F8FAFC';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, W * 0.5, cy + 1);
    ctx.restore();
  }

  return {
    W, H, BEATS, clamp, lerp, invlerp, smoothstep,
    easeOutCubic, easeInOutCubic, easeOutExpo,
    hash, roundRectPath,
    drawCleanBlackBg, drawVideoSprite, drawRealSceneBg, drawRealClipCard,
    drawScaleStamp, drawScaleBracket,
    drawEarth3D, drawStarSphere, drawMillionEarthDotFill,
    drawSaturnOrbit, drawPhotonRace,
    drawSpiralGalaxy, drawEllipticalGalaxy,
    drawFilmGrain, drawDocCaption
  };
})();
