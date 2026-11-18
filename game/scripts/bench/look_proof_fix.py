# Proof sheets of the look fixes (same-moment reference set made by look_ref.js): each row = Inkbolt | Inkshot (Godot) |
# abs diff x4, cropped to the subject.   python3 look_proof_fix.py <ref dir> <godot dir> <out dir> [rest]
import sys, numpy as np
from PIL import Image, ImageDraw
def bbox(raw_path, pad=14, ground=False):
    A = np.asarray(Image.open(raw_path).convert('RGB')).astype(int)
    m = np.abs(A - A[2, 2]).sum(axis=2) > 24
    if ground:   # ignore the ground plane: use rows above the horizon and columns from the subject there
        gm = np.abs(A - A[-3, 3]).sum(axis=2) > 24
        m = m & gm
    ys, xs = np.where(m)
    return (max(0, xs.min() - pad), max(0, ys.min() - pad), min(A.shape[1], xs.max() + pad), min(A.shape[0], ys.max() + pad))
def row(ref, gd, crop, label, width=560):
    a = Image.open(ref).convert('RGB').crop(crop); b = Image.open(gd).convert('RGB').crop(crop)
    A = np.asarray(a).astype(float); B = np.asarray(b).astype(float); d = np.abs(A - B)
    stats = 'mean abs diff %.2f / 255, mean colour Inkbolt (%d,%d,%d) Godot (%d,%d,%d)' % ((d.mean(),) + tuple(A.mean(axis=(0, 1)).round()) + tuple(B.mean(axis=(0, 1)).round()))
    dd = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8))
    z = width / a.width; h = int(a.height * z); rs = Image.NEAREST if z >= 2 else Image.LANCZOS
    out = Image.new('RGB', (width * 3 + 20, h + 20), (16, 16, 20))
    dr = ImageDraw.Draw(out)
    for i, (im, lab) in enumerate([(a, 'INKBOLT  ' + label), (b, 'INKSHOT (Godot)   ' + stats), (dd, 'abs diff x4')]):
        out.paste(im.resize((width, h), rs), (i * (width + 10), 20)); dr.text((i * (width + 10) + 4, 4), lab, fill=(255, 220, 120))
    print(label, '|', stats)
    return out
def sheet(rows, path, maxh=2200):
    w = max(r.width for r in rows); h = sum(r.height for r in rows)
    o = Image.new('RGB', (w, h), (16, 16, 20)); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height
    if o.height > maxh: o = o.resize((int(o.width * maxh / o.height), maxh), Image.LANCZOS)
    if o.width > 1700: o = o.resize((1700, int(o.height * 1700 / o.width)), Image.LANCZOS)
    o.save(path, quality=90); print('->', path, o.size)
import os
R, G, P = [a.rstrip('/') + '/' for a in sys.argv[1:4]]
os.makedirs(P, exist_ok=True)
def post(n, label=None, width=560, pad=14): return row(R + n + '.png', G + n + '.png', bbox(R + n + '-raw.png', pad), label or n + ' (post)', width)
if len(sys.argv) > 4 and sys.argv[4] == 'rest':   # the second capture set: the other robots and rarity tiers
    sheet([post('actor-' + n, n + ' (post)', 420, 30) for n in ['crawler', 'bomber', 'drone', 'blader', 'hawk']], P + 'F6_robots_rest_post.jpg', 2600)
    sheet([post(n) for n in ['vm-rivet-green', 'vm-rivet-blue', 'vm-rivet-purple', 'vm-rivet-orange', 'vm-handcannon', 'vm-triplet-orange', 'vm-rivet-ads']], P + 'F7_tiers_post.jpg', 2600)
    sys.exit(0)
sheet([post(n) for n in ['vm-hornet-orange', 'vm-whisk-orange', 'vm-needle-orange', 'vm-railspike-orange']], P + 'F1_legendary_finishes.jpg')
sheet([row(R + 'vm-hornet-orange-raw.png', G + 'vm-hornet-orange-raw.png', (700, 420, 1060, 640), 'hornet molten veins (raw, x1.5)'),
       row(R + 'vm-pip-purple-raw.png', G + 'vm-pip-purple-raw.png', (800, 430, 1040, 600), 'pip purple camo (raw, x2.3)'),
       row(R + 'vm-needle-orange-raw.png', G + 'vm-needle-orange-raw.png', (900, 480, 1280, 720), 'needle damascus + shimmer (raw)')], P + 'F1b_pattern_zoom.jpg')
sheet([row(R + 'vm-pip-orange.png', G + 'vm-pip-orange.png', (700, 380, 1220, 720), 'pearl pip: bloom halo into the scene (post)', 560),
       post('vm-pip-purple'), post('vm-pip'), post('vm-rivet')], P + 'F2_pip_halo_and_base.jpg')
sheet([post('actor-' + n, n + ' (post, same moment as the dump)', 380) for n in ['soldier', 'soldier-front', 'grenadier', 'rocketeer', 'mech']], P + 'F3_troopers_post.jpg', 2600)
sheet([post('actor-' + n, n + ' (post)', 420, 30) for n in ['gunner', 'gunner-front', 'jet']], P + 'F4_robots_post.jpg', 2600)
sheet([post('actor-gunner-' + n, 'gunner ' + n + ' (post)', 420, 30) for n in ['flash', 'rogue', 'wet', 'inked']], P + 'F4b_robot_states_post.jpg', 2600)
sheet([row(R + 'actor-gunner.png', G + 'actor-gunner.png', (560, 180, 700, 290), 'gunner head: ink line weight (post, x4)'),
       row(R + 'actor-soldier.png', G + 'actor-soldier.png', (590, 190, 730, 300), 'soldier head: ink line weight (post, x4)'),
       row(R + 'actor-gunner-ground.png', G + 'actor-gunner-ground.png', (360, 100, 920, 540), 'gunner over mid-grey ground (post)')], P + 'F5_edges.jpg', 2600)
