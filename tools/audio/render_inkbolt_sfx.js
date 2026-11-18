#!/usr/bin/env node
/* Renders every Inkbolt sound effect to a WAV file by running Inkbolt's own synth code
   (Source/src/game/audio.js and the gear sounds in Source/src/game/gear.js) unmodified in headless Chromium.

   Usage:
     node tools/audio/render_inkbolt_sfx.js bake <outdir> [--src <Inkbolt Source dir>] [--seed N | --seed none]
         One 44.1 kHz 16-bit mono WAV per buffer in IB.Audio.bufs, plus manifest.json (samples, duration, peak, rms).
     node tools/audio/render_inkbolt_sfx.js scenario <scenario.json> <out.wav> [--src ...] [--seed ...]
         Plays a timed list of IB.Audio.play / IB.Audio.gem calls through Inkbolt's real graph (voice gain,
         StereoPanner, master gain 0.8, DynamicsCompressor) on an OfflineAudioContext and writes the stereo result
         as a 32-bit float WAV. Used as the reference when checking the Godot mixer (tools/audio/compare_mix.py).
         scenario.json: { "length": seconds, "listener": {x,z,yaw} | null,
                          "compressor": false (optional: sets the ratio to 1, to check everything but the compressor),
                          "events": [ { "t": seconds, "name": "pip", "opts": {pitch, gain, pos:{x,z}} } |
                                      { "t": seconds, "gem": nowSeconds } ] }

   Inkbolt fills its noise with Math.random() when the page loads, so every page load of the original game has
   different noise samples (same spectrum, same envelope). --seed (default 1) swaps Math.random for a seeded
   generator so the bake is reproducible; "--seed none" keeps the browser's own generator.
   Nothing is written inside the Inkbolt tree. */
'use strict';
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const argv = process.argv.slice(2);
function opt(name, dflt) { const i = argv.indexOf('--' + name); if (i < 0) return dflt; const v = argv[i + 1]; argv.splice(i, 2); return v; }
const SRC = path.resolve(opt('src', '/home/user/inkbolt_/Source'));
const SEED = opt('seed', '1');
const mode = argv[0];
if (mode !== 'bake' && mode !== 'scenario') { console.error('usage: render_inkbolt_sfx.js bake <outdir> | scenario <scenario.json> <out.wav>'); process.exit(2); }

function wav16(float32, channels, rate) {
  const n = float32.length, buf = Buffer.alloc(44 + n * 2);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 2, 4); buf.write('WAVE', 8); buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(channels, 22); buf.writeUInt32LE(rate, 24);
  buf.writeUInt32LE(rate * channels * 2, 28); buf.writeUInt16LE(channels * 2, 32); buf.writeUInt16LE(16, 34);
  buf.write('data', 36); buf.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) { const v = Math.max(-1, Math.min(1, float32[i])); buf.writeInt16LE(Math.round(v * 32767), 44 + i * 2); }
  return buf;
}
function wavF32(float32, channels, rate) {
  const n = float32.length, buf = Buffer.alloc(44 + n * 4);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 4, 4); buf.write('WAVE', 8); buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(3, 20); buf.writeUInt16LE(channels, 22); buf.writeUInt32LE(rate, 24);
  buf.writeUInt32LE(rate * channels * 4, 28); buf.writeUInt16LE(channels * 4, 32); buf.writeUInt16LE(32, 34);
  buf.write('data', 36); buf.writeUInt32LE(n * 4, 40);
  for (let i = 0; i < n; i++) buf.writeFloatLE(float32[i], 44 + i * 4);
  return buf;
}

