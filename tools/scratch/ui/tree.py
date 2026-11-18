#!/usr/bin/env python3
"""tree.py <layout.json> [root-selector-substring]: element tree with boxes and text"""
import sys, json
d = json.load(open(sys.argv[1])); els = d['els']
root = sys.argv[2] if len(sys.argv) > 2 else None
depth = {}; keep = set()
for e in els:
    depth[e['i']] = 0 if e['p'] < 0 else depth[e['p']] + 1
    sid = e['tag'] + ('#' + e['id'] if e.get('id') else '') + ('.' + e['cls'].replace(' ', '.') if e.get('cls') else '')
    if root is None or root in sid or e['p'] in keep:
        if root is not None: keep.add(e['i'])
        t = ''
        if e.get('lines'): t = ' "' + ' | '.join(' '.join(x) for x in e['lines'])[:60] + '"'
        tf = ' tf=' + e['tf'][:40] if e.get('tf') else ''
        print('  ' * min(depth[e['i']], 12) + '%d %s [%g %g %g %g]%s%s%s' % (e['i'], sid[:80], *e['l'], t, ' HID' if e.get('vis') == 0 else '', tf))
