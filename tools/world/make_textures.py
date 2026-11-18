#!/usr/bin/env python3
"""Inkbolt world textures -> game/assets/textures/world (run once; needs Pillow with WebP).

  detail.png   the tiling detail array of surface.js S.loadDetail: assets/tex/detail-a.webp (R albedo, G gloss) and
               detail-n.webp (R, G = normal x, y) interleaved exactly as the game does it in a canvas:
               R = a.r, G = a.g, B = n.r, A = n.g. A vertical strip of 512 x 512 layers; Godot imports it as a
               Texture2DArray (detail.png.import: 1 x 14 slices, mipmaps, lossless, no alpha-border fix).
  decals.webp  dress.js decal atlas (8 x 8 cells), copied unchanged.

    python3 tools/world/make_textures.py [/home/user/inkbolt_/Source]
"""
import os, shutil, sys
from PIL import Image

SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/user/inkbolt_/Source'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/textures/world')
os.makedirs(OUT, exist_ok=True)
a = Image.open(os.path.join(SRC, 'assets/tex/detail-a.webp')).convert('RGB')
n = Image.open(os.path.join(SRC, 'assets/tex/detail-n.webp')).convert('RGB')
assert a.size == n.size and a.size[1] % a.size[0] == 0, a.size
ar, ag, _ = a.split()
nr, ng, _ = n.split()
out = Image.merge('RGBA', (ar, ag, nr, ng))
out.save(os.path.join(OUT, 'detail.png'), optimize=True)
layers = a.size[1] // a.size[0]
print('detail.png', out.size, 'layers', layers)
# decode check of surface.js: each layer's mean albedo and gloss byte within 3 of 128
w = a.size[0]
for l in range(layers):
    box = (0, l * w, w, (l + 1) * w)
    mr = sum(ar.crop(box).getdata()) / (w * w); mg = sum(ag.crop(box).getdata()) / (w * w)
    assert abs(mr - 128) <= 3 and abs(mg - 128) <= 3, (l, mr, mg)
shutil.copyfile(os.path.join(SRC, 'assets/tex/decals.webp'), os.path.join(OUT, 'decals.webp'))
print('decals.webp copied')
