"""Make the background plates (2160x3840) from the real king room photo.

night.jpg   the room with the lamps off, lit by the window
gold.jpg    the same frame with firework light coming through the curtain
morning.jpg the room by day
entrance.jpg the golden entrance photo cropped for the closing card

Usage: python3 plates.py <king-room.png> <golden-entrance.jpg>
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2160, 3840
SCALE = 2.16        # output pixels per pixel of the 1600 px wide photo
X0, Y0 = 500, 616   # left edge of the crop in the photo, top of the photo in the frame
WINDOW = [(1290, 322), (1500, 270), (1497, 606), (1284, 604)]


def place(photo):
    """Crop the photo to the frame; returns the frame with the photo at Y0."""
    s = photo.width / 1600
    h = round(photo.height / s * SCALE)
    box = (X0 * s, 0, (X0 + W / SCALE) * s, photo.height)
    part = photo.resize((W, h), Image.LANCZOS, box=box)
    return part


def vertical_blend(part, top, bottom):
    """Extend the photo above and below into plain colour with soft joins."""
    frame = Image.new('RGB', (W, H))
    tint = Image.new('RGB', (1, H))
    for y in range(H):
        tint.putpixel((0, y), top if y < H // 2 else bottom)
    frame.paste(tint.resize((W, H)))
    y = np.arange(part.height, dtype=np.float32)
    a = np.clip(y / 620, 0, 1)
    b = np.clip((part.height - y) / 700, 0, 1)
    m = np.minimum(a * a * (3 - 2 * a), b * b * (3 - 2 * b)) * 255
    mask = Image.fromarray(np.repeat(m.astype(np.uint8)[:, None], W, 1))
    frame.paste(part, (0, Y0), mask)
    return frame


def window_mask(size, blur):
    m = Image.new('L', (size[0] // 4, size[1] // 4))
    ImageDraw.Draw(m).polygon([((x - X0) * SCALE / 4, y * SCALE / 4) for x, y in WINDOW], fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur / 4)).resize(size, Image.BICUBIC)


def as_float(im):
    return np.asarray(im, dtype=np.float32) / 255


def relight(part, ambient, window, spill):
    """Remove the lamp light, then light the room from the window only."""
    rgb = as_float(part)
    lum = rgb @ np.array([.3, .59, .11], np.float32)
    small = Image.fromarray((lum * 255).astype(np.uint8)).resize((W // 8, part.height // 8))
    soft = as_float(small.filter(ImageFilter.GaussianBlur(26)).resize(part.size, Image.BICUBIC))
    flat = np.clip(lum / np.maximum(soft, .12) ** .85, 0, 1.25) ** 1.25
    detail = flat[..., None] * (0.75 + 0.25 * rgb / np.maximum(lum, .05)[..., None])
    glow = as_float(window_mask(part.size, 520))[..., None]
    glass = as_float(window_mask(part.size, 10))[..., None]
    out = detail * (np.array(ambient, np.float32) + glow * np.array(spill, np.float32))
    folds = np.clip(lum, 0, 1)[..., None] ** 1.5
    out = out * (1 - glass) + folds * np.array(window, np.float32) * glass
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def grain(im, amount=5):
    """Fine film grain, so the dark gradients do not band or turn blocky."""
    n = np.random.default_rng(1).normal(0, amount, (H // 2, W // 2))
    n = np.asarray(Image.fromarray((n + 128).astype(np.uint8)).resize((W, H), Image.BICUBIC), dtype=np.int16) - 128
    return Image.fromarray(np.clip(np.asarray(im, dtype=np.int16) + n[..., None], 0, 255).astype(np.uint8))


def main():
    king = Image.open(sys.argv[1]).convert('RGB')
    part = place(king)
    navy_top, navy_low = (6, 16, 34), (4, 10, 22)
    night = relight(part, (.15, .21, .33), (.31, .45, .68), (.24, .33, .50))
    grain(vertical_blend(night, navy_top, navy_low)).save('photos/night.jpg', quality=93, subsampling=0)
    gold = relight(part, (.22, .22, .27), (1.0, .76, .40), (.95, .66, .28))
    grain(vertical_blend(gold, (12, 20, 38), navy_low)).save('photos/gold.jpg', quality=93, subsampling=0)
    vertical_blend(part, (238, 233, 227), (120, 112, 104)).save('photos/morning.jpg', quality=93, subsampling=0)

    e = Image.open(sys.argv[2]).convert('RGB')
    # 1000 x 620 panel at 2x, framed on the lit sign and the doors
    w = e.width
    h = round(w * 620 / 1000)
    top = round(e.height * .36)
    e.resize((2000, 1240), Image.LANCZOS, box=(0, top, w, top + h)).save('photos/entrance.jpg', quality=93, subsampling=0)


main()
