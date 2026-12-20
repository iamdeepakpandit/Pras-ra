"""Sound for What If You Fall Into a Black Hole? (9:16 Scale Zoom Explainer)."""
import json, os, sys, argparse
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

LIB = os.environ.get('LIB') or os.path.join(os.path.expanduser('~'), 'lemo-opuscar')
sys.path.insert(0, LIB)
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, whoosh, ding, t_, norm

ap = argparse.ArgumentParser()
ap.add_argument('--from', dest='frm', type=float, default=0.0)
ap.add_argument('--to', type=float, default=44.0)
ap.add_argument('--events', default='out/events.json')
ap.add_argument('--out', default='out/mix.wav')
A = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, A.events)))
FROM, DUR = A.frm, float(D['dur'])
EV = D['ev']
N = int(round(DUR * SR))
rng = np.random.default_rng(77)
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
    elif k == 'whoosh':
        add(fx, whoosh(0.55, 0.45), t - FROM, pan=pan)
    elif k == 'lock':
        add(fx, click(pitch=1.2, v=0.55), t - FROM, pan=pan)
        add(fx, ding(0.35), t - FROM + 0.04, pan=pan)
    elif k == 'tick':
        add(fx, lp(click(pitch=0.9, v=0.5), 3200), t - FROM, pan=pan)
    elif k == 'stretch':
        tt = t_(1.8)
        f = 180 * (420 / 180) ** (tt / 1.8)
        sw = np.sin(np.cumsum(f) / SR * 2 * np.pi) * np.sin(np.pi * tt / 1.8) * 0.22
        add(fx, sw, t - FROM, pan=pan)
    elif k == 'chime':
        add(fx, ding(0.45), t - FROM, pan=-0.2)
        add(fx, ding(0.35), t - FROM + 0.12, pan=0.2)

# 108 BPM cosmic vibraphone & bowed bass bed
mus = np.zeros((N, 2))
beat = 60.0 / 108.0
notes = [220.0, 261.63, 329.63, 392.0, 329.63, 261.63]
for b in range(int(DUR / beat)):
    tb = b * beat
    f = notes[b % len(notes)]
    if 17.9 <= tb < 33.8:
        f *= 0.5  # deeper octave inside the event horizon
    tt = t_(0.65)
    vib = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / 0.28) * 0.14
    add(mus, vib, tb - FROM, pan=0.15 if b % 2 else -0.15)
    if b % 2 == 0:
        tt_b = t_(1.0)
        bass = np.sin(2 * np.pi * 55.0 * tt_b) * np.exp(-tt_b / 0.55) * 0.18
        add(mus, bass, tb - FROM, pan=0)

vo_m = compress(vo.mean(1), thr=0.14, ratio=3.2)
vo_c = np.column_stack([vo_m, vo_m])
v_rms = np.sqrt((vo_c ** 2).mean() + 1e-9)
m_rms = np.sqrt((mus ** 2).mean() + 1e-9)
mus *= (v_rms / (m_rms + 1e-9)) * 0.32
env = np.abs(vo_m)
duck = 1.0 - 0.32 * np.clip(lp(env, 6) * 8, 0, 1)
mus *= duck[:, None]
fx *= (1.0 - 0.18 * np.clip(lp(env, 6) * 8, 0, 1))[:, None]

raw = vo_c + mus + fx * 0.85
mix = np.column_stack([limit(raw[:, 0], ceil=0.92), limit(raw[:, 1], ceil=0.92)])
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
sf.write(A.out, mix, SR, subtype='PCM_16')
print('wrote', A.out)