(async () => {
  const audioJs = fs.readFileSync(path.join(SRC, 'src/game/audio.js'), 'utf8');
  const gearJs = fs.readFileSync(path.join(SRC, 'src/game/gear.js'), 'utf8');
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto('about:blank');
  const scenario = mode === 'scenario' ? JSON.parse(fs.readFileSync(argv[1], 'utf8')) : null;

  // environment: seeded Math.random, an AudioContext pinned to 44.1 kHz (bake) or an OfflineAudioContext (scenario)
  await page.evaluate(({ seed, offlineLen }) => {
    if (seed !== 'none') {
      let a = (parseInt(seed, 10) >>> 0) || 1;
      Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    }
    const Real = window.AudioContext;
    if (offlineLen) {
      window.AudioContext = function () { return new OfflineAudioContext(2, Math.ceil(offlineLen * 44100), 44100); };
    } else {
      window.AudioContext = function () { return new Real({ sampleRate: 44100 }); };
    }
    window.webkitAudioContext = undefined;
  }, { seed: SEED, offlineLen: scenario ? scenario.length : 0 });

  await page.addScriptTag({ content: audioJs });
  await page.addScriptTag({ content: gearJs });
  const info = await page.evaluate(() => {
    IB.Audio.init();
    return { ready: IB.Audio.ready, rate: IB.Audio.ctx.sampleRate, names: Object.keys(IB.Audio.bufs), gear: !!IB.Audio._gear,
      comp: { threshold: IB.Audio.comp.threshold.value, knee: IB.Audio.comp.knee.value, ratio: IB.Audio.comp.ratio.value, attack: IB.Audio.comp.attack.value, release: IB.Audio.comp.release.value },
      master: IB.Audio.master.gain.value, maxVoices: IB.Audio.maxVoices };
  });
  if (!info.ready || info.rate !== 44100) throw new Error('audio did not initialise at 44.1 kHz: ' + JSON.stringify(info));
  if (errors.length) console.error('page errors while loading (gear.js runs without the rest of the game; errors after its sound block are harmless):\n  ' + errors.join('\n  '));
  console.error('graph: ' + JSON.stringify(info.comp) + ' master ' + info.master + ' voices ' + info.maxVoices);

  if (mode === 'bake') {
    const outdir = path.resolve(argv[1]); fs.mkdirSync(outdir, { recursive: true });
    const manifest = { source: 'Inkbolt src/game/audio.js RECIPES + src/game/gear.js synth()', sample_rate: 44100, seed: SEED, sounds: {} };
    for (const name of info.names) {
      const arr = await page.evaluate(n => Array.from(IB.Audio.bufs[n].getChannelData(0)), name);
      const f = Float32Array.from(arr);
      let peak = 0, sq = 0; for (let i = 0; i < f.length; i++) { peak = Math.max(peak, Math.abs(f[i])); sq += f[i] * f[i]; }
      fs.writeFileSync(path.join(outdir, name + '.wav'), wav16(f, 1, 44100));
      manifest.sounds[name] = { samples: f.length, duration: +(f.length / 44100).toFixed(6), peak: +peak.toFixed(6), rms: +Math.sqrt(sq / f.length).toFixed(6) };
    }
    fs.writeFileSync(path.join(outdir, 'manifest.json'), JSON.stringify(manifest, null, 1) + '\n');
    console.log('baked ' + info.names.length + ' sounds to ' + outdir + ': ' + info.names.join(' '));
  } else {
    const out = await page.evaluate(async (sc) => {
      const A = IB.Audio, ctx = A.ctx;
      A.listener = sc.listener || undefined;
      if (sc.compressor === false) A.comp.ratio.value = 1;   // ratio 1: the compressor passes the signal at unity (its 6 ms look-ahead stays)
      const evs = sc.events.slice().sort((a, b) => a.t - b.t);
      // group events by render quantum so each suspend point is unique
      const groups = new Map();
      evs.forEach(e => { const q = Math.round(e.t * 44100 / 128) * 128 / 44100; if (!groups.has(q)) groups.set(q, []); groups.get(q).push(e); });
      const fire = list => list.forEach(e => { if (e.gem !== undefined) A.gem(e.gem); else A.play(e.name, e.opts); });
      const played = [];
      for (const [q, list] of groups) {
        if (q <= 0) { fire(list); continue; }
        ctx.suspend(q).then(() => { fire(list); played.push(q); ctx.resume(); });
      }
      const buf = await ctx.startRendering();
      const L = buf.getChannelData(0), R = buf.getChannelData(1), o = new Array(L.length * 2);
      for (let i = 0; i < L.length; i++) { o[i * 2] = L[i]; o[i * 2 + 1] = R[i]; }
      return { data: o, groups: groups.size };
    }, scenario);
    fs.mkdirSync(path.dirname(path.resolve(argv[2])), { recursive: true });
    fs.writeFileSync(path.resolve(argv[2]), wavF32(Float32Array.from(out.data), 2, 44100));
    console.log('rendered ' + scenario.events.length + ' events (' + out.groups + ' start times) to ' + argv[2]);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
