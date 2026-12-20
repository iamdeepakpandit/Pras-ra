"""Comedy/Troll Sound Design for What If Taylor Swift Sang on Mars? (54.5s, 9:16)."""
import json, os, sys, argparse
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

LIB = os.environ.get('LIB') or os.path.join(os.path.expanduser('~'), 'lemo-opuscar')
sys.path.insert(0, LIB)
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, whoosh, ding, pop, t_, norm

ap = argparse.ArgumentParser()
ap.add_argument('--from', dest='frm', type=float, default=0.0)
ap.add_argument('--to', type=float, default=49.0)
ap.add_argument('--events', default='out/events.json')
ap.add_argument('--out', default='out/mix.wav')
A = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, A.events)))
FROM, DUR = A.frm, float(D['dur'])
EV = D['ev']
N = int(round(DUR * SR))
rng = np.random.default_rng(1989)
fx = np.zeros((N, 2))
vo = np.zeros((N, 2))

for e in EV:
    t, k, pan = e['t'], e['type'], e.get('pan', 0) * 0.7
    if k == 'vo':
        y, sr = sf.read(os.path.join(HERE, 'vo', e['id'] + '.wav'), dtype='float32')
        if y.ndim > 1:
            y = y.mean(1)
        if sr != SR:
            y = resample_poly(y, SR, sr)
        add(vo, y, t - FROM, pan=0)
    elif k == 'pop_chord':
        tt = t_(1.2)
        ch = sum(np.sin(2 * np.pi * f * tt) for f in [261.63, 329.63, 392.0, 493.88]) * np.exp(-tt / 0.5)
        add(fx, norm(ch) * 0.35, t - FROM, pan=pan)
    elif k == 'crickets':
        for i in range(3):
            tt = t_(0.12)
            cr = np.sin(2 * np.pi * 4200 * tt) * np.sin(2 * np.pi * 24 * tt) * np.exp(-tt / 0.08)
            add(fx, norm(cr) * 0.25, t - FROM + i * 0.16, pan=pan)
    elif k == 'scratch':
        tt = t_(0.35); f = np.linspace(900, 180, len(tt))
        add(fx, norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.18)) * 0.45, t - FROM, pan=pan)
    elif k == 'one_star':
        add(fx, ding(0.4), t - FROM, pan=pan)
    elif k == 'dj_slow':
        tt = t_(0.55); f = np.linspace(380, 95, len(tt))
        add(fx, norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.3)) * 0.45, t - FROM, pan=pan)
    elif k == 'radio_beep':
        tt = t_(0.2); add(fx, norm(np.sin(2 * np.pi * 1850 * tt) * np.exp(-tt / 0.08)) * 0.35, t - FROM, pan=pan)
    elif k == 'boing_whoosh':
        tt = t_(0.5); f = 180 + 360 * (tt / 0.5)
        add(fx, norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.22)) * 0.35, t - FROM, pan=pan)
        add(fx, whoosh(0.5, 0.35), t - FROM, pan=pan)

mus = np.zeros((N, 2))
beat = 60.0 / 138.0
for b in range(int(DUR / beat)):
    tb = b * beat
    if tb >= 48.2:
        continue
    tt = t_(0.22)
    f = 130.81 if b % 4 == 0 else (164.81 if b % 4 == 2 else 196.0)
    add(mus, np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.10) * 0.12, tb - FROM, pan=0)
    if b % 2 == 1:
        cl = bp(rng.standard_normal(int(0.06 * SR)), 1600, 5500) * np.exp(-t_(0.06) / 0.018) * 0.09
        add(mus, cl, tb - FROM, pan=0.15)

vo_m = compress(vo.mean(1), thr=0.14, ratio=3.2)
vo_c = np.column_stack([vo_m, vo_m])
v_rms = np.sqrt((vo_c ** 2).mean() + 1e-9)
m_rms = np.sqrt((mus ** 2).mean() + 1e-9)
mus *= (v_rms / (m_rms + 1e-9)) * 0.22
env = np.abs(vo_m)
duck = np.clip(lp(env, 8) * 10, 0, 1)
mus *= (1.0 - 0.55 * duck)[:, None]
fx *= (1.0 - 0.85 * duck)[:, None]

raw = vo_c + mus + fx * 0.85
mix = np.column_stack([limit(raw[:, 0], ceil=0.92), limit(raw[:, 1], ceil=0.92)])
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
sf.write(A.out, mix, SR, subtype='PCM_16')
print('wrote', A.out)
