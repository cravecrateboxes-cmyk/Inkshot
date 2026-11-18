// Inkbolt reference shots: VFX (muzzle flash, tracers, impacts, robot wrecks, blast, frag can, rocket, shock / acid,
// Undercover cloak, enemy fire). "mountains" map, HUD hidden, viewmodel on, frame loop stepped at exactly 1/60 s.
//   node tools/ref/vfx.js <outdir>
// Env: ONLY=muzzle,hits,deaths,blast,grenade,rocket,status,cloak,enemyfire (default all)   PLAN (default mountains)   SEED (default 12)
// Staging follows Inkbolt's own tests/e2e/vfx-shots.js: the player stands on the most open patch of zone 0 and looks
// down its longest clear line; things are placed "ahead" (metres forward, metres to the right).
// Every effect that lasts is shot at several frames and also joined into a strip (<name>-strip.jpg).
const path = require('path'), fs = require('fs');
const { session, takeOverLoop, strip } = require('./lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node vfx.js <outdir>'); process.exit(2); }
const PLAN = process.env.PLAN || 'mountains', SEED = +(process.env.SEED || 12);
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const want = k => !ONLY || ONLY.includes(k);

(async () => {
  const S = await session(OUT, { category: 'vfx', script: 'vfx.js', env: { PLAN, SEED } });
  const pg = await S.open({ plan: PLAN });
  await pg.waitForTimeout(2500);
  await pg.evaluate(() => {
    const G = IB.Game, AI = IB.AI;
    window.__seed = (a) => { Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    while (!IB.LightGrid.idle()) IB.LightGrid.work(50);
    ['hud', 'touch', 'menuBtn', 'pauseBtn'].forEach(id => { const el = document.getElementById(id); if (el) el.style.visibility = 'hidden'; });
    G.run.started = true; G.run.introT = 0;
  });
  await takeOverLoop(pg);
  const stage = await pg.evaluate(() => {
    const G = IB.Game, AI = IB.AI, p = G.player, w = G.level.world, z = G.level.zones[G.zone], N = z.nav;
    AI.robots.forEach(r => { if (r.on) { r.on = false; r.state = 'off'; } });
    G.level.zones.forEach(zz => { zz.queue.length = 0; zz.plan = Object.assign({}, zz.plan, { waves: [[]] }); zz.wave = 0; });
    (G.pickups || []).forEach(pk => { pk.on = false; if (pk.mesh) pk.mesh.visible = false; });
    const open = (i, j) => i >= 0 && j >= 0 && i < N.nx && j < N.nz && !N.blocked[j * N.nx + i];
    let bestC = null, bs = -1;
    for (let j = 8; j < N.nz - 8; j += 3) for (let i = 8; i < N.nx - 8; i += 3) {
      if (!open(i, j)) continue; let r = 2; while (r < 12 && IB.Boom.clearPatch(open, i, j, r + 2)) r += 2;
      const x = z.ox + (i + 0.5) * 0.5, zz = z.oz + (j + 0.5) * 0.5;
      if (Math.hypot(x - z.entry.x, zz - z.entry.z) < 5) continue;
      if (r > bs) { bs = r; bestC = { x: x, z: zz }; }
    }
    if (bestC) { p.x = bestC.x; p.z = bestC.z; }
    let best = 0, by = 0;
    for (let k = 0; k < 24; k++) { const yaw = k / 24 * Math.PI * 2, dx = -Math.sin(yaw), dz = -Math.cos(yaw); const h = w.ray(p.x, 0.6, p.z, dx, 0, dz, 40), h2 = w.ray(p.x, 1.5, p.z, dx, 0, dz, 40); const d = Math.min(h ? h.t : 40, h2 ? h2.t : 40); if (d > best) { best = d; by = yaw; } }
    p.yaw = by; p.pitch = -0.08;
    const back = Math.min(3, best * 0.15); p.x += Math.sin(by) * back; p.z += Math.cos(by) * back;
    window.__home = { x: p.x, z: p.z, yaw: by };
    window.__ahead = (d, side) => { const dx = -Math.sin(by), dz = -Math.cos(by); return { x: __home.x + dx * d - dz * (side || 0), z: __home.z + dz * d + dx * (side || 0) }; };
    window.__spawn = (type, d, side, o) => {
      const a = __ahead(d, side); AI.spawn(type, a.x, a.z, G.zone, p.x, p.z, Object.assign({ pose: true }, o || {}));
      const r = AI.robots.filter(q => q.on && q.type === type).pop(); r.yaw = Math.atan2(p.x - r.x, p.z - r.z); return r;
    };
    // back to a clean stage: robots, shots, smoke and decals from the last scene are gone
    window.__reset = (seed, pitch) => {
      AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); if (AI.clear) AI.clear();
      if (IB.Projectiles.clear) IB.Projectiles.clear(); if (IB.Throwables) IB.Throwables.clear(); if (IB.Boom.clear) IB.Boom.clear();
      if (IB.Status && IB.Status.clear) IB.Status.clear();
      IB.Input.fire = false; IB.Input.aim = false;
      p.x = __home.x; p.z = __home.z; p.yaw = __home.yaw; p.pitch = pitch === undefined ? -0.08 : pitch; p.vx = p.vz = 0; p.protect = 1e9; p.health = p.maxHp;
      G.ws.recoilP = G.ws.recoilY = 0; G.shake = 0; G.trauma = 0;
      G.level.zones[G.zone].state = 'active';
      __step(150, false, true); __seed(seed); __step(2, false, true);
    };
    window.__gun = (id) => { const W = IB.Weapons, s = G.ws; W.give(s, id); W.equip(s, id, true); s.state = 'idle'; const g = W.current(s); if (g) { g.mag = W.magSize(s, g.def); } s.next = 0; };
    return { home: __home, clearLine: best };
  });
  S.log('stage', JSON.stringify(stage));
  const tmp = path.join(S.outDir, 'strip-frames'); fs.mkdirSync(tmp, { recursive: true });
  const FX_CROP = { x: 360, y: 110, width: 560, height: 420 };
  const base = { hud: false, viewmodelShown: true, stage: { playerAt: [stage.home.x, 0, stage.home.z], yaw: stage.home.yaw }, randomSeed: SEED };
  // series(name, [[tag, framesToStepBefore, label], ...], meta): one JPEG per frame + a strip
  const series = async (name, frames, meta, o) => {
    const files = [], labels = []; let total = 0;
    for (const [tag, n, label] of frames) {
      if (n) await pg.evaluate(n => __step(n), n); total += n;
      await S.shot(pg, name + '-' + tag, Object.assign({ effect: name, frame: total, timeSeconds: +(total / 60).toFixed(3), state: label }, base, meta));
      files.push(path.join(S.outDir, name + '-' + tag + '.jpg')); labels.push(tag + ' +' + total + 'f ' + (label || ''));
    }
    if (files.length > 1 && !(o && o.noStrip)) {
      const crop = o && o.crop ? FX_CROP : null;   // effects 5-10 m away are small in the frame: the strip shows the middle of the screen at native pixels
      strip(files, path.join(S.outDir, name + '-strip.jpg'), labels.map(l => l.slice(0, 44)), crop ? 420 : 300, crop);
      S.record(name + '-strip.jpg', Object.assign({ kind: 'strip', effect: name, frames: frames.map(f => f[0]), cropPx: crop }, base, meta));
    }
  };

  if (want('muzzle')) {
    await pg.evaluate((seed) => { __reset(seed, -0.25); __gun('buzz'); IB.Input.fire = true; IB.Input.firePressed = true; }, SEED);
    await series('muzzle-smg', [['f1', 1, 'first shot: flash full'], ['f2', 1, 'flash second frame (smaller)'], ['f9', 7, 'auto fire: tracers, casings, ground hits']], { weapon: 'buzz', pitch: -0.25, note: 'KV-9 Buzzsaw held on full auto, aimed at the snow 0.25 rad down: muzzle star + side flares + cone, casings, tracers, impact puffs and decals' });
    await pg.evaluate(() => { IB.Input.fire = false; });
    await pg.evaluate((seed) => { __reset(seed, -0.04); __gun('rivet'); IB.Input.fire = true; IB.Input.firePressed = true; }, SEED + 1);
    await series('tracer-rifle', [['f1', 1, 'first shot'], ['f3', 2, ''], ['f6', 3, 'tracers in flight down the range']], { weapon: 'rivet', pitch: -0.04, note: 'AR-22 Rivet on full auto down the open line: tracers (IB.Boom.tracer) and far impacts' });
    await pg.evaluate(() => { IB.Input.fire = false; });
    await pg.evaluate((seed) => { __reset(seed, -0.06); __gun('scrapper'); IB.Input.fire = true; IB.Input.firePressed = true; }, SEED + 2);
    await series('muzzle-shotgun', [['f1', 1, 'shot: flash full, pellets out'], ['f4', 3, 'pump, smoke']], { weapon: 'scrapper', pitch: -0.06, note: 'SG-9 Scrapper: the biggest flash (class scale 1.7), pellet tracers' }, { noStrip: true });
    await pg.evaluate(() => { IB.Input.fire = false; });
  }
  if (want('hits')) {
    await pg.evaluate((seed) => { __reset(seed, -0.06); __gun('buzz'); const r = __spawn('gunner', 6, 0); r.state = 'idle'; r.hp = 1e6; r.maxHp = 1e6; IB.AI.update = (function (u) { window.__aiU = u; return function () {}; })(IB.AI.update); __step(3); IB.Input.fire = true; IB.Input.firePressed = true; }, SEED + 3);
    await series('impact-robot', [['f2', 2, 'first hits'], ['f5', 3, ''], ['f9', 4, 'sparks, hit flash, chips']], { weapon: 'buzz', target: { enemy: 'gunner', ahead: 6 }, note: 'SMG stream into a Gunner 6 m ahead (it cannot die): hit sparks, body flash (IB.Boom.robotHit)' }, { crop: true });
    await pg.evaluate(() => { IB.Input.fire = false; IB.AI.update = window.__aiU; });
    // world impacts: a wall / cover close by
    const wall = await pg.evaluate((seed) => {
      __reset(seed, -0.02); __gun('rivet');
      const G = IB.Game, p = G.player, w = G.level.world; let best = null;
      for (let k = 0; k < 48; k++) { const yaw = k / 48 * Math.PI * 2, dx = -Math.sin(yaw), dz = -Math.cos(yaw), h = w.ray(p.x, 1.2, p.z, dx, 0, dz, 30); if (h && h.t > 2.5 && (!best || h.t < best.t)) best = { t: h.t, yaw }; }
      if (best) { p.yaw = best.yaw; p.pitch = -0.05; }
      __step(3); IB.Input.fire = true; IB.Input.firePressed = true;
      return best;
    }, SEED + 4);
    await series('impact-world', [['f3', 3, 'first hits'], ['f8', 5, 'bullet holes, dust, sparks']], { weapon: 'rivet', wall, note: 'rifle fire into the nearest solid thing (' + (wall ? wall.t.toFixed(1) + ' m away' : 'none found') + '): IB.Boom.impact puffs + decals' }, { noStrip: true });
    await pg.evaluate(() => { IB.Input.fire = false; });
  }
  if (want('deaths')) {
    await pg.evaluate((seed) => { __reset(seed); __gun('pip'); window.__r = [__spawn('crawler', 6.5, -1.6), __spawn('gunner', 8, 1.4), __spawn('crawler', 9.5, 0.2)]; __step(2); IB.AI.kill(__r[0], IB.Game.onKill); }, SEED + 5);
    await series('death-crawler', [['f4', 4, 'crawler wreck: burst'], ['f10', 6, 'parts + ink silhouette tipping'], ['f24', 14, 'smoke, gems']], { robots: [['crawler', 6.5, -1.6], ['gunner', 8, 1.4], ['crawler', 9.5, 0.2]], note: 'IB.AI.kill on the near crawler (level 1 intensity)' }, { crop: true });
    await pg.evaluate(() => { IB.AI.kill(__r[1], IB.Game.onKill); IB.AI.kill(__r[2], IB.Game.onKill); });
    await series('death-pair', [['f7', 7, 'gunner + far crawler wrecked'], ['f23', 16, 'smoke']], { note: 'the other two killed on the same frame' }, { noStrip: true });
    await pg.evaluate((seed) => { __reset(seed, 0.12); window.__d = __spawn('drone', 7, 0); __step(3); IB.AI.kill(__d, IB.Game.onKill); }, SEED + 6);
    await series('death-drone', [['f3', 3, 'drone shot'], ['f20', 17, 'falling, spinning'], ['f40', 20, 'ground']], { robots: [['drone', 7, 0]], pitch: 0.12 }, { crop: true });
  }
  if (want('blast')) {
    await pg.evaluate((seed) => { __reset(seed); __gun('pip'); const a = __ahead(7, 0.5); IB.Projectiles.explode(a.x, 0.45, a.z, 3, 0, 0, { type: 'bomber' }); }, SEED + 7);
    await series('explosion', [['f2', 2, 'flash'], ['f5', 3, 'fireball + word'], ['f9', 4, 'ring, debris'], ['f16', 7, 'smoke rising'], ['f30', 14, 'smoke'], ['f55', 25, 'scorch left']], { at: { ahead: 7, side: 0.5, y: 0.45 }, radius: 3, note: 'IB.Projectiles.explode(x, 0.45, z, R = 3, type bomber): the standard blast (bomber, canister, frag)' }, { crop: true });
  }
  if (want('grenade')) {
    const g = await pg.evaluate((seed) => { __reset(seed, 0.02); __gun('rivet'); const G = IB.Game; G.slot = G.slot || {}; G.slot.frag = true; G.grenades = 3; IB.Weapons.throwStart(G.ws); const d = G.ws.throwing.dur; return { dur: d, release: Math.round(d * 60 * 0.52) }; }, SEED + 8);
    await series('grenade', [['hand', Math.round(g.dur * 60 * 0.4), 'can in the support hand (40% of the throw)'], ['air', g.release - Math.round(g.dur * 60 * 0.4) + 12, '12 frames after release: in the air']], { weapon: 'frag', throwSeconds: g.dur, note: 'G: frag can thrown along the view (speed 18 x 0.68, lift 4 x 0.8)' }, { noStrip: true });
    const land = await pg.evaluate(() => { let n = 0; const T = IB.Throwables; while (n < 400 && T.live() > 0) { __step(1, false, true); n++; if (T.live() > 0) { const c = T.list.find(q => q.on); window.__canPos = [c.x, c.y, c.z]; window.__fuse = c.fuse !== undefined ? c.fuse : (c.t !== undefined ? c.t : null); } if (n === 45) break; } return { n, pos: window.__canPos, live: T.live() }; });
    await pg.evaluate(() => { IB.Game.player.pitch = -0.12; __step(1); });
    await S.shot(pg, 'grenade-ground', Object.assign({ effect: 'grenade', state: 'the can on the ground: blinking fuse light and the red reach ring', framesAfterRelease: 12 + land.n, canAt: land.pos }, base));
    const boom = await pg.evaluate(() => { let n = 0; const T = IB.Throwables; while (n < 400 && T.live() > 0) { __step(1, false, true); n++; } return n; });
    await series('grenade-blast', [['f3', 3, 'burst'], ['f8', 5, 'fireball'], ['f20', 12, 'smoke']], { framesFuseAfterGround: boom, canAt: land.pos }, { crop: true });
  }
  if (want('rocket')) {
    const ok = await pg.evaluate((seed) => { __reset(seed, 0.0); __TEST__.giveLauncher('hothead', { elem: 'none' }); __TEST__.setRockets && __TEST__.setRockets(20); const G = IB.Game; IB.Weapons.equip(G.ws, 'hothead', true); G.ws.state = 'idle'; const g = IB.Weapons.current(G.ws); g.mag = Math.max(1, g.mag); __step(20, false, true); IB.Input.fire = true; IB.Input.firePressed = true; __step(1); IB.Input.fire = false; return { cur: G.ws.cur, st: __TEST__.launcherState() }; }, SEED + 9);
    await S.shot(pg, 'rocket-launch-f1', Object.assign({ effect: 'rocket', frame: 1, state: 'RL-3 Hothead fired: launch flash, back-blast', weapon: 'hothead', launcher: ok }, base));
    await series('rocket', [['f6', 5, 'rocket leaving: exhaust glow + smoke trail'], ['f14', 8, 'down range']], { weapon: 'hothead' }, { noStrip: true });
    const fl = await pg.evaluate(() => { let n = 0; while (n < 600 && __TEST__.launcherState().inFlight > 0) { __step(1, false, true); n++; } return n; });
    await series('rocket-blast', [['f3', 3, 'impact'], ['f9', 6, 'fireball'], ['f24', 15, 'smoke']], { framesOfFlightAfterF14: fl, weapon: 'hothead' }, { crop: true });
  }
  if (want('status')) {
    await pg.evaluate((seed) => {
      __reset(seed, -0.05); __gun('pip');
      const a = __spawn('crawler', 5, -1.2), b = __spawn('gunner', 6, 1.2), c = __spawn('crawler', 7.5, 0.3);
      [a, b, c].forEach(r => { r.state = 'idle'; r.hp = r.maxHp = 1e6; });
      IB.AI.update = (function (u) { window.__aiU = u; return function () {}; })(IB.AI.update);
      IB.Status.apply(a, 'shock', 5, 30); IB.Status.apply(b, 'acid', 5, 30); window.__s = [a, b, c];
      __step(20);
    }, SEED + 10);
    await S.shot(pg, 'status-shock-acid', Object.assign({ effect: 'status', state: 'left crawler shocked (electric arcs), gunner on the right coated in acid (drips), 20 frames in', robots: [['crawler', 5, -1.2, 'shock'], ['gunner', 6, 1.2, 'acid'], ['crawler', 7.5, 0.3, 'none']] }, base));
    await pg.evaluate(() => { const [a, b, c] = __s; IB.Boom.lightning(a.x, 0.6, a.z, c.x, 0.6, c.z); IB.Boom.lightning(c.x, 0.6, c.z, b.x, 0.7, b.z); IB.Boom.chainBurst(b.x, b.z, 3); });
    await series('skill-chain-lightning', [['f2', 2, 'lightning between the three robots + chain burst'], ['f6', 4, 'fading']], { note: 'IB.Boom.lightning x2 + IB.Boom.chainBurst(R=3): the chain / shock skill effect' }, { noStrip: true });
    await pg.evaluate(() => { IB.AI.update = window.__aiU; });
  }
  if (want('cloak')) {
    const st = await pg.evaluate((seed) => {
      __reset(seed, -0.05); __gun('pip');
      const a = __spawn('crawler', 5, -1.2), b = __spawn('gunner', 7, 1.2); [a, b].forEach(r => { r.state = 'idle'; r.hp = r.maxHp = 1e6; });
      __TEST__.setSkills({ undercover: 1 }); __step(5, false, true);
      const ok = IB.SkillFX.tryCloak(IB.Game.player); __step(45);
      return { ok, cloak: IB.SkillFX.cloakState() };
    }, SEED + 11);
    await S.shot(pg, 'skill-undercover-cloak', Object.assign({ effect: 'skill', state: 'Undercover (F) 0.75 s in: the screen in comic black / grey / white, robots outlined in glowing red', cloak: st, hud: false }, base));
    await pg.evaluate(() => { document.getElementById('hud').style.visibility = ''; __step(2); });
    await S.shot(pg, 'skill-undercover-cloak-hud', Object.assign({ effect: 'skill', state: 'the same with the HUD on (cloak badge + timer)', cloak: st }, base, { hud: true }));
    await pg.evaluate(() => { document.getElementById('hud').style.visibility = 'hidden'; IB.SkillFX.cloakT = 0.01; __step(30, false, true); __TEST__.setSkills({}); });
  }
  if (want('enemyfire')) {
    for (const [type, dist] of [['gunner', 9], ['soldier', 10]]) {
      const r = await pg.evaluate(([type, dist, seed]) => {
        __reset(seed, 0.0); __gun('pip');
        const G = IB.Game, AI = IB.AI, p = G.player, a = __ahead(dist, 0.6);
        const r = AI.spawn(type, a.x, a.z, G.zone, p.x, p.z, {}); r.state = 'alert'; r.st = 0; r.x = a.x; r.z = a.z; r.y = 0; r.can = null;
        let n = 0; const live = () => IB.Projectiles.boltCount || 0;
        while (n < 900 && !(live() > 0)) { p.x = __home.x; p.z = __home.z; p.health = p.maxHp; __step(1, false, true); n++; }
        return { frames: n, live: live(), state: r.state, act: r.act || '' };
      }, [type, dist, SEED + 12]);
      await series('enemyfire-' + type, [['f2', 2, 'first bolt out: muzzle flash'], ['f8', 6, 'bolts / tracers in flight toward the player']], { enemy: type, ahead: dist, framesUntilFirstShot: r.frames, note: 'live ' + type + ' ' + dist + ' m ahead opening fire on the standing player' }, { noStrip: true });
    }
  }
  fs.rmSync(tmp, { recursive: true, force: true });
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 8).join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
