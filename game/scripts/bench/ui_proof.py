#!/usr/bin/env python3
"""UI proof: Inkbolt DOM captures (flat backdrop) against the Godot bench shots of the same screens.
   python3 ui_proof.py <inkbolt dir> <godot dir> <out dir> name[:x,y,w,h[:zoom]] ...
For every name writes <out>/<name>-sbs.jpg (left Inkbolt, right Godot, third panel = difference x4) and prints the
share of pixels that differ by more than 8 / 32 of 255 and the mean difference. With a crop the pair is cut to the
box and enlarged (nearest) so single pixels can be compared."""
import sys, os
from PIL import Image, ImageChops, ImageDraw, ImageFont
ref, gd, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
for spec in sys.argv[4:]:
    parts = spec.split(':'); name = parts[0]
    fa, fb = os.path.join(ref, name + '.png'), os.path.join(gd, name + '.png')
    if not os.path.exists(fa) or not os.path.exists(fb): print(name, 'MISSING', os.path.exists(fa), os.path.exists(fb)); continue
    a = Image.open(fa).convert('RGB'); b = Image.open(fb).convert('RGB')
    if a.size != b.size: print(name, 'size differs', a.size, b.size); b = b.resize(a.size)
    tag = ''
    if len(parts) > 1 and parts[1]:
        x, y, w, h = [int(v) for v in parts[1].split(',')]; a = a.crop((x, y, x + w, y + h)); b = b.crop((x, y, x + w, y + h)); tag = '-%d_%d' % (x, y)
    d = ImageChops.difference(a, b)
    px = list(d.getdata()); n = len(px)
    o8 = sum(1 for p in px if max(p) > 8) / n * 100; o32 = sum(1 for p in px if max(p) > 32) / n * 100; mean = sum(sum(p) for p in px) / (n * 3)
    zoom = float(parts[2]) if len(parts) > 2 else min(1.0, 800.0 / a.width)
    sz = (max(1, int(a.width * zoom)), max(1, int(a.height * zoom)))
    rs = Image.NEAREST if zoom > 1 else Image.LANCZOS
    A, B = a.resize(sz, rs), b.resize(sz, rs)
    D = d.point(lambda v: min(255, v * 4)).resize(sz, rs)
    three = sz[0] * 3 + 8 <= 1600
    W = sz[0] * (3 if three else 2) + (8 if three else 4); Hh = sz[1] * (1 if three else 2) + 22 + (0 if three else 4)
    im = Image.new('RGB', (W, Hh), (16, 16, 20)); dr = ImageDraw.Draw(im)
    im.paste(A, (0, 22)); im.paste(B, (sz[0] + 4, 22))
    if three: im.paste(D, (sz[0] * 2 + 8, 22))
    else: im.paste(D, (0, 22 + sz[1] + 4))
    dr.text((4, 4), 'INKBOLT  ' + name + tag, font=font, fill=(255, 196, 60)); dr.text((sz[0] + 8, 4), 'GODOT   >8: %.2f%%  >32: %.2f%%  mean %.2f' % (o8, o32, mean), font=font, fill=(110, 200, 255))
    f = os.path.join(out, name + tag + '-sbs.jpg'); im.save(f, 'JPEG', quality=93)
    print('%-34s >8: %6.2f%%  >32: %6.2f%%  mean %5.2f   %s' % (name + tag, o8, o32, mean, f))
