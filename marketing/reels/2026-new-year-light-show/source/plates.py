"""Split the real entrance photo into relightable plates.
Usage: python3 plates.py <Merica-Golden-Entrance-8K.jpg> <out dir>
Coordinates in PX() are from the photo scaled to 1536 wide with the top 600 rows cut off."""
import sys, numpy as np, cv2
src, out = sys.argv[1:3]
W, H = 2160, 3840
K = W / 1536                      # 1536-space to canvas
OY = 760                          # photo top on the canvas
def PX(pts): return np.array([[x * K, (y + 600) * K + OY] for x, y in pts], np.float32)

ph = cv2.resize(cv2.imread(src), (W, 2700), interpolation=cv2.INTER_AREA)
can = np.zeros((H, W, 3), np.uint8)
can[OY:OY + 2700] = ph
# pavement: ease the last strip of the photo down to the bottom of the frame
g0, g1 = OY + 2480, OY + 2700
u = np.linspace(0, 1, H - g0)
rows = g0 + (g1 - 1 - g0) * (1 - (1 - u) ** 1.6)
mx = np.tile(np.arange(W, dtype=np.float32), (H - g0, 1))
can[g0:] = cv2.remap(can, mx, np.repeat(rows[:, None], W, 1).astype(np.float32), cv2.INTER_CUBIC)

