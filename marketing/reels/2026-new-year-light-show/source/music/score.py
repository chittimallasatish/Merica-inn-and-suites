"""Score for the light show: our own arrangement of "Auld Lang Syne" (traditional, public domain).
Orchestra from the MuseScore General soundfont; drums, synths and fireworks are made here from
sine tones and noise. No recording by anyone else is used. Usage: python3 music/score.py <out.wav>"""
import sys, os, subprocess, tempfile, numpy as np, mido
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from timing import *
SR = 48000; N = int(SR * END); rng = np.random.default_rng(2027); Q = BEAT
def T(d): return np.arange(int(SR * d)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def put(bus, t, x, g=1., pan=0.):
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    bus[i:i + len(x)] += x * g
def orch(notes):
    """notes: (program, start, length, pitch, velocity, pan)"""
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); ev = []; ch = {}
    first = {}
    for p, s, l, k, v, pan in notes:
        pan = first.setdefault(p, pan)      # one channel per instrument
        if (p, pan) not in ch:
            c = len(ch) + (len(ch) >= 9); ch[p, pan] = c; ev += [(0, 0, mido.Message('program_change', channel=c, program=p)), (0, 0, mido.Message('control_change', channel=c, control=10, value=pan))]
        c = ch[p, pan]; ev += [(s, 2, mido.Message('note_on', channel=c, note=k, velocity=int(min(v, 127)))), (s + l, 1, mido.Message('note_off', channel=c, note=k))]
    last = 0
    for s, _, m in sorted(ev, key=lambda e: e[:2]): k = round(s * 1920); tr.append(m.copy(time=k - last)); last = k
    with tempfile.TemporaryDirectory() as d:
        mf.save(d + '/a.mid')
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.5', '-r', str(SR), '-F', d + '/a.wav', '/usr/share/sounds/sf3/MuseScore_General_Full.sf3', d + '/a.mid'], check=True, stdout=subprocess.DEVNULL)
        x = wavfile.read(d + '/a.wav')[1].astype(np.float64) / 32768
    o = np.zeros((N, 2)); n = min(N, len(x)); o[:n] = x[:n]; return o

F = 65
# melody as (beats, pitch); the pickup is the lone bell in the dark
MEL = [(1.5, 65), (.5, 65), (1, 65), (1, 69), (1.5, 67), (.5, 65), (1, 67), (1, 69), (1.5, 65), (.5, 65), (1, 69), (1, 72), (3, 74), (1, 74),
       (1.5, 72), (.5, 69), (1, 69), (1, 65), (1.5, 67), (.5, 65), (1, 67), (1, 69), (1.5, 65), (.5, 62), (1, 62), (1, 60), (4, 65)]
CH = [(0, 4, 41, (53, 57, 60, 65)), (4, 4, 36, (52, 55, 58, 60)), (8, 4, 41, (53, 57, 60, 65)), (12, 4, 46, (53, 58, 62, 65)),
      (16, 4, 45, (57, 60, 65, 69)), (20, 4, 36, (52, 55, 58, 60)), (24, 2, 38, (53, 57, 62, 65)), (26, 2, 36, (52, 55, 58, 60)), (28, 4.6, 41, (53, 57, 60, 65))]
o = []; at = lambda b: MID + b * Q
def n(p, t, l, k, v, pan=64): o.append((p, t, l, k, v, pan))
# opening: held low strings, a glockenspiel hint of the tune
for k in (29, 41, 48): n(48, 0.02, COUNT0 - .05, k, 58)
for b, k, v in [(0, 72, 62), (1, 77, 74), (2.5, 77, 58), (3, 77, 66), (4, 81, 78), (5, 79, 70), (6.5, 77, 58), (7, 79, 70)]:
    n(9, b * Q, 1.2, k + 12, v, 80); n(0, b * Q, .9, k, v - 6, 50)
# the count: ostinato that climbs and thickens
for i in range(40):
    b = i / 2; lev = b / 20; k = (65, 72, 69, 72)[i % 4] + (12 if b >= 12 else 0)
    n(45, COUNT0 + b * Q, .3, k, 62 + 40 * lev, 40); n(48, COUNT0 + b * Q, .22, k - 12, 56 + 50 * lev, 84)
for i, (root, tri) in enumerate([(41, (53, 60)), (39, (55, 58)), (38, (53, 57)), (37, (53, 56)), (36, (52, 55))]):   # F Eb Dm Db C: bass walks down as the numbers do
    s = COUNT0 + i * 4 * Q
    for k in (root, root - 12): n(43, s, 4 * Q - .03, k, 70 + 9 * i)
    for k in tri: n(48, s, 4 * Q - .03, k + 12, 58 + 11 * i, 74)
    if i >= 2:
        for k in tri: n(60, s, 4 * Q - .05, k, 60 + 12 * i, 54)
    if i >= 3:
        for k in (tri[0] + 12, tri[1] + 12, root + 24): n(52, s, 4 * Q - .03, k, 70 + 10 * i)
