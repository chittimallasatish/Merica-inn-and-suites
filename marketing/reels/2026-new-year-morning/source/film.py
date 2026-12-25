"""Film "Good morning, 2027". Usage: python3 film.py <plates dir> <text dir> <photos dir> <rubik700.ttf> <out dir> [--stills t,..] [--part i n]
Plates come from plates.py, which splits the real entrance photo into relightable layers."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
P, TX, PH, FONT, OUT = sys.argv[1:6]
W, H, FPS, END = 2160, 3840, 30, 24.0
SLEEP, DAWN, UP, BED, FOOD, CARD = 3.0, 6.0, 9.0, 12.0, 15.0, 18.0     # beats of the 80 bpm score
g = lambda n: np.load(f'{P}/{n}.npy')
night, albedo, golden, signp, sky = g('night'), g('albedo'), g('golden'), g('signp'), g('sky')
sky3 = cv2.merge([sky] * 3); land3 = 255 - sky3
nsky, nland = cv2.multiply(night, sky3, scale=1 / 255), cv2.multiply(night, land3, scale=1 / 255)
mz = np.load(f'{P}/maps.npz'); IX = {str(n): i for i, n in enumerate(mz['names'])}; WIN = [mz['maps'][IX[f'win{i}']] for i in range(10)]
OFF = [3.9, 3.3, 4.8, 4.2, 5.1, 3.6, 4.5, 3.45, 4.95, 4.05]           # when each window goes dark
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(float(np.clip(x, 0, 1)))
C = lambda *rgb: np.array(rgb[::-1], np.float32)
# sky colours (top, middle, horizon) through the night, over u = 0..1
KEY = [(0., C(3, 9, 27), C(8, 22, 62), C(14, 32, 84)), (.38, C(8, 18, 52), C(34, 42, 104), C(96, 66, 122)), (.60, C(34, 58, 122), C(138, 98, 156), C(255, 138, 96)),
       (.80, C(70, 116, 184), C(196, 164, 186), C(255, 188, 120)), (1., C(92, 150, 214), C(168, 202, 230), C(255, 222, 172))]
yy = np.linspace(0, 1, 960)[:, None]; HZ = .56
def sky_at(u, t):
    i = max(0, min(len(KEY) - 2, sum(u >= k[0] for k in KEY) - 1)); a, b = KEY[i], KEY[i + 1]; f = ease((u - a[0]) / (b[0] - a[0])); top, mid, hor = [a[j] * (1 - f) + b[j] * f for j in (1, 2, 3)]
    v = np.clip(yy / HZ, 0, 1); col = np.where(v < .55, top + (mid - top) * (v / .55), mid + (hor - mid) * np.clip((v - .55) / .45, 0, 1) ** 1.3)
    s = np.repeat(col[:, None], 540, 1).astype(np.float32)
    lit = np.clip((u - .25) / .3, 0, 1)
    if lit > 0:
        sh = int((t - DAWN) * 46); cl = CLOUD[:, 500 - sh % 480:500 - sh % 480 + 540][..., None] * lit * np.clip(1.15 - abs(yy[..., None] - .36) * 3.0, 0, 1)
        under = hor * .55 + C(255, 170, 150) * .45 if u < .8 else C(255, 236, 214); s = s * (1 - cl * .75) + under * cl * .75
    sun = np.clip((u - .45) / .3, 0, 1)
    if sun > 0: s += (np.exp(-(((XX - 70) / 230) ** 2 + ((YY - 555) / 190) ** 2)) * sun)[..., None] * C(150, 92, 34)
    return s
XX, YY = np.meshgrid(np.arange(540, dtype=np.float32), np.arange(960, dtype=np.float32))
r = np.random.default_rng(12); CLOUD = np.zeros((960, 1100), np.float32)
for o in range(5):                                                     # long thin winter clouds
    q = r.random((10 * 2 ** o, 4 * 2 ** o)).astype(np.float32); CLOUD += cv2.resize(q, (1100, 960), interpolation=cv2.INTER_CUBIC) * .5 ** o
CLOUD = np.clip((CLOUD / 1.94 - .50) * 5.0, 0, 1)
CONF = [(r.uniform(0, W), r.uniform(-1500, 2700), r.uniform(420, 760), r.uniform(0, 6.3), r.uniform(4, 9), r.uniform(13, 25), [(60, 40, 225), (250, 250, 250), (225, 120, 40)][i % 3]) for i in range(230)]
def confetti(img, t):
    a = 1 - ease((t - 2.7) / 1.2)
    for x, y, v, ph, w, s, c in CONF:
        yq = y + v * t
        if a <= .02 or not -40 < yq < H + 40: continue
        xq = x + 50 * np.sin(t * 1.7 + ph); th = ph + t * w * .35; ex = np.array([np.cos(th), np.sin(th)]) * s; ey = np.array([-np.sin(th), np.cos(th)]) * s * .62 * np.cos(t * w + ph)
        q = np.array([[xq, yq] + ex * i + ey * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); k = (.72 + .28 * abs(np.cos(t * w + ph))) * (.55 + .45 * a)
        if a > .98: cv2.fillPoly(img, [(q * 8).astype(np.int32)], [int(z * k) for z in c], cv2.LINE_AA, 3)
        else:
            x0, y0 = np.maximum(q.min(0).astype(int) - 2, 0); x1, y1 = q.max(0).astype(int) + 3; o = img[y0:y1, x0:x1].copy()
            if o.size: cv2.fillPoly(img, [(q * 8).astype(np.int32)], [int(z * k) for z in c], cv2.LINE_AA, 3); img[y0:y1, x0:x1] = cv2.addWeighted(img[y0:y1, x0:x1], a, o, 1 - a, 0)
def u_at(t): return ease((t - DAWN - .1) / (UP - DAWN)) if t < UP + .1 else 1.
def hotel(t):
    u = u_at(t); amb = np.clip((u - .3) / .7, 0, 1)                    # daylight on the building
    s = cv2.resize(np.clip(sky_at(u, t), 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    s = cv2.multiply(s, sky3, scale=1 / 255); k = 1 - ease(u / .45)
    if k > 0: s = cv2.addWeighted(s, 1 - k, nsky, k, 0)
    nf = 1 - ease((t - SLEEP) / 2.6)                                    # porch lights settle for the night, then the sun takes over
    gl = .26 + .30 * nf + .24 * amb
    img = cv2.add(s, cv2.convertScaleAbs(nland, alpha=1 - .6 * amb)); img = cv2.add(img, cv2.convertScaleAbs(golden, alpha=gl)); img = cv2.add(img, signp)
    if amb > 0:
        c = C(255, 196, 150) * (1 - amb) + C(255, 232, 206) * amb; a = np.array(cv2.merge([cv2.convertScaleAbs(ch, alpha=float(c[i] / 255 * amb * .98)) for i, ch in enumerate(cv2.split(albedo))])); img = cv2.add(img, a)
    w = np.zeros((1920, 1080), np.float32)
    for i, (m, o) in enumerate(zip(WIN, OFF)): w += m * (.72 + .28 * np.sin(i * 2.4)) * (1 - ease((t - o) / .09))
    if t < 5.4: ww = np.clip(w * 150, 0, 255).astype(np.uint8); L = cv2.resize(cv2.merge([cv2.convertScaleAbs(ww, alpha=a) for a in (.45, .78, 1.)]), (W, H)); img = cv2.add(img, cv2.multiply(albedo, L, scale=1 / 105)); img = cv2.add(img, cv2.convertScaleAbs(L, alpha=.07))
    z = 1.075 - .075 * ease(t / 12.5); img = cv2.warpAffine(img, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 2560 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if t < 4: confetti(img, t)
    return img
def crop(f, cx, cy, w, shade=.62):
    im = cv2.imread(f'{PH}/Merica-{f}-Pro.png'); h = w * H / W; x = np.clip(cx * im.shape[1] - w / 2, 0, im.shape[1] - w); y = np.clip(cy * im.shape[0] - h / 2, 0, im.shape[0] - h); s = W * 1.04 / w
    o = cv2.resize(im[int(y):int(y + h), int(x):int(x + w)], (round(W * 1.04), round(H * 1.04)), interpolation=cv2.INTER_LANCZOS4); o = cv2.addWeighted(o, 1.4, cv2.GaussianBlur(o, (0, 0), 1.6 * s), -.4, 0)
    o = np.clip(o * np.array([.93, .99, 1.03], np.float32), 0, 255); v = np.clip(1 - np.linspace(0, 1, o.shape[0]) / .42, 0, 1)[:, None, None] ** .8 * shade     # morning warmth, and a shade behind the words
    return (o * (1 - v) + np.array([46, 26, 10]) * v).astype(np.uint8)
ROOM = [crop('Two-Queen-Room', .5, .5, 1314), crop('Breakfast-Room', .33, .5, 903, .80)]
def room(k, t):
    im = ROOM[k]; t0 = (BED, FOOD)[k]; z = 1 + .035 * (t - t0 + .2) / 3.4
    return cv2.warpAffine(im, np.float32([[z, 0, W / 2 - z * im.shape[1] / 2], [0, z, H / 2 - z * im.shape[0] / 2]]), (W, H), flags=cv2.INTER_LINEAR)
morning = None
def closing(t):
    global morning
    if morning is None: morning = hotel(12.5)
    z = 1 + .012 * (t - CARD) / (END - CARD); return cv2.warpAffine(morning, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 2560 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
CUTS = [BED, FOOD, CARD]; SC = [hotel, lambda t: room(0, t), lambda t: room(1, t), closing]
L = lambda n: cv2.imread(f'{TX}/{n}.png', -1)
LN, card = [L(f'l{i}') for i in range(5)], L('card')
def paste(c, im, y, a):
    if a > .003: q = c[y:y + im.shape[0]]; al = im[..., 3:].astype(np.float32) * (a / 255); q[:] = (q * (1 - al) + im[..., :3] * al + .5).astype(np.uint8)
F1, F2 = ImageFont.truetype(FONT, 330), ImageFont.truetype(FONT, 130)
DG = max(F1.getlength(d) for d in '0123456789')
def clock(m):
    """12-hour clock on fixed-width digits so it does not shake while it spins"""
    m = int(m); h = m // 60 % 12 or 12; s = f'{h}:{m % 60:02d}'; ap = 'AM'; wd = sum(DG if c.isdigit() else 110 for c in s); tot = wd + 36 + F2.getlength(ap); x = (W - tot) / 2
    al = Image.new('L', (W, 420)); d = ImageDraw.Draw(al)
    for c in s: k = DG if c.isdigit() else 110; d.text((x + (k - F1.getlength(c)) / 2, 330), c, 255, F1, anchor='ls'); x += k
    d.text((x + 36, 330), ap, 255, F2, anchor='ls'); al = np.array(al); sh = cv2.GaussianBlur(al, (0, 0), 16); o = np.zeros((420, W, 4), np.uint8); a = np.maximum(al, (sh * .6).astype(np.uint8)); o[..., 3] = a; o[..., :3] = (al.astype(np.float32) / np.maximum(a, 1) * 255)[..., None]; o[..., 0] = np.maximum(o[..., 0], 24); return o
def minutes(t):
    if t < SLEEP: return 1
    if t < DAWN: return 1 + 19 * ease((t - SLEEP) / 1.6)
    if t < BED: u = u_at(t); return float(np.interp(u, [0, .30, .60, 1], [20, 375, 425, 446]))     # the sky keeps real winter sunrise times
    return 581 if t < FOOD else 598
WORDS = [(-1, 2.7, 0), (4.2, 5.8, 1), (9.2, 11.7, 2), (12.35, 14.7, 3), (15.35, 17.7, 4)]
def frame(t):
    k = sum(t >= c - 1 / 6 for c in CUTS); im = SC[k](t)
    if k and t < CUTS[k - 1] + 1 / 6: u = ease((t - CUTS[k - 1] + 1 / 6) * 3); im = cv2.addWeighted(SC[k - 1](t), 1 - u, im, u, 0)
    a = 1.
    for c in CUTS: a = min(a, 1 - ease((t - c + .32) / .15) if t < c else ease((t - c - .17) / .18))
    if t < CARD: paste(im, clock(minutes(t)), 470, a)
    for t0, t1, i in WORDS: paste(im, LN[i], 870, ease((t - t0) / .22) * (1 - ease((t - t1) / .15)))
    e = ease((t - CARD - .2) / .35); paste(im, card, 376 + int(50 * (1 - e)), e)
    if t > END - .4: im = cv2.convertScaleAbs(im, alpha=1 - ease((t - END + .4) / .38))
    return im
if '--stills' in sys.argv:
    for t in [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]: cv2.imwrite(f'{OUT}/s{t:05.2f}.jpg', cv2.resize(frame(t), (540, 960), interpolation=cv2.INTER_AREA))
elif '--part' in sys.argv:
    i, n = map(int, sys.argv[-2:]); T = round(END * FPS)
    for k in range(T * i // n, T * (i + 1) // n): cv2.imwrite(f'{OUT}/f{k:04d}.jpg', frame(k / FPS), [cv2.IMWRITE_JPEG_QUALITY, 95])
elif '--frames' in sys.argv:
    i, n = map(int, sys.argv[-2:])
    for k in range(i, n): cv2.imwrite(f'{OUT}/f{k:04d}.jpg', frame(k / FPS), [cv2.IMWRITE_JPEG_QUALITY, 95])