# sky mask: bright blue pixels joined to the top of the photo
hsv = cv2.cvtColor(ph, cv2.COLOR_BGR2HSV)
s = ((ph[..., 0] > 125) & (hsv[..., 1] > 120) & (hsv[..., 0] > 95) & (hsv[..., 0] < 125)).astype(np.uint8)
s[int(900 * K):] = 0
n, lab = cv2.connectedComponents(s)
s = (lab == lab[5, W // 2]).astype(np.uint8)
s = cv2.morphologyEx(s, cv2.MORPH_CLOSE, np.ones((9, 9)))
s = cv2.dilate(s, np.ones((5, 5)))
sky = np.zeros((H, W), np.uint8); sky[:OY] = 255; sky[OY:OY + 2700] = s * 255
sky = cv2.GaussianBlur(sky, (0, 0), 1.6)
notsky = 255 - sky

def poly(p, blur=3):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [PX(p).astype(np.int32)], 255)
    return cv2.GaussianBlur(m, (0, 0), blur)
sign = poly([(562, 185), (975, 185), (975, 328), (562, 328)], 14)

lc = cv2.GaussianBlur(can, (0, 0), 1).astype(np.int16); wall = np.median(lc[sign > 250], 0)   # letters only, so no lit box around them
letters = ((np.abs(lc - wall).max(-1) > 46) & (sign > 128)).astype(np.uint8) * 255
letters = cv2.morphologyEx(letters, cv2.MORPH_CLOSE, np.ones((13, 13)))
sign = cv2.GaussianBlur(cv2.dilate(letters, np.ones((5, 5))), (0, 0), 2)
f = can.astype(np.float32) / 255
Y = f @ np.array([.114, .587, .299], np.float32)
q = cv2.resize(Y, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
bl = cv2.resize(cv2.GaussianBlur(q, (0, 0), 9), (W, H))
alb = np.clip(.50 * (Y / (bl + .05)) ** .95, 0, 1)
grey = alb[..., None] * (.80 + .20 * f / (Y[..., None] + .05))
grey = np.clip(grey, 0, 1)
night = np.clip(alb * .55 + Y * .25, 0, 1)[..., None] * np.array([.30, .185, .13], np.float32) * 1.45
u8 = lambda a: np.clip(a * 255 + np.random.default_rng(1).random(a.shape) * .99, 0, 255).astype(np.uint8)
ns = (notsky / 255.)[..., None]; sg = (sign / 255.)[..., None]
np.save(f'{out}/golden.npy', u8(f * ns * (1 - sg)))
np.save(f'{out}/signp.npy', u8(f * ns * sg))
np.save(f'{out}/albedo.npy', u8(grey * ns * (1 - sg * .9)))
np.save(f'{out}/sky.npy', sky)

# night sky with stars
y = np.linspace(0, 1, H)[:, None]
top, hor = np.array([.105, .035, .012]), np.array([.33, .125, .055])
v = np.clip(y / .62, 0, 1) ** 1.7
sk = np.repeat((top * (1 - v) + hor * v)[:, None], W, 1).astype(np.float32)
r = np.random.default_rng(7); st = np.zeros((H, W), np.uint8)
for _ in range(330):
    x, yy = r.integers(0, W), int(r.random() ** 1.5 * 2100)
    cv2.circle(st, (int(x), yy), int(r.choice([1, 2, 2, 3])), int(r.integers(60, 190)), -1, cv2.LINE_AA)
sk += (cv2.GaussianBlur(st, (0, 0), 1) / 255.)[..., None] * .6
np.save(f'{out}/night.npy', u8(sk * (sky / 255.)[..., None] + night * ns * (1 - sg * .6)))

# light maps at 1080x1920, one per fixture
h, w = 1920, 1080
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
def reg(p, b=1.6):
    return cv2.resize(poly(p, b * 2), (w, h), interpolation=cv2.INTER_AREA) / 255.
def pt(x, y): a = PX([(x, y)])[0] / 2; return a[0], a[1]
def fan(x, y, spread, reach, base=26):
    X, Yb = pt(x, y); d = np.clip(Yb - yy, 0, None)
    return np.exp(-((xx - X) / (base + d * spread)) ** 2 / 1.2) * np.exp(-d / reach) * (yy < Yb + 6)
wl = reg([(0, 345), (420, 345), (420, 425), (150, 440), (207, 500), (188, 1060), (0, 1060)])
wr = reg([(1114, 340), (1536, 330), (1536, 1045), (1326, 1055), (1290, 500), (1350, 432), (1114, 420)])
tw = reg([(420, 170), (524, 170), (1008, 170), (1114, 170), (1114, 420), (740, 406), (420, 425)])
cl = reg([(215, 462), (330, 465), (356, 1120), (174, 1120)]); cr = reg([(1165, 462), (1278, 460), (1328, 1128), (1140, 1122)])
fa = reg([(140, 432), (740, 428), (1352, 430), (1290, 500), (1165, 540), (335, 540), (215, 480)])
ce = reg([(335, 540), (1165, 540), (1062, 655), (1040, 700), (495, 700), (465, 690)])
inn = reg([(335, 560), (470, 690), (1060, 690), (1160, 560), (1145, 1050), (352, 1050)]) * (1 - ce)
gr = (yy > pt(0, 1050)[1]).astype(np.float32); gr = cv2.GaussianBlur(gr, (0, 0), 4)
M = {
 'colL': cl * (fan(262, 1120, .5, 330, 60) * 1.25 + .16), 'colR': cr * (fan(1235, 1120, .5, 330, 60) * 1.25 + .16),
 'pilL': tw * fan(472, 425, .25, 210, 34) * 1.3, 'pilR': tw * fan(1060, 425, .25, 210, 34) * 1.3,
 'tower': tw * fan(766, 430, .9, 190, 190) * .8,
 'wL1': wl * fan(20, 1060, .20, 420, 34) * 1.3, 'wL2': wl * fan(168, 1060, .20, 420, 34) * 1.3, 'wL3': wl * fan(355, 560, .22, 160, 36) * 1.1,
 'wR1': wr * fan(1516, 1060, .20, 420, 34) * 1.3, 'wR2': wr * fan(1372, 1060, .20, 420, 34) * 1.3, 'wR3': wr * fan(1180, 560, .22, 160, 36) * 1.1,
 'faL': fa * np.exp(-((xx - pt(300, 0)[0]) / 170) ** 2), 'faC': fa * np.exp(-((xx - pt(748, 0)[0]) / 170) ** 2), 'faR': fa * np.exp(-((xx - pt(1196, 0)[0]) / 170) ** 2),
 'ceil': ce * .9, 'inner': inn * (.45 + .55 * np.exp(-((xx - w / 2) / 190) ** 2)),
 'grL': gr * np.exp(-((xx - pt(150, 0)[0]) / 230) ** 2 - ((yy - pt(0, 1120)[1]) / 120) ** 2),
 'grC': gr * np.exp(-((xx - w / 2) / 260) ** 2 - ((yy - pt(0, 1130)[1]) / 130) ** 2),
 'grR': gr * np.exp(-((xx - pt(1386, 0)[0]) / 230) ** 2 - ((yy - pt(0, 1120)[1]) / 120) ** 2),
 'all': cv2.resize(notsky, (w, h), interpolation=cv2.INTER_AREA) / 255. * (.6 + .4 * np.clip((1700 - yy) / 900, 0, 1)),
}
for i, (a, b, c, d) in enumerate([(52, 380, 146, 476), (226, 378, 318, 430), (50, 608, 144, 706), (46, 893, 140, 990), (624, 340, 722, 408), (810, 338, 907, 408),
        (1146, 374, 1240, 424), (1323, 373, 1417, 469), (1326, 604, 1420, 702), (1328, 893, 1425, 993)]):
    m = reg([(a + 3, b + 3), (c - 3, b + 3), (c - 3, d - 3), (a + 3, d - 3)], 1)
    M[f'win{i}'] = m * 1.7
    for k in ('wL1', 'wL2', 'wL3', 'wR1', 'wR2', 'wR3', 'tower', 'pilL', 'pilR'): M[k] = M[k] * (1 - .8 * m)
sg2 = cv2.resize(sign, (w, h)) / 255.
for k in ('tower', 'pilL', 'pilR', 'all'): M[k] = M[k] * (1 - sg2)
np.savez(f'{out}/maps.npz', names=np.array(list(M)), maps=np.stack([m.astype(np.float32) for m in M.values()]))

# LED pixel runs along the real roof lines (canvas px)
def run(p, step):
    p = PX(p); o = []
    for a, b in zip(p, p[1:]):
        n = max(1, int(np.hypot(*(b - a)) / step)); o += [a + (b - a) * i / n for i in range(n)]
    return np.array(o + [p[-1]])
np.savez(f'{out}/leds.npz', tower=run([(371, 145), (770, 140), (1166, 142)], 19), porch=run([(146, 438), (740, 431), (1349, 432)], 19),
         eL=run([(0, 340), (418, 340)], 19), eR=run([(1536, 296), (1500, 330), (1116, 335)], 19))
cv2.imwrite(f'{out}/check.jpg', cv2.resize(np.hstack([np.load(f'{out}/night.npy'), np.load(f'{out}/albedo.npy'), np.load(f'{out}/golden.npy')]), (1620, 960), interpolation=cv2.INTER_AREA))
