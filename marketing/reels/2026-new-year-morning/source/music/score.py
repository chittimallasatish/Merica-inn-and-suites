"""Score for "Good morning, 2027": our own gentle arrangement of "Auld Lang Syne" (traditional, public domain) for piano,
celesta and strings. Sound effects are made from noise and sine tones. Usage: python3 score.py <out.wav>"""
import sys, subprocess, tempfile, numpy as np, mido
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, END, Q = 48000, 24.0, .75; N = int(SR * END); rng = np.random.default_rng(9); CUTS = [12, 15, 18]
OFF = [3.9, 3.3, 4.8, 4.2, 5.1, 3.6, 4.5, 3.45, 4.95, 4.05]
T = lambda d: np.arange(int(SR * d)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def put(bus, t, x, g=1., pan=0.):
    i = int(round(t * SR)); x = x[:max(0, N - i)]
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    bus[i:i + len(x)] += x * g
PAN = {0: 58, 8: 82, 48: 64, 42: 76, 46: 44, 73: 50, 32: 60}
def orch(notes):
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); ev = []; ch = {}
    for p, s, l, k, v in notes:
        if p not in ch: ch[p] = len(ch); ev += [(0, 0, mido.Message('program_change', channel=ch[p], program=p)), (0, 0, mido.Message('control_change', channel=ch[p], control=10, value=PAN[p]))]
        ev += [(s, 2, mido.Message('note_on', channel=ch[p], note=k, velocity=int(min(127, v)))), (s + l, 1, mido.Message('note_off', channel=ch[p], note=k))]
    last = 0
    for s, _, m in sorted(ev, key=lambda e: e[:2]): k = round(s * 1920); tr.append(m.copy(time=k - last)); last = k
    with tempfile.TemporaryDirectory() as d:
        mf.save(d + '/a.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.5', '-r', str(SR), '-F', d + '/a.wav', '/usr/share/sounds/sf3/MuseScore_General_Full.sf3', d + '/a.mid'], check=True, stdout=subprocess.DEVNULL)
        x = wavfile.read(d + '/a.wav')[1].astype(np.float64) / 32768
    o = np.zeros((N, 2)); n = min(N, len(x)); o[:n] = x[:n]; return o
o = []; n = lambda p, b, l, k, v: o.append((p, b * Q, l * Q, k, v))
# 32 beats: first strain for the night, second for the sunrise and the morning; scenes change on beats 16, 20 and 24
MEL = [(1.5, 65), (.5, 65), (1, 65), (1, 69), (1.5, 67), (.5, 65), (1, 67), (1, 69), (1.5, 65), (.5, 65), (1, 69), (1, 72), (3, 74), (1, 74),
       (1.5, 72), (.5, 69), (1, 69), (1, 65), (1.5, 67), (.5, 65), (1, 67), (1, 69), (1.5, 65), (.5, 62), (1, 62), (1, 60), (4, 65)]
b = 0
for d, k in MEL:
    v = 84 if b < 4 else 62 if b < 8 else 78 + (b - 8) * 2 if b < 16 else 88
    n(0, b, d * .98, k + 12, v)
    if b < 4 or b >= 16: n(8, b, d * .9, k + 24, 52)
    if 8 <= b < 16 or b >= 24: n(48, b, d, k + 12, 66 if b < 16 else 74); n(42, b, d, k, 60)
    b += d
CH = [(0, 4, 41, (53, 57, 60)), (4, 4, 36, (52, 55, 60)), (8, 2, 41, (53, 57, 60)), (10, 2, 38, (53, 57, 62)), (12, 4, 46, (53, 58, 62)), (16, 4, 41, (53, 57, 60)), (20, 4, 36, (52, 58, 60)), (24, 2, 38, (53, 57, 62)), (26, 2, 36, (52, 55, 60)), (28, 4, 41, (53, 57, 60, 65))]
for b, d, r, tri in CH:
    lev = 46 if b < 8 else 60 + (b - 8) * 3 if b < 16 else 64
    n(32, b, d * .95, r, 70); n(0, b, d, r, 58)
    for k in tri: n(48, b, d, k, lev)
    for j in range(int(d * 2)):
        if j: n(0, b + j / 2, .6, (tri + tri[1:2])[j % len(tri + tri[1:2])], 50 if b < 8 else 58)
    if 8 <= b < 16:
        for j in range(d * 4): n(46, b + j / 4, .4, sorted(tri + tuple(k + 12 for k in tri))[j % 6] + 12, 44 + (b - 8) * 3 + j)
