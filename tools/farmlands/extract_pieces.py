#!/usr/bin/env python3
"""Farmlands map: the piece table the map builder reads at run time.

Reads game/data/inkbolt/world/kits.json (every piece of every world family: bounds and the _COL / _WCOL collision
boxes authored in the kit, piece-local, metres) and writes game/data/farmlands/pieces.json with the pieces of the
families the Farmlands map draws from. kits.json itself (3 MB) is not read by the game.

    python3 tools/farmlands/extract_pieces.py [--used game/scripts/levels/farmlands]   # --used: only pieces named there
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAMS = ['kit-windfarm', 'kit-frontier', 'kit-garden', 'kit-railyard', 'kit-castle', 'kit-stronghold', 'kit-airfield7',
        'kit-nuclearplant', 'kit-mountains', 'kit-toytown', 'kit-roboticslab', 'kit-nuclearfar', 'kit-factory', 'dress']

def main():
    kits = json.load(open(os.path.join(ROOT, 'game/data/inkbolt/world/kits.json')))
    used = None
    if '--used' in sys.argv:
        src = sys.argv[sys.argv.index('--used') + 1]
        text = ''
        for dp, _, fs in os.walk(os.path.join(ROOT, src) if not os.path.isabs(src) else src):
            for f in fs:
                if f.endswith('.gd'):
                    text += open(os.path.join(dp, f)).read()
        used = set(re.findall(r'KIT_[A-Z0-9]+_[A-Za-z0-9_]+', text))
    out = {}
    for fam in FAMS:
        if fam not in kits:
            continue
        for name, p in kits[fam]['pieces'].items():
            if used is not None and name not in used:
                continue
            r = lambda v: [round(x, 4) for x in v]
            cols = [[round(c['x'], 4), round(c['y'], 4), round(c['z'], 4), round(c['hx'], 4), round(c['hy'], 4), round(c['hz'], 4), int(c.get('walk', 0))] for c in p.get('cols', [])]
            out[name] = {'fam': fam, 'min': r(p['min']), 'max': r(p['max']), 'cols': cols}
    dst = os.path.join(ROOT, 'game/data/farmlands/pieces.json')
    with open(dst, 'w') as f:
        json.dump({'format': 1, 'pieces': out}, f, separators=(',', ':'))
    print('pieces.json:', len(out), 'pieces,', os.path.getsize(dst), 'bytes')

main()
