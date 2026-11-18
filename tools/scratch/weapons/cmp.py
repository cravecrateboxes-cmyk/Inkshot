#!/usr/bin/env python3
# Compare Inkbolt reference frames with the Godot bench frames: mean absolute pixel difference (0..255 scale),
# overall and inside the viewmodel (pixels that differ from the flat background in either image), side-by-sides.
#   python3 cmp.py <ref dir> <godot dir> <out dir> [names...]
import sys, os, json
from PIL import Image, ImageChops, ImageDraw
import numpy as np
ref, gd, out = sys.argv[1:4]
names = sys.argv[4:] or sorted(f[:-4] for f in os.listdir(gd) if f.endswith('.png'))
os.makedirs(out, exist_ok=True)
rows = []
for n in names:
    pa, pb = os.path.join(ref, n + '.png'), os.path.join(gd, n + '.png')
    if not (os.path.exists(pa) and os.path.exists(pb)): continue
    a = Image.open(pa).convert('RGB'); b = Image.open(pb).convert('RGB')
    if a.size != b.size: b = b.resize(a.size)
    A = np.asarray(a).astype(np.int16); B = np.asarray(b).astype(np.int16)
    d = np.abs(A - B)
    # the background is one flat colour under the vignette, which is symmetric left / right and top / bottom, and the
    # viewmodel never reaches the top-left quarter: mirror that quarter to get each image's own background
    def bg(X):
        H, W = X.shape[:2]; q = X[:H // 2, :W // 2]
        top = np.concatenate([q, q[:, ::-1]], axis=1); return np.concatenate([top, top[::-1]], axis=0)
    mA = (np.abs(A - bg(A)).max(axis=2) > 5); mB = (np.abs(B - bg(B)).max(axis=2) > 5)
    m = mA | mB
    inter = (mA & mB).sum(); union = m.sum()
    mad = d.mean(); mad_vm = d[m].mean() if union else 0.0
    rows.append((n, mad, mad_vm, inter / union if union else 1.0, int(union)))
    diff = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8))
    W, H = a.size; s = 0.55; w, h = int(W * s), int(H * s)
    sheet = Image.new('RGB', (w * 3 + 8, h + 22), (20, 18, 28))
    for i, im in enumerate((a, b, diff)): sheet.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 4), 22))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 5), 'INKBOLT  ' + n, fill=(255, 253, 247)); dr.text((w + 10, 5), 'GODOT', fill=(255, 253, 247))
    dr.text((2 * w + 14, 5), 'abs diff x4   mean %.2f / viewmodel %.2f   silhouette IoU %.3f' % (mad, mad_vm, rows[-1][3]), fill=(255, 178, 30))
    sheet.save(os.path.join(out, n + '.jpg'), quality=90)
with open(os.path.join(out, '_report.txt'), 'w') as f:
    f.write('%-34s %8s %10s %8s\n' % ('frame', 'mean', 'viewmodel', 'IoU'))
    for r in rows: f.write('%-34s %8.3f %10.3f %8.4f\n' % r[:4])
    if rows: f.write('%-34s %8.3f %10.3f %8.4f\n' % ('AVERAGE (%d frames)' % len(rows), sum(r[1] for r in rows) / len(rows), sum(r[2] for r in rows) / len(rows), sum(r[3] for r in rows) / len(rows)))
print(open(os.path.join(out, '_report.txt')).read())
