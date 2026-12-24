"""Film the light show. Usage: python3 show.py <plates dir> <out dir> <rubik700.ttf> [--stills t,t,..] [--part i n]"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import linear_sum_assignment
from timing import *
cv2.setNumThreads(1)
P, OUT, FONT = sys.argv[1:4]
W, H = 2160, 3840
L = lambda n: np.load(f'{P}/{n}.npy')
night, albedo, golden, signp, sky = L('night'), L('albedo'), L('golden'), L('signp'), L('sky')
sky3 = cv2.merge([sky] * 3)
mz = np.load(f'{P}/maps.npz'); NAMES = [str(n) for n in mz['names']]; MAPS = mz['maps'].reshape(len(NAMES), -1); IX = {n: i for i, n in enumerate(NAMES)}
leds = {k: v for k, v in np.load(f'{P}/leds.npz').items()}
RGB = lambda r, g, b: np.array([b, g, r], np.float32)
RED, WHITE, BLUE = RGB(1, .03, .05), RGB(1, .92, .84), RGB(.03, .16, 1)
CYAN, VIO, AMBER, MAG = RGB(.0, .75, 1), RGB(.45, .05, 1), RGB(1, .5, .08), RGB(1, .03, .5)
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(float(np.clip(x, 0, 1)))
XF = {'colL': .16, 'colR': .8, 'pilL': .3, 'pilR': .69, 'tower': .5, 'wL1': .01, 'wL2': .11, 'wL3': .23, 'wR1': .99, 'wR2': .89, 'wR3': .77,
      'faL': .2, 'faC': .49, 'faR': .78, 'ceil': .5, 'inner': .5, 'grL': .1, 'grC': .5, 'grR': .9}
WX = [.06, .18, .06, .06, .44, .56, .78, .89, .89, .89]
WINGS = ['wL1', 'wL2', 'wL3', 'wR1', 'wR2', 'wR3']; COLS = ['colL', 'colR']; PIL = ['pilL', 'pilR']; FA = ['faL', 'faC', 'faR']; GR = ['grL', 'grC', 'grR']

# ---------- light cues ----------
def cues(t):
    A = np.zeros((len(NAMES), 3), np.float32)
    def on(names, col, k):
        for n in names: A[IX[n]] += col * k
    b = t / BEAT; ph = b % 1; hit = .55 + .75 * np.exp(-ph * 3.2)
    g, sg, bed = .10, 1., 1.
    warm = RGB(1, .74, .42)
    def windows(k, f=lambda i: warm):
        for i in range(10): on([f'win{i}'], f(i), k)
    if t < COUNT0:
        for i in range(10):
            on([f'win{i}'], warm, .75 * ease((b + .1 - [2, 5, 0, 4, 1, 3, 5, 2, 4, 0][i] * .7) * 5))
        g = .10 + .10 * ease((b - 4) / 3)
        on(COLS, WHITE, .5 * ease((b - 6) * 3)); on(GR, WHITE, .12 * ease((b - 6) * 3))
    elif t < DARK:
        n = int((t - COUNT0) / NUM); pal = [WHITE, RED, BLUE]; c, c2, c3 = pal[n % 3], pal[(n + 1) % 3], pal[(n + 2) % 3]
        g = .14 - .008 * n
        half = int((t - COUNT0) / BEAT) % 2
        on(COLS, c, 1.0 * hit); on(GR, c, .30 * hit)
        windows(.75)
        if n >= 1: on(PIL, c, 1.0 * hit)
        if n >= 2: on(WINGS, c2, .85 * hit)
        if n >= 3: on(FA, c3, .8 * hit); on(['ceil', 'inner'], c, .30 * hit)
        if n >= 4:
            A[[IX[f'win{i}'] for i in range(10)]] = 0
            windows(.95, lambda i: c if (i + half) % 2 else c3)
        if 5 <= n < 7:      # colour runs across the front
            for k, x in XF.items(): A[IX[k]] *= .45 + 1.1 * np.exp(-((((t - COUNT0) / NUM * 1.0 - x + .5) % 1 - .5) / .2) ** 2)
        if n >= 7:          # 3, 2, 1: one colour, whole building
            A *= .35; on(COLS + PIL + WINGS + FA, c, .75 * hit); on(['ceil', 'inner', 'tower'], c, .55 * hit); on(GR, c, .4 * hit); windows(.7, lambda i: c)
            on(['all'], c, .10 * hit)
    elif t < MID:
        k = 1 - ease((t - DARK) / .16); g = .10 * k; sg = max(k, .0) * .9 + .1; bed = .75 + .25 * k; on(COLS + PIL + WINGS + FA, WHITE, .41 * k); on(['ceil', 'inner', 'tower'], WHITE, .3 * k)
    else:
        s = t - MID; card = ease((t - CARD) / 1.2)
        g = .10 + .74 * card; amp = (1 - .93 * card); bed = 1 - .3 * card
        pals = [[RED, WHITE, BLUE], [MAG, AMBER, CYAN], [BLUE, WHITE, RED], [VIO, CYAN, WHITE]]
        bar = s / BAR; i0 = int(bar) % 4; mix = ease((bar % 1 - .8) / .2)
        def wave(x, y=0.):
            u = (x * 1.3 - s * .42 + y) % 1 * 3; i = int(u) % 3; f = ease(u % 1)
            q = lambda p: p[i] * (1 - f) + p[(i + 1) % 3] * f
            return q(pals[i0]) * (1 - mix) + q(pals[(i0 + 1) % 4]) * mix
        for k, x in XF.items():
            on([k], wave(x, .15 if k in COLS else 0), amp * hit * {'gr': .36, 'ce': .4, 'in': .4, 'to': .5}.get(k[:2], .95))
        for i in range(10): on([f'win{i}'], wave(WX[i], .33) * (1 - card) + warm * card, .9 - .45 * card)
        on(['all'], WHITE, 1.1 * np.exp(-s * 3.2) * ease(s / .05))
    return A, g, sg, bed

# ---------- drones ----------
N = 760
def lattice(lines, box, size):
    im = Image.new('L', (2160, 1500)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 400)
    ims = []
    for s in lines:
        x0, y0, x1, y1 = f.getbbox(s); g = Image.new('L', (x1 - x0, y1 - y0)); ImageDraw.Draw(g).text((-x0, -y0), s, 255, f); ims.append(g)
    k = min(box[0] / max(g.width for g in ims), (box[1] - size * (len(ims) - 1)) / sum(g.height for g in ims))
    ims = [g.resize((int(g.width * k), int(g.height * k))) for g in ims]
    tot = sum(g.height for g in ims) + size * (len(ims) - 1); m = np.zeros((tot, max(g.width for g in ims)), np.uint8); y = 0
    for g in ims: x = (m.shape[1] - g.width) // 2; m[y:y + g.height, x:x + g.width] = np.array(g); y += g.height + size
    m = cv2.erode(m, np.ones((5, 5)))
    lo, hi = 8., 90.
    for _ in range(22):
        s = (lo + hi) / 2; ys = np.arange(s / 2, m.shape[0], s * .87); pts = []
        for j, yy in enumerate(ys):
            xs = np.arange(s / 4 + (j % 2) * s / 2, m.shape[1], s); pts += [(x, yy) for x in xs if m[int(yy), int(x)] > 127]
        if len(pts) > N: lo = s
        else: hi = s; best, bs = pts, s
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 127).astype(np.uint8))      # which letter each drone belongs to
    rank = np.zeros(n, int); base = [y for y in np.cumsum([0] + [g.height + size for g in ims])]
    for ln in range(len(ims)):
        ids = [k for k in range(1, n) if st[k, 4] > 400 and base[ln] <= st[k, 1] + st[k, 3] / 2 < base[ln + 1]]
        for j, k in enumerate(sorted(ids, key=lambda k: st[k, 0])): rank[k] = j
    global LETTER; LETTER = np.array([rank[lab[int(y), int(x)]] for x, y in best])
    a = np.array(best, np.float32) - [m.shape[1] / 2, m.shape[0] / 2]
    return a, bs
rng = np.random.default_rng(3)
CY = 1130
FORM = []   # time, points, spacing, colour fn
def add(t, lines, box, gap, col, order=None):
    a, s = lattice(lines, box, gap); lit = np.arange(N) < len(a)
    pad = rng.integers(0, len(a), N - len(a)); L3 = np.concatenate([LETTER, LETTER[pad]]) % 3; a = np.vstack([a, a[pad]]) + [W / 2, CY]
    FORM.append([t, a.astype(np.float32), s, (np.stack([RED, WHITE, LB]) * .9 + .1)[L3] if col is third else col(a), lit])
flat = lambda c: (lambda a: np.repeat((c * .9 + .1)[None], len(a), 0))
third = 'red, white, blue by letter'
LB = RGB(.12, .36, 1)
# take-off cloud: rows of drones rising from behind the roof into a ring
ang = np.linspace(0, 2 * np.pi, N, endpoint=False)
ring = np.stack([W / 2 + np.cos(ang) * 560 * (1 + .12 * (np.arange(N) % 3 - 1)), CY + np.sin(ang) * 150 * (1 + .12 * (np.arange(N) % 3 - 1))], 1).astype(np.float32)
start = np.stack([W / 2 + (rng.random(N) - .5) * 1500, 1960 + rng.random(N) * 700], 1).astype(np.float32)
for i in range(10):
    add(COUNT0 + i * NUM, [str(10 - i)], (1300, 960), 0, flat([WHITE, RED, LB][i % 3]))
add(MID + .5 * BEAT, ['2027'], (1780, 760), 0, third)
add(WISH, ['HAPPY', 'NEW YEAR'], (1780, 860), 90, third)
prev = ring
for f in FORM:                      # shortest flights between shapes
    d = ((prev[:, None] - f[1][None]) ** 2).sum(-1); _, j = linear_sum_assignment(d)
    f[1], f[3], f[4] = f[1][j], f[3][j], f[4][j]; prev = f[1]
def drones(t):
    """positions, colours, brightness, dot size"""
    w = np.stack([np.sin(t * 1.7 + np.arange(N) * 1.3), np.cos(t * 1.4 + np.arange(N) * 2.1)], 1) * 2.2
    if t < COUNT0 - .3:
        k = np.clip((t + 1.1 - rng2 * .9) / 2.6, 0, 1)[:, None]; k = k * k * (3 - 2 * k)
        a = np.stack([ring[:, 0] - W / 2, ring[:, 1] - CY], 1); th = max(0, t) * .16; c, s = np.cos(th), np.sin(th)
        a = np.stack([a[:, 0] * c - a[:, 1] * s * 1.6, a[:, 0] * s * .45 + a[:, 1] * c], 1) + [W / 2, CY + 330]
        col = np.stack([RED, WHITE, LB])[np.arange(N) % 3] * .8 + .2
        return start * (1 - k) + a * k + w * 2, col, np.full(N, .62 ), 9.
    lead = lambda k: .3 if k == 0 else (.2 if k < 10 else 0)      # numbers fly early so they land on the beat
    i = max([k for k, f in enumerate(FORM) if t >= f[0] - lead(k)] or [0])
    tm, p, s, c, lit = FORM[i]; mv = .3 if i < 10 else (.42 if i == 10 else .7)
    t0 = tm - lead(i); u = ease((t - t0) / mv)
    if i == 0: q, c0, l0 = drones(COUNT0 - .3001)[0], drones(COUNT0 - .3001)[1], np.ones(N, bool); s0 = 28
    else: q, c0, l0, s0 = FORM[i - 1][1], FORM[i - 1][3], FORM[i - 1][4], FORM[i - 1][2]
    if i == 10: q, c0, l0 = [W / 2, CY] + (rng3 - .5) * 260, c, lit      # 2027 bursts out of one point
    b = l0 * (1 - u) + lit * u; b = b * (.45 + .55 * abs(2 * u - 1))
    pu = 1 + .35 * np.exp(-((t - tm) / BEAT % 1) * 3)
    if DARK <= t < MID + .5 * BEAT: b = b * (1 - ease((t - DARK) / .12))
    if i >= 10: b = b * (ease((t - tm) / .12) if i == 10 else 1)
    b = b * (1 - ease((t - CARD + .75) / .6))
    r = (s0 * (1 - u) + s * u) * .31
    return q * (1 - u) + p * u + w, c0 * (1 - u) + c * u, b * pu, r
rng2 = rng.random(N); rng3 = rng.random((N, 2))

# ---------- fireworks ----------
SH = []
def shell(t, x, y, col, kind='peony', size=1., seed=None):
    r = np.random.default_rng(len(SH) + 11); n = {'peony': 130, 'willow': 90, 'ring': 60, 'big': 210}[kind]
    a = r.random(n) * 2 * np.pi; z = r.random(n) * 2 - 1; q = np.sqrt(1 - z * z)
    v = np.stack([np.cos(a) * q, np.sin(a) * q], 1)
    if kind == 'ring': a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.stack([np.cos(a), np.sin(a) * .55 + np.cos(a) * .2], 1)
    sp = {'peony': 1050, 'willow': 720, 'ring': 1150, 'big': 1500}[kind] * size * (.86 + .14 * r.random(n))[:, None]
    SH.append(dict(t=t, c=np.array([x * 2, y * 2.], np.float32), v=v * sp, col=col, kind=kind, life={'peony': 1.7, 'willow': 2.7, 'ring': 1.5, 'big': 2.2}[kind] * (.75 + .25 * r.random(n)), ph=r.random(n)))
GOLD = RGB(1, .72, .32)
B = lambda b: MID + b * BEAT
for a in [(0, 250, 420, WHITE, 'big', .9), (0, 830, 420, WHITE, 'big', .9), (1, 540, 270, RED, 'big', 1.), (2, 150, 330, LB, 'peony', 1.), (3, 930, 330, RED, 'peony', 1.),
          (4, 330, 240, GOLD, 'willow', 1.2), (5, 760, 230, WHITE, 'ring', .9), (6, 130, 330, MAG, 'peony', .9), (7, 950, 320, CYAN, 'peony', .9),
          (8, 540, 235, LB, 'big', .9), (9, 180, 300, RED, 'peony', 1.), (10, 900, 300, WHITE, 'peony', 1.), (11.5, 350, 250, VIO, 'ring', .9), (12, 740, 250, GOLD, 'willow', 1.2),
          (13, 120, 320, CYAN, 'peony', .9), (14, 960, 330, MAG, 'peony', .9), (15, 540, 240, WHITE, 'peony', 1.),
          (16, 90, 300, RED, 'peony', 1.), (18, 990, 280, LB, 'peony', 1.), (20, 110, 560, WHITE, 'peony', .8), (22, 970, 600, RED, 'peony', .8),
          (24, 70, 330, LB, 'peony', .9), (26, 1010, 330, GOLD, 'willow', 1.), (28, 110, 420, WHITE, 'big', .8), (28, 970, 420, WHITE, 'big', .8),
          (30, 70, 300, RED, 'peony', .9), (30.5, 1010, 300, LB, 'peony', .9)]:
    shell(B(a[0]), *a[1:])
def fireworks(t, hi, lo, A):
    for s in SH:
        d = t - s['t']
        if -.75 < d < 0:             # rocket climbing from behind the hotel
            u = 1 + d / .75; e = 1 - (1 - u) ** 2; y0 = 2200
            q = lambda e: (s['c'][0] + 40 * np.sin(e * 9 + s['c'][0]) * (1 - e), y0 + (s['c'][1] - y0) * e)
            for j in range(6):
                a, b = q(max(0, e - j * .02)), q(max(0, e - (j + 1) * .02))
                cv2.line(hi, tuple(int(z * 8) for z in a), tuple(int(z * 8) for z in b), tuple(float(z) for z in (GOLD * 190 * (1 - j / 6) * (1 - u * .4))), 4, cv2.LINE_AA, 3)
            continue
        if d < 0 or d > 2.9: continue
        k, gr = (1.7, 230) if s['kind'] != 'willow' else (1.3, 420)
        def pos(x): x = max(x, 0); return s['c'] + s['v'] * (1 - np.exp(-k * x)) / k + np.array([0, gr * x * x / 2], np.float32)
        al = np.clip(1 - d / s['life'], 0, 1) ** 1.1 * (1 if d < .5 else .55 + .45 * np.sin(t * 38 + s['ph'] * 40) ** 2)
        c = s['col'][None] * (1 - np.exp(-d * 7)) + np.array([1, 1, 1]) * np.exp(-d * 7)
        dt = .035 if s['kind'] != 'willow' else .085; pts = [pos(d - j * dt) for j in range(6)]
        for j in range(4, -1, -1):
            e = al * (1 - j / 5.) ** 1.3 * 255; a, b = (pts[j] * 8).astype(int), (pts[j + 1] * 8).astype(int)
            for i in np.nonzero(e > 6)[0]:
                cv2.line(hi, (int(a[i, 0]), int(a[i, 1])), (int(b[i, 0]), int(b[i, 1])), (c[0] * e[i]).tolist(), 5 if j < 2 else 3, cv2.LINE_AA, 3)
        f = np.exp(-d * 2.6) * min(1, d / .04)
        if f > .02:                   # smoke lit by the burst, and light on the front of the hotel
            cx, cy = s['c'] / 8; r = 105 + 60 * d
            y0, y1, x0, x1 = [int(z) for z in (max(0, cy - 2 * r), min(480, cy + 2 * r), max(0, cx - 2 * r), min(270, cx + 2 * r))]
            yy, xx = np.mgrid[y0:y1, x0:x1]; lo[y0:y1, x0:x1] += (np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r * .45)) * f)[..., None] * s['col'] * .30
            A[IX['all']] += s['col'] * (.13 if t < CARD else .05) * f

# ---------- frame ----------
hook, cardp = [cv2.imread(f'{P}/{n}.png', -1) for n in ('hook', 'card')]
def paste(img, spr, y, a):
    if a <= .003: return
    h = spr.shape[0]; al = spr[..., 3:].astype(np.float32) * (a / 255); r = img[y:y + h]
    r[:] = np.clip(r * (1 - al) + spr[..., :3] * al + .5, 0, 255).astype(np.uint8)
GY = 760 + int((600 + 1062) * W / 1536)      # ground line for the wet reflection
ramp = np.clip((np.arange(H) - GY) / 90, 0, 1)[GY // 4 * 4:, None, None].astype(np.float32); RY = GY // 4 * 4
def frame(t):
    A, g, sg, bed = cues(t)
    hi = np.zeros((H, W, 3), np.uint8); lo = np.zeros((480, 270, 3), np.float32)
    fireworks(t, hi, lo, A)
    # beams from the roof
    bm = np.zeros((960, 540, 3), np.uint8); k = 0
    if t > COUNT0 + 5 * NUM: k = ease((t - COUNT0 - 5 * NUM) / .3) * .5
    if t >= DARK: k *= 1 - ease((t - DARK) / .12)
    if t >= MID: k = .75 * ease((t - MID) / .2) * (1 - .55 * ease((t - CARD) / 1))
    if k > .01:
        for j, x in enumerate([-60, 40, 150, 270, 390, 500, 600]):
            an = np.sin(t * 1.05 + j * .9) * .42 + (270 - x) * -.0007; c = [RED, WHITE, LB][j % 3] * 255 * k * .34
            tip = (x + np.sin(an) * 760, 520 - np.cos(an) * 760); n = np.array([np.cos(an), np.sin(an)]); poly = np.zeros_like(bm)
            cv2.fillPoly(poly, [np.array([[x - 3, 520], [x + 3, 520], np.array(tip) + n * 26, np.array(tip) - n * 26], np.int32)], c.tolist(), cv2.LINE_AA)
            bm = cv2.add(bm, poly)
        bm = cv2.GaussianBlur(bm, (0, 0), 3.2); fall = np.clip(np.linspace(-.15, 1.25, 960), 0, 1)[:, None, None]; bm = (bm * fall).astype(np.uint8)
    # drones
    p, c, b, r = drones(t); dr = np.zeros_like(hi)
    for i in np.nonzero(b > .02)[0]:
        q = (int(p[i, 0] * 8), int(p[i, 1] * 8)); v = min(b[i], 1.35)
        cv2.circle(dr, q, int(r * 8), np.minimum(c[i] * 255 * v, 255).tolist(), -1, cv2.LINE_AA, 3)
        cv2.circle(dr, q, int(r * 4), np.minimum((c[i] * .7 + .3) * 255 * v, 255).tolist(), -1, cv2.LINE_AA, 3)
    num = float(np.clip(b.mean(), 0, 1)) if t > COUNT0 - .3 else 0
    if num > .1: hi = cv2.convertScaleAbs(hi, alpha=1 - .25 * num)
    hi = cv2.max(hi, dr)
    glow = cv2.GaussianBlur(cv2.resize(hi, (540, 960), interpolation=cv2.INTER_AREA), (0, 0), 7)
    glow = cv2.addWeighted(glow, 1.5, bm, 1, 0); glow = cv2.add(glow, cv2.resize(np.clip(lo * 255, 0, 255).astype(np.uint8), (540, 960)))
    add = cv2.multiply(cv2.add(hi, cv2.resize(glow, (W, H))), sky3, scale=1 / 255)
    # building
    Lt = np.clip((A.T @ MAPS).T.reshape(1920, 1080, 3), 0, 2.5); Lt = np.clip(Lt / (1 + .16 * Lt) * 128, 0, 255).astype(np.uint8)
    img = cv2.multiply(albedo, cv2.resize(Lt, (W, H)), scale=1 / 105)
    img = cv2.add(img, cv2.convertScaleAbs(night, alpha=bed)); img = cv2.add(img, cv2.convertScaleAbs(golden, alpha=g)); img = cv2.add(img, cv2.convertScaleAbs(signp, alpha=sg))
    img = cv2.add(img, add)
    # roof pixels
    ld = np.zeros((H, W, 3), np.uint8); kl = 0 if t < 4 * BEAT else (.0 if DARK + .1 <= t < MID else 1.)
    if kl:
        bt = t / BEAT
        for name, pts in leds.items():
            for j, q in enumerate(pts):
                if t < COUNT0:
                    v = 1. * ((t - 4 * BEAT) / (3.4 * BEAT) > abs(q[0] / W - .5) * 2); cc = WHITE
                elif t < DARK:
                    n = int((t - COUNT0) / NUM); v = .35 + .65 * (((j / 9 - bt * 2) % 1) < .45); cc = [WHITE, RED, LB][n % 3] if n >= 7 else [WHITE, RED, LB][(j // 9 + n) % 3]
                else:
                    v = .45 + .55 * (((j / 9 - bt * 1.5) % 1) < .5); cc = [RED, WHITE, LB][(j // 9) % 3]
                if v > 0: cv2.circle(ld, (int(q[0] * 8), int(q[1] * 8)), 44, (np.minimum(cc * .75 + .25, 1) * 255 * v).tolist(), -1, cv2.LINE_AA, 3)
        img = cv2.add(img, ld)
        img = cv2.add(img, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(cv2.resize(ld, (540, 960), interpolation=cv2.INTER_AREA), (0, 0), 5), alpha=1.7), (W, H)))
    # bloom, then wet ground
    sm = cv2.resize(img, (540, 960), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(cv2.subtract(sm, (120, 120, 120, 0)), (0, 0), 10); img = cv2.add(img, cv2.resize(cv2.convertScaleAbs(bl, alpha=.55 - .3 * ease((t - CARD) / 1.2)), (W, H)))
    gh = 960 - RY // 4; my = np.repeat((RY / 4 - 1 - np.arange(gh) * 2.1)[:, None], 540, 1).astype(np.float32)
    yy = np.arange(gh)[:, None]; mxx = np.tile(np.arange(540, dtype=np.float32), (gh, 1)) + np.sin(yy * .9 + t * 2) * (0.3 + yy * .012)
    rf = cv2.remap(sm, mxx.astype(np.float32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    rf = cv2.GaussianBlur(rf, (0, 0), sigmaX=1.6, sigmaY=9); rf = cv2.resize(rf, (W, H - RY)).astype(np.float32) * ramp * .46
    img[RY:] = cv2.add(img[RY:], rf.astype(np.uint8))
    # one slow camera move: ease back through the count, drift in after midnight
    z = 1.10 - .10 * ease(t / MID) + .045 * ease((t - MID) / (END - MID))
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 2560 * (1 - z)]]); img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    paste(img, hook, 540, ease((t + .25) / .2) * (1 - ease((t - 3.05) / .3)))
    u = ease((t - CARD) / .3); paste(img, cardp, 346 + int(50 * (1 - u)), u)
    if t > END - .45: img = cv2.convertScaleAbs(img, alpha=1 - ease((t - END + .45) / .42))
    return img
if '--stills' in sys.argv:
    ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
    for t in ts: cv2.imwrite(f'{OUT}/s{t:05.2f}.jpg', cv2.resize(frame(t), (540, 960), interpolation=cv2.INTER_AREA))
elif '--part' in sys.argv:
    i, n = map(int, sys.argv[-2:]); T = round(END * FPS)
    for k in range(T * i // n, T * (i + 1) // n): cv2.imwrite(f'{OUT}/f{k:04d}.jpg', frame(k / FPS), [cv2.IMWRITE_JPEG_QUALITY, 95])
