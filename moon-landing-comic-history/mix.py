"""Sound for One Giant Paper Leap (9:16 English Comic History Cartoon)."""
import json, os, sys, argparse
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

LIB = os.environ.get('LIB') or os.path.join(os.path.expanduser('~'), 'lemo-opuscar')
sys.path.insert(0, LIB)
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, t_, norm

ap = argparse.ArgumentParser()
ap.add_argument('--from', dest='frm', type=float, default=0.0)
ap.add_argument('--to', type=float, default=48.0)
ap.add_argument('--events', default='out/events.json')
ap.add_argument('--out', default='out/mix.wav')
A = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, A.events)))
FROM, DUR = A.frm, float(D['dur'])
EV = D['ev']
N = int(round(DUR * SR))
rng = np.random.default_rng(1969)
fx = np.zeros((N, 2))
vo = np.zeros((N, 2))


def paper_slap(v=1.0, size=1.0):
    d = 0.45; tt = t_(d)
    crack = hp(rng.standard_normal(len(tt)), 1800) * np.exp(-tt / 0.006)
    body = bp(rng.standard_normal(len(tt)), 500, 4500) * np.exp(-tt / (0.035 * size))
    knock = np.sin(2 * np.pi * 95 * tt * (1 - 0.4 * tt)) * np.exp(-tt / (0.06 * size))
    return norm(crack * 0.9 + body + knock * 0.8 * size) * v


def snip(v=1.0):
    d = 0.09; tt = t_(d)
    a = hp(rng.standard_normal(len(tt)), 3000) * np.exp(-tt / 0.002)
    ring = np.sin(2 * np.pi * 4300 * tt) * np.exp(-tt / 0.012) * 0.35 + np.sin(2 * np.pi * 6100 * tt) * np.exp(-tt / 0.008) * 0.2
    shear = bp(rng.standard_normal(len(tt)), 2500, 7000) * np.exp(-((tt - 0.01) / 0.012) ** 2) * 0.5
    return norm(a + np.roll(a, int(0.018 * SR)) * 0.6 + ring + shear) * v


def rip(d, v=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    dens = 0.02 + 0.2 * (tt / d)
    x = (rng.random(n) < dens) * rng.standard_normal(n) * 2
    x = bp(x, 900, 7000) + bp(rng.standard_normal(n), 1200, 4000) * 0.25
    return norm(x * np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.04)) * v


def slide_whistle(d, f0, f1, v=1.0):
    tt = t_(d); f = f0 * (f1 / f0) ** (tt / d); ph = np.cumsum(f) / SR * 2 * np.pi
    x = np.sin(ph) + 0.25 * np.sin(2 * ph) + bp(rng.standard_normal(len(tt)), 1500, 5000) * 0.05
    return x * np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.04) * v


def page_slide(d, v=1.0):
    n = int(d * SR)
    return lp(bp(rng.standard_normal(n), 300, 3000) * np.sin(np.pi * np.arange(n) / n) ** 2, 4000) * v


def metal_ping(v=1.0, f=1900):
    d = 0.6; tt = t_(d)
    return norm(sum(a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt / tau) for m, a, tau in [(1, 1, 0.18), (2.76, 0.5, 0.08), (5.4, 0.3, 0.04)])) * v


def alarm_beep(v=1.0):
    d = 0.18; tt = t_(d)
    return norm((np.sin(2 * np.pi * 880 * tt) + 0.4 * np.sin(2 * np.pi * 1760 * tt)) * np.exp(-tt / 0.09)) * v


for e in EV:
    t, k, pan = e['t'], e['type'], e.get('pan', 0) * 0.7
    if k == 'vo':
        y, sr = sf.read(os.path.join(HERE, 'vo', e['id'] + '.wav'), dtype='float32')
        if y.ndim > 1:
            y = y.mean(1)
        if sr != SR:
            y = resample_poly(y, SR, sr)
        add(vo, y, t - FROM, pan=0)
    elif k == 'slap':
        add(fx, paper_slap(0.85, e.get('size', 1.0)), t - FROM, pan=pan)
    elif k == 'snip':
        add(fx, snip(0.65), t - FROM, pan=pan)
    elif k == 'rip':
        add(fx, rip(e.get('dur', 0.35), 0.7), t - FROM, pan=pan)
    elif k == 'hat_pop':
        add(fx, slide_whistle(0.28, 420, 1300, 0.5), t - FROM, pan=pan)
    elif k == 'hop':
        add(fx, lp(click(pitch=1.1, v=0.6), 4000), t - FROM, pan=pan)
    elif k == 'page_slide':
        add(fx, page_slide(e.get('dur', 0.6), 0.45), t - FROM, pan=pan)
    elif k == 'pin':
        add(fx, metal_ping(0.65, 1950), t - FROM, pan=pan)
    elif k == 'alarm':
        add(fx, alarm_beep(0.45), t - FROM, pan=pan)
    elif k == 'stamp':
        add(fx, paper_slap(0.95, 1.3), t - FROM, pan=pan)

# 116 BPM score
mus = np.zeros((N, 2))
beat = 60.0 / 116.0
for b in range(int(DUR / beat)):
    tb = b * beat
    if 19.2 <= tb < 25.2:
        # Serious Apollo 1 section: low string drone pulse only
        tt = t_(beat * 1.8)
        drone = np.sin(2 * np.pi * 65.4 * tt) * np.exp(-tt / 0.7) * 0.14
        add(mus, drone, tb - FROM, pan=0)
        continue
    if 37.8 <= tb < 38.8:
        continue  # near-silence before touchdown
    # Bass oom-pah + brushed snare
    f_bass = 87.3 if (b % 4 in (0, 1)) else 116.5
    tt = t_(0.28)
    bass = (np.sin(2 * np.pi * f_bass * tt) + 0.3 * np.sin(2 * np.pi * 2 * f_bass * tt)) * np.exp(-tt / 0.11) * 0.18
    add(mus, bass, tb - FROM, pan=-0.15)
    if b % 2 == 1:
        sn = bp(rng.standard_normal(int(0.08 * SR)), 1800, 6000) * np.exp(-t_(0.08) / 0.025) * 0.09
        add(mus, sn, tb - FROM, pan=0.2)

# Triumphant brass chord at touchdown (38.8s)
tt_ch = t_(3.2)
chord = sum(np.sin(2 * np.pi * f * tt_ch) for f in [233.08, 293.66, 349.23, 466.16]) * 0.07 * np.minimum(1, tt_ch / 0.05) * np.exp(-tt_ch / 1.4)
add(mus, chord, 38.8 - FROM, pan=0)

# Mix: compress voice, duck music & foley under voice
vo_m = compress(vo.mean(1), thr=0.14, ratio=3.2)
vo_c = np.column_stack([vo_m, vo_m])
v_rms = np.sqrt((vo_c ** 2).mean() + 1e-9)
m_rms = np.sqrt((mus ** 2).mean() + 1e-9)
mus *= (v_rms / (m_rms + 1e-9)) * 0.32  # ~10 dB under voice
env = np.abs(vo_m)
duck = 1.0 - 0.32 * np.clip(lp(env, 6) * 8, 0, 1)
mus *= duck[:, None]
fx *= (1.0 - 0.18 * np.clip(lp(env, 6) * 8, 0, 1))[:, None]

raw = vo_c + mus + fx * 0.85
mix = np.column_stack([limit(raw[:, 0], ceil=0.92), limit(raw[:, 1], ceil=0.92)])
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
sf.write(A.out, mix, SR, subtype='PCM_16')
print('wrote', A.out)
