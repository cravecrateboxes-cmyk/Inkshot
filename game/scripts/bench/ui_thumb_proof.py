#!/usr/bin/env python3
"""Item pictures: Inkbolt (IB.Thumbs PNGs) against the Godot port (InkThumbs), pair by pair.
   python3 ui_thumb_proof.py <inkbolt thumbs dir> <godot thumbs dir> <out dir>
Writes sheets (left of each pair = Inkbolt, right = Godot, on the field kit's panel blue) and prints per-picture
size and colour differences."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageChops
ref, gd, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
idx = json.load(open(os.path.join(ref, 'index.json')))
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
BG = (24, 44, 78)
rows = []
for it in idx:
    a = Image.open(os.path.join(ref, it['file'])).convert('RGBA')
    p = os.path.join(gd, it['file'])
    if not os.path.exists(p):
        rows.append((it['id'], a, None, None)); continue
    b = Image.open(p).convert('RGBA')
    st = {'size_ref': a.size, 'size_gd': b.size}
    if a.size == b.size:
        fa = Image.new('RGB', a.size, BG); fa.paste(a, (0, 0), a)
        fb = Image.new('RGB', b.size, BG); fb.paste(b, (0, 0), b)
        d = ImageChops.difference(fa, fb); px = list(d.getdata())
        st['mean'] = sum(sum(p) for p in px) / (len(px) * 3)
        st['over8'] = sum(1 for p in px if max(p) > 8) / len(px)
        da = ImageChops.difference(a.split()[3], b.split()[3]); pa = list(da.getdata())
        st['alpha_over8'] = sum(1 for v in pa if v > 8) / len(pa)
    rows.append((it['id'], a, b, st))
def sheet(items, name, cols=3, cw=250, ch=150):
    n = len(items); r = (n + cols - 1) // cols
    im = Image.new('RGB', (cols * cw * 2, r * ch), BG); dr = ImageDraw.Draw(im)
    for i, (id_, a, b, st) in enumerate(items):
        x = (i % cols) * cw * 2; y = (i // cols) * ch
        for j, t in enumerate((a, b)):
            if t is None: continue
            t = t.copy(); t.thumbnail((cw - 16, ch - 34), Image.LANCZOS)
            im.paste(t, (x + j * cw + (cw - t.width) // 2, y + (ch - 22 - t.height) // 2), t)
        lab = id_ + ('' if not st else '  %dx%d | %dx%d' % (st['size_ref'] + st['size_gd']) + ('  d=%.1f' % st['mean'] if 'mean' in st else ''))
        dr.text((x + 6, y + ch - 19), lab, font=font, fill=(235, 240, 250))
        dr.line((x + cw * 2 - 1, y, x + cw * 2 - 1, y + ch), fill=(60, 90, 140))
    im.save(os.path.join(out, name), 'JPEG', quality=92)
guns = [r for r in rows if r[0].split('@')[0] == r[0] and not r[0].startswith(('shield', 'grip', 'scope', 'acid', 'shock', 'blast', 'void', 'mag', 'armor'))]
gear = [r for r in rows if r[0].split('.')[0] in ('shield', 'grip', 'scope', 'acid', 'shock', 'blast', 'void', 'mag', 'armor')]
tiers = [r for r in rows if '@' in r[0]]
sheet(guns, 'thumbs-guns-sbs.jpg'); sheet(gear, 'thumbs-gear-sbs.jpg')
for k in range(0, len(tiers), 24): sheet(tiers[k:k + 24], 'thumbs-tiers-sbs-%d.jpg' % (k // 24), cols=4, cw=200, ch=120)
same = [r for r in rows if r[3] and 'mean' in r[3]]
diff = [r for r in rows if r[3] and 'mean' not in r[3]]
miss = [r[0] for r in rows if r[2] is None]
print('pictures', len(rows), 'same size', len(same), 'different size', len(diff), 'missing', len(miss), miss)
if same:
    print('mean abs colour difference over blue (0..255): avg %.2f  worst %.2f (%s)' % (sum(r[3]['mean'] for r in same) / len(same), max(r[3]['mean'] for r in same), max(same, key=lambda r: r[3]['mean'])[0]))
    print('pixels differing by more than 8/255: avg %.2f%%  worst %.2f%%' % (100 * sum(r[3]['over8'] for r in same) / len(same), 100 * max(r[3]['over8'] for r in same)))
    print('silhouette (alpha) pixels differing by more than 8/255: avg %.2f%% worst %.2f%% (%s)' % (100 * sum(r[3]['alpha_over8'] for r in same) / len(same), 100 * max(r[3]['alpha_over8'] for r in same), max(same, key=lambda r: r[3]['alpha_over8'])[0]))
for r in diff: print('  size differs', r[0], r[3]['size_ref'], r[3]['size_gd'])
