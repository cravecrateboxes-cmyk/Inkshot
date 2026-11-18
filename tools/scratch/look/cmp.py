# cmp.py <ref.png> <godot.png> <out.jpg> [x,y,w,h crop in pixels] [zoom]
# Left = Inkbolt, middle = Godot, right = abs diff x4. Prints difference statistics over the crop.
import sys
import numpy as np
from PIL import Image, ImageDraw
a = Image.open(sys.argv[1]).convert('RGB'); b = Image.open(sys.argv[2]).convert('RGB')
if b.size != a.size: b = b.resize(a.size, Image.LANCZOS)
crop = None
if len(sys.argv) > 4 and sys.argv[4] != 'auto':
    x, y, w, h = map(int, sys.argv[4].split(',')); crop = (x, y, x + w, y + h)
else:
    A = np.asarray(a).astype(int); bg = A[2, 2]
    m = (np.abs(A - bg).sum(axis=2) > 24)
    # ignore the lower half when a ground plane is there: use the columns/rows that differ from both corners
    ys, xs = np.where(m)
    if len(xs):
        crop = (max(0, xs.min() - 12), max(0, ys.min() - 12), min(a.width, xs.max() + 12), min(a.height, ys.max() + 12))
    else: crop = (0, 0, a.width, a.height)
zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 0
ca, cb = a.crop(crop), b.crop(crop)
A = np.asarray(ca).astype(float); B = np.asarray(cb).astype(float)
d = np.abs(A - B)
print('crop', crop, 'mean abs diff', d.mean().round(2), 'per channel', d.mean(axis=(0, 1)).round(2), 'p50/p90/p99', np.percentile(d.max(axis=2), [50, 90, 99]).round(1),
      'mean ref', A.mean(axis=(0, 1)).round(1), 'mean godot', B.mean(axis=(0, 1)).round(1), 'share of pixels > 12:', (d.max(axis=2) > 12).mean().round(4))
dd = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8))
w, h = ca.size
if not zoom: zoom = min(4.0, 590.0 / w, 900.0 / h)
zw, zh = int(w * zoom), int(h * zoom)
rs = Image.NEAREST if zoom >= 2 else Image.LANCZOS
out = Image.new('RGB', (zw * 3 + 20, zh + 22), (16, 16, 20))
for i, (im, lab) in enumerate([(ca, 'INKBOLT'), (cb, 'INKSHOT (Godot)'), (dd, 'abs diff x4')]):
    out.paste(im.resize((zw, zh), rs), (i * (zw + 10), 22))
    ImageDraw.Draw(out).text((i * (zw + 10) + 4, 5), lab, fill=(255, 220, 120))
out.save(sys.argv[3], quality=92)
