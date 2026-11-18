# Builds the proof sheets: each row = Inkbolt | Inkshot (Godot) | abs diff x4, cropped to the subject.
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
R, G, R2, G2 = 'ref/', 'gd/', 'ref2/', 'gd2/'
P = 'proof/'
# A: viewmodel, full pipeline (post), plain and over the mid-grey ground
rows = []
for n in ['vm-rivet', 'vm-pip']:
    bb = bbox(R + n + '-raw.png')
    rows.append(row(R + n + '.png', G + n + '.png', bb, n + ' (post, plain background)'))
    rows.append(row(R + n + '-ground.png', G + n + '-ground.png', (0, 0, 1280, 720), n + ' over mid-grey ground (post, full frame)'))
sheet(rows, P + 'A_viewmodel_rivet_pip.jpg')
# B: detail zooms (raw material output): gun texture, glove, sleeve, outline
rows = [row(R + 'vm-rivet-raw.png', G + 'vm-rivet-raw.png', (900, 470, 1100, 620), 'rivet receiver / rail (raw x3)'),
        row(R + 'vm-rivet-raw.png', G + 'vm-rivet-raw.png', (620, 520, 860, 720), 'glove, sleeve, wrist screen (raw)'),
        row(R + 'vm-pip-raw.png', G + 'vm-pip-raw.png', (800, 430, 1040, 640), 'pip slide / glove (raw)'),
        row(R + 'vm-rivet-ads.png', G + 'vm-rivet-ads.png', bbox(R + 'vm-rivet-ads-raw.png'), 'rivet aimed (post)')]
sheet(rows, P + 'B_viewmodel_detail.jpg')
# C: rarity tiers
rows = [row(R + n + '.png', G + n + '.png', bbox(R + n + '-raw.png'), n + ' (post)') for n in ['vm-rivet-green', 'vm-rivet-blue', 'vm-rivet-purple', 'vm-rivet-orange', 'vm-pip-purple', 'vm-pip-orange']]
sheet(rows, P + 'C_rarity_tiers.jpg')
rows = [row(R + n + '.png', G + n + '.png', bbox(R + n + '-raw.png'), n + ' (post)') for n in ['vm-handcannon', 'vm-triplet-orange', 'vm-hornet-orange', 'vm-whisk-orange', 'vm-needle-orange', 'vm-railspike-orange']]
sheet(rows, P + 'C2_legendary_finishes.jpg')
# D: troopers (raw: the post frame of an animated trooper was captured one animation frame earlier)
rows = [row(R2 + 'actor-' + n + '-raw.png', G2 + 'actor-' + n + '-raw.png', bbox(R2 + 'actor-' + n + '-raw.png'), n + ' (raw)', 380) for n in ['soldier', 'soldier-front', 'grenadier', 'rocketeer', 'mech']]
sheet(rows, P + 'D_troopers.jpg', 2600)
rows = [row(R2 + 'actor-soldier-ground.png', G2 + 'actor-soldier-ground.png', (360, 180, 920, 620), 'soldier over mid-grey ground (post)'),
        row(R2 + 'actor-gunner-ground.png', G2 + 'actor-gunner-ground.png', (360, 100, 920, 540), 'gunner over mid-grey ground (post)')]
sheet(rows, P + 'D2_actors_ground.jpg')
# E: robots, full pipeline
for i, names in enumerate([['crawler', 'gunner', 'bomber', 'drone'], ['blader', 'hawk', 'jet', 'gunner-front']]):
    rows = [row(R2 + 'actor-' + n + '.png', G2 + 'actor-' + n + '.png', bbox(R2 + 'actor-' + n + '-raw.png', 30), n + ' (post)', 420) for n in names]
    sheet(rows, P + 'E%d_robots.jpg' % (i + 1), 2600)