for i in range(10): n(14, COUNT0 + 2 * i * Q, 1.5, 65 if i < 8 else 72, 58 + 5 * i, 70)
for i in range(16): n(47, COUNT0 + (16 + i / 4) * Q, .2, 36, 45 + 5 * i)
# midnight
b = 0
for d, k in MEL:
    t = at(b); l = d * Q * .97; soft = b >= 16; v = 122 if not soft else 98
    if b == 28: l = 2.0
    for p, oc, dv, pan in [(56, 0, -4, 74), (61, 0, 0, 58), (48, 12, 0, 48), (48, 0, -8, 84), (9, 24, -24, 86), (52, 12, -22, 64)]:
        if soft and p == 56: continue
        n(p, t, l, k + oc, v + dv, pan)
    b += d
for b, d, r, tri in CH:
    soft = b >= 16; v = 104 if not soft else 84
    for k in (r, r - 12 if r > 40 else r): n(43, at(b), d * Q * .98, k, v)
    for k in tri: n(48, at(b), d * Q * .98, k, v - 16, 64); n(60, at(b), d * Q * .98, k, v - 24, 44); n(52, at(b), d * Q * .98, k + 12, v - 14, 70)
    for j in range(int(d * 2)): n(0, at(b + j / 2), .35, sorted(tri)[j % 4] + 12, v - 22, 40)
for b in (0, 4, 8, 12, 16, 24, 28): n(47, at(b), 1.2, CH[0][2] - 5 if b % 8 else 41, 110); n(14, at(b), 3, 65, 96, 76)
orc = orch(o)
bell = orch([(14, DARK, 2.2, 72, 100, 64), (9, DARK, 2.2, 84, 74, 64)])

# drums and synths
dr = np.zeros((N, 2)); sy = np.zeros((N, 2)); fx = np.zeros((N, 2)); duck = np.ones(N)
def kick(g):
    t = T(.38); return np.tanh(np.sin(2 * np.pi * (48 * t + 120 / 34 * (1 - np.exp(-34 * t)))) * np.exp(-t * 9) * 1.8) * g + filt(rng.normal(size=len(t)), 'high', 3000) * np.exp(-t * 300) * .15 * g
def snare(g):
    t = T(.3); return (filt(rng.normal(size=len(t)), 'band', (900, 8000)) * np.exp(-t * 17) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .5) * g
def clap(g):
    t = T(.35); e = sum(np.exp(-np.clip(t - d, 0, None) * (90 if d < .03 else 14)) * (t >= d) for d in (0, .011, .022, .034)); return filt(rng.normal(size=len(t)), 'band', (800, 6500)) * e * .32 * g
def hat(g, d=60): t = T(.2); return filt(rng.normal(size=len(t)), 'high', 7500) * np.exp(-t * d) * .3 * g
def boom(g, d=1.6): t = T(d); return (np.sin(2 * np.pi * (36 * t + 60 / 9 * (1 - np.exp(-9 * t)))) * np.exp(-t * 2.6) + filt(rng.normal(size=len(t)), 'low', 260) * np.exp(-t * 3.5) * .9) * g
def crash(g, d=2.6): t = T(d); x = np.stack([rng.normal(size=len(t)) for _ in 'lr'], 1); return filt(x, 'high', 3800) * np.exp(-t * 1.9)[:, None] * .22 * g
def dk(t, a=.45):
    i = int(t * SR); m = min(N - i, int(.24 * SR)); duck[i:i + m] = np.minimum(duck[i:i + m], 1 - a * (1 - np.arange(m) / (.24 * SR)) ** 1.5)
for b in range(8): put(dr, b * Q, hat(.35, 90), 1, .3 if b % 2 else -.3)
put(dr, 4 * Q, kick(.35)); put(dr, 6 * Q, kick(.45))
for b in range(20):
    g = .6 + .4 * b / 20; put(dr, COUNT0 + b * Q, kick(g)); dk(COUNT0 + b * Q, .35)
    if b % 2 == 0: put(dr, COUNT0 + b * Q, boom(.35 + .02 * b, .9))
    if b % 2 and b >= 4: put(dr, COUNT0 + b * Q, clap(.8))
    if b >= 4: put(dr, COUNT0 + (b + .5) * Q, hat(.8), 1, .25)
for i in range(8): put(dr, COUNT0 + (12 + i / 2) * Q, snare(.22 + .03 * i))
for i in range(16): put(dr, COUNT0 + (16 + i / 4) * Q, snare(.22 + .035 * i))
for b in range(28):
    soft = b >= 16
    put(dr, at(b), kick(1.05 if not soft else .8)); dk(at(b), .5 if not soft else .35)
    if b % 2: put(dr, at(b), clap(1.1 if not soft else .7)); put(dr, at(b), snare(.4 if not soft else .2))
    put(dr, at(b + .5), hat(1.1 if not soft else .6, 30), 1, .3)
    for s in (.25, .75): put(dr, at(b + s), hat(.5, 80), 1, -.3)
