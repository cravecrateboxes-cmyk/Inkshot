// Inkbolt reference shots: ENEMIES. Every robot type alone on the snowy "mountains" map (level 1), HUD + viewmodel hidden.
//   node tools/ref/enemies.js <outdir>
// Env: TYPES=crawler,gunner,...  (default: every type in IB.AI.types)   PLAN (default mountains)   SEED (default 5)
//      ONLY=portraits|strips|lineup (default all)   SECONDS (strip simulation length, default 12)
// Per type:
//   <type>-front.jpg   the game camera (player eye, 1.55 m) 6 m in front of the enemy, enemy in its review pose (AI state 'pose')
//   <type>-34.jpg      same, the enemy turned 40 deg (three-quarter)
//   <type>-close-front/-close-34/-close-back.jpg   from 2.8 m: front, three-quarter (40 deg), back three-quarter (143 deg)
//   <type>-turnaround.jpg   those three joined, cropped to the enemy (the library keeps this one)
//   <type>-strip.jpg   6 frames of the LIVE enemy (real AI, fixed 1/60 s steps) fighting the player, joined left to right;
//                      a tracking camera 2.6-3.6 m from the enemy, 50 deg off the enemy->player line. Frame numbers, AI state,
//                      act and animation values of every frame are in the manifest.
// Extra: crawler / blader in their late-game skins (AI level 35), lineup of all types.
const path = require('path'), fs = require('fs');
const { session, takeOverLoop, clearRobots, hideUI, strip } = require('./lib.js');
const OUT = process.argv[2]; if (!OUT && require.main === module) { console.log('usage: node enemies.js <outdir>'); process.exit(2); }
const PLAN = process.env.PLAN || 'mountains', SEED = +(process.env.SEED || 5), SECONDS = +(process.env.SECONDS || 12);
const ONLY = (process.env.ONLY || 'portraits,strips,lineup').split(',');
const VW = 1280, VH = 720;

const TURN_CROP = { x: 380, y: 40, width: 520, height: 640 };
function turnaround(S, type) {
  const views = ['close-front', 'close-34', 'close-back'], files = views.map(v => path.join(S.outDir, type + '-' + v + '.jpg'));
  if (!files.every(f => fs.existsSync(f))) return;
  strip(files, path.join(S.outDir, type + '-turnaround.jpg'), ['front (2.8 m)', 'three-quarter, turned 40 deg', 'back three-quarter, turned 143 deg'], 640, TURN_CROP);
  const src = views.map(v => S.entries.find(e => e.file === 'enemies/' + type + '-' + v + '.jpg')).filter(Boolean);
  S.record(type + '-turnaround.jpg', { kind: 'strip', view: 'turnaround', enemy: type, cropPx: TURN_CROP, hud: false, viewmodelShown: false,
    url: src[0] && src[0].url, plan: src[0] && src[0].plan, viewport: [VW, VH], variant: src[0] && src[0].variant, hitCapsule: src[0] && src[0].hitCapsule, hoverInPlay: src[0] && src[0].hoverInPlay,
    frames: src.map(e => ({ view: e.view, camera: e.camera, enemyPos: e.enemyPos, enemyYaw: e.enemyYaw, distance: e.distance, turnDeg: e.turnDeg })),
    note: 'review pose, game camera at the player eye 2.8 m away, three headings; each panel is the 1280x720 frame cropped to cropPx' });
}
module.exports = { turnaround };

