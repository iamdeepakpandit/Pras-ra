"""Sound for What If You Landed on Mercury? (48s, 9:16)."""
import json, os, sys, argparse
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

LIB = os.environ.get('LIB') or os.path.join(os.path.expanduser('~'), 'lemo-opuscar')
sys.path.insert(0, LIB)
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, whoosh, thump, ding, t_, norm

ap = argparse.ArgumentParser()
ap.add_argument('--from', dest='frm', type=float, default=0.0)
ap.add_argument('--to', type=float, default=33.0)
ap.add_argument('--events', default='out/events.json')
ap.add_argument('--out', default='out/mix.wav')
A = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, A.events)))
FROM, DUR = A.frm, float(D['dur'])
EV = D['ev']
N = int(round(DUR * SR))
rng = np.random.default_rng(176)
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
    elif k == 'riser':
        d = e.get('dur', 0.6); tt = t_(d)
        add(fx, bp(rng.standard_normal(len(tt)), 400, 3500) * (tt / d) ** 2 * 0.4, t - FROM, pan=pan)
    elif k == 'fwoosh':
        add(fx, whoosh(0.45, 0.6), t - FROM, pan=pan)
    elif k == 'icy_chime':
        add(fx, ding(0.45), t - FROM, pan=pan)
    elif k == 'pad_whoosh':
        add(fx, whoosh(0.65, 0.4), t - FROM, pan=pan)
    elif k == 'thud':
        add(fx, thump(65, 0.8), t - FROM, pan=pan)
    elif k == 'sizzle':
        d = e.get('dur', 5.0); tt = t_(d)
        sz = hp(rng.standard_normal(len(tt)), 3200) * 0.08 * np.sin(np.pi * tt / d)
        add(fx, sz, t - FROM, pan=pan)
    elif k == 'cold_drone':
        d = e.get('dur', 5.0); tt = t_(d)
        dr = np.sin(2 * np.pi * 65.4 * tt) * 0.14 * np.sin(np.pi * tt / d)
        add(fx, dr, t - FROM, pan=pan)
    elif k == 'clock_tick':
        d = e.get('dur', 4.0)
        for i in range(10):
            add(fx, click(pitch=1.1 + i * 0.05, v=0.45), t - FROM + i * (d / 10), pan=pan)
    elif k == 'ukulele':
        for i, f in enumerate([261.6, 329.6, 392.0, 523.2, 392.0, 329.6, 261.6, 392.0]):
            tt = t_(0.45)
            plk = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / 0.16) * 0.22
            add(fx, plk, t - FROM + i * 0.5, pan=0.15 if i % 2 else -0.15)
    elif k == 'ding':
        add(fx, ding(0.55), t - FROM, pan=pan)

# Light synth pulse bed
mus = np.zeros((N, 2))
beat = 0.5
for b in range(int(DUR / beat)):
    tb = b * beat
    if 9.5 <= tb < 10.2 or tb >= 28.5:
        continue
    tt = t_(0.22)
    p = np.sin(2 * np.pi * (110.0 if b % 2 == 0 else 164.8) * tt) * np.exp(-tt / 0.09) * 0.12
    add(mus, p, tb - FROM, pan=0)

vo_m = compress(vo.mean(1), thr=0.14, ratio=3.2)
vo_c = np.column_stack([vo_m, vo_m])
v_rms = np.sqrt((vo_c ** 2).mean() + 1e-9)
m_rms = np.sqrt((mus ** 2).mean() + 1e-9)
mus *= (v_rms / (m_rms + 1e-9)) * 0.28
env = np.abs(vo_m)
duck = 1.0 - 0.32 * np.clip(lp(env, 6) * 8, 0, 1)
mus *= duck[:, None]
fx *= (1.0 - 0.18 * np.clip(lp(env, 6) * 8, 0, 1))[:, None]

raw = vo_c + mus + fx * 0.85
mix = np.column_stack([limit(raw[:, 0], ceil=0.92), limit(raw[:, 1], ceil=0.92)])
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
sf.write(A.out, mix, SR, subtype='PCM_16')
print('wrote', A.out)