for b, g in [(0, 1.3), (8, .8), (16, 1.0), (28, 1.1)]: put(dr, at(b), crash(g)); put(dr, at(b), boom(1.1 * g, 2.2))
for i in range(4): put(dr, at(15 + i / 4), snare(.3 + .08 * i)); put(dr, at(27 + i / 4), snare(.2 + .06 * i))
def saw(k, d, g, det=(-.13, -.07, 0, .06, .14)):
    t = T(d); f = 440 * 2 ** ((k - 69) / 12); o = np.zeros((len(t), 2))
    for j, c in enumerate(det):
        x = 2 * ((t * f * 2 ** (c / 12) + rng.random()) % 1) - 1; p = j / 4; o += np.stack([x * (1 - .7 * p), x * (.3 + .7 * p)], 1)
    e = np.minimum(1, t / .012) * np.minimum(1, (d - t) / .05); return o * e[:, None] * g / 5
for b, d, r, tri in CH:
    soft = b >= 16; L = min(d * Q, END - at(b))
    for k in tri: put(sy, at(b), saw(k + 12, L, .16 if not soft else .09))
    t = T(L); f = 440 * 2 ** ((r - 69) / 12); put(sy, at(b), np.tanh(1.6 * np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .01) * np.minimum(1, (L - t) / .05) * (.34 if not soft else .25))
b = 0
for d, k in MEL[:14]: put(sy, at(b), saw(k + 12, d * Q * .95, .22)); b += d
sy = filt(sy, 'low', 7500)
t = T(4 * NUM); u = t / t[-1]; r = rng.normal(size=(len(t), 2)); rise = sum(filt(r, 'band', (300 * 2 ** a, 700 * 2 ** a), 1) * np.clip(1 - abs(u * 4 - a), 0, 1)[:, None] for a in range(5))
put(sy, DARK - 4 * NUM, rise * (u ** 2)[:, None] * .5)
# fireworks, kept under the music and landing on the same beats as the picture
def crackle(d=1.3):
    x = np.zeros((int(SR * d), 2)); c = filt(rng.normal(size=(220, 2)), 'high', 2500) * np.exp(-np.arange(220) / 38)[:, None]
    for _ in range(90): i = int((.15 + .85 * rng.random() ** 1.4) * (len(x) - 300) * .95); x[i:i + 220] += c * rng.random() * (1 - i / len(x))
    return x
for b, x in [(0, -.4), (0, .4), (1, 0), (2, -.7), (3, .7), (4, -.3), (6, -.7), (7, .7), (8, 0), (9, -.6), (10, .6), (12, .3), (13, -.7), (14, .7), (15, 0), (16, -.8), (18, .8), (20, -.8), (22, .8), (24, -.8), (26, .8), (28, -.7), (28, .7)]:
    g = .55 if b < 16 else .28; put(fx, at(b), boom(g, 1.3) + np.pad(filt(rng.normal(size=4800), 'low', 1800) * np.exp(-np.arange(4800) / 900) * g * .7, (0, int(SR * 1.3) - 4800)), 1, x * .7); put(fx, at(b) + .25, crackle(), .30 if b < 16 else .16, x)

# hall, balance, and the one held breath before midnight
ir = np.stack([rng.normal(size=int(SR * 2.4)) for _ in 'lr'], 1) * np.exp(-np.arange(int(SR * 2.4)) / SR * 2.7)[:, None]; ir = filt(filt(ir, 'low', 5500), 'high', 220); ir /= np.sqrt((ir ** 2).sum(0))
hall = lambda x: np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
rms = lambda x, a, b: np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean())
orc *= .16 / rms(orc, MID, CARD); sy *= duck[:, None]; sy *= .075 / rms(sy, MID, CARD); fx *= .035 / rms(fx, MID, CARD); dr *= .13 / rms(dr, MID, CARD)
bell *= .5 / abs(bell).max() * .55
gate = np.ones(N); i0, i1 = int(DARK * SR), int(MID * SR); gate[i0:i1] = 0; gate[i0 - 240:i0] = np.linspace(1, 0, 240)
dry = (orc * duck[:, None] ** .5 + sy + dr) * gate[:, None]
mix = dry + fx + bell + hall(orc * gate[:, None] * .30 + dr * gate[:, None] * .05 + sy * gate[:, None] * .12 + fx * .4 + bell * .6)
ride = np.interp(np.arange(N) / SR, [0, COUNT0 - .3, COUNT0, DARK - .1, DARK + .02, MID - .02, MID, CARD, CARD + .3, END], [2.7, 2.3, 1.1, 1.02, 1, 1, 1, 1, 1.05, 1.05])
mix *= ride[:, None]; mix = np.tanh(mix * 1.15) / 1.15
fo = int(.5 * SR); mix[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None] ** 2
wavfile.write(sys.argv[1], SR, (mix / abs(mix).max() * .9).astype(np.float32))
