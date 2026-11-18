#!/usr/bin/env python3
"""Proof sheets for the ENEMIES port (left / top = Inkbolt, right / bottom = Inkshot).

    python3 game/scripts/bench/enemies_proof.py <ref dir> <godot dir> <out dir> [library dir]

<ref dir>     enemies_ref.js output (enemies_ref.json + frames/*.png): the running Inkbolt, one robot on the stub world
<godot dir>   enemies_bench --out output (frames/*.png, same names, same cameras; frames/<type>-close-*.png with --turnaround)
library dir   reference/shots/enemies (default: the repository's)
Writes <run>-strip.jpg (the motion frames of every live run: Inkbolt row over Inkshot row, frame / time / AI state under
each), <type>-portraits.jpg (front + three-quarter at 6 m: library | Inkshot | diff x4) and <type>-turnaround.jpg (the
library's 2.8 m turnaround over the same three views from Inkshot).
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MAXW = 1600
TURN_CROP = (380, 40, 520, 640)


def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def rows(title, top, bottom, captions, out, row_names=('INKBOLT', 'INKSHOT')):
    n = len(top)
    cw = min(300, (MAXW - 120) // max(1, n))
    ch = int(cw * top[0].height / top[0].width)
    W = 110 + n * (cw + 6)
    H = 40 + 2 * (ch + 26) + 10
    sheet = Image.new('RGB', (W, H), (18, 18, 20))
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), title, fill=(235, 235, 235), font=font(18))
    for ri, (row, nm, col) in enumerate(((top, row_names[0], (255, 196, 64)), (bottom, row_names[1], (96, 208, 255)))):
        y = 40 + ri * (ch + 26)
        d.text((10, y + ch // 2 - 8), nm, fill=col, font=font(15))
        for i, im in enumerate(row):
            x = 110 + i * (cw + 6)
            if im is not None:
                sheet.paste(im.convert('RGB').resize((cw, ch), Image.LANCZOS), (x, y))
            else:
                d.rectangle((x, y, x + cw, y + ch), outline=(120, 40, 40))
                d.text((x + 8, y + 8), 'missing', fill=(255, 120, 120), font=font(14))
            if ri == 1:
                d.text((x + 2, y + ch + 4), captions[i], fill=(200, 200, 200), font=font(12))
    sheet.save(out, quality=90)


def load(p):
    return Image.open(p) if os.path.exists(p) else None


def main():
    ref_dir, gd_dir, out_dir = sys.argv[1:4]
    lib = sys.argv[4] if len(sys.argv) > 4 else os.path.join(REPO, 'reference', 'shots', 'enemies')
    os.makedirs(out_dir, exist_ok=True)
    ref = json.load(open(os.path.join(ref_dir, 'enemies_ref.json')))
    types = []
    for run in ref['runs']:
        spec, shots = run['spec'], run.get('shots', [])
        if spec['type'] not in types:
            types.append(spec['type'])
        if spec.get('pose') or not shots:
            continue
        top = [load(os.path.join(ref_dir, 'frames', s['file'])) for s in shots]
        bot = [load(os.path.join(gd_dir, 'frames', s['file'])) for s in shots]
        caps = ['f%d %.2fs %s' % (s['frame'], s['frame'] / 60.0, s['label']) for s in shots]
        rows('%s: live AI, same seed, same frames, same camera (stub world, mountains backdrop)' % spec['name'], top, bot, caps,
             os.path.join(out_dir, spec['name'] + '-strip.jpg'))
    sbs = os.path.join(REPO, 'tools', 'sbs.py')
    for t in types:
        pairs, titles = [], []
        for v in ('front', '34'):
            a = os.path.join(lib, '%s-%s.jpg' % (t, v))
            b = os.path.join(gd_dir, 'frames', '%s-%s-f4.png' % (t, v))
            if os.path.exists(a) and os.path.exists(b):
                pairs += [a, b]; titles.append('%s %s (6 m, review pose)' % (t, v))
        if pairs:
            subprocess.run([sys.executable, sbs, '--grid', os.path.join(out_dir, t + '-portraits.jpg')] + pairs +
                           ['--titles', '|'.join(titles), '--crop', '0.2,0.05,0.6,0.9', '--width', str(MAXW)], check=False)
        views = [load(os.path.join(gd_dir, 'frames', '%s-close-%s.png' % (t, v))) for v in ('front', '34', 'back')]
        libt = load(os.path.join(lib, t + '-turnaround.jpg'))
        if libt is not None and all(v is not None for v in views):
            x, y, w, h = TURN_CROP
            crops = [v.crop((x, y, x + w, y + h)) for v in views]
            g = Image.new('RGB', (w * 3, h), (18, 18, 20))
            for i, c in enumerate(crops):
                g.paste(c.convert('RGB'), (i * w, 0))
            sc = libt.width / g.width
            g = g.resize((libt.width, int(g.height * sc)), Image.LANCZOS)
            W = min(MAXW, libt.width)
            k = W / libt.width
            a2 = libt.resize((W, int(libt.height * k)), Image.LANCZOS)
            b2 = g.resize((W, int(g.height * k)), Image.LANCZOS)
            sheet = Image.new('RGB', (W, a2.height + b2.height + 60), (18, 18, 20))
            d = ImageDraw.Draw(sheet)
            d.text((8, 4), 'INKBOLT (library %s-turnaround.jpg)' % t, fill=(255, 196, 64), font=font(16))
            sheet.paste(a2, (0, 26))
            d.text((8, a2.height + 32), 'INKSHOT (same three 2.8 m views, same crop)', fill=(96, 208, 255), font=font(16))
            sheet.paste(b2, (0, a2.height + 56))
            sheet.save(os.path.join(out_dir, t + '-turnaround.jpg'), quality=90)
    print('enemies_proof: wrote', out_dir)


if __name__ == '__main__':
    main()
