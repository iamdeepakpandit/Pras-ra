"""Sound for The Secret of a Painted Sky (40s, 9:16 Impasto)."""
import json, os, sys, argparse
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

LIB = os.environ.get('LIB') or os.path.join(os.path.expanduser('~'), 'lemo-opuscar')
sys.path.insert(0, LIB)
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, ding, t_, norm

ap = argparse.ArgumentParser()
ap.add_argument('--from', dest='frm', type=float, default=0.0)
ap.add_argument('--to', type=float, default=40.0)
ap.add_argument('--events', default='out/events.json')
ap.add_argument('--out', default='out/mix.wav')
A = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, A.events)))
FROM, DUR = A.frm, float(D['dur'])
EV = D['ev']
N = int(round(DUR * SR))
rng = np.random.default_rng(1889)
fx = np.zeros((N, 2))
vo = np.zeros((N, 2))


def knife_scrape(d=0.8, v=0.6):
    tt = t_(d)
    x = bp(rng.standard_normal(len(tt)), 900, 4200) * np.sin(np.pi * tt / d) ** 0.7
    grain = hp(rng.standard_normal(len(tt)), 2600) * (rng.random(len(tt)) < 0.03) * 1.4
    return norm(x + grain * 0.35) * v


for e in EV:
    t, k, pan = e['t'], e['type'], e.get('pan', 0) * 0.7
    if k == 'vo':
        y, sr = sf.read(os.path.join(HERE, 'vo', e['id'] + '.wav'), dtype='float32')
        if y.ndim > 1:
            y = y.mean(1)
        if sr != SR:
            y = resample_poly(y, SR, sr)
        add(vo, y, t - FROM, pan=0)
    elif k == 'scrape':
        add(fx, knife_scrape(e.get('dur', 0.8), 0.55), t - FROM, pan=pan)
    elif k == 'dab':
        add(fx, ding(0.35), t - FROM, pan=pan)
    elif k == 'step':
        add(fx, lp(click(pitch=0.75, v=0.45), 1600), t - FROM, pan=pan)

# Warm acoustic felt-piano & cello bed in D minor -> D major
mus = np.zeros((N, 2))
beat = 0.75
chords = [[146.83, 220.0, 293.66], [130.81, 196.0, 261.63], [116.54, 174.61, 233.08], [146.83, 220.0, 293.66]]
for b in range(int(DUR / beat)):
    tb = b * beat
    ch = chords[(b // 2) % len(chords)]
    f = ch[b % len(ch)]
    tt = t_(1.1)
    note = (np.sin(2 * np.pi * f * tt) + 0.18 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / 0.45) * 0.14
    add(mus, note, tb - FROM, pan=0.18 if b % 2 else -0.18)
    if b % 4 == 0:
        tt_c = t_(2.4)
        cello = np.sin(2 * np.pi * (ch[0] * 0.5) * tt_c) * np.sin(np.pi * tt_c / 2.4) * 0.15
        add(mus, cello, tb - FROM, pan=0)

vo_m = compress(vo.mean(1), thr=0.14, ratio=3.2)
vo_c = np.column_stack([vo_m, vo_m])
v_rms = np.sqrt((vo_c ** 2).mean() + 1e-9)
m_rms = np.sqrt((mus ** 2).mean() + 1e-9)
mus *= (v_rms / (m_rms + 1e-9)) * 0.30
env = np.abs(vo_m)
duck = 1.0 - 0.32 * np.clip(lp(env, 6) * 8, 0, 1)
mus *= duck[:, None]
fx *= (1.0 - 0.18 * np.clip(lp(env, 6) * 8, 0, 1))[:, None]

raw = vo_c + mus + fx * 0.85
mix = np.column_stack([limit(raw[:, 0], ceil=0.92), limit(raw[:, 1], ceil=0.92)])
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
sf.write(A.out, mix, SR, subtype='PCM_16')
print('wrote', A.out)
