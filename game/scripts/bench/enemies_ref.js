// Inkbolt reference capture for the ENEMIES port (game/scripts/enemies): numbers and pictures from the RUNNING game.
//   node game/scripts/bench/enemies_ref.js <outdir>            (never inside the Inkbolt checkout)
// Env: TYPES=crawler,gunner,...   SHOTS=0 (numbers only)   PLAN (default mountains)
// The real IB.AI / IB.Troops / IB.Jets / IB.TrooperRig code runs one robot at a time against a scripted player on a flat
// stub world (no walls: query -> [], floorAt -> 0, los -> true, ray -> null), with Math.random replaced by a seeded
// mulberry32 and effects / sound / projectiles stubbed so they draw no random numbers. The Godot port runs the same
// scenario with the same generator (game/scripts/test/enemies_compare.gd): every number below must come out the same.
// Per run the dump holds: every frame's robot state (state, act, position, yaw, velocity, hp, animation values), every
// 3rd frame the instance matrix of every drawn part (rigid robots), the corpse matrix, or the world positions of the
// trooper rig's bones; the events (hurt, fire, explode, kill); and for the frames in `shots` a screenshot (PNG, the
// tracking camera of tools/ref/enemies.js) with its camera. Portrait runs (pose: true) shoot the review pose from 6 m.
const path = require('path'), fs = require('fs');
const { session, takeOverLoop, clearRobots, hideUI } = require('/home/user/inkshot/tools/ref/lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node enemies_ref.js <outdir>'); process.exit(2); }
const PLAN = process.env.PLAN || 'mountains', SHOTS = process.env.SHOTS !== '0';
const VW = 1280, VH = 720, CROP = { x: VW / 2 - 270, y: VH / 2 - 300, width: 540, height: 600 };
const BONES = ['DEF-hips', 'DEF-spine003', 'DEF-head', 'DEF-handL', 'DEF-handR', 'DEF-forearmL', 'DEF-forearmR', 'DEF-shinL', 'DEF-shinR', 'DEF-footL', 'DEF-footR', 'TROOPER_MUZZLE'];

function runs(types) {
  const out = [];
  const live = (name, type, set, extra) => out.push(Object.assign({ name, type, seed: 5, level: 1, frames: 660, dist: 9, set: set || {},
    events: [[330, 'damage', 0.3, 0, -3], [480, 'kill']], player: 'static' }, extra || {}));
  types.forEach(t => {
    if (t === 'blader') { live('blader-katana', t, { weaponId: 'katana', reach: 1.5 }); live('blader-eaxe', t, { weaponId: 'eaxe', reach: 1.32 }); live('blader-kusari', t, { weaponId: 'kusari', reach: 1.5 }); }
    else if (t === 'rocketeer') { live('rocketeer-hothead', t, { launcher: 'hothead' }); live('rocketeer-murmur', t, { launcher: 'murmur' }); }
    else live(t, t);
    // a second run against a strafing player (lead, turning, orbiting), other seed
    live(t + '-strafe', t, t === 'blader' ? { weaponId: 'katana', reach: 1.5 } : t === 'rocketeer' ? { launcher: 'hothead' } : {}, { seed: 11, player: 'strafe', frames: 480, events: [[400, 'kill']], noShots: true });
    out.push({ name: t + '-front', type: t, seed: 5, level: 1, pose: true, dist: 6, turn: 0, frames: 4 });
    out.push({ name: t + '-34', type: t, seed: 5, level: 1, pose: true, dist: 6, turn: 0.7, frames: 4 });
  });
  ['crawler', 'blader'].filter(t => types.includes(t)).forEach(t => out.push({ name: t + '-34-level35', type: t, seed: 5, level: 35, pose: true, dist: 2.8, turn: 0.7, frames: 4 }));
  return out;
}

