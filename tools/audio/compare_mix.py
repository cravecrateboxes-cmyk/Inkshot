#!/usr/bin/env python3
"""Compares a mixer capture from Godot (scenes/test/audio_mix_capture.tscn) with the same scenario rendered by
Inkbolt's own audio code in Chromium (render_inkbolt_sfx.js scenario ...).

  python3 tools/audio/compare_mix.py <scenario.json> <inkbolt.wav> <godot.wav> [--out table.txt] [--plot out.png]
                                     [--sim thr_db,ratio,attack_us,release_ms,gain_db,mix] [--range t0,t1] [--quiet]

Events closer together than 0.25 s share a window (headless Godot delivers audio in 93 ms bursts and the bench
clocks events by it, so a burst cannot be lined up shot by shot; such windows are marked * and left out of the summary). For every window the Godot recording is placed with the capture marks and
lined up with Inkbolt's by cross-correlation, then RMS and peak are printed per channel for both, with the difference.
"null" is the level of (Godot - Inkbolt) relative to Inkbolt after alignment: very negative means the same waveform
sample for sample (only meaningful for a single sound at pitch 1).
--sim runs a model of Godot's AudioEffectCompressor over the Godot recording first (for trying compressor settings
on a recording made with --nocomp). --plot writes waveforms and spectrograms of both, Inkbolt above Godot
(--range limits the picture to t0..t1 seconds).
"""
import json, struct, sys, math
import numpy as np

SR = 44100
GAP = 0.25


def read_f32(path):
    b = open(path, 'rb').read()
    pos = 12
    fmt = None
    while pos < len(b):
        cid = b[pos:pos + 4]; size = struct.unpack('<I', b[pos + 4:pos + 8])[0]
        if cid == b'fmt ':
            fmt = struct.unpack('<HHIIHH', b[pos + 8:pos + 24])
        elif cid == b'data':
            assert fmt and fmt[0] == 3 and fmt[5] == 32, 'expected 32-bit float wav'
            a = np.frombuffer(b[pos + 8:pos + 8 + size], dtype='<f4').reshape(-1, fmt[1])
            return a.astype(np.float64), fmt[2]
        pos += 8 + size + (size & 1)
    raise ValueError('no data chunk in ' + path)


def db(x):
    return 20 * math.log10(x) if x > 1e-9 else -180.0


def xcorr(y, x):
    """sum(y[lag + i] * x[i]) for lag = 0 .. len(y) - len(x), through the FFT."""
    n = 1
    while n < len(y): n *= 2
    c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)
    return c[:len(y) - len(x) + 1]


def godot_compressor(a, thr_db, ratio, attack_us, release_ms, gain_db, mix):
    """servers/audio/effects/audio_effect_compressor.cpp, sample for sample (no sidechain)."""
    thr = 10 ** (thr_db / 20)
    atc = math.exp(-1 / (attack_us / 1e6 * SR)); rlc = math.exp(-1 / (release_ms / 1e3 * SR))
    makeup = 10 ** (gain_db / 20)
    peak = np.abs(a).max(axis=1)
    with np.errstate(divide='ignore'):
        over = 2.08136898 * 20 * np.log10(np.maximum(peak, 1e-30) / thr)
    over = np.maximum(over, 0.0).tolist()
    run = 0.0
    g = [0.0] * len(over)
    k = (ratio - 1) / ratio
    for i, o in enumerate(over):
        if o > run: run = o + atc * (run - o)
        else: run = o + rlc * (run - o)
        g[i] = run
    grv = 10 ** (-np.array(g) * k / 20)
    return a * (grv * makeup * mix + (1 - mix))[:, None]


def windows(sc):
    evs = sorted(sc['events'], key=lambda e: e['t'])
    groups = []
    for e in evs:
        if groups and e['t'] - groups[-1][-1]['t'] < GAP: groups[-1].append(e)
        else: groups.append([e])
    out = []
    for k, g in enumerate(groups):
        t0 = g[0]['t']; t1 = groups[k + 1][0]['t'] if k + 1 < len(groups) else sc['length']
        names = [('gem' if 'gem' in e else e['name']) for e in g]
        if len(set(names)) == 1 and len(names) > 1: label = '%s x%d' % (names[0], len(names))
        else: label = '+'.join(names)
        if len(label) > 30: label = label[:27] + '...'
        o = g[0].get('opts', {}) if len(g) == 1 else {}
        ts = sorted(set(e['t'] for e in g))
        burst = any(b - a < 0.1 for a, b in zip(ts, ts[1:]))      # closer than the 93 ms steps of the headless capture clock
        out.append({'t0': t0, 't1': t1, 'label': label, 'n': len(g), 'pitch': o.get('pitch', 1), 'gain': o.get('gain', 1), 'burst': burst})
    return out


