#!/usr/bin/env python3
# numeric comparison of the 12 pairs: mean abs difference per channel (0..255), mean colour of both, and a diff x4 sheet
import json, sys, os
from PIL import Image, ImageChops, ImageStat
d = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else None
shots = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/shots.json'))
tot = 0; n = 0
for s in shots:
    g = f"{d}/{s['plan']}-{s['name']}.png"
    if not os.path.exists(g): continue
    a = Image.open(s['ref']).convert('RGB'); b = Image.open(g).convert('RGB').resize(a.size)
    df = ImageChops.difference(a, b)
    m = ImageStat.Stat(df).mean; ma = ImageStat.Stat(a).mean; mb = ImageStat.Stat(b).mean
    print(f"{s['plan']:12s} {s['name']:8s} mean|diff| {sum(m)/3:5.2f}   ref mean {ma[0]:5.1f} {ma[1]:5.1f} {ma[2]:5.1f}   godot {mb[0]:5.1f} {mb[1]:5.1f} {mb[2]:5.1f}   delta {mb[0]-ma[0]:+5.1f} {mb[1]-ma[1]:+5.1f} {mb[2]-ma[2]:+5.1f}")
    tot += sum(m) / 3; n += 1
    if out:
        os.makedirs(out, exist_ok=True)
        df.point(lambda v: min(255, v * 4)).save(f"{out}/{s['plan']}-{s['name']}-diff.jpg", quality=88)
print('average', round(tot / max(n, 1), 2))
