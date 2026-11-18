// Inkbolt side of the effect bench: fires the scenes of fx_scenes.json in the running game on a plain stage (the
// level hidden, a flat ground, a flat background, the look's own post stack), stepping exactly 1/60 s per frame, and
// saves one PNG per sampled frame plus the instance data of the effect batches (cards, puffs, particles, gems) as
// JSON for a number-by-number comparison with the Godot port (fx_bench.gd -> fx_proof.py).
//   node game/scripts/bench/fx_ref.js <outdir>      env: PLAN (default greybox)  ONLY=name,name  GROUP=explosions,...
// Math.random is replaced by a seeded mulberry32 stream ONLY while effect code runs (the calls of a scene and the
// IB.FX / IB.Status / IB.SkillFX updates), so the Godot port (FxRand) draws the same numbers in the same order.
const path = require('path'), fs = require('fs');
const { session, takeOverLoop } = require('/home/user/inkshot/tools/ref/lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node fx_ref.js <outdir>'); process.exit(2); }
const PLAN = process.env.PLAN || 'greybox';
const SPEC = JSON.parse(fs.readFileSync(path.join(__dirname, 'fx_scenes.json'), 'utf8'));
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null, GROUP = process.env.GROUP ? process.env.GROUP.split(',') : null;
const scenes = SPEC.scenes.filter(s => (!ONLY || ONLY.includes(s.name)) && (!GROUP || GROUP.includes(s.group)));

