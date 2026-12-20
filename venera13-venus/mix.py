"""Sound for Venera 13: The Probe That Survived on Venus for 2 Hours (43s, 9:16)."""
import json, os, sys, argparse
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

LIB = os.environ.get('LIB') or os.path.join(os.path.expanduser('~'), 'lemo-opuscar')
sys.path.insert(0, LIB)
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, whoosh, thump, t_, norm

ap = argparse.ArgumentParser()
ap.add_argument('--from', dest='frm', type=float, default=0.0)
ap.add_argument('--to', type=float, default=36.5)
ap.add_argument('--events', default='out/events.json')
ap.add_argument('--out', default='out/mix.wav')
A = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, A.events)))
FROM, DUR = A.frm, float(D['dur'])
EV = D['ev']
N = int(round(DUR * SR))
rng = np.random.default_rng(1982)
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
    elif k == 'venus_chord':
        tt = t_(1.8)
        ch = sum(np.sin(2 * np.pi * f * tt) for f in [146.83, 220.0, 293.66, 349.23]) * np.exp(-tt / 0.75)
        add(fx, norm(ch) * 0.35, t - FROM, pan=pan)
    elif k == 'entry_whoosh':
        add(fx, whoosh(0.65, 0.55), t - FROM, pan=pan)
    elif k == 'chute_snap':
        tt = t_(0.35)
        snap = bp(rng.standard_normal(len(tt)), 600, 3200) * np.exp(-tt / 0.04)
        add(fx, norm(snap) * 0.65, t - FROM, pan=pan)
    elif k == 'lander_thud':
        add(fx, thump(58, 0.85), t - FROM, pan=pan)
    elif k == 'timer_beep':
        tt = t_(0.14)
        add(fx, norm(np.sin(2 * np.pi * 1760 * tt) * np.exp(-tt / 0.05)) * 0.35, t - FROM, pan=pan)
        add(fx, norm(np.sin(2 * np.pi * 2093 * tt) * np.exp(-tt / 0.06)) * 0.35, t - FROM + 0.14, pan=pan)
    elif k == 'shutter_drill':
        add(fx, click(pitch=1.4, v=0.65), t - FROM, pan=pan)
        tt = t_(0.45); dr = bp(rng.standard_normal(len(tt)), 400, 1800) * np.sin(2 * np.pi * 45 * tt)
        add(fx, norm(dr) * 0.4, t - FROM + 0.12, pan=pan)
    elif k == 'power_down':
        tt = t_(0.75); f = np.linspace(480, 90, len(tt))
        add(fx, norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.35)) * 0.45, t - FROM, pan=pan)

mus = np.zeros((N, 2))
beat = 60.0 / 132.0
for b in range(int(DUR / beat)):
    tb = b * beat
    if tb >= 36.0:
        continue
    tt = t_(0.35)
    f = 110.0 if b % 4 == 0 else 164.81
    add(mus, np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.16) * 0.11, tb - FROM, pan=0)
    if b % 2 == 1:
        cl = bp(rng.standard_normal(int(0.05 * SR)), 1600, 5000) * np.exp(-t_(0.05) / 0.015) * 0.07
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