(async () => {
  const S = await session(OUT, { category: 'enemies', script: 'enemies_ref.js', w: VW, h: VH });
  const pg = await S.open({ plan: PLAN });
  await pg.waitForTimeout(2500);
  await clearRobots(pg);
  await hideUI(pg);
  const TYPES = process.env.TYPES ? process.env.TYPES.split(',') : await pg.evaluate(() => Object.keys(IB.AI.types));
  await takeOverLoop(pg);
  const info = await pg.evaluate((BONES) => {
    const G = IB.Game, AI = IB.AI, R = IB.Render, TR = IB.TrooperRig, noop = function () {};
    while (!IB.LightGrid.idle()) IB.LightGrid.work(50);
    (G.pickups || []).forEach(pk => { pk.on = false; if (pk.mesh) pk.mesh.visible = false; });
    (G.weaponStands || []).forEach(w => { w.taken = true; w.group.visible = false; });
    const H = window.__H = { ev: [], f: 0, k: 0, base: 1e6, rn: 0 };
    window.__seed = (a) => { H.rn = 0; Math.random = function () { H.rn++; a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    // effects, sound and projectiles: present (the JS guards read true) but silent and without random numbers
    Object.keys(IB.FX).forEach(k => { if (typeof IB.FX[k] === 'function' && k !== 'update' && k !== 'clear' && k !== 'init') IB.FX[k] = noop; });
    Object.keys(IB.Boom).forEach(k => { if (typeof IB.Boom[k] === 'function' && !/^(update|clear|init|levelStart)$/.test(k)) IB.Boom[k] = noop; });
    IB.Audio.play = noop;
    IB.Projectiles.fire = function (x, y, z, dx, dy, dz, speed, dmg, src, vs) { H.ev.push(['fire', H.f, x, y, z, dx, dy, dz, speed, dmg, vs]); return { dmg: dmg, kind: '' }; };
    IB.Projectiles.explode = function (x, y, z, Rr, D, Dr) { H.ev.push(['explode', H.f, x, y, z, Rr, D, Dr]); };
    if (IB.WeaponDrops) { IB.WeaponDrops.melee = noop; IB.WeaponDrops.roll = noop; }
    if (IB.Status) IB.Status.clearRobot = noop;
    const stub = { query: function (a, b, c, d, out) { out.length = 0; return out; }, floorAt: function () { return 0; }, los: function () { return true; }, ray: function () { return null; } };
    IB.Zones.world = stub; H.stub = stub;
    performance.now = function () { return H.base + (H.k * 1000) / 60; };
    G.paused = false; G.run.started = false; G.run.introT = 1e9;
    AI.clear(); H.k++; AI.sync();   // the trooper rig's clock starts from the stubbed time
    const draw0 = R.render;
    H.draw = function (cam) {
      R.camera.position.set(cam.pos[0], cam.pos[1], cam.pos[2]); R.camera.rotation.set(0, 0, 0); R.camera.lookAt(cam.at[0], cam.at[1], cam.at[2]); R.camera.updateMatrixWorld();
      draw0.call(R, false);
    };
    // an open, level spot (the one tools/ref/enemies.js uses)
    const Zn = G.level.zones[0], world = G.level.world, D = 10; let best = null;
    for (let C = 5; C >= 2 && !best; C--) for (let r = C; r < Zn.h - C; r++) for (let c = C; c < Zn.w - C; c++) {
      const x = Zn.ox + c + 0.5, z = Zn.oz + r + 0.5; let ok = true;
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
    H.spot = best;
    const KEYS = ['st', 'walk', 'aim', 'crouch', 'tilt', 'wob', 'lid', 'gunOut', 'kick', 'roll', 'spin', 'bankX', 'bankZ', 'fuse', 'capPop', 'hop', 'flash', 'cool', 'legRel', 'legMove', 'rigPitch', 'rigPush',
      'throwL', 'twist', 'hub', 'spinV', 'bspin', 'lean', 'kR', 'kang', 'fanT', 'pitch', 'rollV', 'legP', 'legR', 'armP', 'armR', 'thrust', 'pod', 'lidA', 'podAim', 'hy', 'air', 'shoulder', 'shield', 'hp'];
    H.KEYS = KEYS;
    const m4 = new THREE.Matrix4(), v3 = new THREE.Vector3();
    H.parts = function (r) {   // instance matrices (3 x 4, column major) of the parts this robot draws
      const T = AI.types[r.type], out = {};
      if (TR.ready && TR.TYPES[r.type]) return out;
      T.partList.forEach(Pt => { for (let k = 0; k < Pt.count; k++) { Pt.mesh.getMatrixAt(r.slot * Pt.count + k, m4); const e = m4.elements; if (e[0] === 0 && e[5] === 0 && e[10] === 0 && e[1] === 0 && e[2] === 0) continue; out[Pt.name + ':' + k] = [e[0], e[1], e[2], e[4], e[5], e[6], e[8], e[9], e[10], e[12], e[13], e[14]]; } });
      return out;
    };
    H.bones = function (Rg) {
      const out = {}, by = {}; Rg.mesh.skeleton.bones.forEach(b => { by[b.name] = b; });
      BONES.forEach(n => { const b = by[n]; if (b) { b.getWorldPosition(v3); out[n] = [v3.x, v3.y, v3.z]; } });
      return out;
    };
    /* one run */
    H.begin = function (spec) {
      const p = G.player, sp = H.spot, v = AI.VIS[spec.type];
      AI.clear(); AI.tokens = 0; AI.soldierSeq = 0; AI.cloaked = false; H.ev = []; H.f = 0;
      __seed(spec.seed); AI.setLevel(spec.level || 1);
      const dist = spec.dist, px = sp.x + Math.sin(sp.a) * dist, pz = sp.z + Math.cos(sp.a) * dist;
      H.px = px; H.pz = pz; H.spec = spec;
      const P = H.P = { x: px, y: 0, z: pz, vx: 0, vz: 0, alive: true };
      H.ctx = { player: P, world: stub, level: null, activeZone: -1, hurt: function (src, dmg) { H.ev.push(['hurt', H.f, dmg, src.type || '']); }, shake: noop, onKill: function (r) { H.ev.push(['kill', H.f, r.type]); } };
      const r = H.r = (AI._spawnOrig || AI.spawn).call(AI, spec.type, sp.x, sp.z, 0, px, pz, spec.pose ? { pose: true } : {});
      r.zig = 1.3; r.idleT = 2.1; r.losT = 0.05; r.spin = 0.7; r.fizzT = 0.4; r.wanderT = 0; r.walk = 0.5;
      if (spec.pose) {
        r.x = sp.x; r.z = sp.z; r.vx = r.vz = 0;
        if (v.flying) r.y = Math.min(r.hy, Math.max(0.2, 1.45 - (v.y0 + v.y1) / 2));
        r.yaw = Math.atan2(px - r.x, pz - r.z) + spec.turn;
      } else {
        r.state = 'alert'; r.st = 0; r.x = sp.x; r.z = sp.z; r.y = v.flying ? r.hy : 0; r.vx = r.vz = 0; r.can = null; r.ceil = Infinity; r.landY = 0; r.fy = r.gy = 0;
      }
      Object.keys(spec.set || {}).forEach(k => { r[k] = spec.set[k]; });
      const tv0 = r.trVariant, rn0 = H.rn;
      H.k++; AI.sync();   // one pose pass so the trooper rig's clock starts from a known time
      H.last = { x: r.x, y: r.y, z: r.z };
      return { spot: sp, player: [px, 0, pz], variant: { armour: r.armour, tintHex: r.tintHex, torso: r.torso, helm: r.helm, elem: r.elem, weaponId: r.weaponId, launcher: r.launcher, round: r.round, skin: r.skin, sloppy: r.sloppy, trVariant: r.trVariant, hover: r.hover, specks: r.specks, split: r.split },
        rn: H.rn, rn0: rn0, tv0: tv0 === undefined ? null : tv0, vis: { radius: v.radius, y0: v.y0, y1: v.y1, coreY: v.coreY, coreZ: v.coreZ, coreR: v.coreR, headY: v.headY, headR: v.headR, headZ: v.headZ, eye: v.eye }, maxHp: r.maxHp, maxShield: r.maxShield };
    };
    H.cam = function () {
      const r = H.r, v = AI.VIS[r.type], P = H.P, spec = H.spec;
      if (spec.pose) { const cy = r.y + (v.y0 + v.y1) / 2; return { pos: [H.px, 1.55, H.pz], at: [r.x, cy, r.z] }; }
      if (r.on) H.last = { x: r.x, y: r.y, z: r.z };
      const L = H.last, dx = H.px - L.x, dz = H.pz - L.z, a = Math.atan2(dx, dz) + 50 * Math.PI / 180, cy = L.y + (v.y0 + v.y1) / 2, D = Math.max(2.6, (v.y1 - v.y0) * 1.9);
      return { pos: [L.x + Math.sin(a) * D, Math.max(0.5, cy + 0.3), L.z + Math.cos(a) * D], at: [L.x, cy, L.z] };
    };
    H.step = function (n) {
      const spec = H.spec, r = H.r, P = H.P, out = [];
      for (let i = 0; i < n; i++) {
        H.f++;
        if (spec.player === 'strafe') { const t = H.f / 60, ux = Math.cos(H.spot.a), uz = -Math.sin(H.spot.a), s = 3 * Math.sin(t * 1.2), sv = 3 * 1.2 * Math.cos(t * 1.2); P.x = H.px + ux * s; P.z = H.pz + uz * s; P.vx = ux * sv; P.vz = uz * sv; }
        (spec.events || []).forEach(e => {
          if (e[0] !== H.f || !r.on) return;
          if (e[1] === 'damage') AI.damage(r, (r.shield || 0) + r.maxHp * e[2], { kx: e[3], kz: e[4] }, H.ctx.onKill);
          if (e[1] === 'kill') AI.damage(r, 1e9, {}, H.ctx.onKill);
        });
        AI.update(1 / 60, H.ctx); H.k++; AI.sync(); AI.updateCorpses(1 / 60);
        const row = { rn: H.rn, f: H.f, on: r.on, state: r.state, act: r.act || '', x: r.x, y: r.y, z: r.z, yaw: r.yaw, vx: r.vx, vz: r.vz, sees: !!r.seesPlayer, s: {} };
        KEYS.forEach(k => { if (typeof r[k] === 'number') row.s[k] = r[k]; });
        if (r.weaponId === 'kusari') { row.s.ksx = r.ks.x; row.s.ksy = r.ks.y; row.s.ksz = r.ks.z; row.km = r.km; }
        if (H.f % 3 === 0 || spec.pose) {
          if (r.on) row.parts = H.parts(r);
          const Rg = TR.ready && TR.TYPES[r.type] ? (TR.live[r.type + r.slot] || TR.dying[TR.dying.length - 1]) : null;
          if (Rg) row.bones = H.bones(Rg);
          const T = AI.types[r.type], cs = T.corpses.filter(c => c.on)[0];
          if (cs) { T.corpse.getMatrixAt(cs.idx, m4); const e = m4.elements; row.corpse = [e[0], e[1], e[2], e[4], e[5], e[6], e[8], e[9], e[10], e[12], e[13], e[14]]; }
        }
        out.push(row);
      }
      return out;
    };
    H.end = function () { return { ev: H.ev, knock: [H.P.knockX || 0, H.P.knockZ || 0], nades: IB.Troops.grenades.filter(g => g.on).length, rockets: IB.EnemyRockets.stats() }; };
    return { spot: best, fov: R.camera.fov, zone: { ox: Zn.ox, oz: Zn.oz, w: Zn.w, h: Zn.h }, keys: KEYS };
  }, BONES);
  S.log('ready', JSON.stringify(info.spot));
  const all = { info, bones: BONES, runs: [] };
  const shotDir = path.join(S.outDir, 'frames'); fs.mkdirSync(shotDir, { recursive: true });
  for (const spec of runs(TYPES)) {
    // pass 1: numbers
    const head = await pg.evaluate((s) => __H.begin(s), spec);
    const frames = await pg.evaluate((n) => __H.step(n), spec.frames);
    const tail = await pg.evaluate(() => __H.end());
    const run = { spec, head, frames, tail, shots: [] };
    // the frames to draw: one early (moving), mid windup, mid attack, recover, the hit reaction, the death
    let picks = [];
    if (spec.pose) picks = [spec.frames];
    else if (!spec.noShots) {
      const lab = frames.map(f => !f.on ? 'dead' : f.state + (f.act ? ':' + f.act : '')), seen = {}, segs = [];
      lab.forEach((l, i) => { const k = segs[segs.length - 1]; if (k && k.l === l) k.b = i + 1; else segs.push({ l, a: i + 1, b: i + 1 }); });
      const want = [/^(keep|chase|stalk)/, /^windup/, /^attack/, /^recover/, /^stagger/, /^dead/];
      want.forEach(re => { const sg = segs.find(s => re.test(s.l) && s.b - s.a >= 2); if (sg) picks.push(re.source === '^dead' ? Math.min(sg.a + 8, sg.b) : sg.a + Math.floor((sg.b - sg.a) * 0.45)); });
      picks = [...new Set(picks)].sort((a, b) => a - b);
    }
    if (SHOTS && picks.length) {
      await pg.evaluate((s) => __H.begin(s), spec);
      let at = 0;
      for (const f of picks) {
        const cam = await pg.evaluate((n) => { if (n > 0) __H.step(n); const c = __H.cam(); __H.draw(c); return c; }, f - at);
        at = f;
        const file = spec.name + '-f' + f + '.png';
        await pg.screenshot(Object.assign({ path: path.join(shotDir, file), timeout: 300000 }, spec.pose ? {} : { clip: CROP }));
        const fr = frames[f - 1];
        run.shots.push({ frame: f, file, cam, label: !fr.on ? 'dead' : fr.state + (fr.act ? ':' + fr.act : '') });
      }
    }
    all.runs.push(run);
    S.log(spec.name, 'frames', frames.length, 'events', tail.ev.length, 'shots', run.shots.map(s => s.frame + ':' + s.label).join(' '));
    fs.writeFileSync(path.join(S.outDir, 'enemies_ref.json'), JSON.stringify(all));
  }
  if (pg.logs.length) S.log('page errors', pg.logs.slice(0, 8).join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
