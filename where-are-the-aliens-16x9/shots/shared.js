// Shared Cosmic Noir + Archival Investigation rendering engine (1920x1080 widescreen)
window.DOC = (() => {
  const W = 1920;
  const H = 1080;
  const BEATS = {
  "voice": "en-US-AndrewMultilingualNeural",
  "total_duration": 143.503,
  "shots": {
    "s01": {
      "start": 0.0,
      "end": 14.327
    },
    "s02": {
      "start": 14.327,
      "end": 39.316
    },
    "s03": {
      "start": 39.316,
      "end": 62.319
    },
    "s04": {
      "start": 62.319,
      "end": 85.672
    },
    "s05": {
      "start": 85.672,
      "end": 100.676
    },
    "s06": {
      "start": 100.676,
      "end": 114.286
    },
    "s07": {
      "start": 114.286,
      "end": 131.463
    },
    "s08": {
      "start": 131.463,
      "end": 143.503
    }
  },
  "lines": [
    {
      "idx": 0,
      "shot": "s01",
      "text": "There are hundreds of billions of stars in our Milky Way alone... and trillions of galaxies spinning out into the dark.",
      "start": 0.4,
      "end": 7.726,
      "duration": 7.326
    },
    {
      "idx": 1,
      "shot": "s01",
      "text": "With cosmic real estate that unfathomably massive... where is everybody?",
      "start": 8.066,
      "end": 13.607,
      "duration": 5.542
    },
    {
      "idx": 2,
      "shot": "s02",
      "text": "Back in nineteen fifty, physicist Enrico Fermi asked that exact question over lunch... igniting what science calls the Fermi Paradox.",
      "start": 14.327,
      "end": 23.199,
      "duration": 8.871
    },
    {
      "idx": 3,
      "shot": "s02",
      "text": "Since then, our telescopes have confirmed thousands of exoplanets, many tucked safely inside liquid-water habitable zones.",
      "start": 23.519,
      "end": 32.451,
      "duration": 8.932
    },
    {
      "idx": 4,
      "shot": "s02",
      "text": "Statistically, the night sky should be roaring with neighbors. Instead... dead silence.",
      "start": 32.751,
      "end": 38.636,
      "duration": 5.885
    },
    {
      "idx": 5,
      "shot": "s03",
      "text": "In nineteen sixty-one, astronomer Frank Drake built a famous equation to tally how many talking worlds might exist.",
      "start": 39.316,
      "end": 47.045,
      "duration": 7.728
    },
    {
      "idx": 6,
      "shot": "s03",
      "text": "Carl Sagan warned that a cosmos this empty... would be an awful waste of space.",
      "start": 47.365,
      "end": 53.173,
      "duration": 5.808
    },
    {
      "idx": 7,
      "shot": "s03",
      "text": "And for decades, Seth Shostak and the SETI Institute have kept giant radio dishes locked on the sky... listening for a whisper.",
      "start": 53.493,
      "end": 61.639,
      "duration": 8.146
    },
    {
      "idx": 8,
      "shot": "s04",
      "text": "So why the cosmic ghost town? The Rare Earth hypothesis argues complex life needs a lightning-strike miracle of cosmic luck.",
      "start": 62.319,
      "end": 71.238,
      "duration": 8.919
    },
    {
      "idx": 9,
      "shot": "s04",
      "text": "Or perhaps civilizations hit a Great Filter... a brutal barrier that wipes them out before they can ever travel the stars.",
      "start": 71.558,
      "end": 80.161,
      "duration": 8.603
    },
    {
      "idx": 10,
      "shot": "s04",
      "text": "And we must ask whether that wall sits safely behind us... or straight ahead.",
      "start": 80.461,
      "end": 84.992,
      "duration": 4.531
    },
    {
      "idx": 11,
      "shot": "s05",
      "text": "Maybe alien empires are out there... simply trapped behind impossible cosmic distances.",
      "start": 85.672,
      "end": 91.727,
      "duration": 6.055
    },
    {
      "idx": 12,
      "shot": "s05",
      "text": "Even at light speed, messages crawl across thousands of light-years... turning contact into a multi-millennium waiting game.",
      "start": 92.027,
      "end": 99.996,
      "duration": 7.97
    },
    {
      "idx": 13,
      "shot": "s06",
      "text": "Or worse... the Dark Forest theory. What if advanced species hide in absolute silence,",
      "start": 100.676,
      "end": 106.811,
      "duration": 6.134
    },
    {
      "idx": 14,
      "shot": "s06",
      "text": "knowing that in a universe full of predators... shouting hello could be your civilization's last mistake?",
      "start": 107.071,
      "end": 113.566,
      "duration": 6.495
    },
    {
      "idx": 15,
      "shot": "s07",
      "text": "Yet before we panic, zoom out for one humbling perspective check.",
      "start": 114.286,
      "end": 118.267,
      "duration": 3.981
    },
    {
      "idx": 16,
      "shot": "s07",
      "text": "Humanity has only been leaking radio waves for roughly one hundred years.",
      "start": 118.547,
      "end": 123.349,
      "duration": 4.802
    },
    {
      "idx": 17,
      "shot": "s07",
      "text": "Inside a thirteen point eight billion year old universe... we haven't been ignored. We may have only just started talking.",
      "start": 123.669,
      "end": 130.743,
      "duration": 7.074
    },
    {
      "idx": 18,
      "shot": "s08",
      "text": "So either we are completely alone in an empty cathedral of stars... or we're sharing the dark.",
      "start": 131.463,
      "end": 137.315,
      "duration": 5.852
    },
    {
      "idx": 19,
      "shot": "s08",
      "text": "Both answers are mind-blowing. What do you think is hiding out there? Tell me in the comments.",
      "start": 137.675,
      "end": 142.453,
      "duration": 4.778
    }
  ],
  "captions": [
    {
      "text": "There are hundreds of billions of stars",
      "start": 0.425,
      "end": 2.597
    },
    {
      "text": "in our Milky Way alone...",
      "start": 2.597,
      "end": 3.913
    },
    {
      "text": "and trillions of galaxies spinning out into",
      "start": 4.35,
      "end": 7.176
    },
    {
      "text": "the dark.",
      "start": 7.176,
      "end": 7.786
    },
    {
      "text": "With cosmic real estate that unfathomably massive...",
      "start": 8.09,
      "end": 11.806
    },
    {
      "text": "where is everybody?",
      "start": 12.349,
      "end": 13.667
    },
    {
      "text": "Back in nineteen fifty,",
      "start": 14.352,
      "end": 15.618
    },
    {
      "text": "physicist Enrico Fermi asked that exact question",
      "start": 15.754,
      "end": 19.28
    },
    {
      "text": "over lunch... igniting what science calls the",
      "start": 19.28,
      "end": 22.019
    },
    {
      "text": "Fermi Paradox.",
      "start": 22.019,
      "end": 23.259
    },
    {
      "text": "Since then, our telescopes have confirmed thousands",
      "start": 23.543,
      "end": 26.844
    },
    {
      "text": "of exoplanets, many tucked safely inside liquid-water",
      "start": 26.844,
      "end": 31.35
    },
    {
      "text": "habitable zones.",
      "start": 31.35,
      "end": 32.511
    },
    {
      "text": "Statistically, the night sky should be roaring",
      "start": 32.776,
      "end": 35.575
    },
    {
      "text": "with neighbors. Instead... dead silence.",
      "start": 35.575,
      "end": 38.696
    },
    {
      "text": "In nineteen sixty-one,",
      "start": 39.341,
      "end": 40.639
    },
    {
      "text": "astronomer Frank Drake built a famous equation",
      "start": 41.062,
      "end": 44.198
    },
    {
      "text": "to tally how many talking worlds might",
      "start": 44.385,
      "end": 46.406
    },
    {
      "text": "exist.",
      "start": 46.406,
      "end": 47.105
    },
    {
      "text": "Carl Sagan warned that a cosmos this",
      "start": 47.389,
      "end": 49.954
    },
    {
      "text": "empty... would be an awful waste of",
      "start": 49.954,
      "end": 52.427
    },
    {
      "text": "space.",
      "start": 52.427,
      "end": 53.233
    },
    {
      "text": "And for decades,",
      "start": 53.518,
      "end": 54.605
    },
    {
      "text": "Seth Shostak and the SETI Institute have",
      "start": 54.605,
      "end": 57.028
    },
    {
      "text": "kept giant radio dishes locked on the",
      "start": 57.028,
      "end": 59.268
    },
    {
      "text": "sky... listening for a whisper.",
      "start": 59.268,
      "end": 61.699
    },
    {
      "text": "So why the cosmic ghost town?",
      "start": 62.343,
      "end": 63.999
    },
    {
      "text": "The Rare Earth hypothesis argues complex life",
      "start": 64.358,
      "end": 67.897
    },
    {
      "text": "needs a lightning-strike miracle of cosmic luck.",
      "start": 68.125,
      "end": 71.298
    },
    {
      "text": "Or perhaps civilizations hit a Great Filter...",
      "start": 71.583,
      "end": 75.375
    },
    {
      "text": "a brutal barrier that wipes them out",
      "start": 75.97,
      "end": 78.092
    },
    {
      "text": "before they can ever travel the stars.",
      "start": 78.092,
      "end": 80.221
    },
    {
      "text": "And we must ask whether that wall",
      "start": 80.486,
      "end": 82.062
    },
    {
      "text": "sits safely behind us...",
      "start": 82.062,
      "end": 83.776
    },
    {
      "text": "or straight ahead.",
      "start": 84.198,
      "end": 85.052
    },
    {
      "text": "Maybe alien empires are out there...",
      "start": 85.697,
      "end": 87.723
    },
    {
      "text": "simply trapped behind impossible cosmic distances.",
      "start": 88.253,
      "end": 91.787
    },
    {
      "text": "Even at light speed,",
      "start": 92.052,
      "end": 93.314
    },
    {
      "text": "messages crawl across thousands of light-years...",
      "start": 93.672,
      "end": 96.724
    },
    {
      "text": "turning contact into a multi-millennium waiting game.",
      "start": 96.952,
      "end": 100.056
    },
    {
      "text": "Or worse... the Dark Forest theory.",
      "start": 100.701,
      "end": 102.807
    },
    {
      "text": "What if advanced species hide in absolute",
      "start": 103.166,
      "end": 106.024
    },
    {
      "text": "silence,",
      "start": 106.024,
      "end": 106.871
    },
    {
      "text": "knowing that in a universe full of",
      "start": 107.095,
      "end": 109.002
    },
    {
      "text": "predators... shouting hello could be your civilization's",
      "start": 109.002,
      "end": 112.723
    },
    {
      "text": "last mistake?",
      "start": 112.723,
      "end": 113.626
    },
    {
      "text": "Yet before we panic,",
      "start": 114.311,
      "end": 115.509
    },
    {
      "text": "zoom out for one humbling perspective check.",
      "start": 115.72,
      "end": 118.327
    },
    {
      "text": "Humanity has only been leaking radio waves",
      "start": 118.572,
      "end": 121.307
    },
    {
      "text": "for roughly one hundred years.",
      "start": 121.307,
      "end": 123.409
    },
    {
      "text": "Inside a thirteen point eight billion year",
      "start": 123.694,
      "end": 126.224
    },
    {
      "text": "old universe... we haven't been ignored.",
      "start": 126.224,
      "end": 128.721
    },
    {
      "text": "We may have only just started talking.",
      "start": 129.083,
      "end": 130.803
    },
    {
      "text": "So either we are completely alone in",
      "start": 131.488,
      "end": 133.526
    },
    {
      "text": "an empty cathedral of stars...",
      "start": 133.526,
      "end": 135.702
    },
    {
      "text": "or we're sharing the dark.",
      "start": 136.113,
      "end": 137.375
    },
    {
      "text": "Both answers are mind-blowing.",
      "start": 137.7,
      "end": 139.3
    },
    {
      "text": "What do you think is hiding out",
      "start": 139.661,
      "end": 140.688
    },
    {
      "text": "there? Tell me in the comments.",
      "start": 140.688,
      "end": 142.513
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
  const easeOutBack = x => {
    const t = clamp(x);
    const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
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

  // Precomputed 3D Cosmic Noir starfield + f/1.8 cinema foreground bokeh orbs (deterministic)
  const STARS = Array.from({ length: 280 }, (_, i) => ({
    x: hash(i * 1.13 + 3.1) * W,
    y: hash(i * 2.71 + 7.4) * H,
    z: 0.12 + hash(i * 4.19 + 1.9) * 0.88,
    size: 0.55 + Math.pow(hash(i * 5.83 + 2.2), 2.5) * 2.5,
    twPhase: hash(i * 7.07) * Math.PI * 2,
    twSpeed: 0.7 + hash(i * 9.31) * 1.8,
    tint: i % 8 === 0 ? '#FDE68A' : (i % 5 === 0 ? '#BAE6FD' : (i % 13 === 0 ? '#FBCFE8' : '#F8FAFC'))
  }));

  const BOKEH = Array.from({ length: 18 }, (_, i) => ({
    x: hash(i * 3.7 + 12.1) * W,
    y: hash(i * 5.1 + 19.3) * H,
    r: 22 + hash(i * 7.9) * 68,
    spdX: (hash(i * 11.3) - 0.5) * 12,
    spdY: -4 - hash(i * 13.7) * 8,
    col: i % 3 === 0 ? '251, 191, 36' : (i % 3 === 1 ? '56, 189, 248' : '167, 139, 250'),
    alpha: 0.025 + hash(i * 17.1) * 0.045
  }));

  function drawCosmicNoirBg(ctx, t, opts = {}) {
    const driftX = opts.driftX ?? (t * -3.0);
    const driftY = opts.driftY ?? (t * -1.2);
    const zoom = opts.zoom ?? 1.0;
    const nebulaIntensity = opts.nebula ?? 1.0;
    const gridAlpha = opts.grid ?? 0.032;
    const bokehIntensity = opts.bokeh ?? 1.0;

    // Deep obsidian cosmic cinema gradient
    const bg = ctx.createRadialGradient(W * 0.52, H * 0.44, 60, W * 0.5, H * 0.5, W * 0.82);
    bg.addColorStop(0.0, '#101B33');
    bg.addColorStop(0.48, '#070D1B');
    bg.addColorStop(1.0, '#020408');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Multi-layered volumetric cosmic nebula dust bands
    if (nebulaIntensity > 0.01) {
      ctx.save();
      ctx.globalAlpha = nebulaIntensity;
      // Tilted Milky Way ambient band across deep sky
      ctx.save();
      ctx.translate(W * 0.5, H * 0.5);
      ctx.rotate(-0.34);
      const band = ctx.createLinearGradient(0, -340, 0, 340);
      band.addColorStop(0.0, 'rgba(15, 23, 42, 0)');
      band.addColorStop(0.35, 'rgba(30, 58, 138, 0.14)');
      band.addColorStop(0.5, 'rgba(56, 189, 248, 0.10)');
      band.addColorStop(0.68, 'rgba(180, 83, 9, 0.09)');
      band.addColorStop(1.0, 'rgba(15, 23, 42, 0)');
      ctx.fillStyle = band;
      ctx.fillRect(-W, -340, W * 2, 680);
      ctx.restore();

      const nebulae = [
        [W * 0.24, H * 0.32, 620, 'rgba(37, 99, 235, 0.16)'],
        [W * 0.76, H * 0.62, 580, 'rgba(217, 119, 6, 0.11)'],
        [W * 0.52, H * 0.78, 520, 'rgba(13, 148, 136, 0.10)'],
        [W * 0.84, H * 0.22, 460, 'rgba(124, 58, 237, 0.10)']
      ];
      for (let i = 0; i < nebulae.length; i++) {
        const [nx, ny, nr, ncol] = nebulae[i];
        const ox = Math.sin(t * 0.08 + i) * 18;
        const nG = ctx.createRadialGradient(nx + ox, ny, 20, nx + ox, ny, nr);
        nG.addColorStop(0, ncol);
        nG.addColorStop(1, 'rgba(15, 23, 42, 0)');
        ctx.fillStyle = nG;
        ctx.fillRect(0, 0, W, H);
      }
      ctx.restore();
    }

    // Subtle astrometric coordinate grid
    if (gridAlpha > 0.005) {
      ctx.save();
      ctx.strokeStyle = `rgba(148, 163, 184, ${gridAlpha})`;
      ctx.lineWidth = 1;
      const step = 120;
      const ox = ((driftX * 0.22) % step + step) % step;
      const oy = ((driftY * 0.22) % step + step) % step;
      for (let x = ox; x < W; x += step) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
      }
      for (let y = oy; y < H; y += step) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
      }
      ctx.restore();
    }

    // Parallax drifting stars
    ctx.save();
    for (let i = 0; i < STARS.length; i++) {
      const s = STARS[i];
      let px = ((s.x + driftX * s.z) % W + W) % W;
      let py = ((s.y + driftY * s.z) % H + H) % H;
      if (zoom !== 1.0) {
        px = W * 0.5 + (px - W * 0.5) * zoom;
        py = H * 0.5 + (py - H * 0.5) * zoom;
      }
      if (px < -10 || px > W + 10 || py < -10 || py > H + 10) continue;
      const tw = 0.42 + 0.58 * (0.5 + 0.5 * Math.sin(t * s.twSpeed + s.twPhase));
      ctx.globalAlpha = tw * (0.35 + 0.65 * s.z);
      ctx.fillStyle = s.tint;
      ctx.beginPath();
      ctx.arc(px, py, s.size, 0, Math.PI * 2);
      ctx.fill();

      if (s.size > 2.35) {
        ctx.globalAlpha = tw * 0.30;
        ctx.strokeStyle = s.tint;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(px - s.size * 3.8, py);
        ctx.lineTo(px + s.size * 3.8, py);
        ctx.moveTo(px, py - s.size * 3.8);
        ctx.lineTo(px, py + s.size * 3.8);
        ctx.stroke();
      }
    }
    ctx.restore();

    // f/1.8 foreground optical bokeh orbs
    if (bokehIntensity > 0.02) {
      ctx.save();
      for (let i = 0; i < BOKEH.length; i++) {
        const b = BOKEH[i];
        const bx = ((b.x + t * b.spdX) % (W + 160) + (W + 160)) % (W + 160) - 80;
        const by = ((b.y + t * b.spdY) % (H + 160) + (H + 160)) % (H + 160) - 80;
        const g = ctx.createRadialGradient(bx, by, b.r * 0.25, bx, by, b.r);
        g.addColorStop(0.0, `rgba(${b.col}, ${b.alpha * bokehIntensity * 0.5})`);
        g.addColorStop(0.78, `rgba(${b.col}, ${b.alpha * bokehIntensity})`);
        g.addColorStop(1.0, `rgba(${b.col}, 0)`);
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(bx, by, b.r, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    }

    // Cinema optical vignette
    const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.33, W * 0.5, H * 0.5, W * 0.74);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(2,4,9,0.78)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);
  }

  function drawAnamorphicFlare(ctx, x, y, width = 320, color = '251, 191, 36', alpha = 0.45) {
    if (alpha <= 0.01) return;
    ctx.save();
    const g = ctx.createLinearGradient(x - width, y, x + width, y);
    g.addColorStop(0.0, `rgba(${color}, 0)`);
    g.addColorStop(0.42, `rgba(${color}, ${alpha * 0.35})`);
    g.addColorStop(0.5, `rgba(255, 255, 255, ${alpha})`);
    g.addColorStop(0.58, `rgba(${color}, ${alpha * 0.35})`);
    g.addColorStop(1.0, `rgba(${color}, 0)`);
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.ellipse(x, y, width, 3.2, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawExoplanetOrb(ctx, cx, cy, r, t = 0, opts = {}) {
    const baseHue = opts.ocean ? '#0284C7' : (opts.tint ?? '#0EA5E9');
    const rimCol = opts.rim ?? '56, 189, 248';
    ctx.save();
    ctx.translate(cx, cy);

    // Atmospheric scatter aura
    const aura = ctx.createRadialGradient(-r * 0.25, -r * 0.25, r * 0.7, 0, 0, r * 1.45);
    aura.addColorStop(0.0, `rgba(${rimCol}, 0.45)`);
    aura.addColorStop(0.55, `rgba(${rimCol}, 0.14)`);
    aura.addColorStop(1.0, `rgba(${rimCol}, 0)`);
    ctx.fillStyle = aura;
    ctx.beginPath(); ctx.arc(0, 0, r * 1.45, 0, Math.PI * 2); ctx.fill();

    // Sphere lit 3:1
    const grad = ctx.createRadialGradient(-r * 0.36, -r * 0.34, r * 0.08, 0, 0, r);
    grad.addColorStop(0.0, '#E0F2FE');
    grad.addColorStop(0.35, baseHue);
    grad.addColorStop(0.82, '#0B1D3A');
    grad.addColorStop(1.0, '#020617');
    ctx.fillStyle = grad;
    ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.fill();

    // Swirling clouds + continental bands inside clip
    ctx.save();
    ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = 'rgba(248, 250, 252, 0.24)';
    for (let k = 0; k < 4; k++) {
      const ox = ((t * (10 + k * 4) + k * 40) % (r * 3.2)) - r * 1.6;
      const oy = (k - 1.5) * r * 0.38;
      ctx.beginPath();
      ctx.ellipse(ox, oy, r * 0.72, r * 0.11, -0.1, 0, Math.PI * 2);
      ctx.fill();
    }
    // Warm 3200K cinema rim edge on lower-right limb
    ctx.strokeStyle = 'rgba(251, 146, 60, 0.42)';
    ctx.lineWidth = Math.max(2, r * 0.08);
    ctx.beginPath();
    ctx.arc(0, 0, r * 0.96, -0.2, 1.3);
    ctx.stroke();
    ctx.restore();

    ctx.restore();
  }

  function drawStarFlare(ctx, x, y, size, color = '#FFFFFF', alpha = 1) {
    if (size <= 0.5 || alpha <= 0.01) return;
    ctx.save();
    ctx.translate(x, y);
    ctx.globalAlpha = alpha;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.moveTo(0, -size);
    ctx.quadraticCurveTo(size * 0.12, -size * 0.12, size, 0);
    ctx.quadraticCurveTo(size * 0.12, size * 0.12, 0, size);
    ctx.quadraticCurveTo(-size * 0.12, size * 0.12, -size, 0);
    ctx.quadraticCurveTo(-size * 0.12, -size * 0.12, 0, -size);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function drawCinemaFrameOverlay(ctx, absTime, chapterLabel = '', opts = {}) {
    const alpha = opts.alpha ?? 0.92;
    ctx.save();
    ctx.globalAlpha = alpha;

    // Subtle precision viewfinder corner brackets (safe zone 46px inset)
    const pad = 42, len = 26;
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.32)';
    ctx.lineWidth = 1.5;
    const corners = [
      [pad, pad, 1, 1],
      [W - pad, pad, -1, 1],
      [pad, H - pad, 1, -1],
      [W - pad, H - pad, -1, -1]
    ];
    for (const [cx, cy, dx, dy] of corners) {
      ctx.beginPath();
      ctx.moveTo(cx, cy + dy * len);
      ctx.lineTo(cx, cy);
      ctx.lineTo(cx + dx * len, cy);
      ctx.stroke();
    }

    // Top-left chapter badge
    if (chapterLabel) {
      ctx.font = '700 17px Jost, sans-serif';
      const tw = ctx.measureText(chapterLabel).width;
      const bw = tw + 52;
      roundRectPath(ctx, 64, 48, bw, 36, 6);
      ctx.fillStyle = 'rgba(10, 15, 28, 0.78)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(245, 158, 11, 0.45)';
      ctx.lineWidth = 1.2;
      ctx.stroke();

      // Blinking amber archival indicator dot
      const pulse = 0.55 + 0.45 * Math.sin(absTime * 3.5);
      ctx.fillStyle = `rgba(245, 158, 11, ${pulse})`;
      ctx.beginPath();
      ctx.arc(84, 66, 4.5, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#E2E8F0';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(chapterLabel, 100, 67);
    }

    // Top-right archival timecode & telemetry
    const mins = Math.floor(absTime / 60);
    const secs = Math.floor(absTime % 60);
    const frms = Math.floor((absTime * 30) % 30);
    const tc = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}:${String(frms).padStart(2, '0')}`;
    ctx.font = '600 16px monospace';
    ctx.fillStyle = 'rgba(148, 163, 184, 0.72)';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ctx.fillText(`REC // ${tc}`, W - 66, 66);

    ctx.restore();
  }

  // Multi-arm barred spiral Milky Way galaxy renderer
  function drawSpiralGalaxy(ctx, cx, cy, radius, tiltY = 0.44, tiltAngle = -0.24, spin = 0, t = 0, opts = {}) {
    const arms = opts.arms ?? 4;
    const starCount = opts.starCount ?? 460;
    const exoplanets = opts.exoplanets ?? 0; // 0..1 reveal
    const coreScale = opts.coreScale ?? 1.0;

    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(tiltAngle);

    // Outer galactic halo
    ctx.save();
    ctx.scale(1, tiltY);
    const halo = ctx.createRadialGradient(0, 0, radius * 0.04, 0, 0, radius * 1.12);
    halo.addColorStop(0.0, 'rgba(254, 243, 199, 0.85)');
    halo.addColorStop(0.18, 'rgba(251, 191, 36, 0.36)');
    halo.addColorStop(0.42, 'rgba(56, 189, 248, 0.16)');
    halo.addColorStop(0.75, 'rgba(99, 102, 241, 0.06)');
    halo.addColorStop(1.0, 'rgba(15, 23, 42, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, radius * 1.12, 0, Math.PI * 2);
    ctx.fill();

    // Glowing spiral nebula dust arm ribbons underneath stars
    for (let arm = 0; arm < arms; arm++) {
      ctx.beginPath();
      for (let s = 0; s <= 24; s++) {
        const rn = 0.14 + (s / 24) * 0.84;
        const ang = (arm / arms) * Math.PI * 2 + rn * 3.85 + spin;
        const px = Math.cos(ang) * rn * radius;
        const py = Math.sin(ang) * rn * radius;
        if (s === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = arm % 2 === 0 ? 'rgba(56, 189, 248, 0.11)' : 'rgba(251, 191, 36, 0.09)';
      ctx.lineWidth = radius * 0.16;
      ctx.lineCap = 'round';
      ctx.stroke();
    }

    // Spiral arm star knots
    for (let i = 0; i < starCount; i++) {
      const u = hash(i * 1.7 + 11.3);
      const rNorm = 0.08 + Math.pow(u, 0.72) * 0.92;
      const armIdx = i % arms;
      const baseAngle = (armIdx / arms) * Math.PI * 2;
      const spiralTwist = rNorm * 3.85;
      const scatter = (hash(i * 3.9 + 5.1) - 0.5) * (0.42 + rNorm * 0.35);
      const angle = baseAngle + spiralTwist + scatter + spin;

      const x = Math.cos(angle) * rNorm * radius;
      const y = Math.sin(angle) * rNorm * radius;
      const sz = (1.1 + hash(i * 6.3) * 2.6) * (1.2 - rNorm * 0.45);

      if (i % 14 === 0 && rNorm > 0.22 && rNorm < 0.85) {
        // Warm H-II star-forming nebula cloud
        ctx.fillStyle = i % 28 === 0 ? 'rgba(56, 189, 248, 0.13)' : 'rgba(244, 114, 182, 0.11)';
        ctx.beginPath();
        ctx.arc(x, y, sz * 7.5, 0, Math.PI * 2);
        ctx.fill();
      }

      const alpha = (0.35 + hash(i * 9.1) * 0.6) * (1 - rNorm * 0.25);
      ctx.fillStyle = rNorm < 0.28
        ? `rgba(254, 240, 138, ${alpha})`
        : (i % 4 === 0 ? `rgba(125, 211, 252, ${alpha})` : `rgba(241, 245, 249, ${alpha})`);
      ctx.beginPath();
      ctx.arc(x, y, sz, 0, Math.PI * 2);
      ctx.fill();
    }

    // Luminous central galactic bulge
    const core = ctx.createRadialGradient(0, 0, 0, 0, 0, radius * 0.26 * coreScale);
    core.addColorStop(0.0, 'rgba(255, 255, 255, 0.98)');
    core.addColorStop(0.35, 'rgba(254, 240, 138, 0.88)');
    core.addColorStop(0.75, 'rgba(245, 158, 11, 0.28)');
    core.addColorStop(1.0, 'rgba(245, 158, 11, 0)');
    ctx.fillStyle = core;
    ctx.beginPath();
    ctx.ellipse(0, 0, radius * 0.28 * coreScale, radius * 0.18 * coreScale, 0.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Subtle cinema anamorphic core streak
    drawAnamorphicFlare(ctx, 0, 0, radius * 0.52 * coreScale, '251, 191, 36', 0.32);

    // Glowing exoplanet discovery beacons (un-squashed HUD rings so icons stay crisp)
    if (exoplanets > 0.01) {
      const markerCount = 18;
      for (let m = 0; m < markerCount; m++) {
        const revealAt = m / markerCount;
        const p = clamp((exoplanets - revealAt * 0.7) / 0.3);
        if (p <= 0.01) continue;
        const rNorm = 0.24 + hash(m * 13.7 + 2.1) * 0.64;
        const arm = m % arms;
        const angle = (arm / arms) * Math.PI * 2 + rNorm * 3.85 + spin + (hash(m * 7.3) - 0.5) * 0.25;
        const mx = Math.cos(angle) * rNorm * radius;
        const my = Math.sin(angle) * rNorm * radius * tiltY;

        const pulse = 0.6 + 0.4 * Math.sin(t * 4.5 + m * 1.4);
        const ringR = (8 + pulse * 9) * easeOutBack(p);
        const isAmber = m % 4 === 0;
        const col = isAmber ? '245, 158, 11' : '56, 189, 248';

        ctx.strokeStyle = `rgba(${col}, ${(1 - pulse * 0.45) * p})`;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(mx, my, ringR, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = isAmber ? '#FBBF24' : '#38BDF8';
        ctx.beginPath();
        ctx.arc(mx, my, 3.8 * p, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();
  }

  // Vox-style Aged Archival Dossier Parchment Card
  function drawArchivalDossier(ctx, x, y, w, h, rotDeg = 0, opts = {}) {
    const stampText = opts.stamp ?? '';
    const stampColor = opts.stampColor ?? '#B91C1C';
    const headerTag = opts.headerTag ?? '';
    const tape = opts.tape !== false;

    ctx.save();
    ctx.translate(x + w * 0.5, y + h * 0.5);
    ctx.rotate(rotDeg * Math.PI / 180);
    ctx.translate(-w * 0.5, -h * 0.5);

    // Soft layered archival shadow
    ctx.shadowColor = 'rgba(0, 0, 0, 0.62)';
    ctx.shadowBlur = 32;
    ctx.shadowOffsetX = 10;
    ctx.shadowOffsetY = 16;

    // Warm antique paper card
    const paper = ctx.createLinearGradient(0, 0, w, h);
    paper.addColorStop(0.0, '#F3EBDC');
    paper.addColorStop(0.6, '#EAE0CC');
    paper.addColorStop(1.0, '#DFD2B8');
    roundRectPath(ctx, 0, 0, w, h, 4);
    ctx.fillStyle = paper;
    ctx.fill();

    ctx.shadowColor = 'transparent';
    ctx.strokeStyle = '#C4B393';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Faint archival ruled ledger lines + halftone dots strip
    ctx.save();
    roundRectPath(ctx, 0, 0, w, h, 4);
    ctx.clip();

    ctx.strokeStyle = 'rgba(120, 96, 62, 0.11)';
    ctx.lineWidth = 1;
    for (let ly = 64; ly < h - 24; ly += 28) {
      ctx.beginPath();
      ctx.moveTo(24, ly);
      ctx.lineTo(w - 24, ly);
      ctx.stroke();
    }

    // Subtle top index tab stripe
    ctx.fillStyle = 'rgba(30, 41, 59, 0.08)';
    ctx.fillRect(0, 0, w, 42);
    ctx.fillStyle = '#334155';
    if (headerTag) {
      ctx.font = '700 14px monospace';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(headerTag, 20, 22);
    }

    // Red ink rubber stamp
    if (stampText) {
      ctx.save();
      ctx.translate(w - 115, 62);
      ctx.rotate(-0.14);
      ctx.strokeStyle = stampColor;
      ctx.lineWidth = 2.5;
      ctx.globalAlpha = 0.82;
      ctx.font = '800 16px monospace';
      const sw = ctx.measureText(stampText).width + 24;
      ctx.strokeRect(-sw * 0.5, -16, sw, 32);
      ctx.fillStyle = stampColor;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(stampText, 0, 1);
      ctx.restore();
    }
    ctx.restore();

    // Translucent masking tape corners
    if (tape) {
      ctx.save();
      ctx.fillStyle = 'rgba(229, 211, 173, 0.72)';
      ctx.strokeStyle = 'rgba(180, 155, 110, 0.35)';
      ctx.lineWidth = 1;

      ctx.save();
      ctx.translate(22, 4);
      ctx.rotate(-0.42);
      ctx.fillRect(-38, -11, 76, 22);
      ctx.strokeRect(-38, -11, 76, 22);
      ctx.restore();

      ctx.save();
      ctx.translate(w - 22, 4);
      ctx.rotate(0.38);
      ctx.fillRect(-38, -11, 76, 22);
      ctx.strokeRect(-38, -11, 76, 22);
      ctx.restore();
      ctx.restore();
    }

    ctx.restore();
  }

  // Photorealistic Widescreen B-Roll Scene Renderer (Ken Burns Slow Dolly + Dark Cinema Grade)
  function drawRealSceneBg(ctx, imgEl, t, opts = {}) {
    if (!imgEl || !imgEl.complete || !imgEl.naturalWidth) return false;
    const alpha = opts.alpha ?? 0.55;
    if (alpha <= 0.01) return false;

    const scale = opts.scale ?? (1.02 + Math.min(0.08, t * 0.006));
    const panX = opts.panX ?? 0;
    const panY = opts.panY ?? 0;
    const tint = opts.tint ?? 'rgba(4, 8, 18, 0.42)';

    const iw = imgEl.naturalWidth;
    const ih = imgEl.naturalHeight;
    const fit = Math.max(W / iw, H / ih) * scale;
    const dw = iw * fit;
    const dh = ih * fit;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.drawImage(imgEl, (W - dw) * 0.5 + panX, (H - dh) * 0.5 + panY, dw, dh);

    // Rich Cosmic Noir cinema contrast & moody dark-edge vignette
    ctx.fillStyle = tint;
    ctx.fillRect(0, 0, W, H);

    const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.25, W * 0.5, H * 0.5, W * 0.72);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(2,4,9,0.88)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
    return true;
  }

  // Real Archival Photograph Mounting (circular cover crop + cinema contrast + vignette + amber rim)
  function drawArchivalPhoto(ctx, imgEl, cx, cy, r, biasY = -0.06, opts = {}) {
    if (!imgEl || !imgEl.complete || !imgEl.naturalWidth) {
      drawPortraitSketch(ctx, cx, cy, r, opts.fallback || 'fermi', 0);
      return;
    }
    ctx.save();
    ctx.translate(cx, cy);

    // Subtle mounting shadow
    ctx.shadowColor = 'rgba(15, 23, 42, 0.42)';
    ctx.shadowBlur = 14;
    ctx.shadowOffsetY = 5;
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.fillStyle = '#0F172A';
    ctx.fill();
    ctx.shadowColor = 'transparent';

    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.clip();

    const iw = imgEl.naturalWidth;
    const ih = imgEl.naturalHeight;
    const d = r * 2;
    const scale = Math.max(d / iw, d / ih) * (opts.zoom ?? 1.08);
    const dw = iw * scale;
    const dh = ih * scale;
    const dx = -dw * 0.5;
    const dy = -dh * 0.5 - dh * biasY;

    ctx.filter = opts.sepia ? 'contrast(1.08) sepia(0.18) brightness(0.98)' : 'contrast(1.06) saturate(0.92)';
    ctx.drawImage(imgEl, dx, dy, dw, dh);
    ctx.filter = 'none';

    // Inner archival vignette for photographic depth
    const vig = ctx.createRadialGradient(0, 0, r * 0.58, 0, 0, r);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(10,14,24,0.48)');
    ctx.fillStyle = vig;
    ctx.fillRect(-r, -r, d, d);
    ctx.restore();

    // Brass / Amber archival bevel ring
    ctx.strokeStyle = '#D97706';
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(255, 255, 255, 0.35)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(0, 0, r - 2.5, 0, Math.PI * 2);
    ctx.stroke();

    ctx.restore();
  }

  // Stylised Cosmic Noir Archival Vector Portraits (fallback)
  function drawPortraitSketch(ctx, cx, cy, r, who, t = 0) {
    ctx.save();
    ctx.translate(cx, cy);

    // Circular archival photograph frame
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    const bg = ctx.createRadialGradient(-r * 0.25, -r * 0.3, r * 0.1, 0, 0, r);
    bg.addColorStop(0, '#334155');
    bg.addColorStop(0.7, '#1E293B');
    bg.addColorStop(1, '#0F172A');
    ctx.fillStyle = bg;
    ctx.fill();

    ctx.save();
    ctx.clip();

    // Halftone scanline shading inside photo
    ctx.fillStyle = 'rgba(248, 250, 252, 0.04)';
    for (let y = -r; y < r; y += 6) {
      ctx.fillRect(-r, y, r * 2, 2);
    }

    const headY = -r * 0.08;
    const headRx = r * 0.27;
    const headRy = r * 0.33;

    // Shoulders & Suit / Turtleneck
    ctx.fillStyle = who === 'sagan' ? '#1E293B' : '#0F172A';
    ctx.beginPath();
    ctx.ellipse(0, r * 0.72, r * 0.66, r * 0.44, 0, Math.PI, Math.PI * 2);
    ctx.fill();

    if (who === 'sagan') {
      // Iconic turtleneck collar + warm brown blazer lapel
      ctx.fillStyle = '#475569';
      roundRectPath(ctx, -r * 0.19, r * 0.24, r * 0.38, r * 0.28, 12);
      ctx.fill();
      ctx.fillStyle = '#92400E';
      ctx.beginPath();
      ctx.moveTo(-r * 0.48, r * 0.95);
      ctx.lineTo(-r * 0.19, r * 0.38);
      ctx.lineTo(-r * 0.08, r * 0.95);
      ctx.closePath();
      ctx.fill();
      ctx.beginPath();
      ctx.moveTo(r * 0.48, r * 0.95);
      ctx.lineTo(r * 0.19, r * 0.38);
      ctx.lineTo(r * 0.08, r * 0.95);
      ctx.closePath();
      ctx.fill();
    } else {
      // Crisp shirt collar & tie
      ctx.fillStyle = '#E2E8F0';
      ctx.beginPath();
      ctx.moveTo(-r * 0.16, r * 0.28);
      ctx.lineTo(0, r * 0.56);
      ctx.lineTo(r * 0.16, r * 0.28);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = who === 'fermi' ? '#B91C1C' : '#334155';
      ctx.beginPath();
      ctx.moveTo(-r * 0.04, r * 0.36);
      ctx.lineTo(r * 0.04, r * 0.36);
      ctx.lineTo(r * 0.07, r * 0.85);
      ctx.lineTo(-r * 0.07, r * 0.85);
      ctx.closePath();
      ctx.fill();
    }

    // Neck + Head silhouette in warm sepia/slate duotone
    ctx.fillStyle = '#CBD5E1';
    ctx.fillRect(-r * 0.11, r * 0.14, r * 0.22, r * 0.24);

    const skinGrad = ctx.createRadialGradient(-r * 0.08, headY - r * 0.08, r * 0.05, 0, headY, r * 0.42);
    skinGrad.addColorStop(0, '#F1E5D1');
    skinGrad.addColorStop(0.7, '#D6C7AE');
    skinGrad.addColorStop(1, '#948671');
    ctx.fillStyle = skinGrad;
    ctx.beginPath();
    ctx.ellipse(0, headY, headRx, headRy, 0, 0, Math.PI * 2);
    ctx.fill();

    // Eyes & Brow line (high-contrast noir lighting)
    ctx.fillStyle = '#1E293B';
    ctx.beginPath();
    ctx.ellipse(-r * 0.10, headY - r * 0.02, r * 0.042, r * 0.026, 0, 0, Math.PI * 2);
    ctx.ellipse(r * 0.10, headY - r * 0.02, r * 0.042, r * 0.026, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = '#1E293B';
    ctx.lineWidth = Math.max(2, r * 0.032);
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(-r * 0.17, headY - r * 0.09);
    ctx.quadraticCurveTo(-r * 0.10, headY - r * 0.12, -r * 0.03, headY - r * 0.08);
    ctx.moveTo(r * 0.03, headY - r * 0.08);
    ctx.quadraticCurveTo(r * 0.10, headY - r * 0.12, r * 0.17, headY - r * 0.09);
    ctx.stroke();

    // Nose & Mouth
    ctx.strokeStyle = 'rgba(30, 41, 59, 0.55)';
    ctx.lineWidth = Math.max(1.5, r * 0.022);
    ctx.beginPath();
    ctx.moveTo(0, headY - r * 0.02);
    ctx.lineTo(-r * 0.02, headY + r * 0.10);
    ctx.lineTo(r * 0.03, headY + r * 0.11);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(-r * 0.08, headY + r * 0.19);
    ctx.quadraticCurveTo(0, headY + (who === 'sagan' ? r * 0.22 : r * 0.20), r * 0.08, headY + r * 0.19);
    ctx.stroke();

    // Signature Hair / Glasses / Beard per scientist
    if (who === 'fermi') {
      // High intellectual forehead, receding dark-grey hair sides
      ctx.fillStyle = '#334155';
      ctx.beginPath();
      ctx.arc(-headRx * 0.85, headY - r * 0.14, r * 0.10, 0, Math.PI * 2);
      ctx.arc(headRx * 0.85, headY - r * 0.14, r * 0.10, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(0, headY - r * 0.30, headRx * 0.85, r * 0.06, 0, Math.PI, Math.PI * 2);
      ctx.fill();
    } else if (who === 'drake') {
      // 1961 neat parted hair + iconic horn-rimmed glasses
      ctx.fillStyle = '#1E293B';
      ctx.beginPath();
      ctx.ellipse(0, headY - r * 0.26, headRx * 1.04, r * 0.13, -0.08, Math.PI, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#0F172A';
      ctx.lineWidth = Math.max(2.2, r * 0.03);
      ctx.strokeRect(-r * 0.18, headY - r * 0.08, r * 0.14, r * 0.10);
      ctx.strokeRect(r * 0.04, headY - r * 0.08, r * 0.14, r * 0.10);
      ctx.beginPath();
      ctx.moveTo(-r * 0.04, headY - r * 0.03);
      ctx.lineTo(r * 0.04, headY - r * 0.03);
      ctx.stroke();
    } else if (who === 'sagan') {
      // Swept dark 1970s hair
      ctx.fillStyle = '#1E293B';
      ctx.beginPath();
      ctx.ellipse(0, headY - r * 0.25, headRx * 1.16, r * 0.17, 0.12, Math.PI * 0.9, Math.PI * 2.1);
      ctx.fill();
    } else if (who === 'shostak') {
      // SETI silver swept hair + trim beard + radio headset arc
      ctx.fillStyle = '#E2E8F0';
      ctx.beginPath();
      ctx.ellipse(0, headY - r * 0.27, headRx * 1.08, r * 0.14, 0, Math.PI, Math.PI * 2);
      ctx.fill();
      // Trim beard along lower jaw
      ctx.fillStyle = 'rgba(226, 232, 240, 0.85)';
      ctx.beginPath();
      ctx.arc(0, headY + r * 0.08, headRx * 0.86, 0.2, Math.PI - 0.2);
      ctx.fill();
      ctx.fillStyle = '#D6C7AE';
      ctx.beginPath();
      ctx.ellipse(0, headY + r * 0.16, r * 0.09, r * 0.05, 0, 0, Math.PI * 2);
      ctx.fill();
      // Subtle mouth re-draw
      ctx.strokeStyle = '#334155';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(-r * 0.06, headY + r * 0.17);
      ctx.lineTo(r * 0.06, headY + r * 0.17);
      ctx.stroke();
    }

    ctx.restore();

    // Outer brass/amber archival vignette border
    ctx.strokeStyle = '#F59E0B';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.stroke();

    ctx.restore();
  }

  function drawRadioTelescope(ctx, cx, cy, scale = 1.0, dishAngle = -0.65, t = 0, scanP = 1.0) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);

    // Pedestal base & lattice tower
    ctx.strokeStyle = '#94A3B8';
    ctx.fillStyle = '#1E293B';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(-36, 95);
    ctx.lineTo(-18, 0);
    ctx.lineTo(18, 0);
    ctx.lineTo(36, 95);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Truss crossbars
    ctx.strokeStyle = '#64748B';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(-28, 60); ctx.lineTo(22, 30);
    ctx.moveTo(28, 60); ctx.lineTo(-22, 30);
    ctx.moveTo(-32, 95); ctx.lineTo(32, 95);
    ctx.stroke();

    // Rotating parabolic dish
    ctx.save();
    ctx.translate(0, -6);
    ctx.rotate(dishAngle);

    // Back counterweight
    ctx.fillStyle = '#334155';
    ctx.fillRect(-14, 4, 28, 20);

    // Parabolic reflector arc
    ctx.strokeStyle = '#E2E8F0';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(0, -24, 72, 0.35, Math.PI - 0.35);
    ctx.stroke();

    ctx.fillStyle = 'rgba(148, 163, 184, 0.22)';
    ctx.beginPath();
    ctx.arc(0, -24, 72, 0.35, Math.PI - 0.35);
    ctx.closePath();
    ctx.fill();

    // Feed horn tripod struts
    ctx.strokeStyle = '#CBD5E1';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(-64, 0); ctx.lineTo(0, -82);
    ctx.moveTo(64, 0); ctx.lineTo(0, -82);
    ctx.moveTo(0, 44); ctx.lineTo(0, -82);
    ctx.stroke();

    ctx.fillStyle = '#38BDF8';
    ctx.beginPath();
    ctx.arc(0, -84, 6, 0, Math.PI * 2);
    ctx.fill();

    // Outward / listening radio wave arcs
    if (scanP > 0.02) {
      for (let k = 0; k < 4; k++) {
        const phase = ((t * 0.7 + k * 0.25) % 1.0);
        const arcR = 32 + phase * 190;
        const alpha = (1 - phase) * 0.65 * scanP;
        ctx.strokeStyle = `rgba(56, 189, 248, ${alpha})`;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(0, -84, arcR, -Math.PI * 0.72, -Math.PI * 0.28);
        ctx.stroke();
      }
    }

    ctx.restore();
    ctx.restore();
  }

  // =========================================================================
  // Procedural 3D Sphere-Raytraced Documentary Earth
  // =========================================================================
  const TEX_W = 320;
  const TEX_H = 160;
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
    const elev = new Float32Array(N);
    const waterMask = new Uint8Array(N);
    const cityGlow = new Uint8Array(N);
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
        elev[idx] = h;

        const seaLevel = 0.62;
        if (h <= seaLevel) {
          waterMask[idx] = 1;
          const shelf = clamp((h - (seaLevel - 0.16)) / 0.16);
          const deep = clamp((seaLevel - h) / 0.45);
          colR[idx] = (lerp(6, 26, Math.pow(shelf, 2.4)) * (1 - deep * 0.25)) | 0;
          colG[idx] = (lerp(34, 178, Math.pow(shelf, 1.9)) * (1 - deep * 0.2)) | 0;
          colB[idx] = (lerp(96, 218, Math.pow(shelf, 1.45)) * (1 - deep * 0.18)) | 0;
        } else {
          waterMask[idx] = 0;
          const alt = clamp((h - seaLevel) / 0.55);
          const polar = clamp((Math.abs(lat) + alt * 0.22 - 1.12) / 0.18);
          const desertBand = Math.exp(-Math.pow((Math.abs(lat) - 0.40) / 0.24, 2));
          const aridity = clamp((nMacro * 1.15 - 0.42) * 2.1) * desertBand;

          let rC = lerp(24, 58, nDetail);
          let gC = lerp(112, 168, nMacro);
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

          if (Math.abs(lat) < 1.08 && alt < 0.32 && nDetail > 0.54) {
            const spark = hash3(x * 0.91, y * 0.91, 13.7);
            if (spark > 0.82) cityGlow[idx] = Math.round(((spark - 0.82) / 0.18) * 255);
          }
        }

        const warp = fbm3(ux * 2.5 + 8.0, uy * 2.5, uz * 2.5, 3);
        const cNoise = fbm3(ux * 4.4 + warp * 1.4, uy * 6.2 + Math.sin(lat * 3.0) * 0.4, uz * 4.4 + warp * 1.4, 4);
        cloudVal[idx] = Math.round(clamp((cNoise - 0.51) * 4.2) * 245);
      }
    }
    earthCache = { colR, colG, colB, elev, waterMask, cityGlow, cloudVal };
    return earthCache;
  }

  function renderEarth3DBuffer(r, t) {
    const tex = ensureEarthTextures();
    const D = Math.min(340, Math.max(130, Math.round(r * 1.45)));
    if (!offCanvas || offCanvas.width !== D) {
      offCanvas = document.createElement('canvas');
      offCanvas.width = D;
      offCanvas.height = D;
      offCtx = offCanvas.getContext('2d');
      offImgData = offCtx.createImageData(D, D);
    }
    const data = offImgData.data;

    const tilt = 0.38;
    const cosTilt = Math.cos(tilt), sinTilt = Math.sin(tilt);
    const spin = 1.45 + t * 0.22;
    const cloudSpin = spin + 0.35 + t * 0.06;

    const lx = -0.58, ly = -0.32, lz = 0.74;
    const hx = -0.32, hy = -0.18, hz = 0.93;
    const rlx = 0.78, rly = 0.18, rlz = -0.60;

    const invR = 2.0 / D;
    const twoPiInv = 1.0 / (Math.PI * 2);
    const piInv = 1.0 / Math.PI;
    const { colR, colG, colB, elev, waterMask, cityGlow, cloudVal } = tex;

    for (let py = 0; py < D; py++) {
      const ny = (py + 0.5) * invR - 1.0;
      const ny2 = ny * ny;
      const rowOff = py * D;
      for (let px = 0; px < D; px++) {
        const nx = (px + 0.5) * invR - 1.0;
        const rr = nx * nx + ny2;
        const pIdx = (rowOff + px) * 4;
        if (rr >= 1.0) { data[pIdx + 3] = 0; continue; }

        const nz = Math.sqrt(1.0 - rr);
        const edgeA = clamp((1.0 - Math.sqrt(rr)) * D * 0.42, 0.0, 1.0);
        const tx = nx * 0.96 - ny * 0.28;
        const ty = ny * 0.96 + nx * 0.28;
        const rz = nz * cosTilt - ty * sinTilt;
        const ry = ty * cosTilt + nz * sinTilt;
        const lat = Math.asin(clamp(-ry, -1.0, 1.0));
        const lonBase = Math.atan2(tx, rz);

        let u = (lonBase + spin) * twoPiInv;
        u = u - Math.floor(u);
        const v = clamp(0.5 - lat * piInv, 0.0, 0.9999);
        const ix = (u * TEX_W) | 0;
        const iy = (v * TEX_H) | 0;
        const idx = iy * TEX_W + ix;

        const ixR = (ix + 1) % TEX_W;
        const iyD = iy + 1 < TEX_H ? iy + 1 : iy;
        const dHdx = (elev[iy * TEX_W + ixR] - elev[idx]) * 4.2;
        const dHdy = (elev[iyD * TEX_W + ix] - elev[idx]) * 4.2;

        let bnx = nx - dHdx * (1 - waterMask[idx]);
        let bny = ny - dHdy * (1 - waterMask[idx]);
        let bnz = nz;
        const bLen = 1.0 / Math.sqrt(bnx * bnx + bny * bny + bnz * bnz);
        bnx *= bLen; bny *= bLen; bnz *= bLen;

        const ndl = bnx * lx + bny * ly + bnz * lz;
        const diff = clamp(ndl * 1.15 + 0.04, 0.03, 1.0);
        const termTint = clamp(1.0 - Math.abs(ndl) * 4.2, 0.0, 1.0);
        const ndh = Math.max(0.0, bnx * hx + bny * hy + bnz * hz);
        const spec = waterMask[idx] ? Math.pow(ndh, 38) * 0.65 * clamp(ndl + 0.15) : 0.0;

        let cu = (lonBase + cloudSpin) * twoPiInv;
        cu = cu - Math.floor(cu);
        const cix = (cu * TEX_W) | 0;
        const cAlpha = cloudVal[iy * TEX_W + cix] * (1.0 / 255.0);
        const shIx = (cix + 4) % TEX_W;
        const shDark = cloudVal[iy * TEX_W + shIx] * (0.28 / 255.0);

        const fresnel = Math.pow(1.0 - nz, 2.7);
        const sunSide = clamp(nx * lx + ny * ly + nz * lz + 0.35, 0.0, 1.0);
        const rimDot = Math.max(0.0, nx * rlx + ny * rly + nz * rlz);
        const warmRim = Math.pow(1.0 - nz, 2.2) * Math.pow(rimDot, 1.5) * 0.72;

        let rOut = colR[idx] * diff * (1.0 - shDark) + spec * 245;
        let gOut = colG[idx] * diff * (1.0 - shDark) + spec * 250;
        let bOut = colB[idx] * diff * (1.0 - shDark) + spec * 255;
        rOut += termTint * 20;
        gOut += termTint * 8;

        // Luminous night-side civilization city lights
        const nightMask = clamp((-ndl - 0.02) * 4.0);
        if (nightMask > 0.01 && cityGlow[idx] > 0) {
          const cg = (cityGlow[idx] / 255.0) * nightMask * 1.65;
          rOut += cg * 255;
          gOut += cg * 195;
          bOut += cg * 85;
        }

        const cloudLit = clamp(nx * lx + ny * ly + nz * lz + 0.12, 0.08, 1.0);
        rOut = lerp(rOut, 245 * cloudLit + 12, cAlpha * 0.88);
        gOut = lerp(gOut, 250 * cloudLit + 18, cAlpha * 0.88);
        bOut = lerp(bOut, 255 * cloudLit + 28, cAlpha * 0.88);

        rOut = rOut + fresnel * (42 * sunSide) + warmRim * 255;
        gOut = gOut + fresnel * (168 * sunSide + 24) + warmRim * 158;
        bOut = bOut + fresnel * (255 * sunSide + 52) + warmRim * 58;

        data[pIdx]     = rOut > 255 ? 255 : (rOut < 0 ? 0 : rOut | 0);
        data[pIdx + 1] = gOut > 255 ? 255 : (gOut < 0 ? 0 : gOut | 0);
        data[pIdx + 2] = bOut > 255 ? 255 : (bOut < 0 ? 0 : bOut | 0);
        data[pIdx + 3] = Math.round(edgeA * 255);
      }
    }
    offCtx.putImageData(offImgData, 0, 0);
    return offCanvas;
  }

  function drawEarth3D(ctx, cx, cy, r, t) {
    if (r < 2) return;
    ctx.save();
    ctx.translate(cx, cy);

    const outerHalo = ctx.createRadialGradient(-r * 0.25, -r * 0.2, r * 0.82, 0, 0, r * 1.46);
    outerHalo.addColorStop(0.0, 'rgba(56,189,248,0.46)');
    outerHalo.addColorStop(0.35, 'rgba(14,165,233,0.20)');
    outerHalo.addColorStop(1.0, 'rgba(2,132,199,0)');
    ctx.fillStyle = outerHalo;
    ctx.beginPath();
    ctx.arc(0, 0, r * 1.46, 0, Math.PI * 2);
    ctx.fill();

    const rimGlow = ctx.createRadialGradient(r * 0.35, r * 0.15, r * 0.78, 0, 0, r * 1.24);
    rimGlow.addColorStop(0.0, 'rgba(251,146,60,0.0)');
    rimGlow.addColorStop(0.65, 'rgba(251,146,60,0.18)');
    rimGlow.addColorStop(1.0, 'rgba(251,146,60,0.0)');
    ctx.fillStyle = rimGlow;
    ctx.beginPath();
    ctx.arc(0, 0, r * 1.24, 0, Math.PI * 2);
    ctx.fill();

    const sphereBuf = renderEarth3DBuffer(r, t);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(sphereBuf, -r, -r, r * 2, r * 2);

    ctx.restore();
  }

  // Clean widescreen documentary subtitle bar (y = 975, never crowding [y:120..885])
  function drawDocCaption(ctx, absTime, opts = {}) {
    const caps = BEATS.captions || [];
    let active = null;
    for (let i = 0; i < caps.length; i++) {
      if (absTime >= caps[i].start - 0.04 && absTime <= caps[i].end + 0.12) {
        active = caps[i];
        break;
      }
    }
    if (!active) return;

    const fadeIn = smoothstep(active.start - 0.04, active.start + 0.10, absTime);
    const fadeOut = 1 - smoothstep(active.end - 0.06, active.end + 0.12, absTime);
    const alpha = Math.min(fadeIn, fadeOut);
    if (alpha <= 0.02) return;

    const text = active.text;
    const cy = opts.y ?? 978;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.font = '700 32px Jost, sans-serif';
    const tw = ctx.measureText(text).width;
    const bw = Math.min(1480, tw + 68);
    const bh = 58;
    const bx = (W - bw) * 0.5;
    const by = cy - bh * 0.5;

    ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 8;

    roundRectPath(ctx, bx, by, bw, bh, 12);
    ctx.fillStyle = 'rgba(7, 11, 20, 0.88)';
    ctx.fill();

    ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(245, 158, 11, 0.42)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = '#F8FAFC';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, W * 0.5, cy + 1);
    ctx.restore();
  }

  return {
    W, H, BEATS,
    clamp, lerp, invlerp, smoothstep,
    easeOutCubic, easeInOutCubic, easeOutExpo, easeOutBack,
    hash, roundRectPath,
    drawCosmicNoirBg, drawRealSceneBg, drawStarFlare, drawAnamorphicFlare, drawExoplanetOrb, drawCinemaFrameOverlay,
    drawSpiralGalaxy, drawArchivalDossier, drawArchivalPhoto, drawPortraitSketch,
    drawRadioTelescope, drawEarth3D, drawDocCaption
  };
})();
