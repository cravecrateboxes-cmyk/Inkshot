#!/usr/bin/env python3
# side-by-side sheets: left Inkbolt reference, right Godot; one sheet per map (4 rows) + singles
import json, sys, os, subprocess
from PIL import Image
d = sys.argv[1]; out = sys.argv[2]
os.makedirs(out, exist_ok=True)
shots = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/shots.json'))
only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
by = {}
for s in shots:
    g = f"{d}/{s['plan']}-{s['name']}.png"
    if not os.path.exists(g): continue
    if only and s['plan'] not in only: continue
    by.setdefault(s['plan'], []).append((s['ref'], g, s['name']))
for plan, rows in by.items():
    W, H = 800, 450
    im = Image.new('RGB', (W * 2, H * len(rows)))
    for i, (a, b, n) in enumerate(rows):
        im.paste(Image.open(a).convert('RGB').resize((W, H), Image.LANCZOS), (0, i * H))
        im.paste(Image.open(b).convert('RGB').resize((W, H), Image.LANCZOS), (W, i * H))
        s = Image.new('RGB', (2560, 720)); s.paste(Image.open(a).convert('RGB'), (0, 0)); s.paste(Image.open(b).convert('RGB').resize((1280, 720)), (1280, 0))
        s.save(f"{out}/{plan}-{n}.jpg", quality=92)
    im.save(f"{out}/{plan}.jpg", quality=88)
    print(f"{out}/{plan}.jpg")
