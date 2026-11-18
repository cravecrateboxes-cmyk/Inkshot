#!/usr/bin/env python3
"""Effect bench proof: joins the Inkbolt frames (fx_ref.js) and the Godot frames (fx_bench.gd) of every scene into
one side-by-side sheet (left Inkbolt, middle Godot, right abs difference x4; one row per sampled frame) and compares
the dumped instance data (cards, puffs, particles, gems, words) number by number.
    python3 fx_proof.py <inkbolt dir>[,<inkbolt dir2>] <godot dir> <out dir>
Writes <out>/<scene>.jpg and <out>/numbers.txt (also printed)."""
import sys, os, json, glob
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, 'fx_scenes.json')))
# crop (x, y, w, h) in 1280 x 720 pixels per scene; default: the whole frame
CROPS = {
    'explode_1': (160, 150, 960, 330), 'explode_2': (160, 150, 960, 330), 'explode_3': (160, 150, 960, 330), 'explode_4': (100, 120, 1080, 372),
    'explode_5': (100, 130, 1080, 372), 'explode_L9': (140, 90, 1000, 400), 'death_1': (180, 80, 920, 400),
    'impact_look_a': (240, 150, 800, 300), 'impact_look_b': (240, 150, 800, 300), 'impact_fx': (200, 230, 880, 400), 'hits': (160, 150, 960, 300),
    'tracers': (240, 240, 800, 280), 'arcs': (140, 200, 1000, 330), 'status': (300, 240, 680, 290), 'dmgnum': (300, 150, 680, 180),
    'gate_shatter': (150, 130, 980, 380), 'shatter_2': (150, 130, 980, 380), 'dustline_zone': (120, 60, 1040, 420), 'fireworks': (0, 0, 1280, 620),
    'words_1': (120, 80, 1040, 420), 'words_2': (120, 80, 1040, 420), 'canister': (200, 160, 880, 340), 'gems': (300, 170, 680, 460),
    'drops_gear': (140, 60, 1000, 440), 'wdrops_1': (140, 0, 1000, 480), 'wdrops_2': (140, 0, 1000, 480), 'skill_pool': (200, 300, 880, 360),
    'skill_coat_chain': (240, 130, 800, 360), 'onfire': (560, 300, 420, 240), 'muzzle_classes': (150, 250, 980, 230), 'muzzle_tier': (150, 250, 980, 230),
}
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
except Exception:
    FONT = ImageFont.load_default()


def find(dirs, name):
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def sheet(sc, ib_dirs, gd_dir, out):
    W = 520
    rows, stats = [], []
    for f in sc['frames']:
        fn = '%s_%03d.png' % (sc['name'], f)
        a, b = find(ib_dirs, fn), os.path.join(gd_dir, fn)
        if not a or not os.path.exists(b):
            continue
        A, B = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
        if B.size != A.size:
            B = B.resize(A.size, Image.LANCZOS)
        c = CROPS.get(sc['name'])
        if c:
            box = (c[0], c[1], c[0] + c[2], c[1] + c[3])
            A, B = A.crop(box), B.crop(box)
        D = ImageChops.difference(A, B)
        h = D.convert('L').histogram()
        n = A.width * A.height
        mean = sum(i * v for i, v in enumerate(h)) / n
        over = sum(h[9:]) / n * 100.0
        stats.append((f, mean, over))
        D = D.point(lambda v: min(255, v * 4))
        H = round(A.height * W / A.width)
        rows.append((f, [im.resize((W, H), Image.LANCZOS) for im in (A, B, D)], mean, over))
    if not rows:
        return None
    H = rows[0][1][0].height
    top = 42
    img = Image.new('RGB', (W * 3 + 8, top + (H + 20) * len(rows)), (18, 18, 20))
    d = ImageDraw.Draw(img)
    d.text((6, 4), '%s: %s' % (sc['name'], sc.get('labels', '')[:150]), font=FONT, fill=(255, 220, 120))
    for i, t in enumerate(('INKBOLT (three.js)', 'INKSHOT (Godot)', 'abs difference x4')):
        d.text((6 + i * (W + 4), 23), t, font=FONT, fill=(235, 235, 235))
    y = top
    for f, ims, mean, over in rows:
        for i, im in enumerate(ims):
            img.paste(im, (i * (W + 4), y))
        d.text((6, y + H + 2), 'frame %d (%.3f s)   mean abs diff %.2f / 255, %.1f %% of pixels differ by more than 8' % (f, f / 60.0, mean, over), font=FONT, fill=(200, 200, 200))
        y += H + 20
    p = os.path.join(out, sc['name'] + '.jpg')
    img.save(p, 'JPEG', quality=90)
    return stats


def nonzero(m, i):
    return any(abs(v) > 1e-9 for v in m[i * 16:i * 16 + 12])


