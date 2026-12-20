// Shared Panspermia Documentary Rendering Engine (1920x1080 widescreen)
window.DOC = (() => {
  const W = 1920;
  const H = 1080;
  const BEATS = {
  "voice": "en-US-AndrewMultilingualNeural",
  "total_duration": 131.856,
  "shots": {
    "s01": {
      "start": 0.0,
      "end": 8.441
    },
    "s02": {
      "start": 8.441,
      "end": 26.198
    },
    "s03": {
      "start": 26.198,
      "end": 48.622
    },
    "s04": {
      "start": 48.622,
      "end": 89.459
    },
    "s05": {
      "start": 89.459,
      "end": 106.929
    },
    "s06": {
      "start": 106.929,
      "end": 120.476
    },
    "s07": {
      "start": 120.476,
      "end": 131.856
    }
  },
  "lines": [
    {
      "idx": 0,
      "shot": "s01",
      "text": "We've spent decades searching the universe for aliens.",
      "start": 0.45,
      "end": 3.992,
      "duration": 3.542
    },
    {
      "idx": 1,
      "shot": "s01",
      "text": "But what if the aliens we've been looking for... are us?",
      "start": 4.342,
      "end": 7.591,
      "duration": 3.249
    },
    {
      "idx": 2,
      "shot": "s02",
      "text": "It's called panspermia... the idea that life didn't start on Earth.",
      "start": 8.441,
      "end": 12.627,
      "duration": 4.186
    },
    {
      "idx": 3,
      "shot": "s02",
      "text": "It may have been born somewhere else, hitched a ride aboard asteroids and comets, and landed here billions of years ago.",
      "start": 12.977,
      "end": 19.921,
      "duration": 6.945
    },
    {
      "idx": 4,
      "shot": "s02",
      "text": "It sounds like science fiction, but serious scientists have taken it seriously for over a century.",
      "start": 20.301,
      "end": 25.478,
      "duration": 5.177
    },
    {
      "idx": 5,
      "shot": "s03",
      "text": "Swedish chemist Svante Arrhenius proposed it in nineteen oh three.",
      "start": 26.198,
      "end": 30.46,
      "duration": 4.262
    },
    {
      "idx": 6,
      "shot": "s03",
      "text": "Astronomer Fred Hoyle and his colleague Chandra Wickramasinghe championed it later.",
      "start": 30.82,
      "end": 36.05,
      "duration": 5.229
    },
    {
      "idx": 7,
      "shot": "s03",
      "text": "Even Francis Crick, who co-discovered the structure of DNA, suggested life might have been seeded on purpose.",
      "start": 36.41,
      "end": 43.188,
      "duration": 6.778
    },
    {
      "idx": 8,
      "shot": "s03",
      "text": "Most scientists remain skeptical... but the evidence keeps getting stranger.",
      "start": 43.528,
      "end": 47.902,
      "duration": 4.374
    },
    {
      "idx": 9,
      "shot": "s04",
      "text": "In nineteen sixty-nine, a meteorite crashed in Murchison, Australia.",
      "start": 48.622,
      "end": 53.79,
      "duration": 5.168
    },
    {
      "idx": 10,
      "shot": "s04",
      "text": "Inside were more than seventy amino acids, the building blocks of proteins, and most of them don't even exist in earthly life.",
      "start": 54.09,
      "end": 61.9,
      "duration": 7.81
    },
    {
      "idx": 11,
      "shot": "s04",
      "text": "Then NASA's OSIRIS-REx mission brought back dust from asteroid Bennu.",
      "start": 62.32,
      "end": 66.679,
      "duration": 4.359
    },
    {
      "idx": 12,
      "shot": "s04",
      "text": "It contained amino acids and all five nucleobases, the letters of our genetic code.",
      "start": 66.999,
      "end": 72.994,
      "duration": 5.995
    },
    {
      "idx": 13,
      "shot": "s04",
      "text": "Japan's Hayabusa two found similar ingredients on asteroid Ryugu, including uracil, a key piece of RNA.",
      "start": 73.394,
      "end": 81.611,
      "duration": 8.217
    },
    {
      "idx": 14,
      "shot": "s04",
      "text": "The ingredients of life are floating around space... and they've been raining down on Earth for billions of years.",
      "start": 81.991,
      "end": 88.709,
      "duration": 6.718
    },
    {
      "idx": 15,
      "shot": "s05",
      "text": "And life is tougher than we thought.",
      "start": 89.459,
      "end": 91.091,
      "duration": 1.632
    },
    {
      "idx": 16,
      "shot": "s05",
      "text": "In two thousand seven, tardigrades, tiny microscopic animals, were exposed to the vacuum of open space, and many survived.",
      "start": 91.391,
      "end": 100.342,
      "duration": 8.95
    },
    {
      "idx": 17,
      "shot": "s05",
      "text": "So the question isn't whether life could survive a cosmic journey. It's whether it already did.",
      "start": 100.762,
      "end": 106.179,
      "duration": 5.417
    },
    {
      "idx": 18,
      "shot": "s06",
      "text": "To be clear, nobody has found living organisms in a meteorite, and panspermia is still unproven.",
      "start": 106.929,
      "end": 113.937,
      "duration": 7.008
    },
    {
      "idx": 19,
      "shot": "s06",
      "text": "But finding the ingredients of life out there means we can no longer say we know where it all began.",
      "start": 114.287,
      "end": 119.756,
      "duration": 5.469
    },
    {
      "idx": 20,
      "shot": "s07",
      "text": "So maybe we aren't waiting for visitors from another world. Maybe we're their descendants.",
      "start": 120.476,
      "end": 124.856,
      "duration": 4.38
    },
    {
      "idx": 21,
      "shot": "s07",
      "text": "Are we the aliens? Do you think life began here, or out there? Tell me in the comments.",
      "start": 125.276,
      "end": 130.706,
      "duration": 5.429
    }
  ],
  "captions": [
    {
      "line": 0,
      "shot": "s01",
      "start": 0.45,
      "end": 3.992,
      "text": "We've spent decades searching the universe for aliens."
    },
    {
      "line": 1,
      "shot": "s01",
      "start": 4.342,
      "end": 7.591,
      "text": "But what if the aliens we've been looking for... are us?"
    },
    {
      "line": 2,
      "shot": "s02",
      "start": 8.441,
      "end": 12.627,
      "text": "It's called panspermia\u2014the idea that life didn't start on Earth."
    },
    {
      "line": 3,
      "shot": "s02",
      "start": 12.977,
      "end": 15.154,
      "text": "It may have been born somewhere else,"
    },
    {
      "line": 3,
      "shot": "s02",
      "start": 15.154,
      "end": 17.685,
      "text": "hitched a ride aboard asteroids and comets,"
    },
    {
      "line": 3,
      "shot": "s02",
      "start": 17.685,
      "end": 19.921,
      "text": "and landed here billions of years ago."
    },
    {
      "line": 4,
      "shot": "s02",
      "start": 20.301,
      "end": 21.973,
      "text": "It sounds like science fiction,"
    },
    {
      "line": 4,
      "shot": "s02",
      "start": 21.973,
      "end": 24.669,
      "text": "but serious scientists have taken it seriously for"
    },
    {
      "line": 4,
      "shot": "s02",
      "start": 24.669,
      "end": 25.478,
      "text": "over a century."
    },
    {
      "line": 5,
      "shot": "s03",
      "start": 26.198,
      "end": 30.46,
      "text": "Swedish chemist Svante Arrhenius proposed it in 1903."
    },
    {
      "line": 6,
      "shot": "s03",
      "start": 30.82,
      "end": 33.818,
      "text": "Astronomer Fred Hoyle and his colleague Chandra"
    },
    {
      "line": 6,
      "shot": "s03",
      "start": 33.818,
      "end": 36.05,
      "text": "Wickramasinghe championed it later."
    },
    {
      "line": 7,
      "shot": "s03",
      "start": 36.41,
      "end": 39.799,
      "text": "Even Francis Crick, who co-discovered the structure of"
    },
    {
      "line": 7,
      "shot": "s03",
      "start": 39.799,
      "end": 43.188,
      "text": "DNA, suggested life might have been seeded on purpose."
    },
    {
      "line": 8,
      "shot": "s03",
      "start": 43.528,
      "end": 45.569,
      "text": "Most scientists remain skeptical..."
    },
    {
      "line": 8,
      "shot": "s03",
      "start": 45.569,
      "end": 47.902,
      "text": "but the evidence keeps getting stranger."
    },
    {
      "line": 9,
      "shot": "s04",
      "start": 48.622,
      "end": 53.79,
      "text": "In 1969, a meteorite crashed in Murchison, Australia."
    },
    {
      "line": 10,
      "shot": "s04",
      "start": 54.09,
      "end": 56.693,
      "text": "Inside were more than 70 amino acids,"
    },
    {
      "line": 10,
      "shot": "s04",
      "start": 56.693,
      "end": 58.945,
      "text": "the building blocks of proteins,"
    },
    {
      "line": 10,
      "shot": "s04",
      "start": 58.945,
      "end": 61.9,
      "text": "and most don't even exist in earthly life."
    },
    {
      "line": 11,
      "shot": "s04",
      "start": 62.32,
      "end": 66.679,
      "text": "Then NASA's OSIRIS-REx mission brought back dust from asteroid Bennu."
    },
    {
      "line": 12,
      "shot": "s04",
      "start": 66.999,
      "end": 70.654,
      "text": "It contained amino acids and all five nucleobases,"
    },
    {
      "line": 12,
      "shot": "s04",
      "start": 70.654,
      "end": 72.994,
      "text": "the letters of our genetic code."
    },
    {
      "line": 13,
      "shot": "s04",
      "start": 73.394,
      "end": 77.251,
      "text": "Japan's Hayabusa2 found similar ingredients on"
    },
    {
      "line": 13,
      "shot": "s04",
      "start": 77.251,
      "end": 80.018,
      "text": "asteroid Ryugu, including uracil,"
    },
    {
      "line": 13,
      "shot": "s04",
      "start": 80.018,
      "end": 81.611,
      "text": "a key piece of RNA."
    },
    {
      "line": 14,
      "shot": "s04",
      "start": 81.991,
      "end": 85.082,
      "text": "The ingredients of life are floating around space..."
    },
    {
      "line": 14,
      "shot": "s04",
      "start": 85.082,
      "end": 88.709,
      "text": "and they've been raining down on Earth for billions of years."
    },
    {
      "line": 15,
      "shot": "s05",
      "start": 89.459,
      "end": 91.091,
      "text": "And life is tougher than we thought."
    },
    {
      "line": 16,
      "shot": "s05",
      "start": 91.391,
      "end": 95.36,
      "text": "In 2007, tardigrades, tiny microscopic animals,"
    },
    {
      "line": 16,
      "shot": "s05",
      "start": 95.36,
      "end": 98.822,
      "text": "were exposed to the vacuum of open space,"
    },
    {
      "line": 16,
      "shot": "s05",
      "start": 98.822,
      "end": 100.342,
      "text": "and many survived."
    },
    {
      "line": 17,
      "shot": "s05",
      "start": 100.762,
      "end": 103.643,
      "text": "So the question isn't whether life could survive a"
    },
    {
      "line": 17,
      "shot": "s05",
      "start": 103.643,
      "end": 106.179,
      "text": "cosmic journey. It's whether it already did."
    },
    {
      "line": 18,
      "shot": "s06",
      "start": 106.929,
      "end": 110.691,
      "text": "To be clear, nobody has found living organisms in a"
    },
    {
      "line": 18,
      "shot": "s06",
      "start": 110.691,
      "end": 113.937,
      "text": "meteorite, and panspermia is still unproven."
    },
    {
      "line": 19,
      "shot": "s06",
      "start": 114.287,
      "end": 117.27,
      "text": "But finding the ingredients of life out there means we"
    },
    {
      "line": 19,
      "shot": "s06",
      "start": 117.27,
      "end": 119.756,
      "text": "can no longer say we know where it all began."
    },
    {
      "line": 20,
      "shot": "s07",
      "start": 120.476,
      "end": 123.035,
      "text": "So maybe we aren't waiting for visitors from another"
    },
    {
      "line": 20,
      "shot": "s07",
      "start": 123.035,
      "end": 124.856,
      "text": "world. Maybe we're their descendants."
    },
    {
      "line": 21,
      "shot": "s07",
      "start": 125.276,
      "end": 128.307,
      "text": "Are we the aliens? Do you think life began here,"
    },
    {
      "line": 21,
      "shot": "s07",
      "start": 128.307,
      "end": 130.706,
      "text": "or out there? Tell me in the comments."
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

  const STARS = Array.from({ length: 320 }, (_, i) => ({
    x: hash(i * 1.13 + 3.1) * W,
    y: hash(i * 2.71 + 7.4) * H,
    z: 0.12 + hash(i * 4.19 + 1.9) * 0.88,
    size: 0.55 + Math.pow(hash(i * 5.83 + 2.2), 2.5) * 2.6,
    twPhase: hash(i * 7.07) * Math.PI * 2,
    twSpeed: 0.7 + hash(i * 9.31) * 1.8,
    tint: i % 8 === 0 ? '#FDE68A' : (i % 5 === 0 ? '#67E8F9' : (i % 13 === 0 ? '#FBCFE8' : '#F8FAFC'))
  }));

  const BOKEH = Array.from({ length: 20 }, (_, i) => ({
    x: hash(i * 3.7 + 12.1) * W,
    y: hash(i * 5.1 + 19.3) * H,
    r: 22 + hash(i * 7.9) * 72,
    spdX: (hash(i * 11.3) - 0.5) * 14,
    spdY: -4 - hash(i * 13.7) * 9,
    col: i % 3 === 0 ? '251, 191, 36' : (i % 3 === 1 ? '34, 211, 238' : '56, 189, 248'),
    alpha: 0.028 + hash(i * 17.1) * 0.048
  }));

  function drawCosmicNoirBg(ctx, t, opts = {}) {
    const driftX = opts.driftX ?? (t * -3.5);
    const driftY = opts.driftY ?? (t * -1.4);
    const zoom = opts.zoom ?? 1.0;
    const nebulaIntensity = opts.nebula ?? 1.0;
    const gridAlpha = opts.grid ?? 0.025;
    const bokehIntensity = opts.bokeh ?? 1.0;
    const voidDark = opts.voidDark ?? 0.0;

    const bg = ctx.createRadialGradient(W * 0.52, H * 0.44, 60, W * 0.5, H * 0.5, W * 0.84);
    bg.addColorStop(0.0, voidDark > 0.5 ? '#03060D' : '#0E1930');
    bg.addColorStop(0.50, voidDark > 0.5 ? '#010307' : '#060C19');
    bg.addColorStop(1.0, '#010205');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    if (nebulaIntensity > 0.01) {
      ctx.save();
      ctx.globalAlpha = nebulaIntensity;
      ctx.save();
      ctx.translate(W * 0.5, H * 0.5);
      ctx.rotate(-0.30);
      const band = ctx.createLinearGradient(0, -360, 0, 360);
      band.addColorStop(0.0, 'rgba(15, 23, 42, 0)');
      band.addColorStop(0.32, 'rgba(14, 116, 144, 0.14)');
      band.addColorStop(0.5, 'rgba(34, 211, 238, 0.11)');
      band.addColorStop(0.68, 'rgba(217, 119, 6, 0.09)');
      band.addColorStop(1.0, 'rgba(15, 23, 42, 0)');
      ctx.fillStyle = band;
      ctx.fillRect(-W, -360, W * 2, 720);
      ctx.restore();

      const nebulae = [
        [W * 0.22, H * 0.30, 640, 'rgba(14, 116, 144, 0.18)'],
        [W * 0.78, H * 0.64, 600, 'rgba(217, 119, 6, 0.12)'],
        [W * 0.52, H * 0.78, 540, 'rgba(16, 185, 129, 0.09)'],
        [W * 0.84, H * 0.20, 480, 'rgba(37, 99, 235, 0.14)']
      ];
      for (let i = 0; i < nebulae.length; i++) {
        const [nx, ny, nr, ncol] = nebulae[i];
        const ox = Math.sin(t * 0.08 + i) * 20;
        const nG = ctx.createRadialGradient(nx + ox, ny, 20, nx + ox, ny, nr);
        nG.addColorStop(0, ncol);
        nG.addColorStop(1, 'rgba(15, 23, 42, 0)');
        ctx.fillStyle = nG;
        ctx.fillRect(0, 0, W, H);
      }
      ctx.restore();
    }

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

    const starVis = opts.stars ?? 1.0;
    if (starVis > 0.01) {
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
        ctx.globalAlpha = tw * (0.35 + 0.65 * s.z) * starVis;
        ctx.fillStyle = s.tint;
        ctx.beginPath();
        ctx.arc(px, py, s.size, 0, Math.PI * 2);
        ctx.fill();

        if (s.size > 2.35) {
          ctx.globalAlpha = tw * 0.30 * starVis;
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
    }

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

    const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.34, W * 0.5, H * 0.5, W * 0.74);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(1,2,6,0.82)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);
  }

  function drawAnamorphicFlare(ctx, x, y, width = 320, color = '56, 189, 248', alpha = 0.45) {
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

    // Cover crop calculation inside cell
    const scaleZoom = opts.zoom ?? 1.04;
    const targetAspect = dw / dh;
    const srcAspect = cellW / cellH;
    let sx, sy, sw, sh;
    if (srcAspect > targetAspect) {
      sh = cellH / scaleZoom;
      sw = sh * targetAspect;
    } else {
      sw = cellW / scaleZoom;
      sh = sw / targetAspect;
    }
    sx = c * cellW + (cellW - sw) * (0.5 + (opts.biasX ?? 0));
    sy = r * cellH + (cellH - sh) * (0.5 + (opts.biasY ?? 0));

    ctx.save();
    ctx.globalAlpha = alpha;
    const rad = opts.radius ?? 0;
    if (rad > 0) {
      roundRectPath(ctx, dx, dy, dw, dh, rad);
      ctx.clip();
    } else {
      ctx.beginPath();
      ctx.rect(dx, dy, dw, dh);
      ctx.clip();
    }

    if (opts.filter) ctx.filter = opts.filter;
    ctx.drawImage(imgEl, sx, sy, sw, sh, dx, dy, dw, dh);
    ctx.filter = 'none';

    if (opts.tint) {
      ctx.fillStyle = opts.tint;
      ctx.fillRect(dx, dy, dw, dh);
    }

    if (opts.vignette !== false) {
      const vg = ctx.createRadialGradient(dx + dw * 0.5, dy + dh * 0.5, Math.min(dw, dh) * 0.25, dx + dw * 0.5, dy + dh * 0.5, Math.max(dw, dh) * 0.72);
      vg.addColorStop(0, 'rgba(0,0,0,0)');
      vg.addColorStop(1, 'rgba(2,4,9,0.72)');
      ctx.fillStyle = vg;
      ctx.fillRect(dx, dy, dw, dh);
    }
    ctx.restore();

    if (opts.border) {
      ctx.save();
      ctx.globalAlpha = alpha;
      roundRectPath(ctx, dx, dy, dw, dh, rad);
      ctx.strokeStyle = opts.border;
      ctx.lineWidth = opts.borderWidth ?? 2;
      ctx.stroke();
      ctx.restore();
    }

    if (opts.hud) {
      ctx.save();
      ctx.globalAlpha = alpha * 0.72;
      ctx.strokeStyle = opts.hudColor ?? '#38BDF8';
      ctx.lineWidth = 2.5;
      const cl = 26;
      // 4 subtle corner brackets
      ctx.beginPath();
      ctx.moveTo(dx + 14, dy + 14 + cl); ctx.lineTo(dx + 14, dy + 14); ctx.lineTo(dx + 14 + cl, dy + 14);
      ctx.moveTo(dx + dw - 14 - cl, dy + 14); ctx.lineTo(dx + dw - 14, dy + 14); ctx.lineTo(dx + dw - 14, dy + 14 + cl);
      ctx.moveTo(dx + 14, dy + dh - 14 - cl); ctx.lineTo(dx + 14, dy + dh - 14); ctx.lineTo(dx + 14 + cl, dy + dh - 14);
      ctx.moveTo(dx + dw - 14 - cl, dy + dh - 14); ctx.lineTo(dx + dw - 14, dy + dh - 14); ctx.lineTo(dx + dw - 14, dy + dh - 14 - cl);
      ctx.stroke();
      ctx.restore();
    }
    return true;
  }

  function drawRealSceneBg(ctx, imgEl, t, opts = {}) {
    if (!imgEl || !imgEl.complete || !imgEl.naturalWidth) return false;
    const alpha = opts.alpha ?? 0.68;
    if (alpha <= 0.01) return false;

    const scale = opts.scale ?? (1.02 + Math.min(0.08, Math.max(0, t) * 0.005));
    const panX = opts.panX ?? 0;
    const panY = opts.panY ?? 0;
    const tint = opts.tint ?? 'rgba(3, 7, 16, 0.36)';

    const iw = imgEl.naturalWidth;
    const ih = imgEl.naturalHeight;
    const fit = Math.max(W / iw, H / ih) * scale;
    const dw = iw * fit;
    const dh = ih * fit;

    ctx.save();
    ctx.globalAlpha = alpha;
    if (opts.filter) ctx.filter = opts.filter;
    ctx.drawImage(imgEl, (W - dw) * 0.5 + panX, (H - dh) * 0.5 + panY, dw, dh);
    ctx.filter = 'none';

    ctx.fillStyle = tint;
    ctx.fillRect(0, 0, W, H);

    if (opts.vignette !== false) {
      const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.25, W * 0.5, H * 0.5, W * 0.72);
      vig.addColorStop(0, 'rgba(0,0,0,0)');
      vig.addColorStop(1, 'rgba(2,4,9,0.82)');
      ctx.fillStyle = vig;
      ctx.fillRect(0, 0, W, H);
    }
    ctx.restore();
    return true;
  }

  // Luminous Drifting Asteroid / Meteoroid with glowing biogenic veins & coma trail
  function drawGlowingMeteoroid(ctx, cx, cy, r, t, opts = {}) {
    const rot = opts.rot ?? (t * 0.16);
    const glow = opts.glow ?? 1.0;
    const tailAngle = opts.tailAngle ?? (Math.PI + 0.14);
    const tailLen = opts.tailLen ?? (r * 4.5);
    const seed = opts.seed ?? 1.0;

    ctx.save();
    ctx.translate(cx, cy);

    // Sweeping icy-cyan and amber ionization tail behind rock
    if (tailLen > 5) {
      ctx.save();
      ctx.rotate(tailAngle);
      const tailG = ctx.createLinearGradient(0, 0, tailLen, 0);
      tailG.addColorStop(0.0, `rgba(56, 189, 248, ${0.42 * glow})`);
      tailG.addColorStop(0.35, `rgba(251, 191, 36, ${0.22 * glow})`);
      tailG.addColorStop(1.0, 'rgba(14, 165, 233, 0)');
      ctx.fillStyle = tailG;
      ctx.beginPath();
      ctx.moveTo(-r * 0.3, -r * 0.55);
      ctx.quadraticCurveTo(tailLen * 0.5, -r * 0.15, tailLen, 0);
      ctx.quadraticCurveTo(tailLen * 0.5, r * 0.22, -r * 0.3, r * 0.55);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    // Outer ambient glow halo
    const halo = ctx.createRadialGradient(0, 0, r * 0.4, 0, 0, r * 2.4);
    halo.addColorStop(0.0, `rgba(56, 189, 248, ${0.38 * glow})`);
    halo.addColorStop(0.45, `rgba(245, 158, 11, ${0.16 * glow})`);
    halo.addColorStop(1.0, 'rgba(56, 189, 248, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, r * 2.4, 0, Math.PI * 2);
    ctx.fill();

    // Jagged rotating rocky body
    ctx.save();
    ctx.rotate(rot);
    const pts = 26;
    const verts = [];
    for (let i = 0; i < pts; i++) {
      const a = (i / pts) * Math.PI * 2;
      const rad = r * (0.80 + 0.24 * Math.sin(a * 3 + seed * 2.1) + 0.13 * Math.cos(a * 7 + seed * 5.7) + 0.09 * (hash(i * 4.7 + seed) - 0.5));
      verts.push([Math.cos(a) * rad, Math.sin(a) * rad]);
    }
    ctx.beginPath();
    ctx.moveTo(verts[0][0], verts[0][1]);
    for (let i = 1; i < pts; i++) ctx.lineTo(verts[i][0], verts[i][1]);
    ctx.closePath();

    // Lit obsidian rock shading
    const rockGrad = ctx.createRadialGradient(-r * 0.28, -r * 0.28, r * 0.1, 0, 0, r * 1.15);
    rockGrad.addColorStop(0.0, '#64748B');
    rockGrad.addColorStop(0.45, '#293245');
    rockGrad.addColorStop(0.85, '#111622');
    rockGrad.addColorStop(1.0, '#07090F');
    ctx.fillStyle = rockGrad;
    ctx.fill();

    ctx.save();
    ctx.clip();
    // Craters
    for (let c = 0; c < 6; c++) {
      const cx0 = (hash(c * 3.1 + seed) - 0.5) * r * 1.1;
      const cy0 = (hash(c * 5.7 + seed) - 0.5) * r * 1.1;
      const cr = r * (0.12 + hash(c * 9.3 + seed) * 0.16);
      ctx.fillStyle = 'rgba(2, 6, 14, 0.55)';
      ctx.beginPath();
      ctx.arc(cx0, cy0, cr, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = 'rgba(148, 163, 184, 0.22)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    // Bioluminescent organic fissures glowing cyan & gold from within
    const pulse = 0.72 + 0.28 * Math.sin(t * 2.8 + seed);
    ctx.strokeStyle = `rgba(34, 211, 238, ${0.90 * glow * pulse})`;
    ctx.shadowColor = '#22D3EE';
    ctx.shadowBlur = 14;
    ctx.lineWidth = Math.max(1.8, r * 0.045);
    ctx.beginPath();
    ctx.moveTo(-r * 0.65, -r * 0.15);
    ctx.quadraticCurveTo(-r * 0.1, r * 0.12, r * 0.35, -r * 0.28);
    ctx.moveTo(-r * 0.22, r * 0.08);
    ctx.quadraticCurveTo(r * 0.08, r * 0.38, r * 0.52, r * 0.26);
    ctx.moveTo(-r * 0.15, -r * 0.45);
    ctx.lineTo(r * 0.05, r * 0.02);
    ctx.stroke();

    ctx.strokeStyle = `rgba(251, 191, 36, ${0.72 * glow * pulse})`;
    ctx.shadowColor = '#FBBF24';
    ctx.lineWidth = Math.max(1.2, r * 0.024);
    ctx.stroke();
    ctx.shadowColor = 'transparent';
    ctx.restore();

    // Subtle crisp mineral rim highlight
    ctx.strokeStyle = `rgba(125, 211, 252, ${0.55 * glow})`;
    ctx.lineWidth = 1.8;
    ctx.stroke();
    ctx.restore();

    // Micro drifting dust specks around rock
    for (let p = 0; p < 16; p++) {
      const prog = ((t * 0.38 + hash(p * 7.1 + seed)) % 1.0);
      const px = Math.cos(tailAngle) * prog * tailLen * 0.72 + (hash(p * 3.3) - 0.5) * r * (1.2 + prog * 1.4);
      const py = Math.sin(tailAngle) * prog * tailLen * 0.72 + (hash(p * 9.7) - 0.5) * r * (1.2 + prog * 1.4);
      ctx.fillStyle = p % 3 === 0 ? `rgba(251, 191, 36, ${(1 - prog) * 0.8 * glow})` : `rgba(103, 232, 249, ${(1 - prog) * 0.85 * glow})`;
      ctx.beginPath();
      ctx.arc(px, py, (1 - prog * 0.6) * Math.max(1.5, r * 0.055), 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.restore();
  }

  // Vox-style Aged Archival Dossier Card
  function drawArchivalDossier(ctx, x, y, w, h, rotDeg = 0, opts = {}) {
    const stampText = opts.stamp ?? '';
    const stampColor = opts.stampColor ?? '#B91C1C';
    const headerTag = opts.headerTag ?? '';
    const tape = opts.tape !== false;

    ctx.save();
    ctx.translate(x + w * 0.5, y + h * 0.5);
    ctx.rotate(rotDeg * Math.PI / 180);
    ctx.translate(-w * 0.5, -h * 0.5);

    ctx.shadowColor = 'rgba(0, 0, 0, 0.64)';
    ctx.shadowBlur = 32;
    ctx.shadowOffsetX = 10;
    ctx.shadowOffsetY = 16;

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

    ctx.save();
    roundRectPath(ctx, 0, 0, w, h, 4);
    ctx.clip();

    ctx.strokeStyle = 'rgba(120, 96, 62, 0.11)';
    ctx.lineWidth = 1;
    for (let ly = 64; ly < h - 24; ly += 28) {
      ctx.beginPath(); ctx.moveTo(24, ly); ctx.lineTo(w - 24, ly); ctx.stroke();
    }

    ctx.fillStyle = 'rgba(15, 23, 42, 0.08)';
    ctx.fillRect(0, 0, w, 42);
    if (headerTag) {
      ctx.fillStyle = '#334155';
      ctx.font = '700 14px monospace';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(headerTag, 20, 22);
    }

    if (stampText) {
      ctx.save();
      ctx.translate(w - 102, 60);
      ctx.rotate(-0.14);
      ctx.strokeStyle = stampColor;
      ctx.lineWidth = 2.4;
      ctx.globalAlpha = 0.84;
      ctx.font = '800 15px monospace';
      const sw = ctx.measureText(stampText).width + 22;
      ctx.strokeRect(-sw * 0.5, -15, sw, 30);
      ctx.fillStyle = stampColor;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(stampText, 0, 1);
      ctx.restore();
    }
    ctx.restore();

    if (tape) {
      ctx.save();
      ctx.fillStyle = 'rgba(229, 211, 173, 0.72)';
      ctx.strokeStyle = 'rgba(180, 155, 110, 0.35)';
      ctx.lineWidth = 1;
      ctx.save(); ctx.translate(24, 4); ctx.rotate(-0.40); ctx.fillRect(-36, -11, 72, 22); ctx.strokeRect(-36, -11, 72, 22); ctx.restore();
      ctx.save(); ctx.translate(w - 24, 4); ctx.rotate(0.38); ctx.fillRect(-36, -11, 72, 22); ctx.strokeRect(-36, -11, 72, 22); ctx.restore();
      ctx.restore();
    }

    ctx.restore();
  }

  function drawArchivalPhoto(ctx, imgEl, cx, cy, r, biasY = -0.06, opts = {}) {
    if (!imgEl || !imgEl.complete || !imgEl.naturalWidth) return;
    ctx.save();
    ctx.translate(cx, cy);

    ctx.shadowColor = 'rgba(15, 23, 42, 0.44)';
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
    ctx.filter = opts.sepia ? 'contrast(1.08) sepia(0.22) brightness(0.98)' : 'contrast(1.07) saturate(0.92)';
    ctx.drawImage(imgEl, -dw * 0.5, -dh * 0.5 - dh * biasY, dw, dh);
    ctx.filter = 'none';

    const vig = ctx.createRadialGradient(0, 0, r * 0.58, 0, 0, r);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(10,14,24,0.46)');
    ctx.fillStyle = vig;
    ctx.fillRect(-r, -r, d, d);
    ctx.restore();

    ctx.strokeStyle = opts.ringColor ?? '#D97706';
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

  // Clean Short Caption Tag (Strictly concise name / specimen labels only!)
  function drawShortBadge(ctx, title, subtitle, cx, cy, alpha, opts = {}) {
    if (alpha <= 0.02) return;
    const accent = opts.accent ?? '#38BDF8';
    const align = opts.align ?? 'center';
    ctx.save();
    ctx.globalAlpha = clamp(alpha);
    ctx.font = opts.font ?? '800 34px Jost, sans-serif';
    const w1 = ctx.measureText(title).width;
    let w2 = 0;
    if (subtitle) {
      ctx.font = '700 17px monospace';
      w2 = ctx.measureText(subtitle).width;
    }
    const bw = Math.max(w1, w2) + 54;
    const bh = subtitle ? 76 : 56;
    const bx = align === 'center' ? cx - bw * 0.5 : (align === 'left' ? cx : cx - bw);
    const by = cy - bh * 0.5;

    ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 8;

    roundRectPath(ctx, bx, by, bw, bh, 12);
    ctx.fillStyle = 'rgba(6, 11, 22, 0.86)';
    ctx.fill();
    ctx.shadowColor = 'transparent';

    ctx.strokeStyle = accent;
    ctx.lineWidth = 1.8;
    ctx.stroke();

    // Accent bar on left
    ctx.fillStyle = accent;
    roundRectPath(ctx, bx + 10, by + 12, 4, bh - 24, 2);
    ctx.fill();

    const textCenter = bx + bw * 0.5 + 4;
    ctx.fillStyle = '#F8FAFC';
    ctx.font = opts.font ?? '800 34px Jost, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(title, textCenter, subtitle ? by + 27 : cy + 1);

    if (subtitle) {
      ctx.fillStyle = accent;
      ctx.font = '700 17px monospace';
      ctx.fillText(subtitle, textCenter, by + 55);
    }
    ctx.restore();
  }

  // Animated Glowing Nucleobase / Amino Acid Molecular Constellation
  function drawMoleculeNodes(ctx, cx, cy, r, nodes, t, opts = {}) {
    const alpha = opts.alpha ?? 1.0;
    if (alpha <= 0.02) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx, cy);

    // Subtle orbital ring
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.28)';
    ctx.lineWidth = 1.4;
    ctx.setLineDash([6, 8]);
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);

    const pts = [];
    for (let i = 0; i < nodes.length; i++) {
      const a = (i / nodes.length) * Math.PI * 2 - Math.PI * 0.5 + t * 0.28;
      pts.push([Math.cos(a) * r, Math.sin(a) * r, nodes[i]]);
    }
    // Connecting chemical bond lines
    ctx.strokeStyle = 'rgba(103, 232, 249, 0.34)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let i = 0; i < pts.length; i++) {
      const nx = pts[(i + 1) % pts.length];
      ctx.moveTo(pts[i][0], pts[i][1]);
      ctx.lineTo(nx[0], nx[1]);
    }
    ctx.stroke();

    for (let i = 0; i < pts.length; i++) {
      const [px, py, item] = pts[i];
      const nr = item.radius ?? 26;
      const g = ctx.createRadialGradient(px, py, 2, px, py, nr * 1.9);
      g.addColorStop(0, item.glow ?? 'rgba(56, 189, 248, 0.45)');
      g.addColorStop(1, 'rgba(56, 189, 248, 0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(px, py, nr * 1.9, 0, Math.PI * 2); ctx.fill();

      ctx.beginPath();
      ctx.arc(px, py, nr, 0, Math.PI * 2);
      ctx.fillStyle = '#071122';
      ctx.fill();
      ctx.strokeStyle = item.color ?? '#38BDF8';
      ctx.lineWidth = 2.6;
      ctx.stroke();

      ctx.fillStyle = item.color ?? '#F8FAFC';
      ctx.font = `800 ${Math.round(nr * 0.85)}px Jost, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(item.code, px, py + 1);
    }
    ctx.restore();
  }

  // Real-Time 3D Illuminated Procedural Earth Engine (with Molten Hadean Blend option!)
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
    const lavaGlow = new Uint8Array(N);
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
          colG[idx] = (lerp(36, 182, Math.pow(shelf, 1.9)) * (1 - deep * 0.2)) | 0;
          colB[idx] = (lerp(100, 224, Math.pow(shelf, 1.45)) * (1 - deep * 0.18)) | 0;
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
        }

        // Primordial tectonic magma seams for young Hadean Earth shader blend
        const ridge = 1.0 - Math.abs(fbm3(ux * 6.5 - 1.2, uy * 6.5 + 2.4, uz * 6.5 + 0.3, 4) - 0.5) * 2.0;
        lavaGlow[idx] = ridge > 0.80 ? Math.round(((ridge - 0.80) / 0.20) * 255) : 0;

        const swirl = fbm3(ux * 3.1 + 4.4, uy * 3.8 + 1.2, uz * 3.1 - 2.3, 4);
        const wisp = fbm3(ux * 7.6 + swirl * 1.4, uy * 9.2, uz * 7.6 - swirl * 1.4, 3);
        cloudVal[idx] = clamp((wisp - 0.48) * 3.6) * 255 | 0;
      }
    }
    earthCache = { colR, colG, colB, elev, waterMask, lavaGlow, cloudVal };
    return earthCache;
  }

  function renderEarth3DBuffer(radius, t, opts = {}) {
    const tex = ensureEarthTextures();
    const bufSize = clamp(Math.round(radius * 2), 96, 460);
    if (!offCanvas || offCanvas.width !== bufSize) {
      offCanvas = document.createElement('canvas');
      offCanvas.width = bufSize;
      offCanvas.height = bufSize;
      offCtx = offCanvas.getContext('2d');
      offImgData = offCtx.createImageData(bufSize, bufSize);
    }
    const data = offImgData.data;
    const invR = 1.0 / (bufSize * 0.5);
    const spin = (opts.spin ?? t * 0.14);
    const cloudSpin = spin + t * 0.032;
    const tilt = 0.30;
    const cosT = Math.cos(tilt), sinT = Math.sin(tilt);
    const molten = opts.molten ?? 0.0;

    let lx = opts.lx ?? -0.68, ly = opts.ly ?? -0.28, lz = opts.lz ?? 0.67;
    const lLen = Math.hypot(lx, ly, lz);
    lx /= lLen; ly /= lLen; lz /= lLen;
    let rlx = 0.72, rly = 0.18, rlz = -0.58;
    const rLen = Math.hypot(rlx, rly, rlz);
    rlx /= rLen; rly /= rLen; rlz /= rLen;

    const { colR, colG, colB, waterMask, lavaGlow, cloudVal } = tex;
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
        const cAlpha = (cloudVal[ty * TEX_W + tcx] / 255.0) * (1.0 - molten * 0.45);

        const ndl = nx * lx + ny * ly + nz * lz;
        const diff = ndl > 0 ? Math.pow(ndl, 0.85) * 1.15 : 0.04;
        const shDark = cAlpha * 0.25 * clamp(ndl);

        const isWater = waterMask[idx] === 1 && molten < 0.5;
        const specDot = Math.max(0.0, nx * nhx + ny * nhy + nz * nhz);
        const spec = isWater ? Math.pow(specDot, 36.0) * 0.55 * (1.0 - cAlpha) * clamp(ndl * 3.0) : 0.0;

        let rOut = colR[idx] * diff * (1.0 - shDark) + spec * 245;
        let gOut = colG[idx] * diff * (1.0 - shDark) + spec * 250;
        let bOut = colB[idx] * diff * (1.0 - shDark) + spec * 255;

        // Primordial molten lava veins blend
        if (molten > 0.02) {
          rOut = lerp(rOut, 38 * diff + 22, molten * 0.72);
          gOut = lerp(gOut, 26 * diff + 12, molten * 0.82);
          bOut = lerp(bOut, 24 * diff + 14, molten * 0.88);
          const lg = (lavaGlow[idx] / 255.0) * molten;
          rOut += lg * 290;
          gOut += lg * 115;
          bOut += lg * 18;
        }

        const cloudLit = clamp(ndl + 0.14, 0.08, 1.0);
        rOut = lerp(rOut, 245 * cloudLit + 12, cAlpha * 0.86);
        gOut = lerp(gOut, 250 * cloudLit + 18, cAlpha * 0.86);
        bOut = lerp(bOut, 255 * cloudLit + 28, cAlpha * 0.86);

        const fresnel = Math.pow(1.0 - nz, 3.2);
        const sunSide = clamp(ndl + 0.35, 0.0, 1.0);
        const rimDot = Math.max(0.0, nx * rlx + ny * rly + nz * rlz);
        const warmRim = Math.pow(1.0 - nz, 2.2) * Math.pow(rimDot, 1.5) * 0.72;

        rOut = rOut + fresnel * (42 * sunSide + molten * 190) + warmRim * 255;
        gOut = gOut + fresnel * (168 * sunSide + 24 + molten * 45) + warmRim * 158;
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

  function drawEarth3D(ctx, cx, cy, r, t, opts = {}) {
    if (r < 2) return;
    const molten = opts.molten ?? 0.0;
    ctx.save();
    ctx.translate(cx, cy);

    const outerHalo = ctx.createRadialGradient(-r * 0.25, -r * 0.2, r * 0.82, 0, 0, r * 1.48);
    outerHalo.addColorStop(0.0, molten > 0.3 ? 'rgba(249,115,22,0.44)' : 'rgba(56,189,248,0.46)');
    outerHalo.addColorStop(0.38, molten > 0.3 ? 'rgba(234,88,12,0.18)' : 'rgba(14,165,233,0.20)');
    outerHalo.addColorStop(1.0, 'rgba(2,132,199,0)');
    ctx.fillStyle = outerHalo;
    ctx.beginPath(); ctx.arc(0, 0, r * 1.48, 0, Math.PI * 2); ctx.fill();

    const sphereBuf = renderEarth3DBuffer(r, t, opts);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(sphereBuf, -r, -r, r * 2, r * 2);
    ctx.restore();
  }

  function drawFilmGrain(ctx, t, alpha = 0.022) {
    if (alpha <= 0.002) return;
    ctx.save();
    const seed = Math.floor(t * 24);
    for (let i = 0; i < 65; i++) {
      const x = hash(i * 19.3 + seed) * W;
      const y = hash(i * 37.7 + seed) * H;
      ctx.fillStyle = i % 2 === 0 ? `rgba(255,255,255,${alpha})` : `rgba(0,0,0,${alpha * 1.4})`;
      ctx.fillRect(x, y, 2, 2);
    }
    ctx.restore();
  }

  // Clean High-Contrast Widescreen Documentary Captions (y = 992)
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
    const bw = Math.min(1560, tw + 56);
    const bh = 50;
    const bx = (W - bw) * 0.5;
    const by = cy - bh * 0.5;

    ctx.shadowColor = 'rgba(0, 0, 0, 0.78)';
    ctx.shadowBlur = 20;
    ctx.shadowOffsetY = 6;

    roundRectPath(ctx, bx, by, bw, bh, 12);
    ctx.fillStyle = 'rgba(4, 9, 19, 0.84)';
    ctx.fill();
    ctx.shadowColor = 'transparent';

    ctx.strokeStyle = 'rgba(56, 189, 248, 0.30)';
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
    easeOutCubic, easeInOutCubic, easeOutExpo, easeOutBack,
    hash, roundRectPath,
    drawCosmicNoirBg, drawAnamorphicFlare,
    drawVideoSprite, drawRealSceneBg,
    drawGlowingMeteoroid,
    drawArchivalDossier, drawArchivalPhoto,
    drawShortBadge, drawMoleculeNodes,
    drawEarth3D, drawFilmGrain, drawDocCaption
  };
})();
