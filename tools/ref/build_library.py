#!/usr/bin/env python3
"""Collect raw capture runs into the reference library.

    python3 tools/ref/build_library.py <raw dir> [--out reference/shots] [--check-only]

<raw dir> holds one folder per category as written by the capture scripts (tools/ref/<category>.js <raw>/<category>),
each with its JPEGs and a _manifest.json fragment. This copies the images to <out>/<category>/, merges the fragments
into <out>/manifest.json (adding the shared conventions block), and checks every image: it must exist, open, and not be
blank / black / a boot screen (a failure is printed and the exit code is 1).
The merge is additive: entries already in <out>/manifest.json whose image is still on disk are kept, so a raw folder
with one new shot adds that shot and touches nothing else. An entry is replaced when the raw folder has the same file,
and dropped when tools/ref/exclude.txt names it or its image is gone.
"""
import argparse, fnmatch, json, os, shutil, subprocess, sys, datetime
from PIL import Image, ImageStat

CATS = ['viewmodel', 'enemies', 'hud', 'fieldkit', 'vfx', 'maps']
INKBOLT = os.environ.get('INKBOLT', '/home/user/inkbolt_')

CONVENTIONS = {
    "engine": "three.js r128, WebGL via headless Chromium (swiftshader), deviceScaleFactor 1, graphics tier 'high', tactical look ON, post-processing ON",
    "page": "Source/dev.html?autotest=1[&plan=<id>] served from the Inkbolt checkout (see each entry's url)",
    "axes": "three.js: right-handed, +Y up, +X right, the camera looks down its local -Z. Units are metres.",
    "yaw": "camera.rotation.y in radians, rotation order YXZ. yaw 0 looks toward world -Z; positive yaw turns LEFT (toward -X). forward = (-sin(yaw), 0, -cos(yaw)). Godot's Camera3D uses the same convention (rotation.y, -Z forward), so the numbers carry over unchanged.",
    "pitch": "camera.rotation.x in radians; positive looks UP.",
    "fov": "camera.fovVertical is the VERTICAL field of view in degrees (three.js PerspectiveCamera.fov). The game's setting is horizontal (camera.fovSettingHorizontal, default 100): vertical = 2*atan(tan(h/2)/aspect), 67.67 deg at 16:9. Godot Camera3D.fov with keep_aspect = KEEP_HEIGHT takes the vertical value directly. fovMul < 1 while aiming (zoom) and slightly > 1 while sprinting / sliding.",
    "viewmodelCamera": "the arms + gun are drawn by a second camera at the origin looking down -Z after a depth clear: vertical fov 58 deg, near 0.01, far 10; the viewmodel root's position / rotation (XYZ euler, radians) / scale 0.85 in that camera's space is in entry.viewmodel.vmRoot.",
    "camera.pos": "world position of the camera [x, y, z]; the eye is 1.55 m above the player's feet when standing.",
    "zone coordinates": "zoneInfo.ox / oz = world position of the zone's north-west corner, w / h its size in 1 m cells.",
    "colour": "renderer.outputEncoding = LinearEncoding (3000) and toneMapping = NoToneMapping: no colour management. Palette colours are written to the screen as they are in the source (sRGB hex = pixel value before lighting / post).",
    "time": "frames are 1/60 s. 'kind: frozen' viewmodel frames sample one clip at timeFraction with all procedural springs at rest; 'kind: live' frames come from the real game loop stepped at exactly 60 Hz.",
    "random": "live shots seed Math.random (mulberry32, entry.randomSeed) before the action so they repeat."
}