def measure(sc, ref, got, marks, lags=None):
    rows = []
    mark_at = {}
    for m in marks: mark_at.setdefault(m['t'], m['frame'])
    for w in windows(sc):
        n = int((w['t1'] - w['t0']) * SR) - 4096
        a0 = int(round(w['t0'] * SR / 128) * 128)             # Chromium starts voices on a 128-frame quantum
        ra = ref[a0:a0 + n]
        g0 = max(0, mark_at[w['t0']] - 2048)                  # Chromium's compressor delays its output 6 ms
        seg = got[g0:g0 + n + 6144]
        x = ra.sum(axis=1) if abs(ra[:, 0] + ra[:, 1]).max() > 1e-7 else ra[:, 0] - ra[:, 1]
        y = seg.sum(axis=1) if abs(ra[:, 0] + ra[:, 1]).max() > 1e-7 else seg[:, 0] - seg[:, 1]
        lag = 0
        if lags is not None:
            lag = lags[len(rows)]
        elif np.abs(x).max() > 1e-7 and np.abs(y).max() > 1e-7 and len(y) > len(x):
            m = min(len(x), 16384)
            lag = int(np.argmax(xcorr(y[:m + 6144], x[:m])))
        ga = seg[lag:lag + len(ra)]
        m = min(len(ra), len(ga)); ra = ra[:m]; ga = ga[:m]
        row = dict(w); row['lag'] = lag
        for ch, nm in ((0, 'L'), (1, 'R')):
            row['ref_rms' + nm] = db(math.sqrt(np.mean(ra[:, ch] ** 2)))
            row['got_rms' + nm] = db(math.sqrt(np.mean(ga[:, ch] ** 2)))
            row['ref_pk' + nm] = db(np.abs(ra[:, ch]).max())
            row['got_pk' + nm] = db(np.abs(ga[:, ch]).max())
        e_ref = math.sqrt(np.mean(ra ** 2)); e_dif = math.sqrt(np.mean((ga - ra) ** 2))
        row['null'] = db(e_dif / e_ref) if e_ref > 1e-9 else 0.0
        rows.append(row)
    return rows


def diffs(r):
    def d(a, b):
        if r[a] <= -90 and r[b] <= -90: return 0.0
        if r[a] <= -90 or r[b] <= -90: return float('nan')
        return r[b] - r[a]
    return d('ref_rmsL', 'got_rmsL'), d('ref_rmsR', 'got_rmsR'), d('ref_pkL', 'got_pkL'), d('ref_pkR', 'got_pkR')


def table(rows):
    hdr = '%6s %-30s %2s %5s %5s | %7s %7s %6s | %7s %7s %6s | %7s %7s %6s | %7s %7s %6s | %6s' % (
        't', 'event(s)', 'n', 'pitch', 'gain', 'ibRmsL', 'gdRmsL', 'dL', 'ibRmsR', 'gdRmsR', 'dR', 'ibPkL', 'gdPkL', 'dPkL', 'ibPkR', 'gdPkR', 'dPkR', 'null')
    lines = [hdr]
    worst_rms = worst_pk = 0.0; sq = 0.0; cnt = 0; bad = 0; bursts = 0
    for r in rows:
        dl, dr, dpl, dpr = diffs(r)
        if r['burst']: bursts += 1
        for v in (dl, dr):
            if math.isnan(v): bad += 1
            elif not r['burst']: worst_rms = max(worst_rms, abs(v)); sq += v * v; cnt += 1
        for v in (dpl, dpr):
            if not math.isnan(v) and not r['burst']: worst_pk = max(worst_pk, abs(v))
        lines.append('%6.2f %-30s %2d %5.2f %5.2f | %7.2f %7.2f %+6.2f | %7.2f %7.2f %+6.2f | %7.2f %7.2f %+6.2f | %7.2f %7.2f %+6.2f | %6.1f' % (
            r['t0'], r['label'] + (' *' if r['burst'] else ''), r['n'], r['pitch'], r['gain'], r['ref_rmsL'], r['got_rmsL'], dl, r['ref_rmsR'], r['got_rmsR'], dr,
            r['ref_pkL'], r['got_pkL'], dpl, r['ref_pkR'], r['got_pkR'], dpr, r['null']))
    summary = {'windows': len(rows), 'worst_rms': worst_rms, 'worst_pk': worst_pk, 'rms_of_rms_diff': math.sqrt(sq / max(1, cnt)), 'silent_mismatch': bad}
    lines.append('windows %d (%d rapid-fire windows marked * left out of the summary)   worst RMS difference %.2f dB   worst peak difference %.2f dB   RMS of the RMS differences %.3f dB   one side silent: %d'
                 % (len(rows), bursts, worst_rms, worst_pk, summary['rms_of_rms_diff'], bad))
    lines.append('* shots closer together than 0.1 s: headless Godot hands audio over in 4096-frame (93 ms) bursts and the bench clocks its events by that audio, so the shots bunch up in this recording and the window cannot be compared')
    lines.append('ib = Inkbolt in Chromium (its own audio.js on an OfflineAudioContext), gd = Godot (Master bus capture), d = gd - ib, all in dB')
    return lines, summary


