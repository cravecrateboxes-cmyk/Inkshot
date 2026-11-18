#!/usr/bin/env python3
"""Inkbolt DOM dumps (scripts/bench/ui_dom_dump.js, ui_dom_hud.js) -> the layout files the Godot UI paints
(game/assets/ui/layout/<name>.json, read by InkDom.load_layout).
   python3 ui_layout_build.py <dump dir> <game/assets/ui> [name ...]
A layout keeps, per element: i, p, tag, id, cls, l (layout box with transforms off), s (computed style), tr + lines
(text line boxes and strings), svg, thumb, tf / to (transform), persp / po, bf / af (pseudo elements), vis, scroll,
data, attr, input, canvas. Variant dumps (<name>@<state>.json: the same screen with one control focused or hovered)
are folded into <name>.json as "variants": {state: {element index: {key: value}}} holding only what differs."""
import sys, json, os, glob, shutil
src, dst = sys.argv[1], sys.argv[2]
only = sys.argv[3:]
os.makedirs(os.path.join(dst, 'layout'), exist_ok=True)
KEEP = ('i', 'p', 'tag', 'id', 'cls', 'l', 's', 'tr', 'lines', 'svg', 'thumb', 'tf', 'to', 'persp', 'po', 'bf', 'af', 'vis', 'scroll', 'data', 'attr', 'input', 'canvas', 'src')
DROP_S = ('display', 'flexDirection', 'justifyContent', 'alignItems', 'gap', 'verticalAlign', 'isolation', 'animationName')
def slim(e):
    o = {k: e[k] for k in KEEP if k in e}
    o['s'] = {k: v for k, v in e.get('s', {}).items() if k not in DROP_S or k == 'display'}
    return o
def _mat(tf):
    if not tf or not tf.startswith('matrix('): return None
    a, b, c, dd, e, f = [float(v) for v in tf[7:-1].split(',')]
    return a, b, c, dd, e, f
def unstick(els):
    """An element whose transform is under a CSS transition keeps its transform while the capture switches transforms
    off (phase B), so its layout box (and its descendants') was recorded transformed: r == l with a non-identity
    transform. Map those boxes back through the inverse of the element's own 2D transform."""
    kids = {}
    for e in els: kids.setdefault(e.get('p', -1), []).append(e['i'])
    for e in els:
        m = _mat(e.get('tf'))
        if not m or 'r' not in e: continue
        a, b, c, dd, tx, ty = m
        if abs(b) > 1e-6 or abs(c) > 1e-6 or (abs(a - 1) < 1e-6 and abs(dd - 1) < 1e-6 and abs(tx) < 1e-6 and abs(ty) < 1e-6): continue
        if any(abs(x - y) > 0.02 for x, y in zip(e['r'], e['l'])): continue
        o = [float(v.replace('px', '')) for v in e.get('to', '0px 0px').split()[:2]]
        # true top-left: r.pos = l.pos + o - A o + t
        lx = e['r'][0] - o[0] + a * o[0] - tx; ly = e['r'][1] - o[1] + dd * o[1] - ty
        ox, oy = lx + o[0], ly + o[1]
        def inv(x, y): return ox + (x - ox - tx) / a, oy + (y - oy - ty) / dd
        stack = [e['i']]
        while stack:
            i = stack.pop(); x = els[i]
            x0, y0 = inv(x['l'][0], x['l'][1])
            x['l'] = [round(x0, 2), round(y0, 2), round(x['l'][2] / a, 2), round(x['l'][3] / dd, 2)]
            if 'tr' in x:
                x['tr'] = [[[*inv(q[0], q[1]), q[2] / a, q[3] / dd] for q in rects] for rects in x['tr']]
            stack.extend(kids.get(i, []))
def load(f):
    d = json.load(open(f))
    unstick(d['els'])
    d['els'] = [slim(e) for e in d['els']]
    return d
VKEYS = ('s', 'bf', 'af', 'tf', 'to', 'vis')
names = sorted(set(os.path.basename(f)[:-5].split('@')[0] for f in glob.glob(os.path.join(src, '*.json'))))
for n in names:
    if only and n not in only: continue
    f = os.path.join(src, n + '.json')
    if not os.path.exists(f): continue
    try: d = load(f)
    except Exception as ex: print('skip', n, ex); continue
    if 'els' not in d: continue
    var = {}
    for vf in sorted(glob.glob(os.path.join(src, n + '@*.json'))):
        st = os.path.basename(vf)[:-5].split('@', 1)[1]
        v = load(vf)
        if len(v['els']) != len(d['els']): print('  variant', st, 'has another element count: skipped'); continue
        diff = {}
        for a, b in zip(d['els'], v['els']):
            p = {}
            for k in VKEYS:
                if a.get(k) != b.get(k): p[k] = b.get(k)
            if p: diff[str(a['i'])] = p
        var[st] = diff
    if var: d['variants'] = var
    json.dump(d, open(os.path.join(dst, 'layout', n + '.json'), 'w'), separators=(',', ':'))
    print(n, len(d['els']), 'els', len(var), 'variants', os.path.getsize(os.path.join(dst, 'layout', n + '.json')) // 1024, 'KB')
for f in glob.glob(os.path.join(src, 'img_*.png')):
    shutil.copy(f, os.path.join(dst, os.path.basename(f)))
