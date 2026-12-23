"""Score and mix for "Slept Right Through It".

The tune is "Auld Lang Syne" (traditional, public domain) in our own piano
arrangement, played by fluidsynth. Everything else is made here from noise and
sine tones, so no third-party recording is used.

Usage: python3 score.py <out.wav>
"""
import subprocess, sys, tempfile, os, struct
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR, DUR = 48000, 20.0
N = int(SR * DUR)
SF = '/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
rng = np.random.default_rng(2027)

# ---------- notes: (start s, length s, midi pitch, velocity) ----------
C, F, G, A, C2, D2, F2 = 60, 65, 67, 69, 72, 74, 77


def night():
    """First phrase, one hesitant hand, stopping on an open note."""
    q = .72
    t = .25
    out = [(t, q, C + 12, 50)]
    t += q
    for beats, p, v in [(1.5, F, 56), (.5, F, 46), (1, F, 50), (1, A, 58), (1.5, G, 56), (.5, F, 46), (1, G, 50)]:
        out.append((t, beats * q + .5, p + 12, v))
        t += beats * q
    out += [(.97, 2.8, 53, 40), (.97, 2.8, 60, 36), (3.85, 2.6, 52, 38), (3.85, 2.6, 60, 34)]
    return out


def morning():
    """The answering phrase, landing home exactly on the closing card."""
    home = 14.85
    q = (home - 8.62) / 12
    t = 8.62 - q
    out = [(t, q, D2 , 52)]
    t += q
    tune = [(1.5, C2, 80), (.5, A, 66), (1, A, 72), (1, F, 70),
            (1.5, G, 76), (.5, F, 62), (1, G, 70), (1, A, 72),
            (1.5, F, 74), (.5, 62, 60), (1, 62, 66), (1, C, 66)]
    for beats, p, v in tune:
        out.append((t, beats * q + .12, p, v))
        out.append((t + .006, beats * q + .12, p + 12, v - 26))
        t += beats * q
    # left hand: broken chords, one per half bar
    chords = [(41, 53, 57, 60), (41, 53, 57, 60), (36, 52, 55, 58), (36, 52, 55, 60), (46, 53, 58, 62), (36, 52, 55, 58)]
    for i, c in enumerate(chords):
        s = 8.62 + i * 2 * q
        for j, p in enumerate(c):
            out.append((s + j * q / 2, 2 * q - j * q / 2 + .25, p, 58 if j == 0 else 44))
    # home, then a small rising answer under the closing card
    for j, p in enumerate((29, 41, 48, 53, 57, 60, 65, 77)):
        out.append((home + j * .018, 2.6, p, 82 if j in (0, 7) else 66))
    for t0, p, v in [(16.05, 60, 54), (16.5, 65, 56), (16.95, 69, 60), (17.4, 72, 66)]:
        out.append((t0, 1.6, p + 12, v))
    for j, p in enumerate((41, 53, 60, 65, 69, 77)):
        out.append((17.85 + j * .035, 2.1, p, 62 if j else 70))
    return out


def strings():
    q = (14.85 - 8.62) / 12
    out = []
    for i, c in enumerate([(53, 60, 69), (53, 60, 69), (52, 60, 67), (52, 58, 67), (53, 58, 65), (52, 58, 67)]):
        out += [(8.62 + i * 2 * q, 2 * q + .1, p, 46) for p in c]
    out += [(14.85, 4.9, p, 60) for p in (41, 53, 60, 65, 69, 72)]
    return out


# ---------- a tiny MIDI writer ----------
def vlq(n):
    b = [n & 127]
    while n > 127:
        n >>= 7
        b.append(n & 127 | 128)
    return bytes(reversed(b))


def midi(path, notes, program):
    """960 ticks a second: tempo 500000 us a beat, 480 ticks a beat."""
    ev = [(0, bytes([0xC0, program]))]
    for t, d, p, v in notes:
        t += rng.normal(0, .006)
        ev.append((round(max(t, 0) * 960), bytes([0x90, p, int(np.clip(v + rng.normal(0, 2), 1, 127))])))
        ev.append((round((max(t, 0) + d) * 960), bytes([0x80, p, 0])))
    ev.sort(key=lambda e: (e[0], e[1][0] == 0x90))
    trk, last = b'', 0
    for t, m in ev:
        trk += vlq(t - last) + m
        last = t
    trk += b'\0\xff\x2f\0'
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480) + b'MTrk' + struct.pack('>I', len(trk)) + trk)


