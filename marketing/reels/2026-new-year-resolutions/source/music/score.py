"""Score for "My 2027 resolutions": an original tune for pizzicato strings, clarinet and bassoon, with pen and
page sounds made from noise. No recording by anyone else is used. Usage: python3 score.py <out.wav>"""
import sys, subprocess, tempfile, numpy as np, mido
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, END, Q = 48000, 26.0, .5; N = int(SR * END); rng = np.random.default_rng(5); CUT = [2, 6, 10, 14, 18, 21]
T = lambda d: np.arange(int(SR * d)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def put(bus, t, x, g=1., pan=0.):
    i = int(round(t * SR)); x = x[:max(0, N - i)]
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    bus[i:i + len(x)] += x * g
PAN = {45: 48, 71: 78, 70: 44, 12: 84, 48: 64, 9: 88, 32: 60, 0: 56}
def orch(notes):
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); ev = []; ch = {}
    for p, s, l, k, v in notes:
        if p not in ch: ch[p] = len(ch) + (len(ch) >= 9); ev += [(0, 0, mido.Message('program_change', channel=ch[p], program=p)), (0, 0, mido.Message('control_change', channel=ch[p], control=10, value=PAN[p]))]
        ev += [(s, 2, mido.Message('note_on', channel=ch[p], note=k, velocity=int(min(127, v)))), (s + l, 1, mido.Message('note_off', channel=ch[p], note=k))]
    last = 0
    for s, _, m in sorted(ev, key=lambda e: e[:2]): k = round(s * 1920); tr.append(m.copy(time=k - last)); last = k
    with tempfile.TemporaryDirectory() as d:
        mf.save(d + '/a.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.5', '-r', str(SR), '-F', d + '/a.wav', '/usr/share/sounds/sf3/MuseScore_General_Full.sf3', d + '/a.mid'], check=True, stdout=subprocess.DEVNULL)
        x = wavfile.read(d + '/a.wav')[1].astype(np.float64) / 32768
    o = np.zeros((N, 2)); n = min(N, len(x)); o[:n] = x[:n]; return o
o = []; n = lambda p, t, l, k, v: o.append((p, t, l, k, v))
# two beats a chord; the bass and off-beat plucks run from the first frame to the last
C = {'C': (48, (60, 64, 67)), 'A': (45, (61, 64, 67)), 'D': (50, (62, 65, 69)), 'G': (43, (59, 62, 65)), 'F': (41, (60, 65, 69)), 'Em': (40, (59, 64, 67))}
seq = ['C', 'G'] + ['C', 'A', 'D', 'G'] * 2 + ['F', 'C', 'D', 'G'] + ['F', 'G', 'C', 'C'] + ['F', 'D', 'G'] + ['C', 'F', 'D', 'G', 'C']
for i, c in enumerate(seq):
    r, tri = C[c]; t = i * 2 * Q
    if i == len(seq) - 1: break
    n(45, t, .3, r, 92); n(32, t, .4, r - 12 if r > 43 else r, 84); n(45, t + Q, .3, r + 7 if r < 48 else r - 5, 80); n(32, t + Q, .35, r + 7 if r < 48 else r - 5, 66)
    for b in (.5, 1.5):
        for k in tri: n(45, t + b * Q, .22, k + (12 if i % 2 else 0), 64)
def mel(p, t, s, v=88, oc=0):
    for b, d, k in s: n(p, t + b * Q, d * Q * .85, k + oc, v)
