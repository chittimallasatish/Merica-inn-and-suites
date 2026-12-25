"""Film "My 2027 resolutions". Usage: python3 film.py <layers dir> <photos dir> <golden entrance 8K jpg> <out dir> [--stills t,..] [--part i n]"""
import sys, numpy as np, cv2
cv2.setNumThreads(1)
P, PH, GOLD, OUT = sys.argv[1:5]
W, H, FPS, END = 2160, 3840, 30, 26.0
CUT = [2, 6, 10, 14, 18, 21]          # page flips: every one is on a beat of the 120 bpm score
PHH = 2080                            # height of the photo on the canvas
PX, PY = 180, 1760                    # notepad: left edge, binding line
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(float(np.clip(x, 0, 1)))
def crop(f, cx, cy, w):
    """crop a W:PHH window, w source pixels wide, a little oversize for the slow push"""
    im = cv2.imread(f); h = w * PHH / W; x = np.clip(cx * im.shape[1] - w / 2, 0, im.shape[1] - w); y = np.clip(cy * im.shape[0] - h / 2, 0, im.shape[0] - h)
    s = W * 1.05 / w; o = cv2.resize(im[int(y):int(y + h), int(x):int(x + w)], (round(W * 1.05), round(PHH * 1.05)), interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(o, 1.35, cv2.GaussianBlur(o, (0, 0), 2.2 * s / 1.3), -.35, 0)
p = lambda n: f'{PH}/Merica-{n}-Pro.png'
SHOT = [crop(p('Lobby-Lounge'), .48, .5, 1700), crop(p('Two-Queen-Room'), .8, .50, 1250), crop(p('Breakfast-Room'), .35, .42, 1500),
        crop(p('Two-Queen-Room'), .5, .60, 1752), crop(p('Front-Desk'), .27, .5, 1500), crop(p('Lobby-Lounge'), .30, .60, 1300), crop(GOLD, .5, .47, 5700)]
q = SHOT[-1]; m = ((q[..., 0].astype(int) - q[..., 2] > 70)).astype(np.uint8); m[int(PHH * .55):] = 0        # smooth the banding in the upscaled sky
lab = cv2.connectedComponents(m)[1]; m = cv2.erode((lab == lab[20, W // 2]).astype(np.uint8), np.ones((9, 9))); fm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6)[..., None]
sm = cv2.resize(q, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA).astype(np.float32); sw = cv2.resize(m, (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) + 1e-3
sm = cv2.GaussianBlur(sm * sw[..., None], (0, 0), 14) / cv2.GaussianBlur(sw, (0, 0), 14)[..., None]; sm = cv2.resize(sm, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_CUBIC) + np.random.default_rng(1).normal(0, .9, q.shape[:2])[..., None]
SHOT[-1] = np.clip(q * (1 - fm) + sm * fm + .5, 0, 255).astype(np.uint8)
L = lambda n: cv2.imread(f'{P}/{n}.png', -1)
PAGE = L('blank')[..., :3]; PAGE_A = L('blank')[..., 3]
h, w = PAGE.shape[:2]
def stroke(pts, col, width):
    m = np.zeros((h, w), np.uint8); r = np.random.default_rng(int(pts[0][1])); q = []
    for a, b in zip(pts, pts[1:]):
        for i in range(12): u = i / 12; q.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + r.normal() * 2.2))
    q.append(pts[-1]); q = (np.array(q) * 8).astype(np.int32); cv2.polylines(m, [q], False, 255, width, cv2.LINE_AA, 3)
    o = np.zeros((h, w, 4), np.uint8); o[..., :3] = col; o[..., 3] = m; return o
RED, GRN = (45, 37, 208), (63, 129, 18)
def ext(im): xs = np.nonzero(im[..., 3].max(0) > 40)[0]; return xs[0], xs[-1]
def strike(im, y, col=RED): a, b = ext(im); return stroke([(a - 26, y + 10), ((a + b) / 2, y - 6), (b + 30, y + 4)], col, 13)
def tick(x, y, s=1.): return stroke([(x, y), (x + 34 * s, y + 42 * s), (x + 112 * s, y - 66 * s)], GRN, int(17 * min(1, s * 1.1)))
S = [[(L('p0a'), -1, 0), (L('p0b'), .1, .65)]]      # (layer, start, length) from the flip
for k, y in ((1, 0), (2, 0), (3, 0)):
    a = L(f'p{k}a'); rows = [(a, .30, .65), (strike(a, 344), 1.5, .22)]
    b = L(f'p{k}b'); rows.append((b, 1.95, .6))
    if k > 1: rows.append((L(f'p{k}c'), 2.6 if k == 3 else 2.5, .3 if k == 3 else .5))
    S.append(rows)
a = L('p4a'); S.append([(a, .30, .5), (tick(ext(a)[1] + 40, 330), 1.5, .25), (L('p4b'), 1.95, .5), (L('p4c'), 2.5, .4)])
sm = L('p5a'); rows = [(sm, -1, 0)]
for j in range(4):                      # strike or tick each row of the recap at its own length
    y = 256 + 192 * j; xs = np.nonzero(sm[y - 50:y + 40, :, 3].max(0) > 40)[0]
    if j < 3: rows.append((stroke([(xs[0] - 20, y + 8), ((xs[0] + xs[-1]) / 2, y - 3), (xs[-1] + 26, y + 6)], RED, 10), .3 + .2 * j, .16))
    else: rows.append((tick(xs[-1] + 44, y - 6, 1.), .95, .2))
rows.append((L('p5b'), 1.25, .55)); S.append(rows); S.append([(L('p6'), -1, 0)])
def over(dst, rgb, al): dst[:] = (dst * (1 - al) + rgb * al + .5).astype(np.uint8)
def sheet(k, s):
    o = PAGE.copy()
    if k == 5: o[150:] = o[4, 200]                      # the recap page is plain, so the longer list sits clean
    for im, t0, d in S[k]:
        u = 1.2 if d == 0 else (s - t0) / d
        if u <= 0: continue
        x0, x1 = ext(im); ys = np.nonzero(im[..., 3].max(1))[0]; y0, y1 = ys[0], ys[-1] + 1; al = im[y0:y1, :, 3:].astype(np.float32) / 255
        if u < 1: xx = np.arange(w)[None] + (np.arange(y1 - y0)[:, None] - (y1 - y0) / 2) * .25; al = al * np.clip((x0 + (x1 - x0 + 60) * u - xx) / 24, 0, 1)[..., None]
        over(o[y0:y1], im[y0:y1, :, :3], al)
    return o
SH = np.zeros((h + 160, w + 160), np.uint8); SH[40:40 + h, 80:80 + w] = PAGE_A; SH = cv2.GaussianBlur(SH, (0, 0), 26).astype(np.float32)[..., None] / 255 * .30
def pad(c, pg, sy=1.):
    """lay a page, hinged on the binding line; sy < 1 while it is being turned"""
    hh = max(2, int(h * sy)); q, al = pg, PAGE_A
    if sy < 1: q = cv2.convertScaleAbs(cv2.resize(pg, (w, hh), interpolation=cv2.INTER_AREA), alpha=.72 + .28 * sy); al = cv2.resize(PAGE_A, (w, hh))
    over(c[PY:PY + hh, PX:PX + w], q, al[..., None].astype(np.float32) / 255)
def rings(c):
    cv2.rectangle(c, (PX, PY - 58), (PX + w, PY + 4), (92, 58, 12), -1)
    for x in range(PX + 70, PX + w - 40, 118):
        cv2.circle(c, (x, PY + 42), 15, (70, 60, 55), -1, cv2.LINE_AA); cv2.ellipse(c, (x, PY - 8), (15, 54), 0, 0, 360, (150, 140, 132), 12, cv2.LINE_AA); cv2.ellipse(c, (x - 3, PY - 10), (15, 54), 0, 150, 300, (235, 232, 228), 5, cv2.LINE_AA)
foot = L('foot')
def paste(c, im, x, y, a):
    if a > .003: over(c[y:y + im.shape[0], x:x + im.shape[1]], im[..., :3], im[..., 3:].astype(np.float32) * (a / 255))
T0 = [0] + CUT + [END]
def photo(k, t):
    u = (t - T0[k] + .2) / (T0[k + 1] - T0[k] + .4); z = 1 + .035 * u; im = SHOT[k]
    M = np.float32([[z, 0, W / 2 - z * im.shape[1] / 2], [0, z, PHH / 2 - z * im.shape[0] / 2]]); return cv2.warpAffine(im, M, (W, PHH), flags=cv2.INTER_LINEAR)
def frame(t):
    c = np.full((H, W, 3), 255, np.uint8); k = sum(t >= x - 1 / 6 for x in CUT); u = 1.
    if k and t < CUT[k - 1] + 1 / 6: u = ease((t - CUT[k - 1] + 1 / 6) * 3)
    im = photo(k, t)
    if u < 1: im = cv2.addWeighted(photo(k - 1, t), 1 - u, im, u, 0)
    c[:PHH] = im
    n = sum(t >= x - .28 for x in CUT); s = t - T0[n]
    r = c[PY - 40:PY - 40 + SH.shape[0], PX - 80:PX - 80 + SH.shape[1]]; r[:] = (r * (1 - SH) + .5).astype(np.uint8)
    pad(c, sheet(n, s))
    if n and s < .22: pad(c, sheet(n - 1, 9), max(.02, np.cos(ease((s + .28) / .5) * np.pi / 2)))
    rings(c); paste(c, foot, 0, 3160, 1); return c
if '--stills' in sys.argv:
    for t in [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]: cv2.imwrite(f'{OUT}/s{t:05.2f}.jpg', cv2.resize(frame(t), (540, 960), interpolation=cv2.INTER_AREA))
elif '--part' in sys.argv:
    i, n = map(int, sys.argv[-2:]); T = round(END * FPS)
    for k in range(T * i // n, T * (i + 1) // n): cv2.imwrite(f'{OUT}/f{k:04d}.jpg', frame(k / FPS), [cv2.IMWRITE_JPEG_QUALITY, 95])
elif '--frames' in sys.argv:
    i, n = map(int, sys.argv[-2:])
    for k in range(i, n): cv2.imwrite(f'{OUT}/f{k:04d}.jpg', frame(k / FPS), [cv2.IMWRITE_JPEG_QUALITY, 95])