def spectro(x, width, height):
    """log-magnitude spectrogram, 0..11 kHz bottom to top on a linear scale, as a uint8 image (height x width)."""
    nfft = 1024; hop = max(1, (len(x) - nfft) // width)
    win = np.hanning(nfft)
    cols = []
    for c in range(width):
        s = c * hop
        f = np.abs(np.fft.rfft(x[s:s + nfft] * win)) if s + nfft <= len(x) else np.zeros(nfft // 2 + 1)
        cols.append(f[:256])
    m = 20 * np.log10(np.maximum(np.array(cols).T, 1e-6))          # 256 bins x width
    m = np.clip((m + 70) / 80, 0, 1)                                # -70 .. +10 dB
    idx = (np.arange(height) * 256 // height)[::-1]
    return (m[idx] * 255).astype(np.uint8)


def plot(path, sc, ref, got_aligned, rng=None):
    from PIL import Image, ImageDraw
    if rng:
        i0, i1 = int(rng[0] * SR), int(rng[1] * SR); ref = ref[i0:i1]; got_aligned = got_aligned[i0:i1]
    W, H, ph = 1600, 900, 210
    img = Image.new('RGB', (W, H), (16, 18, 24)); d = ImageDraw.Draw(img)
    n = min(len(ref), len(got_aligned))
    panels = (('Inkbolt (Chromium, its own audio.js) - left channel', ref[:n, 0], (120, 190, 255)),
              ('Godot (Sfx, Master bus capture) - left channel', got_aligned[:n, 0], (255, 170, 90)))
    for k, (title, x, col) in enumerate(panels):
        y0 = 10 + k * (ph + 10)
        step = n / W
        for px in range(W):
            seg = x[int(px * step):int((px + 1) * step) + 1]
            lo, hi = max(-1.0, float(seg.min())), min(1.0, float(seg.max()))   # over full scale: drawn at the panel edge
            d.line([(px, y0 + ph / 2 - hi * ph / 2), (px, y0 + ph / 2 - lo * ph / 2)], fill=col)
        d.text((8, y0 + 2), title + '   (full scale = panel height)', fill=(235, 235, 235))
    for k, (title, x, col) in enumerate(panels):
        y0 = 10 + (2 + k) * (ph + 10)
        sp = spectro(x, W, ph)
        rgb = np.stack([sp, (sp * 0.75).astype(np.uint8), 255 - sp // 2], axis=2) if k == 0 else np.stack([sp, (sp * 0.75).astype(np.uint8), 255 - sp // 2], axis=2)
        rgb[sp < 8] = (16, 18, 24)
        img.paste(Image.fromarray(rgb.astype(np.uint8), 'RGB'), (0, y0))
        d.text((8, y0 + 2), title.replace('left channel', 'spectrogram 0-11 kHz'), fill=(255, 255, 255))
    img.save(path)


def align_whole(sc, got, marks):
    """Godot recording re-timed window by window onto the scenario clock (for the picture). Each window's audio runs
    from its own capture mark to the next window's mark, so nothing is drawn twice."""
    out = np.zeros((int(sc['length'] * SR), 2))
    mark_at = {}
    for m in marks: mark_at.setdefault(m['t'], m['frame'])
    ws = windows(sc)
    for k, w in enumerate(ws):
        a0 = int(w['t0'] * SR); n = min(int((w['t1'] - w['t0']) * SR), len(out) - a0)
        g0 = max(0, mark_at[w['t0']] - 64)
        g1 = mark_at[ws[k + 1]['t0']] - 64 if k + 1 < len(ws) else len(got)
        seg = got[g0:min(g0 + n, g1)]
        out[a0:a0 + len(seg)] = seg
    return out


def main():
    args = sys.argv[1:]
    def take(flag):
        if flag in args:
            i = args.index(flag); v = args[i + 1]; del args[i:i + 2]; return v
        return None
    out = take('--out'); plot_path = take('--plot'); sim = take('--sim'); rng = take('--range')
    quiet = '--quiet' in args
    if quiet: args.remove('--quiet')
    sc = json.load(open(args[0]))
    ref, r1 = read_f32(args[1]); got, r2 = read_f32(args[2])
    assert r1 == SR and r2 == SR, (r1, r2)
    marks = json.load(open(args[2] + '.json'))['marks']
    if sim:
        got = godot_compressor(got, *[float(v) for v in sim.split(',')])
    rows = measure(sc, ref, got, marks)
    lines, summary = table(rows)
    if not quiet: print('\n'.join(lines))
    else: print(lines[-3])
    if out: open(out, 'w').write('\n'.join(lines) + '\n')
    if plot_path: plot(plot_path, sc, ref, align_whole(sc, got, marks), [float(v) for v in rng.split(',')] if rng else None)
    return summary


if __name__ == '__main__':
    main()