mel(71, 0, [(0, .5, 72), (.5, .5, 76), (1, 1, 79), (2, .5, 77), (2.5, .5, 74), (3, 1, 71)], 92); mel(12, 0, [(0, .5, 84), (1, .5, 91), (3, .5, 83)], 62)
# each resolution: a hopeful clarinet question, a pause for the red pen, a bassoon answer
ASK = [[(.0, .5, 76), (.5, .5, 79), (1, .5, 84), (1.5, 1.2, 83)], [(0, .5, 77), (.5, .5, 81), (1, .5, 86), (1.5, 1.2, 84)], [(0, .5, 77), (.5, .5, 81), (1, .5, 84), (1.5, 1.2, 88)]]
ANS = [[(4, .5, 57), (4.5, .5, 53), (5, .5, 50), (6, .5, 47), (6.5, .5, 43)], [(4, .5, 57), (4.5, .5, 60), (5, .5, 57), (5.5, .5, 53), (6, .5, 50), (6.5, .5, 47)], [(4, .5, 50), (5, .5, 57), (6, .5, 50), (7, .4, 43)]]
for k in range(3): mel(71, CUT[k], ASK[k]); mel(70, CUT[k], ANS[k], 104)
t = CUT[3]; mel(71, t, [(0, .5, 77), (.5, .5, 81), (1, .5, 84), (1.5, .5, 86), (2, .5, 86), (3, .5, 88), (3.5, .5, 89), (4, .5, 91), (4.5, .5, 88), (5, .5, 84), (5.5, .5, 88), (6, 1.4, 96)], 94); mel(12, t, [(3, .5, 88), (3.5, .5, 91), (4, .5, 96), (5, .5, 91), (6, .5, 96)], 78)
t = CUT[4]; mel(71, t, [(0, .5, 81), (.5, .5, 79), (1, .5, 77), (1.5, .5, 76), (2, .5, 74), (2.5, .5, 77), (3, .5, 81), (4, .5, 83), (4.5, .5, 79), (5, .5, 83)], 90); mel(70, t, [(0, 1, 53), (2, 1, 50), (4, 1, 43)], 80)
t = CUT[5]; mel(71, t, [(0, .5, 84), (.5, .5, 88), (1, .5, 91), (1.5, .5, 88), (2, .5, 89), (2.5, .5, 86), (3, 1, 84), (4, .5, 81), (4.5, .5, 84), (5, .5, 86), (5.5, .5, 81), (6, .5, 83), (6.5, .5, 86), (7, .5, 83), (8, 1.4, 84)], 92); mel(12, t, [(0, .5, 96), (2, .5, 93), (4, .5, 93), (6, .5, 95), (8, 1, 96)], 72)
for k in (60, 64, 67, 72, 76): n(45, t + 8 * Q, .5, k, 100); n(48, t, 4, k - 12, 40) if k < 70 else None
n(32, t + 8 * Q, .8, 36, 100)
bed = orch(o); ding = orch([(9, 0, 1.5, 91, 100), (9, .09, 1.5, 96, 104)])
pr = np.zeros((N, 2)); fx = np.zeros((N, 2))
def brush(g, d=.09): t = T(d + .05); return filt(rng.normal(size=len(t)), 'band', (2500, 9000)) * np.minimum(1, t / .012) * np.exp(-t / d * 2.2) * g
def snap(g): t = T(.12); return filt(rng.normal(size=len(t)), 'band', (1500, 3200)) * np.exp(-t * 60) * g
for b in range(int((CUT[5] + 4) / Q)):
    put(pr, b * Q, brush(.10), 1, -.2); put(pr, (b + .5) * Q, brush(.06, .05), 1, .3)
    if b % 2: put(pr, b * Q, snap(.42), 1, .15)
def pen(d, g=.3, f=(1800, 6500)):
    """felt pen on paper: noise shaped by small hand strokes"""
    t = T(d); e = np.interp(t, np.linspace(0, d, max(3, int(d * 22))), rng.uniform(.25, 1, max(3, int(d * 22)))) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .02); return filt(rng.normal(size=len(t)), 'band', f) * e * g
def swipe(d): t = T(d); return filt(rng.normal(size=len(t)), 'band', (900, 4200)) * np.sin(np.pi * t / d) ** .6 * .9
def flip():
    t = T(.5); e = np.exp(-((t - .17) / .09) ** 2) + .8 * np.exp(-((t - .36) / .035) ** 2); return filt(rng.normal(size=(len(t), 2)), 'band', (500, 5200)) * e[:, None] * .5
put(fx, .1, pen(.65))
for c in CUT: put(fx, c - .28, flip())
for c in CUT[:3]: put(fx, c + .3, pen(.65)); put(fx, c + 1.5, swipe(.22)); put(fx, c + 1.95, pen(.6))
put(fx, CUT[1] + 2.5, pen(.5)); put(fx, CUT[2] + 2.6, pen(.3))
c = CUT[3]; put(fx, c + .3, pen(.5)); put(fx, c + 1.5, swipe(.2)); put(fx, c + 1.62, ding[:SR * 2], 1.0); put(fx, c + 1.95, pen(.5)); put(fx, c + 2.5, pen(.4))
c = CUT[4]
for j in range(3): put(fx, c + .3 + .2 * j, swipe(.16), .7)
put(fx, c + .95, swipe(.18), .8); put(fx, c + 1.05, ding[:SR * 2], .8); put(fx, c + 1.25, pen(.55))
ir = np.stack([rng.normal(size=int(SR * 1.1)) for _ in 'lr'], 1) * np.exp(-np.arange(int(SR * 1.1)) / SR * 6)[:, None]; ir = filt(filt(ir, 'low', 6000), 'high', 250); ir /= np.sqrt((ir ** 2).sum(0))
rms = lambda x: np.sqrt((x ** 2).mean())
bed *= .1 / rms(bed); pr *= .018 / rms(pr); fx *= .030 / rms(fx)
mix = bed + pr + fx; mix += np.stack([fftconvolve((bed + .5 * fx)[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .22
mix = np.tanh(mix * 1.6) / 1.6; fo = int(.3 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(sys.argv[1], SR, (mix / abs(mix).max() * .9).astype(np.float32))