def cmp_batch(a, b, extra=()):
    """returns (live instances a, live b, max abs matrix diff, max abs extra diff, mismatched slots)"""
    na, nb = a.get('n', 0), b.get('n', 0)
    la = [i for i in range(na) if nonzero(a['m'], i)]
    lb = [i for i in range(nb) if nonzero(b['m'], i)]
    both = sorted(set(la) & set(lb))
    dm = 0.0
    de = 0.0
    for i in both:
        for k in range(15):
            dm = max(dm, abs(a['m'][i * 16 + k] - b['m'][i * 16 + k]))
        for key, size in extra:
            if key in a and key in b and len(a[key]) >= (i + 1) * size and len(b[key]) >= (i + 1) * size:
                for k in range(size):
                    de = max(de, abs(a[key][i * size + k] - b[key][i * size + k]))
    return len(la), len(lb), dm, de, len(set(la) ^ set(lb))


def cmp_free(a, b):
    """particles / gems: the ring cursor of the pool depends on what ran before, so instances are paired by position"""
    def live(x):
        return [x['m'][i * 16:i * 16 + 16] for i in range(x.get('n', 0)) if nonzero(x['m'], i)]
    la, lb = live(a), live(b)
    rest = list(lb)
    dm = 0.0
    for m in la:
        if not rest:
            break
        j = min(range(len(rest)), key=lambda k: sum((m[12 + q] - rest[k][12 + q]) ** 2 for q in range(3)))
        dm = max(dm, max(abs(m[k] - rest[j][k]) for k in range(15)))
        rest.pop(j)
    return len(la), len(lb), dm


def numbers(sc, ib_dirs, gd_dir, lines):
    a, b = find(ib_dirs, sc['name'] + '.json'), os.path.join(gd_dir, sc['name'] + '.json')
    if not a or not os.path.exists(b):
        return
    A, B = json.load(open(a)), json.load(open(b))
    sa, sb = A['start'], B['start']
    lines.append('%s' % sc['name'])
    lines.append('  start   trauma %.4f / %.4f   hitstop %.4f / %.4f   cards %s / %s  puffs %s / %s  debris %s / %s  words %s / %s  events %s / %s' % (
        sa['trauma'], sb['trauma'], sa['hitstop'], sb['hitstop'], sa['stats']['cards'], sb['stats']['cards'], sa['stats']['puffs'], sb['stats']['puffs'],
        sa['stats']['debris'], sb['stats']['debris'], sa['stats']['words'], sb['stats']['words'], sa['stats']['events'], sb['stats']['events']))
    # flash light slots that are lit (intensity > 0); a dead slot keeps whatever the scene before left in it
    def lit(s0):
        return sorted([tuple(round(v, 4) for v in p + c) for p, c in zip(s0['flashP'], s0['flashC']) if c[3] > 0])
    fa0, fb0 = lit(sa), lit(sb)
    fl = max([abs(x - y) for p, q in zip(fa0, fb0) for x, y in zip(p, q)] + [0.0]) if len(fa0) == len(fb0) else 999.0
    lines.append('  flash lights lit %d / %d, max abs diff %.5f   dust colour %06X / %06X  wall colour %06X / %06X' % (len(fa0), len(fb0), fl, sa['dust'], int(sb['dust']), sa['wall'], int(sb['wall'])))
    for f in sc['frames']:
        fa, fb = A['frames'].get(str(f)), B['frames'].get(str(f))
        if not fa or not fb:
            continue
        out = '  f%-4d' % f
        for key in ('parts', 'gems'):
            la, lb, dm = cmp_free(fa[key], fb[key])
            if la or lb:
                out += ' %s %d/%d d=%.4f |' % (key, la, lb, dm)
        for key, extra in (('cards', (('c', 3), ('a', 1), ('r', 4))), ('puffs', (('c', 3), ('p', 3))), ('words', (('a', 1),))):
            la, lb, dm, de, mis = cmp_batch(fa[key], fb[key], extra)
            if la or lb:
                out += ' %s %d/%d d=%.4f%s%s |' % (key, la, lb, dm, (' x=%.4f' % de) if extra else '', (' MISMATCH %d' % mis) if mis else '')
        out += ' trauma %.3f/%.3f' % (fa['trauma'], fb['trauma'])
        if fa.get('numbers') or fb.get('numbers'):
            out += ' numbers %s / %s' % (','.join(n['text'] for n in fa['numbers']), ','.join(n['text'] for n in fb['numbers']))
        lines.append(out)


def main():
    ib_dirs, gd_dir, out = sys.argv[1].split(','), sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    lines = ['instance data, Inkbolt / Godot per sampled frame: live instances, d = max abs difference of the instance matrices (metres),',
             'x = max abs difference of colours / alpha / atlas rect / puff params, MISMATCH = pool slots live on one side only', '']
    pix = []
    for sc in SPEC['scenes']:
        st = sheet(sc, ib_dirs, gd_dir, out)
        if st:
            pix.append('%-18s ' % sc['name'] + '  '.join('f%d %.2f (%.1f%%)' % s for s in st))
        numbers(sc, ib_dirs, gd_dir, lines)
    lines += ['', 'pixels: mean abs difference / 255 over the cropped frame (and % of pixels off by more than 8)'] + pix
    open(os.path.join(out, 'numbers.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
