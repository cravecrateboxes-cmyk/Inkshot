#!/usr/bin/env python3
# contact sheets: every pair cropped to the viewmodel area, Inkbolt above Godot
import sys, os
from PIL import Image, ImageDraw
ref, gd, out = 'ref', 'gd', 'proof'
CROP = (430, 150, 1280, 720)
def cell(n, w=340):
    a = Image.open(os.path.join(ref, n + '.png')).convert('RGB').crop(CROP); b = Image.open(os.path.join(gd, n + '.png')).convert('RGB').crop(CROP)
    h = int(w * a.height / a.width)
    c = Image.new('RGB', (w, h * 2 + 16), (20, 18, 28)); c.paste(a.resize((w, h), Image.LANCZOS), (0, 16)); c.paste(b.resize((w, h), Image.LANCZOS), (0, 16 + h))
    d = ImageDraw.Draw(c); d.text((3, 2), n + '   (top Inkbolt, bottom Godot)', fill=(255, 253, 247)); return c
def sheet(names, cols, name):
    names = [n for n in names if os.path.exists(os.path.join(gd, n + '.png')) and os.path.exists(os.path.join(ref, n + '.png'))]
    cells = [cell(n) for n in names]; w, h = cells[0].size; rows = (len(cells) + cols - 1) // cols
    s = Image.new('RGB', (cols * (w + 4), rows * (h + 4)), (20, 18, 28))
    for i, c in enumerate(cells): s.paste(c, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    s.save(os.path.join(out, name), quality=88); print(name, s.size, len(cells))
GUNS = ['pip', 'handcannon', 'twintap', 'buzz', 'whisk', 'hornet', 'rivet', 'triplet', 'longtom', 'brick', 'needle', 'scrapper', 'vanguard', 'thunder', 'railspike', 'hothead', 'murmur', 'dagger', 'nunchucks', 'katana', 'eaxe']
sheet([g + '-idle' for g in GUNS[:12]], 4, '_sheet_idle_a.jpg')
sheet([g + '-idle' for g in GUNS[12:]], 4, '_sheet_idle_b.jpg')
for g in ['pip', 'buzz', 'rivet', 'scrapper', 'needle', 'hothead']:
    sheet([g + s for s in ['-sprint25-sprint', '-reload25', '-reload53', '-reload80', '-idle-ads', '-fire-f1', '-fire-f3', '-fire-f8']], 4, '_sheet_actions_%s.jpg' % g)
sheet(['katana-strike20', 'katana-strike42', 'katana-strike60', 'katana-strike242', 'katana-strike342', 'katana-swing-f8', 'katana-swing-f17', 'dagger-strike42', 'nunchucks-strike42', 'eaxe-strike42', 'pip-throw40-held', 'scrapper-reload45-held'], 4, '_sheet_melee_held.jpg')
sheet(['gear-rivet', 'gear-pip', 'gear-buzz', 'gear-needle', 'gear-pip-ads', 'gear-buzz-ads', 'rivet-idle-orange', 'rivet-draw50', 'rivet-holster50', 'rivet-slide30-slide', 'pip-slide30-slide', 'hothead-slide30-slide'], 4, '_sheet_gear_misc.jpg')