def blank_reason(path):
    try:
        im = Image.open(path).convert('RGB')
    except Exception as e:
        return 'cannot open: %s' % e
    st = ImageStat.Stat(im.resize((160, 90)))
    mean = sum(st.mean) / 3.0
    dev = sum(st.stddev) / 3.0
    if mean < 6:
        return 'black frame (mean %.1f)' % mean
    if dev < 2.5:
        return 'flat frame (stddev %.1f)' % dev
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw')
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'reference', 'shots'))
    ap.add_argument('--check-only', action='store_true')
    ap.add_argument('--all', action='store_true', help='ignore tools/ref/exclude.txt')
    ap.add_argument('--allow-dark', default='loader,title', help='comma list of name fragments allowed to be mostly dark')
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    allow = [s for s in a.allow_dark.split(',') if s]
    entries, problems, total, skipped = [], [], 0, 0
    excl = []
    ef = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exclude.txt')
    if os.path.exists(ef) and not a.all:
        excl = [l.strip() for l in open(ef) if l.strip() and not l.startswith('#')]
    old = {}
    try:
        for e in json.load(open(os.path.join(out, 'manifest.json')))['images']:
            old[e['file']] = e
    except Exception:
        pass
    fresh = set()
    for cat in CATS:
        src = os.path.join(a.raw, cat)
        mf = os.path.join(src, '_manifest.json')
        if not os.path.exists(mf):
            print('-- %s: no capture yet' % cat)
            continue
        frag = json.load(open(mf))
        dst = os.path.join(out, cat)
        if not a.check_only:
            os.makedirs(dst, exist_ok=True)
        n = 0
        for e in frag:
            name = os.path.basename(e['file'])
            if any(fnmatch.fnmatch(cat + '/' + name, pat) for pat in excl):
                skipped += 1; old.pop(e['file'], None)
                stale = os.path.join(dst, name)
                if not a.check_only and os.path.exists(stale): os.remove(stale)
                continue
            sp = os.path.join(src, name)
            if not os.path.exists(sp):
                problems.append('%s/%s: in the manifest but not on disk' % (cat, name)); continue
            why = blank_reason(sp)
            if why and not any(k in name for k in allow):
                problems.append('%s/%s: %s' % (cat, name, why))
            if isinstance(e.get('viewmodel'), bool):
                e['viewmodelShown'] = e.pop('viewmodel')
            elif cat == 'viewmodel':
                e['viewmodelShown'] = True
            im = Image.open(sp)
            e['imageSize'] = list(im.size)
            if not a.check_only:
                shutil.copy2(sp, os.path.join(dst, name))
            n += 1
            entries.append(e); fresh.add(e['file'])
        # extra folders (item thumbnail PNGs)
        for sub in ('thumbs',):
            sd = os.path.join(src, sub)
            if os.path.isdir(sd) and not a.check_only:
                dd = os.path.join(dst, sub)
                if os.path.isdir(dd): shutil.rmtree(dd)
                shutil.copytree(sd, dd)
                for f in os.listdir(dd):   # lossless re-pack of the PNGs (the browser's data URLs are not size-optimised)
                    if f.endswith('.png'):
                        fp = os.path.join(dd, f); im = Image.open(fp); im.load(); tmp = fp + '.tmp'
                        im.save(tmp, 'PNG', optimize=True)
                        if os.path.getsize(tmp) < os.path.getsize(fp): os.replace(tmp, fp)
                        else: os.remove(tmp)
        print('-- %s: %d images' % (cat, n))
    # keep what is already in the library and was not re-shot this time
    kept = [e for f, e in old.items() if f not in fresh and not any(fnmatch.fnmatch(f, pat) for pat in excl) and os.path.exists(os.path.join(out, f))]
    entries = kept + entries
    order = {c: i for i, c in enumerate(CATS)}
    entries.sort(key=lambda e: (order.get(e.get('category'), 99), e['file']))
    if kept: print('-- kept %d entries already in the library' % len(kept))
    for root, _, fs in os.walk(out):
        total += sum(os.path.getsize(os.path.join(root, f)) for f in fs)
    try:
        commit = subprocess.check_output(['git', '-C', INKBOLT, 'rev-parse', 'HEAD'], text=True).strip()
    except Exception:
        commit = None
    # every weapon id of the game data -> its hip-idle reference (or why there is none)
    coverage = {}
    try:
        wj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'data', 'inkbolt', 'weapons.json')))
        NONE = {'cancannon': 'no viewmodel in Inkbolt: the RL-1 Canister has no model and is not playable (W.playable is false)',
                'popflash': 'no viewmodel in Inkbolt: the FX-2 Pop Flash has no model and is never held or thrown in the current build',
                'frag': 'no viewmodel of its own: the can is thrown by the support hand over the gun in hand -> viewmodel/frag-throw40.jpg, viewmodel/strip-rivet-throw.jpg'}
        for wid in wj['WEAPONS']:
            hit = [e['file'] for e in entries if e.get('category') == 'viewmodel' and e.get('weapon') == wid and e.get('action') == 'Idle' and e.get('mode') == 'hip' and e.get('rarity') == 'gray']
            coverage[wid] = hit[0] if hit else NONE.get(wid, 'MISSING')
            if not hit and wid not in NONE: problems.append('viewmodel: no hip idle shot for weapon id ' + wid)
    except Exception as ex:
        coverage = {'error': str(ex)}
    manifest = {
        'about': 'Inkbolt reference screenshots for the Inkshot (Godot) port. One entry per image under reference/shots/. Regenerate with tools/ref/*.js (see README.md).',
        'generated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'inkboltCommit': commit,
        'conventions': CONVENTIONS,
        'weaponHipIdle': coverage,
        'counts': {c: sum(1 for e in entries if e.get('category') == c) for c in CATS},
        'images': entries,
    }
    if not a.check_only:
        os.makedirs(out, exist_ok=True)
        json.dump(manifest, open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
    print('%d images in the manifest, library is %.1f MB on disk (%d raw images left out by exclude.txt)' % (len(entries), total / 1e6, skipped))
    if problems:
        print('PROBLEMS:'); [print('  ' + p) for p in problems]
        sys.exit(1)


if __name__ == '__main__':
    main()