def play(notes, program):
    with tempfile.TemporaryDirectory() as d:
        m, w = os.path.join(d, 'a.mid'), os.path.join(d, 'a.wav')
        midi(m, notes, program)
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.7', '-r', str(SR), '-R', '0', '-C', '0', '-F', w, SF, m], check=True)
        x = wavfile.read(w)[1].astype(np.float64) / 32768
    out = np.zeros((N, 2))
    n = min(N, len(x))
    out[:n] = x[:n]
    return out


# ---------- sounds ----------
def filt(x, lo=None, hi=None):
    if lo:
        x = sosfilt(butter(2, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi:
        x = sosfilt(butter(2, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x


def put(mix, x, at, gain=1.0):
    i = int(at * SR)
    if x.ndim == 1:
        x = np.repeat(x[:, None], 2, 1)
    n = min(len(x), N - i)
    mix[i:i + n] += gain * x[:n]


def tap(f=880, d=.32):
    """Soft glass tap for each message."""
    t = np.arange(int(d * SR)) / SR
    x = np.sin(6.2832 * f * t) * np.exp(-t * 17) + .45 * np.sin(6.2832 * f * 1.5 * t) * np.exp(-t * 24)
    return x * np.minimum(1, t / .004)


def boom():
    """A firework far away, heard through a closed window."""
    t = np.arange(int(1.5 * SR)) / SR
    n = filt(rng.normal(size=(len(t), 2)), 45, 210) * np.exp(-t * 4.2)[:, None] * 5
    crackle = filt(rng.normal(size=(len(t), 2)) * (rng.random((len(t), 1)) < .004), 300, 900) * np.exp(-((t - .5) / .3) ** 2)[:, None] * 9
    return (n + crackle) * np.minimum(1, t / .012)[:, None]


def whoosh():
    t = np.arange(int(.7 * SR)) / SR
    return filt(rng.normal(size=(len(t), 2)), 250, 1500) * (np.sin(np.pi * t / .7) ** 3)[:, None]


def main():
    piano = play(night() + morning(), 0)
    pad = play(strings(), 48)
    t = np.arange(N) / SR

    dry = piano * 1.0 + filt(pad, 120, 5000) * np.interp(t, [8.4, 10, 14.8, 16, 20], [.2, .55, .7, .8, .5])[:, None]
    ir_t = np.arange(int(1.9 * SR)) / SR
    ir = filt(rng.normal(size=(len(ir_t), 2)) * np.exp(-ir_t * 3.6)[:, None], 200, 5200)
    ir /= np.sqrt((ir ** 2).sum(0))
    wet = np.stack([fftconvolve(dry[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    music = dry * .85 + wet * .30
    # the night phrase is quiet; the last message lands in near silence
    music *= np.interp(t, [0, 3.5, 4.5, 6.6, 7.0, 8.0, 8.05, 10.5, 14.4, 15.2], [1.9, 1.9, 2.6, 2.6, .4, .1, .75, 1.3, 1.3, .78])[:, None]

    mix = music / np.abs(music).max() * .7
    room = filt(rng.normal(size=(N, 2)), 60, 420) * .02
    mix += room * np.interp(t, [0, 8.4, 9.2], [1, 1, .35])[:, None]
    for at, f in [(0.03, 880), (2.5, 880), (4.65, 988), (7.0, 740)]:
        put(mix, tap(f), at, .16)
    for at, g in [(4.55, .5), (5.05, .36), (5.6, .42), (6.05, .3)]:
        put(mix, boom(), at, .11 * g / .5)
    for at in (9.2, 10.9):
        put(mix, tap(1175, .2), at, .10)
    put(mix, tap(988), 12.63, .16)
    for cut in (8.4, 14.5):
        put(mix, whoosh(), cut + 1 / 6 - .35, .06)

    fade = np.interp(t, [0, .02, 19.3, 20], [0, 1, 1, 0])[:, None]
    wavfile.write(sys.argv[1], SR, (np.clip(mix * fade, -1, 1) * 32767).astype(np.int16))


main()
