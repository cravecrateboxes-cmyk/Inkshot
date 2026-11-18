#!/usr/bin/env python3
"""The reference camera spots of the maps (reference/shots/manifest.json, category "maps", kind "clean spot") as a
shot list for the map bench, and a numeric comparison of the bench's pictures with the reference pictures.

    python3 tools/world/ref_shots.py list <shots.json>
        writes [{plan, name, zone, cam: {pos, yaw, pitch, fov, far}, ref}] for
        tools/gd.sh shot res://scenes/bench/zones_bench.tscn -- --shots=<shots.json> --out=<dir> --post --ref-shadow
    python3 tools/world/ref_shots.py compare <shots.json> <dir with the bench PNGs> [diff dir]
        per shot: mean / median absolute difference (0..255), mean colour of both, share of pixels within 6 / 255;
        with a diff dir also an absolute-difference x4 picture per shot.
Pickups, weapon stands and popped spawn-can lids are in the reference pictures only (game objects, not map look), and
the sky's cloud layout depends on the GPU's sin(): expect those in the difference pictures.
"""
import json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')
REF = os.path.join(ROOT, 'reference/shots')


def shot_list(out):
    m = json.load(open(os.path.join(REF, 'manifest.json')))
    shots = []
    for e in m['images']:
        if e.get('category') == 'maps' and e.get('kind') == 'clean spot':
            c = e['camera']
            shots.append({'plan': e['plan'], 'name': e['spot'], 'zone': -1, 'ref': os.path.abspath(os.path.join(REF, e['file'])),
                          'cam': {'pos': c['pos'], 'yaw': c['yaw'], 'pitch': c['pitch'], 'fov': c['fovVertical'], 'far': c['far']}})
    json.dump(shots, open(out, 'w'), indent=1)
    print(len(shots), 'shots ->', out)


def compare(shots_file, d, out=None):
    import numpy as np
    from PIL import Image
    tot = n = 0
    for s in json.load(open(shots_file)):
        g = os.path.join(d, '%s-%s.png' % (s['plan'], s['name']))
        if not os.path.exists(g):
            continue
        a = np.asarray(Image.open(s['ref']).convert('RGB'), float)
        b = np.asarray(Image.open(g).convert('RGB').resize((a.shape[1], a.shape[0])), float)
        df = np.abs(a - b)
        px = df.mean(-1)
        ma, mb = a.reshape(-1, 3).mean(0), b.reshape(-1, 3).mean(0)
        print('%-12s %-8s mean %5.2f  median %4.2f  within 6/255: %5.1f%%   reference mean %5.1f %5.1f %5.1f   bench %5.1f %5.1f %5.1f'
              % (s['plan'], s['name'], df.mean(), np.median(px), (px <= 6).mean() * 100, ma[0], ma[1], ma[2], mb[0], mb[1], mb[2]))
        tot += df.mean(); n += 1
        if out:
            os.makedirs(out, exist_ok=True)
            Image.fromarray(np.clip(df * 4, 0, 255).astype('uint8')).save(os.path.join(out, '%s-%s-diff.jpg' % (s['plan'], s['name'])), quality=88)
    print('shots', n, 'average mean difference', round(tot / max(n, 1), 2))


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'list':
        shot_list(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == 'compare':
        compare(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        print(__doc__)
        sys.exit(2)
