#!/usr/bin/env python3
"""print a DOM dump compactly: dq.py <name> [filter-substring-of-class-or-id] [--style] [--root=<cls/id>]"""
import sys, json, re
name = sys.argv[1]; flt = [a for a in sys.argv[2:] if not a.startswith('--')]; style = '--style' in sys.argv; full = '--full' in sys.argv
root = [a[7:] for a in sys.argv if a.startswith('--root=')]
import os
d = json.load(open(name if os.path.exists(name) else os.path.join(os.environ.get('DOMDIR', '/home/user/Inkshot/game/assets/ui/layout'), name + '.json')))
els = d['els']
def sid(e): return e['tag'] + ('#' + e['id'] if e.get('id') else '') + ('.' + '.'.join(e['cls'].split()) if e.get('cls') else '')
inroot = set()
if root:
    for e in els:
        if e['p'] in inroot or root[0] in sid(e): inroot.add(e['i'])
KEEP = ['color', 'backgroundColor', 'fontSize', 'fontFamily', 'letterSpacing', 'lineHeight', 'textShadow', 'boxShadow', 'borderRadius', 'transform', 'opacity', 'clipPath', 'filter', 'backgroundImage', 'borderTopWidth', 'borderTopColor', 'borderBottomWidth', 'borderBottomColor', 'borderLeftWidth', 'borderLeftColor', 'borderRightWidth', 'paddingTop', 'paddingLeft', 'paddingRight', 'paddingBottom', 'textTransform', 'fontWeight', 'fontStyle', 'webkitTextStrokeWidth', 'webkitTextStrokeColor', 'textAlign', 'mixBlendMode', 'outlineWidth', 'fill', 'stroke', 'position', 'overflow', 'zIndex', 'animationName', 'whiteSpace', 'backgroundSize', 'backgroundPosition', 'transformOrigin', 'perspective', 'strokeWidth', 'paintOrder', 'maskImage', 'webkitMaskImage', 'backdropFilter']
for e in els:
    if root and e['i'] not in inroot: continue
    s = sid(e)
    if flt and not any(f in s for f in flt): continue
    r = e.get('r', e['l'])
    if r[2] == 0 and r[3] == 0 and not full: continue
    line = '%s%d %s [%g %g %g %g]' % ('  ' * min(e.get('d', 0), 12), e['i'], s[:70], r[0], r[1], r[2], r[3])
    if e.get('t'): line += ' "%s"' % e['t'][:60]
    if e.get('thumb'): line += ' thumb=' + e['thumb']
    if e.get('src'): line += ' img=' + e['src'].split('|')[1]
    if e.get('vis') == 0: line += ' HIDDEN'
    print(line)
    if style:
        st = e['s']; print('  ' * min(e.get('d', 0), 12) + '    ' + '; '.join('%s:%s' % (k, (st[k][:300])) for k in KEEP if k in st and not (k == 'fontFamily' and False)))
        for ps in ('bf', 'af'):
            if ps in e: print('  ' * min(e.get('d', 0), 12) + '    ::' + ps + ' ' + '; '.join('%s:%s' % (k, str(v)[:200]) for k, v in e[ps].items() if k not in ('fontFamily', 'fontSize', 'color', 'lineHeight', 'letterSpacing', 'fontWeight', 'textAlign', 'whiteSpace', 'textTransform', 'textShadow', 'fill', 'stroke', 'strokeWidth')))
        if e.get('svg') and full: print('      SVG ' + e['svg'][:1500])