bed = orch(o)
fx = np.zeros((N, 2))
for i in range(26):                                             # a little party pop, then quiet
    t = T(.03); put(fx, .02 + rng.random() ** 2 * .5, filt(rng.normal(size=len(t)), 'band', (900, 7000)) * np.exp(-t * 260) * rng.uniform(.2, .8), 1, rng.uniform(-.7, .7))
t = T(.4); put(fx, .0, filt(rng.normal(size=len(t)), 'low', 900) * np.exp(-t * 22), .9)
for i, a in enumerate(OFF):                                     # one soft light switch for every window
    t = T(.05); put(fx, a, filt(rng.normal(size=len(t)), 'band', (1400, 5200)) * np.exp(-t * 150) + np.sin(2 * np.pi * (520 - 18 * i) * t) * np.exp(-t * 110) * .5, 1.0, -.5 + i / 10)
t = T(3.2); r = rng.normal(size=(len(t), 2)); u = t / t[-1]      # air rushing by while the clock spins
put(fx, 6., sum(filt(r, 'band', (250 * 2 ** a, 600 * 2 ** a), 1) * np.clip(1 - abs(u * 3 - a), 0, 1)[:, None] for a in range(4)) * (np.sin(np.pi * u) ** 1.6)[:, None], .13)
for j in range(24): x = 6.2 + 2.6 * (j / 24); t = T(.03); put(fx, x, np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 200), .16, .3 * (-1) ** j)
def bird(t0, f0, g, pan):
    for j in range(rng.integers(3, 6)): d = rng.uniform(.05, .1); t = T(d); put(fx, t0 + j * .13, np.sin(2 * np.pi * (f0 * t + rng.uniform(-6000, 7000) * t * t)) * np.sin(np.pi * t / d) ** 2, g, pan)
for a, f, p in [(8.7, 3900, -.6), (9.6, 4600, .5), (10.5, 3700, -.3), (11.3, 4400, .7), (18.8, 4100, -.5), (20.4, 4500, .5)]: bird(a, f, .12, p)
for j in range(6): t = T(.07); put(fx, 12.2 + j * .1 + (.25 if j > 2 else 0), np.sin(2 * np.pi * 1760 * t) * np.sin(np.pi * t / .07), .10)      # alarm, then the snooze button
t = T(.05); put(fx, 12.95, filt(rng.normal(size=len(t)), 'low', 1200) * np.exp(-t * 90), .9)
t = T(1.2); put(fx, 15.4, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((2093, 5), (4300, 8), (6200, 12))), .11, .2)                      # cup on a saucer
for c in CUTS: t = T(.7); put(fx, c - .35, filt(rng.normal(size=(len(t), 2)), 'band', (300, 1600)) * (np.sin(np.pi * t / .7) ** 2)[:, None], .16)
ir = np.stack([rng.normal(size=int(SR * 2.2)) for _ in 'lr'], 1) * np.exp(-np.arange(int(SR * 2.2)) / SR * 3)[:, None]; ir = filt(filt(ir, 'low', 5000), 'high', 220); ir /= np.sqrt((ir ** 2).sum(0))
rms = lambda x: np.sqrt((x ** 2).mean()); e = np.arange(N) / SR
bed *= np.interp(e, [0, 2.8, 3.4, 5.7, 6.1, 8, 9, 12, 14, 16, 17.8, 18.1, 24], [1.3, 1.65, 1.45, 2.1, .95, .85, .85, .95, 1.2, 1.2, 1.25, .88, .9])[:, None]; bed *= .1 / rms(bed); fx *= .1 / max(1e-9, np.sort(abs(fx).max(1))[-SR // 4])
mix = bed + fx; mix += np.stack([fftconvolve((bed + .6 * fx)[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .32
mix = np.tanh(mix * 1.5) / 1.5; fo = int(.6 * SR); mix[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None] ** 2
wavfile.write(sys.argv[1], SR, (mix / abs(mix).max() * .9).astype(np.float32))
