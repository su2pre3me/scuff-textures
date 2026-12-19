# Prepares Yaroslav's Nano Banana textures for Scuff.
# Usage: python tools/prepare.py <folder with "1 (N).jpg"> [N N ...]
# For every texture N writes out/tN/ with:
#   8k.jpg (full size), 4k.jpg, 2k.jpg, 1k.jpg  grayscale, q88, progressive
#   thumb.jpg 192 px (the plugin inlines these for the preset strip)
# Steps (all deterministic):
#   1. luminance (the engine only reads luminance)
#   2. flatten: remove the lighting falloff of the shot (gaussian, sigma = 1/12 of the short side),
#      keep the mean, so the rank transform in the plugin does not turn a vignette into a worn zone
#   3. seamless: each edge zone (15 %) cross-fades into the copy shifted by half the size
#      (same rule as seamlessTex in engine2.js), so tiling shows no hard seam; done here because
#      the plugin cannot afford it on 42 Mpx
# Prints stats used to judge the texture as a distress source.
import sys, json, pathlib
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None

src = pathlib.Path(sys.argv[1])
ids = [int(a) for a in sys.argv[2:]] or list(range(1, 10))
out = pathlib.Path(__file__).resolve().parent.parent / 'out'

def smooth01(t):
    return t * t * (3 - 2 * t)

def seamless(a):
    h, w = a.shape
    bx, by = max(1, round(w * .15)), max(1, round(h * .15))
    x = np.arange(w); e = np.minimum(x, w - x)
    wx = np.where(e < bx, 1 - smooth01(np.clip(e / bx, 0, 1)), 0)[None, :]
    a = a + (np.roll(a, -(w >> 1), axis=1) - a) * wx
    y = np.arange(h); f = np.minimum(y, h - y)
    wy = np.where(f < by, 1 - smooth01(np.clip(f / by, 0, 1)), 0)[:, None]
    return a + (np.roll(a, -(h >> 1), axis=0) - a) * wy

def flatten(im):
    w, h = im.size
    f = 16
    small = im.resize((w // f, h // f), Image.BOX)
    sig = min(w, h) / 12 / f
    low = small.filter(ImageFilter.GaussianBlur(sig)).resize((w, h), Image.BICUBIC)
    a = np.asarray(im, np.float32); l = np.asarray(low, np.float32)
    return a - l + a.mean(), float(np.std(l) / 255)

stats = {}
for n in ids:
    p = src / ('1 (%d).jpg' % n)
    im = Image.open(p).convert('L')
    a, light = flatten(im)
    a = seamless(a)
    a = np.clip(a, 0, 255)
    img = Image.fromarray(a.round().astype(np.uint8))
    d = out / ('t%d' % n); d.mkdir(parents=True, exist_ok=True)
    W, H = img.size
    sizes = {}
    for name, side in (('8k', W), ('4k', 4096), ('2k', 2048), ('1k', 1024), ('thumb', 192)):
        s = img if side >= W else img.resize((side, round(side * H / W)), Image.LANCZOS)
        q = 82 if name == 'thumb' else 88
        s.save(d / (name + '.jpg'), 'JPEG', quality=q, optimize=True, progressive=name != 'thumb')
        sizes[name] = [s.size[0], s.size[1], (d / (name + '.jpg')).stat().st_size]
    g = a[::4, ::4] / 255
    q = np.percentile(g, [1, 50, 99])
    stats['t%d' % n] = {'w': W, 'h': H, 'mean': round(float(g.mean()), 3), 'std': round(float(g.std()), 4),
                        'levels_p1_p99': int(round((q[2] - q[0]) * 255)), 'lighting_std_removed': round(light, 4),
                        'files': sizes}
    print('t%d' % n, json.dumps(stats['t%d' % n]))
(out / 'stats.json').write_text(json.dumps(stats, indent=1))