(async () => {
  if (require.main !== module) return;
  const S = await session(OUT, { category: 'enemies', script: 'enemies.js', w: VW, h: VH, env: { PLAN, SEED } });
  const pg = await S.open({ plan: PLAN });
  await pg.waitForTimeout(2500);
  await clearRobots(pg);
  await hideUI(pg);
  const TYPES = process.env.TYPES ? process.env.TYPES.split(',') : await pg.evaluate(() => Object.keys(IB.AI.types));
  // an open spot in zone 0 with clear ground around it and a clear sight line from 10 m away
  const spot = await pg.evaluate(() => {
    const G = IB.Game, AI = IB.AI, R = IB.Render;
    while (!IB.LightGrid.idle()) IB.LightGrid.work(50);
    (G.pickups || []).forEach(pk => { pk.on = false; if (pk.mesh) pk.mesh.visible = false; });
    (G.weaponStands || []).forEach(w => { w.taken = true; w.group.visible = false; });
    window.__seed = (a) => { Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    // camera override for the tracking shots + viewmodel off; installed before the loop is taken over
    const draw0 = R.render;
    R.render = function (vm) {
      const c = window.__cam;
      if (c) { R.camera.position.set(c.pos[0], c.pos[1], c.pos[2]); R.camera.rotation.set(0, 0, 0); R.camera.lookAt(c.at[0], c.at[1], c.at[2]); R.camera.updateMatrixWorld(); }
      return draw0.call(this, false);
    };
    if (IB.Post && IB.Post.M && IB.Post.M.comp && IB.Post.M.comp.uniforms.uGrain) window.__grain = IB.Post.M.comp.uniforms.uGrain.value;
    const Zn = G.level.zones[0], world = G.level.world, D = 10;
    let best = null;
    for (let C = 5; C >= 2 && !best; C--) for (let r = C; r < Zn.h - C; r++) for (let c = C; c < Zn.w - C; c++) {
      const x = Zn.ox + c + 0.5, z = Zn.oz + r + 0.5;
      let ok = true;
      for (let d = -C; d <= C && ok; d++) for (let e = -C; e <= C && ok; e++) if (!IB.Zones.isOpen(Zn, x + d, z + e)) ok = false;
      if (!ok) continue;
      for (let k = 0; k < 16; k++) {
        const a = k / 16 * Math.PI * 2, px = x + Math.sin(a) * D, pz = z + Math.cos(a) * D;
        if (!IB.Zones.isOpen(Zn, px, pz) || !IB.Zones.isOpen(Zn, x + Math.sin(a) * 6, z + Math.cos(a) * 6)) continue;
        if (!(world.los(px, 1.6, pz, x, 0.4, z) && world.los(px, 1.6, pz, x, 1.5, z))) continue;
        const sc = -Math.hypot(x - (Zn.ox + Zn.w / 2), z - (Zn.oz + Zn.h / 2));
        if (!best || sc > best.sc) best = { x, z, a, sc, clear: C };
      }
    }
    return best;
  });
  if (!spot) throw new Error('no open spot');
  S.log('spot', JSON.stringify(spot));
  await takeOverLoop(pg);

  // ---------- portraits: enemy in its review pose, game camera = player eye ----------
  const portrait = (type, dist, turn, level) => pg.evaluate(({ type, dist, turn, level, spot, seed }) => {
    const G = IB.Game, AI = IB.AI, p = G.player, v = AI.VIS[type];
    AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); window.__cam = null;
    __seed(seed); AI.setLevel(level || 1);
    G.run.started = false; G.run.introT = 1e9;
    const px = spot.x + Math.sin(spot.a) * dist, pz = spot.z + Math.cos(spot.a) * dist;
    const r = AI._spawnOrig(type, spot.x, spot.z, 0, px, pz, { pose: true });
    r.x = spot.x; r.z = spot.z; r.vx = r.vz = 0;
    if (v.flying) r.y = Math.min(r.hy, Math.max(0.2, 1.45 - (v.y0 + v.y1) / 2));   // flyers: body centre brought down to eye level for the portrait (in play they hover at def.hover)
    r.yaw = Math.atan2(px - r.x, pz - r.z) + turn;
    const cy = r.y + (v.y0 + v.y1) / 2;
    p.x = px; p.z = pz; p.y = 0; p.vx = p.vz = 0; p.yaw = Math.atan2(-(r.x - px), -(r.z - pz)); p.pitch = Math.atan2(cy - 1.55, dist);
    __step(4);
    const q = n => Math.round(n * 1000) / 1000;
    return { enemy: type, enemyState: r.state, enemyPos: [q(r.x), q(r.y), q(r.z)], enemyYaw: q(r.yaw), distance: dist, turnDeg: Math.round(turn * 180 / Math.PI), aiLevel: AI.level, flying: !!v.flying,
      hoverInPlay: v.flying ? q(r.hy) : 0, variant: { armour: r.armour, tint: r.tintHex !== undefined ? '#' + ('000000' + r.tintHex.toString(16)).slice(-6) : null, torso: r.torso, helm: r.helm, elem: r.elem, weaponId: r.weaponId, launcher: r.launcher, kind: r.kind },
      hitCapsule: { radius: v.radius, y0: v.y0, y1: v.y1 } };
  }, { type, dist, turn, level, spot, seed: SEED });

  if (ONLY.includes('portraits')) {
    for (const type of TYPES) {
      for (const [tag, dist, turn] of [['front', 6, 0], ['34', 6, 0.7], ['close-front', 2.8, 0], ['close-34', 2.8, 0.7], ['close-back', 2.8, 2.5]]) {
        const m = await portrait(type, dist, turn, 1);
        await S.shot(pg, type + '-' + tag, Object.assign({ kind: 'portrait', view: tag, hud: false, viewmodelShown: false, note: 'review pose (AI state "pose": no brain, rest animation), game camera at the player eye' }, m));
      }
    }
    // turnaround: the three 2.8 m views side by side, cropped to the enemy at native pixels (this is what the library keeps;
    // the three full frames are left out by tools/ref/exclude.txt)
    for (const type of TYPES) turnaround(S, type);
    // late-game skins (look only): Crawler from level 20, Blade Bot from level 30
    for (const type of ['crawler', 'blader'].filter(t => TYPES.includes(t))) {
      const m = await portrait(type, 2.8, 0.7, 35);
      await S.shot(pg, type + '-close-34-level35skin', Object.assign({ kind: 'portrait', view: 'close-34', hud: false, viewmodelShown: false, note: 'advanced skin used at high campaign levels (crawler from 20, blade bot from 30)' }, m));
    }
  }

  // ---------- lineup: every type side by side, 7 m ----------
  if (ONLY.includes('lineup')) {
    const m = await pg.evaluate(({ types, spot, seed }) => {
      const G = IB.Game, AI = IB.AI, p = G.player;
      AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); window.__cam = null; __seed(seed); AI.setLevel(1);
      G.run.started = false; G.run.introT = 1e9;
      const dist = 8.5, px = spot.x + Math.sin(spot.a) * dist, pz = spot.z + Math.cos(spot.a) * dist;
      const fx = (spot.x - px) / dist, fz = (spot.z - pz) / dist, ux = fz, uz = -fx, n = types.length, out = [];
      types.forEach((type, i) => {
        const s = (i - (n - 1) / 2) * 1.25, x = spot.x + ux * s, z = spot.z + uz * s;
        const r = AI._spawnOrig(type, x, z, 0, px, pz, { pose: true }); if (!r) return;
        const v = AI.VIS[type];
        r.x = x; r.z = z; if (v.flying) r.y = Math.min(r.hy, Math.max(0.2, 1.45 - (v.y0 + v.y1) / 2)); r.yaw = Math.atan2(px - x, pz - z);
        out.push({ enemy: type, pos: [+x.toFixed(2), +r.y.toFixed(2), +z.toFixed(2)] });
      });
      p.x = px; p.z = pz; p.y = 0; p.yaw = Math.atan2(-fx, -fz); p.pitch = -0.06;
      __step(4);
      return out;
    }, { types: TYPES, spot, seed: SEED });
    await S.shot(pg, 'lineup', { kind: 'lineup', enemies: m, hud: false, viewmodelShown: false, note: 'left to right in the order of "enemies"; review pose; flyers brought down so their body centre is at 1.45 m' });
  }

  // ---------- motion strips: the live enemy fighting the player ----------
  if (ONLY.includes('strips')) {
    const tmp = path.join(S.outDir, 'strip-frames'); fs.mkdirSync(tmp, { recursive: true });
    const CROP = { x: Math.round(VW / 2 - 270), y: Math.round(VH / 2 - 300), width: 540, height: 600 };
    const begin = (type) => pg.evaluate(({ type, spot, seed }) => {
      const G = IB.Game, AI = IB.AI, p = G.player, v = AI.VIS[type];
      AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); AI.clear && AI.clear();
      if (IB.Projectiles.clear) IB.Projectiles.clear();
      __seed(seed); AI.setLevel(1);
      const dist = 9, px = spot.x + Math.sin(spot.a) * dist, pz = spot.z + Math.cos(spot.a) * dist;
      p.x = px; p.z = pz; p.y = 0; p.vx = p.vz = 0; p.yaw = Math.atan2(-(spot.x - px), -(spot.z - pz)); p.pitch = 0; p.protect = 1e9; p.health = p.maxHp;
      G.run.started = true; G.run.introT = 0; G.dead = false;
      const z = G.level.zones[G.zone]; z.state = 'active'; z.clearT = -1;
      const r = AI._spawnOrig(type, spot.x, spot.z, G.zone, px, pz, {});
      r.state = 'alert'; r.st = 0; r.x = spot.x; r.z = spot.z; r.y = v.flying ? r.hy : 0; r.vx = r.vz = 0; r.can = null;   // awake: it has just noticed the player
      window.__r = r; window.__f = 0; window.__last = { x: r.x, y: r.y, z: r.z };
      window.__label = () => { const r = window.__r; return !r.on ? 'dead' : r.state + (r.act ? ':' + r.act : ''); };
      window.__track = () => {
        const r = window.__r, v = AI.VIS[r.type]; if (r.on) window.__last = { x: r.x, y: r.y, z: r.z };
        const L = window.__last, dx = p.x - L.x, dz = p.z - L.z, d = Math.hypot(dx, dz) || 1, a = Math.atan2(dx, dz) + 50 * Math.PI / 180, cy = L.y + (v.y0 + v.y1) / 2;
        const D = Math.max(2.6, (v.y1 - v.y0) * 1.9);
        window.__cam = { dist: D, pos: [L.x + Math.sin(a) * D, Math.max(0.5, cy + 0.3), L.z + Math.cos(a) * D], at: [L.x, cy, L.z] };
      };
      // sim only (no draw): returns the label of every frame
      window.__run = (n) => { const out = []; for (let i = 0; i < n; i++) { const z = G.level.zones[G.zone]; z.state = 'active'; z.clearT = -1; p.x = px; p.z = pz; p.health = p.maxHp; __step(1, false, true); window.__f++; out.push(__label()); if (window.__r.on) window.__last = { x: window.__r.x, y: window.__r.y, z: window.__r.z }; } return out; };
      return true;
    }, { type, spot, seed: SEED });
    for (const type of TYPES) {
      // pass 1: timeline (no drawing)
      await begin(type);
      const labels = await pg.evaluate((n) => __run(n), Math.round(SECONDS * 60));
      const runs = []; labels.forEach((l, i) => { const k = runs[runs.length - 1]; if (k && k.label === l) k.end = i + 1; else runs.push({ label: l, start: i + 1, end: i + 1 }); });
      const seen = new Set(), first = [];
      for (const r of runs) { if (seen.has(r.label) || r.label === 'idle' || r.label === 'alert') continue; seen.add(r.label); first.push(r); }
      let picks = [];
      for (const r of first) {
        const len = r.end - r.start + 1;
        if (r.label === 'dead') { picks.push(Math.min(r.start + 4, r.end)); continue; }
        if (len > 40 && /^(chase|keep|hover|patrol|strafe)$/.test(r.label)) { picks.push(r.start + 10, r.start + 24); } else picks.push(r.start + Math.floor(len * 0.45));
      }
      picks = [...new Set(picks)].sort((a, b) => a - b);
      // too few: add frames spread over the longest runs; too many: keep an even spread
      if (picks.length < 6) { const longest = runs.filter(r => r.label !== 'idle' && r.label !== 'dead').sort((a, b) => (b.end - b.start) - (a.end - a.start)); let i = 0; while (picks.length < 6 && longest.length && i < 24) { const r = longest[i % longest.length], f = r.start + Math.floor((r.end - r.start) * (0.2 + 0.6 * ((i * 0.37) % 1))); if (!picks.includes(f) && picks.every(q => Math.abs(q - f) > 5)) picks.push(f); i++; } picks.sort((a, b) => a - b); }
      if (picks.length > 6) { const keep = []; for (let i = 0; i < 6; i++) keep.push(picks[Math.round(i * (picks.length - 1) / 5)]); picks = [...new Set(keep)]; }
      S.log(type, 'timeline', runs.map(r => r.label + '@' + r.start + '-' + r.end).slice(0, 30).join(' '), '| picks', picks.join(','));
      // pass 2: same seed, draw the picked frames
      await begin(type);
      const files = [], labs = [], frames = []; let at = 0;
      for (const f of picks) {
        const info = await pg.evaluate((n) => {
          if (n > 1) __run(n - 1);
          __track(); const z = IB.Game.level.zones[IB.Game.zone]; z.state = 'active'; z.clearT = -1; __step(1); window.__f++;
          const r = window.__r, q = v => typeof v === 'number' ? Math.round(v * 1000) / 1000 : v, o = {};
          ['state', 'st', 'act', 'x', 'y', 'z', 'yaw', 'vx', 'vz', 'walk', 'aim', 'crouch', 'tilt', 'hop', 'fuse', 'flash', 'gunOut', 'kick', 'lid', 'legMove', 'legRel', 'twist', 'throwL', 'pod', 'thrust', 'spin', 'hp', 'shield'].forEach(k => { if (r[k] !== undefined && typeof r[k] !== 'object') o[k] = q(r[k]); });
          o.on = r.on; o.label = __label(); o.frame = window.__f; o.camera = { pos: window.__cam.pos.map(q), lookAt: window.__cam.at.map(q), dist: q(window.__cam.dist) };
          o.player = [q(IB.Game.player.x), 0, q(IB.Game.player.z)];
          return o;
        }, f - at);
        at = f;
        const file = path.join(tmp, type + '-' + f + '.png');
        await pg.screenshot({ path: file, clip: CROP, timeout: 300000 });
        files.push(file); labs.push('f' + f + ' ' + (f / 60).toFixed(2) + 's ' + info.label); frames.push(info);
      }
      strip(files, path.join(S.outDir, type + '-strip.jpg'), labs, 400);
      const st = await S.readState(pg);
      S.record(type + '-strip.jpg', { kind: 'strip', enemy: type, url: pg.refUrl, plan: st.plan, zone: st.zone, viewport: [VW, VH], cropPx: CROP, fovVertical: st.camera.fovVertical, aiLevel: 1, randomSeed: SEED,
        hud: false, viewmodelShown: false, playerStandsAt: frames[0] ? frames[0].player : null, enemyStartsAt: [spot.x, 0, spot.z], startDistance: 9,
        timeline: runs.slice(0, 60).map(r => [r.label, r.start, r.end]), frames,
        note: 'live AI at 60 fixed steps/s from frame 0 (enemy placed in state alert = it has just noticed the player, 9 m from a standing, invulnerable player). Tracking camera: max(2.6, 1.9 x body height) m from the enemy (frames[].camera.dist), 50 deg off the enemy->player line, looking at its centre. Effects that billboard to the game camera (tracers, flashes) face the player, not this camera.' });
      S.log('strip', type);
    }
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 8).join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