(async () => {
  const S = await session(OUT, { category: 'fx', script: 'fx_ref.js' });
  const pg = await S.open({ plan: PLAN, extra: process.env.EXTRA || '' });
  await pg.waitForTimeout(2000);
  // stage + hooks (before the loop is taken over, so the wrapped R.render is the one the stepper draws with)
  const stage = await pg.evaluate((GRID0) => {
    const G = IB.Game, AI = IB.AI, R = IB.Render, B = IB.Boom, FX = IB.FX, p = G.player;
    while (!IB.LightGrid.idle()) IB.LightGrid.work(50);
    window.__gridInfo = { on: IB.Look.U.uGridOn.value, i: IB.Look.U.uGridI.value, indoor: IB.Look.U.uIndoor.value, shadows: !!(IB.Shadows && IB.Shadows.on) };
    if (GRID0) IB.Look.U.uGridOn.value = 0;
    ['hud', 'touch', 'menuBtn', 'pauseBtn', 'hurt'].forEach(id => { const el = document.getElementById(id); if (el) el.style.visibility = 'hidden'; });
    G.run.started = true; G.run.introT = 0;
    // the damage number layer lives inside the (hidden) HUD: make it now and keep it shown
    FX.damageNumber(0, -999, 0, 1, 'hit'); FX.clearNumbers(); { const dn = document.getElementById('dmgNums'); if (dn) dn.style.visibility = 'visible'; }
    // --- the seeded stream of the effect code ---
    const sys = Math.random; let a = 1;
    const fxr = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    window.__seed = n => { a = n; }; window.__sysRandom = sys;
    window.__fxT = 0; const pnow = performance.now.bind(performance);
    const seeded = fn => function () { const prev = Math.random, pn = performance.now; Math.random = fxr; performance.now = () => window.__fxT * 1000; try { return fn.apply(this, arguments); } finally { Math.random = prev; performance.now = pn; } };
    window.__seeded = seeded;
    FX.update = seeded(FX.update);
    // the frame times the game really passes (1/60 s give or take a rounding error): the Godot bench replays them
    { const fu = FX.update; window.__dts = []; FX.update = function (dt) { window.__dts.push(dt); return fu.apply(this, arguments); }; }
    IB.Status.update = seeded(IB.Status.update);
    IB.SkillFX.update = seeded(IB.SkillFX.update);
    IB.Projectiles.update = seeded(IB.Projectiles.update);   // a canister's blast is played from the projectile queue
    // the bench clock drives the drop animations and the acid pool shader
    const du = IB.Drops.update; IB.Drops.update = function (dt, t, g) { return du.call(this, dt, window.__fxT, g); };
    const wu = IB.WeaponDrops.update; IB.WeaponDrops.update = function (dt, t, g) { return wu.call(this, dt, window.__fxT, g); };
    const sm = IB.SkillFX.syncMesh; IB.SkillFX.syncMesh = function (t) { return sm.call(this, window.__fxT); };
    // staging overrides (the stage is a flat floor at y = 0; the surface class and the gun tier come from the scene)
    IB.Zones.floorY = function () { return 0; };
    const hc = IB.Surface.hitClass; IB.Surface.hitClass = function (box, ny) { return box && box.cls !== undefined ? box.cls : hc.call(this, box, ny); };
    IB.GunSkins.tierOf = function () { return window.__tier || 'gray'; };
    AI.update = function () {};
    // effects the game itself would start on the emptied level are held back (only the scene's own calls run)
    const zc = B.zoneClear, gs = B.gateSlam; window.__own = false;
    B.zoneClear = function () { if (window.__own) return zc.apply(this, arguments); };
    B.gateSlam = function () { if (window.__own) return gs.apply(this, arguments); };
    AI.spawnOrig = AI.spawn;
    // robot code reached from inside an effect call (AI.damage: stagger rolls) keeps its own random numbers
    { const ad = AI.damage; AI.damage = function () { const pr = Math.random; Math.random = sys; try { return ad.apply(this, arguments); } finally { Math.random = pr; } }; }
    G.spawnPickup = function () { return false; };   // no health pickups dropped into the stage by the game
    // --- the plain stage: everything but the effects hidden while drawing ---
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xA9A396, fog: false }));
    ground.position.y = -0.002; ground.visible = false; R.scene.add(ground);
    const BG = new THREE.Color(0x8FA3B8);
    window.__extra = [];
    const draw0 = R.render;
    R.render = function () {
      if (!window.__plain) return draw0.apply(this, arguments);
      const keep = new Set([FX.decals, FX.parts, FX.chunks, FX.tracers, FX.blobs, FX.gemMesh, B.cardMesh, B.wordMesh, B.puffMesh, B.canMesh, IB.SkillFX.mesh, ground]);
      const kids = R.scene.children, i0 = kids.indexOf(B.puffMesh);
      for (let k = i0 + 1; k < kids.length && kids[k] !== B.canMesh; k++) keep.add(kids[k]);
      IB.Drops.pool.forEach(d => keep.add(d.grp)); IB.WeaponDrops.list.forEach(d => keep.add(d.grp));
      const wb = IB.WeaponDrops.batch; if (wb) { keep.add(wb.beam); keep.add(wb.floor); keep.add(wb.motes); }
      window.__extra.forEach(o => keep.add(o));
      const hidden = [];
      kids.forEach(o => { if (o.visible && !keep.has(o) && !o.isLight) { o.visible = false; hidden.push(o); } });   // the lights stay: the sun and the sky light the effects
      const bg = R.scene.background, vr = IB.Weapons.vmRoot, vv = vr.visible;
      ground.visible = true; R.scene.background = BG; vr.visible = false;
      // the hidden level must not shade the stage: no sun shadow on the effects, open sky instead of its light volume
      const U = IB.Look.U, go = U.uGridOn.value; U.uGridOn.value = 0;
      keep.forEach(o => { if (o) o.traverse(k => { k.receiveShadow = false; }); });
      try { return draw0.apply(this, arguments); } finally { hidden.forEach(o => { o.visible = true; }); ground.visible = false; R.scene.background = bg; vr.visible = vv; U.uGridOn.value = go; }
    };
    window.__plain = true;
    // --- stage position: the most open patch of zone 0, looking down its longest clear line (as tools/ref/vfx.js) ---
    AI.robots.forEach(r => { if (r.on) { r.on = false; r.state = 'off'; } });
    G.level.zones.forEach(zz => { zz.queue.length = 0; zz.plan = Object.assign({}, zz.plan, { waves: [[]] }); zz.wave = 0; });
    (G.pickups || []).forEach(pk => { pk.on = false; if (pk.mesh) pk.mesh.visible = false; });
    const w = G.level.world, z = G.level.zones[G.zone], N = z.nav;
    const open = (i, j) => i >= 0 && j >= 0 && i < N.nx && j < N.nz && !N.blocked[j * N.nx + i];
    let bestC = null, bs = -1;
    for (let j = 8; j < N.nz - 8; j += 3) for (let i = 8; i < N.nx - 8; i += 3) {
      if (!open(i, j)) continue; let r = 2; while (r < 12 && B.clearPatch(open, i, j, r + 2)) r += 2;
      const x = z.ox + (i + 0.5) * 0.5, zz = z.oz + (j + 0.5) * 0.5;
      if (Math.hypot(x - z.entry.x, zz - z.entry.z) < 5) continue;
      if (r > bs) { bs = r; bestC = { x: x, z: zz }; }
    }
    if (bestC) { p.x = bestC.x; p.z = bestC.z; }
    let best = 0, by = 0;
    for (let k = 0; k < 24; k++) { const yaw = k / 24 * Math.PI * 2, dx = -Math.sin(yaw), dz = -Math.cos(yaw); const h = w.ray(p.x, 0.6, p.z, dx, 0, dz, 40), h2 = w.ray(p.x, 1.5, p.z, dx, 0, dz, 40); const d = Math.min(h ? h.t : 40, h2 ? h2.t : 40); if (d > best) { best = d; by = yaw; } }
    p.yaw = by; p.pitch = -0.08;
    window.__home = { x: p.x, y: p.y, z: p.z, yaw: by };
    return { grid: window.__gridInfo, sample: IB.LightGrid.sampleAt ? IB.LightGrid.sampleAt(p.x, 0.6, p.z) : null, home: window.__home, clearLine: best, plan: G.plan.id, level: G.plan.level, themeId: G.level.theme.id, env: G.level.theme.env, floorColor: G.level.theme.floor && G.level.theme.floor.color, wallRoof: G.level.theme.wall && G.level.theme.wall.roof };
  }, process.env.GRID0 === '1');
  await takeOverLoop(pg);
  // scene helpers
  await pg.evaluate(() => {
    const G = IB.Game, AI = IB.AI, R = IB.Render, B = IB.Boom, FX = IB.FX, p = G.player, H = window.__home;
    const fdx = -Math.sin(H.yaw), fdz = -Math.cos(H.yaw);
    const at = (d, s) => ({ x: H.x + fdx * d - fdz * (s || 0), z: H.z + fdz * d + fdx * (s || 0) });
    const dir = (f, r) => ({ x: fdx * f - fdz * r, z: fdz * f + fdx * r });
    window.__robots = {};
    const robot = (o) => {
      if (window.__robots[o.id]) return window.__robots[o.id];
      const q = at(o.p[0], o.p[1]); let r;
      if (o.real) {
        const pr = Math.random; Math.random = window.__sysRandom;
        try { AI.spawnOrig.call(AI, o.type, q.x, q.z, G.zone, p.x, p.z, { pose: true }); } finally { Math.random = pr; }
        r = AI.robots.filter(k => k.on && k.type === o.type).pop(); r.state = 'idle'; r.hp = r.maxHp = 1e6; r.x = q.x; r.z = q.z; r.y = o.p[2];
      } else { r = { on: true, type: o.type, state: 'idle', x: q.x, y: o.p[2], z: q.z }; }
      Object.keys(o).forEach(k => { if (!['id', 'type', 'p', 'real'].includes(k)) r[k] = o[k]; });
      window.__robots[o.id] = r; return r;
    };
    const args = (list) => {
      const out = [];
      list.forEach(a => {
        if (a && typeof a === 'object') {
          if (a.p) { const q = at(a.p[0], a.p[1]); out.push(q.x, a.p[2], q.z); }
          else if (a.xz) { const q = at(a.xz[0], a.xz[1]); out.push(q.x, q.z); }
          else if (a.dir) { const q = dir(a.dir[0], a.dir[2]); out.push(q.x, a.dir[1], q.z); }
          else if (a.dirxz) { const q = dir(a.dirxz[0], a.dirxz[1]); out.push(q.x, q.z); }
          else if (a.robot) out.push(robot(a.robot));
          else if (a.v3) { const q = at(a.v3[0], a.v3[1]); out.push({ x: q.x, y: a.v3[2], z: q.z }); }
          else if (a.u) out.push(undefined);
          else if (a.o) { const o = Object.assign({}, a.o); if (o.gate) { const q = at(o.gate[0], o.gate[1]); o.x = q.x; o.z = q.z; delete o.gate; } out.push(o); }
          else out.push(a);
        } else out.push(a);
      });
      return out;
    };
    const mote = (n) => { let s = n >>> 0; return function () { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
    const CALL = {
      'Boom.zoneClear': (g, last) => B.zoneClear({ zones: [{ exitGate: g }], theme: { env: {} }, world: { ray: () => null } }, 0, last),
      'Boom.hitCan': (i, dmg) => B.hitCan(window.__canBoxes[i], dmg),
      'Boom.tracer': function () { const a = Array.from(arguments), def = a[6]; window.__tier = def && def.tier; B.tracer.apply(B, a); },
      'Screen.hurt': (n, death) => B.Screen.hurt(n, death), 'Screen.kick': k => B.Screen.kick(k),
      'SkillFX.touch': () => {},
      'SkillFX.onHit': (r, dmg, zone, killed, end, onKill, shot) => IB.SkillFX.onHit(r, dmg, zone, killed, end, function () {}, shot),
      'Drops.spawn': (item, x, z, y) => { const pr = Math.random; Math.random = window.__sysRandom; let it; try { it = IB.Loot.makeItem(item.type, item.rarity, 3, Math.random); } finally { Math.random = pr; }
        const wq = G.level.world.query; G.level.world.query = function (x0, z0, x1, z1, out) { if (out) out.length = 0; return out || []; };   // the hidden level must not nudge the drop
        let d0; try { d0 = IB.Drops.spawn(it, x, z, y); } finally { G.level.world.query = wq; }
        const d = d0, i = IB.Drops.pool.indexOf(d), s = mote(900 + i); d.seed = []; for (let k = 0; k < 10; k++) d.seed.push([s() * Math.PI * 2, 0.12 + s() * 0.3, s(), 0.6 + s() * 0.7]); },
      'WD.layDown': (g, x, z, y) => { const d = IB.WeaponDrops.layDown(g, x, z, y), i = IB.WeaponDrops.list.indexOf(d), s = mote(700 + i); d.seed = []; for (let k = 0; k < 10; k++) d.seed.push([s() * Math.PI * 2, 0.2 + s() * 0.45, (k + s() * 0.8) / 10, 0.6 + s() * 0.8]); d.phase = s(); },
      'WD.melee': (id, x, z) => { G.slot.melee = []; const d = IB.WeaponDrops.melee({ type: 'blader', x: x, y: 0, z: z }, id, () => 0), i = IB.WeaponDrops.list.indexOf(d), s = mote(700 + i); d.seed = []; for (let k = 0; k < 10; k++) d.seed.push([s() * Math.PI * 2, 0.2 + s() * 0.45, (k + s() * 0.8) / 10, 0.6 + s() * 0.8]); d.phase = s(); }
    };
    const NS = { Boom: B, FX: FX, Status: IB.Status, SkillFX: IB.SkillFX, WD: IB.WeaponDrops, Drops: IB.Drops };
    const FLASH_SCALE = { pistol: 0.95, smg: 1.0, rifle: 1.2, sniper: 1.55, shotgun: 1.7, rocket: 1.4, handcannon: 1.45 }, FLASH_SIDE = { smg: true, rifle: true, sniper: true, shotgun: true };
    window.__scene = (sc) => {
      // back to a clean stage
      window.__extra.forEach(o => R.scene.remove(o)); window.__extra = []; window.__flash = null;
      AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); if (AI.clear) AI.clear(); window.__robots = {};
      if (IB.Projectiles.clear) IB.Projectiles.clear(); if (IB.Throwables) IB.Throwables.clear();
      FX.clear(); FX.pNext = 0; FX.cNext = 0; IB.Status.clear();
      // FX.clear leaves dead chunks / particles of the last scene frozen on screen (their matrices are never zeroed): clean stage
      { const Z = new THREE.Matrix4().makeScale(0, 0, 0); for (let i = 0; i < FX.cCap; i++) FX.chunks.setMatrixAt(i, Z); for (let i = 0; i < FX.pCap; i++) FX.parts.setMatrixAt(i, Z); FX.chunks.instanceMatrix.needsUpdate = true; FX.parts.instanceMatrix.needsUpdate = true; } IB.SkillFX.clear(); IB.Drops.clear(); IB.WeaponDrops.clear();
      IB.SkillFX.force = sc.force || {}; __TEST__.setSkills(sc.skills || {});
      IB.Input.fire = false; IB.Input.aim = false;
      p.x = H.x; p.z = H.z; p.yaw = H.yaw; p.pitch = sc.pitch === undefined ? -0.08 : sc.pitch; p.vx = p.vz = 0; p.protect = 1e9; p.health = p.maxHp;
      G.ws.recoilP = G.ws.recoilY = 0; G.shake = 0; G.trauma = 0; G.hitstop = 0;
      G.level.zones[G.zone].state = 'active';
      B.lvl = sc.level || 1; B.I = B.intensity(B.lvl);
      document.getElementById('hud').style.visibility = 'hidden';
      const dn = document.getElementById('dmgNums'); if (dn) dn.style.visibility = 'visible';
      __step(20, false, true);
      // canisters of the scene
      const cans = (sc.cans || []).map(c => { const q = at(c[0], c[1]); return { x: q.x, z: q.z, zone: G.zone, cells: [], box: {} }; });
      window.__canBoxes = cans.map(c => c.box);
      if (sc.health !== undefined) p.health = p.maxHp * sc.health;
      window.__fxT = 0; window.__dts = []; __seed(sc.seed);
      B.Screen.beat = 0; B.Screen.lowT = 0;   // the heartbeat of the low-health ink starts with the scene
      window.__own = true;
      window.__seeded(() => {
        B.levelStart({ theme: G.level.theme, __cans: cans, zones: G.level.zones, plan: { id: 'bench' } }, B.lvl);
        (sc.calls || []).forEach(c => {
          const name = c[0], a = args(c.slice(1));
          if (CALL[name]) return CALL[name].apply(null, a);
          const k = name.split('.'), ns = NS[k[0]]; ns[k[1]].apply(ns, a);
        });
      })();
      window.__own = false;
      const dn2 = document.getElementById('dmgNums'); if (dn2) dn2.style.visibility = 'visible';
      if (sc.flash) {   // the player gun's flash (weapons.js W.flash) stood in the world, one per class
        const W = IB.Weapons, set = W.flashSets[sc.flash_tier || 'gray'];
        window.__flash = sc.flash.map((cls, i) => {
          const g = new THREE.Group(), q = at(2.2, (i - (sc.flash.length - 1) / 2) * 0.6);
          const m = set.map(o => { const c = o.clone(); c.visible = true; g.add(c); return c; });
          g.position.set(q.x, 1.5, q.z); R.scene.add(g); window.__extra.push(g);
          return { g: g, star: m[0], side: m[1], cone: m[2], cls: cls };
        });
        window.__flashT = 0.055;
      }
      const U = IB.Look.U;
      return { trauma: G.trauma, hitstop: G.hitstop, stats: B.stats(), flashA: B.Screen.flashA, linesA: B.Screen.linesA, dust: B.dustCol, wall: B.wallCol,
        flashP: U.uFlashP.value.map(v => [v.x, v.y, v.z, v.w]), flashC: U.uFlashC.value.map(v => [v.x, v.y, v.z, v.w]), numbers: FX.numbersList(), skillStats: IB.SkillFX.stats,
        robotOrder: AI.robots.filter(r => r.on).map(r => Object.keys(window.__robots).find(k => window.__robots[k] === r)) };
    };
    // one bench frame: the game frame, then the staged flash (as weapons.js update sets it every frame)
    window.__frames = (n, draw) => {
      for (let i = 0; i < n; i++) {
        const last = i === n - 1;
        if (window.__flash) window.__seeded(() => {
          const big = window.__flashT > 0.028 ? 1 : 0.62, on = window.__flashT > 0;
          window.__flash.forEach(f => {
            f.g.visible = on; if (!on) return;
            f.g.rotation.set(0, H.yaw, Math.random() * 6.28);
            const fs = (FLASH_SCALE[f.cls] || 1) * (0.85 + Math.random() * 0.4) * big; f.g.scale.set(fs, fs, fs);
            f.side.visible = !!FLASH_SIDE[f.cls]; f.side.rotation.z = -f.g.rotation.z + (Math.random() - 0.5) * 0.3;
            f.cone.visible = big === 1;
          });
          window.__flashT -= 1 / 60;
        })();
        window.__fxT += 1 / 60;
        __step(1, false, !(draw && last));
        G.hitstop = G.hitstop;   // (kept by the game)
        p.x = H.x; p.z = H.z;
      }
    };
    const arr = (a, n) => Array.from(a.subarray(0, n)).map(v => Math.round(v * 1e5) / 1e5);
    window.__dump = () => {
      const cm = B.cardMesh, pm = B.puffMesh, fp = FX.parts, gm = FX.gemMesh, cam = R.camera;
      let ph = -1; for (let i = 0; i < FX.pCap; i++) if (FX.pool[i].on) ph = i;
      return {
        cards: { n: cm.count, m: arr(cm.instanceMatrix.array, cm.count * 16), c: arr(cm.instanceColor.array, cm.count * 3), a: arr(B.cardA.array, cm.count), r: arr(B.cardRect.array, cm.count * 4) },
        puffs: { n: pm.count, m: arr(pm.instanceMatrix.array, pm.count * 16), c: arr(pm.instanceColor.array, pm.count * 3), p: arr(B.puffP.array, pm.count * 3) },
        parts: { n: ph + 1, m: arr(fp.instanceMatrix.array, (ph + 1) * 16), c: arr(fp.instanceColor.array, (ph + 1) * 3) },
        gems: { n: gm.count, m: arr(gm.instanceMatrix.array, gm.count * 16) },
        words: { n: B.wordMesh.count, m: arr(B.wordMesh.instanceMatrix.array, B.wordMesh.count * 16), a: arr(B.wordA.array, B.wordMesh.count) },
        stats: B.stats(), trauma: G.trauma, hitstop: G.hitstop, numbers: FX.numbersList(), status: IB.Status.active(),
        cam: { pos: [cam.position.x, cam.position.y, cam.position.z], yaw: cam.rotation.y, pitch: cam.rotation.x, fov: cam.fov },
        puffK: [pm.material.uniforms.uPuffK.value.x, pm.material.uniforms.uPuffK.value.y, pm.material.uniforms.uPuffK.value.z],
        puffLight: [pm.material.uniforms.uLight.value.x, pm.material.uniforms.uLight.value.y, pm.material.uniforms.uLight.value.z], uDot: pm.material.uniforms.uDot.value
      };
    };
  });
  // stage facts for the Godot side
  const facts = await pg.evaluate(() => {
    const G = IB.Game, R = IB.Render, p = G.player, H = window.__home, U = IB.Look.U, fog = R.scene.fog, L = IB.Look.cur;
    __frames(3, false);
    const lt = IB.Look.lightAt(H.x - Math.sin(H.yaw) * 3, 0.3, H.z - Math.cos(H.yaw) * 3, [1, 1, 1]);
    const d = __dump();
    const gm = IB.Assets.mat.gear, cg = IB.Assets.get('LOOT_Capsule'); cg.computeBoundingBox(); let hmax = 0; { const h = cg.attributes.aHull.array; for (let i = 0; i < h.length; i += 3) hmax = Math.max(hmax, Math.hypot(h[i], h[i + 1], h[i + 2])); }
    const gear = { type: gm.type, uBaked: gm.userData.shader ? gm.userData.shader.uniforms.uBaked.value : null, outMax: gm.userData.outMax ? gm.userData.outMax.value : null, keys: Object.keys(gm.userData), bbox: [cg.boundingBox.min.toArray(), cg.boundingBox.max.toArray()], hullMax: hmax, verts: cg.attributes.position.count };
    return { gear: gear, cam: d.cam, puffK: d.puffK, puffLight: d.puffLight, uDot: d.uDot, lightAt: lt, fog: fog ? { color: fog.color.getHex(), near: fog.near, far: fog.far } : null,
      look: L, post: IB.Post ? { on: IB.Post.on, w: IB.Post.w, h: IB.Post.h } : null, sunDir: [U.uSunDirW.value.x, U.uSunDirW.value.y, U.uSunDirW.value.z],
      worldOutline: { base: R.worldOutline.uOutBase.value, px: R.worldOutline.px, ink: R.worldOutline.uInk.value.getHex() }, magnet: 2.5, maxHp: p.maxHp, eye: R.camera.position.y - p.y };
  });
  stage.facts = facts; stage.ground = 0xA9A396; stage.background = 0x8FA3B8; stage.viewport = [1280, 720];
  fs.writeFileSync(path.join(OUT, 'stage.json'), JSON.stringify(stage, null, 1));
  S.log('stage', JSON.stringify(stage.home), 'clear line', stage.clearLine.toFixed(1));
  for (const sc of scenes) {
    const dump = { name: sc.name, start: null, frames: {} };
    dump.start = await pg.evaluate(s => __scene(s), sc);
    let at = 0;
    for (const f of sc.frames) {
      await pg.evaluate(n => __frames(n, true), f - at); at = f;
      await pg.screenshot({ path: path.join(OUT, sc.name + '_' + String(f).padStart(3, '0') + '.png'), type: 'png', timeout: 300000 });
      dump.frames[f] = await pg.evaluate(() => __dump());
    }
    dump.dts = await pg.evaluate(() => window.__dts);
    fs.writeFileSync(path.join(OUT, sc.name + '.json'), JSON.stringify(dump));
    S.log('scene', sc.name, JSON.stringify(dump.start.stats));
  }
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 12).join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
