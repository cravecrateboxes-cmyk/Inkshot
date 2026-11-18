// Inkbolt reference for the weapons port: viewmodel frames on a flat background (PNG) with a state dump per frame,
// and numeric dumps of the weapon runtime (timings, springs, projectiles) driven page-side at exactly 1/60 s.
//   node ref.js <outdir>      env: PART=shots,nums,gear
const path = require('path'), fs = require('fs');
const { session, takeOverLoop, clearRobots, hideUI } = require('/home/user/inkshot/tools/ref/lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node ref.js <outdir>'); process.exit(2); }
const PART = (process.env.PART || 'shots,nums,gear').split(',');
const BG = 0x7C8794;
const GUNS = ['pip', 'handcannon', 'twintap', 'buzz', 'whisk', 'hornet', 'rivet', 'triplet', 'longtom', 'brick', 'needle', 'scrapper', 'vanguard', 'thunder', 'railspike', 'hothead', 'murmur'];
const MELEE = ['dagger', 'nunchucks', 'katana', 'eaxe'];
const HERO = ['pip', 'buzz', 'rivet', 'scrapper', 'needle', 'hothead'];

(async () => {
  const S = await session(OUT, { category: 'weapons', script: 'ref.js', w: 1280, h: 720 });
  const pg = await S.open({ plan: 'mountains', extra: '&shadows=0' });
  await pg.waitForTimeout(2500);
  await clearRobots(pg);
  await hideUI(pg);
  await pg.evaluate(({ bg }) => {
    const G = IB.Game, R = IB.Render, W = IB.Weapons;
    while (!IB.LightGrid.idle()) IB.LightGrid.work(50);
    (G.pickups || []).forEach(pk => { pk.on = false; if (pk.mesh) pk.mesh.visible = false; });
    (G.weaponStands || []).forEach(w => { w.taken = true; w.group.visible = false; });
    // three.js draws its object uuids from Math.random: keep them off the seeded sequence (a re-seeded page would hand two clips the same uuid)
    { const R0 = Math.random, gen0 = THREE.MathUtils.generateUUID; THREE.MathUtils.generateUUID = function () { const m = Math.random; Math.random = R0; try { return gen0(); } finally { Math.random = m; } }; }
    // every clip's twin (weapons.js W.play) is cloned now, on the unseeded Math.random, so no two clones share a uuid
    Object.keys(W.clips).forEach(k => { const c = W.clips[k]; if (!c._twin) c._twin = c.clone(); });
    window.__seed = (a) => { Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    const draw0 = R.render;
    R.render = function (vm) {
      const hidden = [];
      R.scene.traverse(x => { if ((x.isMesh || x.isPoints || x.isLine || x.isSprite) && x.visible) { x.visible = false; hidden.push(x); } });
      R.renderer.setClearColor(bg, 1);
      const P = IB.Post, g = P.M.comp.uniforms.uGrain.value; P.M.comp.uniforms.uGrain.value = 0;
      const gridOn = IB.Look.U.uGridOn.value; IB.Look.U.uGridOn.value = 0;
      try { return draw0.call(this, vm); } finally { P.M.comp.uniforms.uGrain.value = g; IB.Look.U.uGridOn.value = gridOn; hidden.forEach(x => { x.visible = true; }); }
    };
    G.player.yaw = 0.9; G.player.pitch = 0.05;
    IB.MODELLED_WEAPONS.forEach(id => W.give(G.ws, id));
    G.slot = G.slot || {}; G.slot.gunTier = G.slot.gunTier || {};
    G.ws.ammo.rocket = 40;
    const orig = W.pose; W.__poseOrig = orig;
    W.pose = function (s, dt, player) {
      const o = window.__VM; if (!o) return orig.apply(this, arguments);
      const sp = o.sprint ? 7.2 : 0;
      const fp = Object.assign({}, player, { vx: -Math.sin(player.yaw) * sp, vz: -Math.cos(player.yaw) * sp, vy: 0, onGround: true, sliding: !!o.slide, sprinting: !!o.sprint, dip: 0, landKick: 0, bobT: 0 });
      Object.assign(s, { flashT: 0, aim: o.aim || 0, sprintK: o.sprint ? 1 : 0, kickZ: 0, kickZv: 0, kickR: 0, kickRv: 0, kickL: 0, kickS: 0, kzT: 0, krT: 0, klT: 0, ksT: 0, swayX: 0, swayY: 0, strafe: 0, vert: 0, slideK: o.slide ? 1 : 0 });
      const clip = W.clips[(o.key || W.models[s.cur].key) + '_' + o.act];
      W.mixer.stopAllAction();
      const act = W.mixer.clipAction(clip); act.reset(); act.setEffectiveWeight(1); act.play(); act.time = o.at * clip.duration;
      W.acts = [act]; act._w = 1;
      W.action = act; W.animName = o.slide ? 'Slide' : o.sprint ? 'Sprint' : 'Idle'; W.animOnce = false;
      orig.call(this, s, 0, fp, 0, 0, true, 0);
      if (W.held) Object.keys(W.held).forEach(k => { W.held[k].visible = o.held === k; });
    };
    const q = v => Math.round(v * 1e6) / 1e6, arr = m => Array.from(m.elements).map(q);
    const val = v => v === null || v === undefined ? null : typeof v === 'number' ? v : v.isColor ? [v.r, v.g, v.b] : v.isVector2 ? [v.x, v.y] : v.isVector3 ? [v.x, v.y, v.z] : v.isVector4 ? [v.x, v.y, v.z, v.w] : null;
    window.__val = val; window.__rq = q;
    // everything needed to rebuild the frame: root transform, clip weights, kick, flash, light, bones
    window.__vmDump = (bones) => {
      const s = G.ws, r = W.vmRoot, g = W.current(s), out = {};
      R.vmScene.updateMatrixWorld(true);
      out.vmRoot = { pos: [q(r.position.x), q(r.position.y), q(r.position.z)], rot: [q(r.rotation.x), q(r.rotation.y), q(r.rotation.z)], scale: q(r.scale.x), visible: r.visible };
      out.acts = W.acts.map(a => ({ clip: a.getClip().name, time: q(a.time), w: q(a.getEffectiveWeight()), _w: q(a._w || 0), dur: q(a.getClip().duration) }));
      out.animName = W.animName; out.animOnce = W.animOnce;
      out.cur = s.cur; out.melee = s.melee ? { id: s.melee.id, t: q(s.melee.t), dur: q(s.melee.dur), combo: s.melee.combo } : null;
      out.state = s.state; out.t = q(s.t); out.aim = q(s.aim); out.sprintK = q(s.sprintK || 0); out.slideK = q(s.slideK || 0); out.flashT = q(s.flashT);
      out.kick = { kickZ: q(s.kickZ), kickR: q(s.kickR), kickL: q(s.kickL || 0), kickS: q(s.kickS || 0), kzT: q(s.kzT || 0), krT: q(s.krT || 0), klT: q(s.klT || 0), ksT: q(s.ksT || 0) };
      out.recoilP = q(s.recoilP); out.recoilY = q(s.recoilY);
      out.vm = {}; Object.keys(s.vm || {}).forEach(k => { out.vm[k] = q(s.vm[k]); });
      out.flash = W.flash.visible ? { rotZ: q(W.flash.rotation.z), scale: q(W.flash.scale.x), side: W.flashSide.visible, sideRot: q(W.flashSide.rotation.z), cone: W.flashCone.visible, cls: s.flashCls, rev: !!s.flashRev } : null;
      out.held = {}; Object.keys(W.held || {}).forEach(k => { out.held[k] = W.held[k].visible; });
      out.vmLight = { lo: val(IB.GunSkins.vmLight.uVmAmbLo.value), hi: val(IB.GunSkins.vmLight.uVmAmbHi.value), flash: val(IB.GunSkins.vmLight.uVmFlash.value) };
      out.vmSun = { color: val(R.vmSun.color), pos: val(R.vmSun.position), intensity: R.vmSun.intensity };
      out.gsTime = IB.GunSkins.time.value;
      out.outline = { ink: val(R.vmOutline.uInk.value), base: R.vmOutline.uOutBase.value, k: R.vmOutline.uOutK.value, px: R.vmOutline.px };
      const cu = {}; Object.keys(IB.Post.M.comp.uniforms).forEach(k => { const v = val(IB.Post.M.comp.uniforms[k].value); if (v !== null) cu[k] = v; });
      out.post = { on: IB.Post.on, bloomAmt: IB.Post.bloomAmt, comp: cu, thr: IB.Post.M.bright.uniforms.uThr.value, knee: IB.Post.M.bright.uniforms.uKnee.value };
      out.vmCam = { fov: R.vmCam.fov, near: R.vmCam.near, far: R.vmCam.far, aspect: R.vmCam.aspect };
      out.tier = g && IB.GunSkins ? IB.GunSkins.tierOf(g.id) : null;
      if (bones !== false) { out.bones = {}; W.rig.traverse(o => { if (o.isBone) out.bones[o.name] = arr(o.matrixWorld); }); }
      const md = W.models[s.melee ? s.melee.id : s.cur];
      if (md) { out.gunM = arr(md.mesh.matrixWorld); if (md.mag) out.magM = arr(md.mag.matrixWorld); if (md.muzzle) out.muzzleM = arr(md.muzzle.matrixWorld); }
      return out;
    };
  }, { bg: BG });
  await takeOverLoop(pg);

  const write = (name, obj) => fs.writeFileSync(path.join(S.outDir, name + '.json'), JSON.stringify(obj));
  const png = async (name) => { await pg.screenshot({ path: path.join(S.outDir, name + '.png'), timeout: 300000 }); S.log('shot', name); };

  const setFrozen = (id, act, at, o) => pg.evaluate(([id, act, at, o]) => {
    const G = IB.Game, W = IB.Weapons, s = G.ws;
    IB.Input.aim = !!o.aim; IB.Input.fire = false;
    G.slot.gunTier[id] = o.tier || 'gray';
    G.run.started = false; G.run.introT = 1e9;
    if (IB.WEAPONS[id].cls === 'melee') { s.melee = null; W.meleeStart(s, id); s.melee.dur = 1e9; s.melee.hits = 2; o = Object.assign({ key: id.toUpperCase() }, o); }
    else { s.melee = null; s.throwing = null; W.equip(s, id, true); s.state = 'idle'; }
    window.__VM = Object.assign({ act: act, at: at }, o);
    __step(3);
    return __vmDump();
  }, [id, act, at, o]);

  const index = [];
  if (PART.includes('shots')) {
    const FROZEN = [];
    GUNS.forEach(id => FROZEN.push([id, 'Idle', 0, {}]));
    MELEE.forEach(id => FROZEN.push([id, 'Idle', 0, {}]));
    HERO.forEach(id => FROZEN.push([id, 'Sprint', 0.25, { sprint: 1 }], [id, 'Reload', 0.25, {}], [id, 'Reload', 0.53, {}], [id, 'Reload', 0.8, {}], [id, 'Idle', 0, { aim: 1 }], [id, 'Slide', 0.3, { slide: 1 }]));
    FROZEN.push(['katana', 'Strike', 0.2, {}], ['katana', 'Strike', 0.42, {}], ['katana', 'Strike', 0.6, {}], ['katana', 'Strike2', 0.42, {}], ['katana', 'Strike3', 0.42, {}],
      ['dagger', 'Strike', 0.42, {}], ['nunchucks', 'Strike', 0.42, {}], ['eaxe', 'Strike', 0.42, {}], ['rivet', 'Idle', 0, { tier: 'orange' }], ['pip', 'Throw', 0.4, { held: 'Frag' }], ['scrapper', 'Reload', 0.45, { held: 'Shell' }],
      ['rivet', 'Draw', 0.5, {}], ['rivet', 'Holster', 0.5, {}], ['rivet', 'Fire', 0.3, {}]);
    for (const [id, act, at, o] of FROZEN) {
      const name = [id, act.toLowerCase() + (at ? Math.round(at * 100) : ''), o.aim ? 'ads' : o.sprint ? 'sprint' : o.slide ? 'slide' : '', o.tier || '', o.held ? 'held' : ''].filter(Boolean).join('-');
      const d = await setFrozen(id, act, at, o);
      d.shot = { kind: 'frozen', id, act, at, o };
      await png(name); write(name, d); index.push(name);
    }
    // live fire: trigger on frame 1, frames 1, 3, 8 (seeded)
    const liveEquip = (id, seed) => pg.evaluate(([id, seed]) => {
      const G = IB.Game, W = IB.Weapons, s = G.ws;
      window.__VM = null; __seed(seed);
      Object.keys(W.held || {}).forEach(k => { W.held[k].visible = false; });
      IB.Input.aim = false; IB.Input.fire = false; IB.Input.keys = {};
      G.slot.gunTier[id] = 'gray';
      G.run.started = true; G.run.introT = 0;
      s.melee = null; s.throwing = null;
      W.equip(s, id, true); s.state = 'idle'; const g = W.current(s); g.mag = W.magSize(s, g.def); if (g.def.ammo) s.ammo.rocket = 40;
      s.recoilP = s.recoilY = 0; s.sinceShot = 9; s.shotsInRow = 0; s.next = 0; s.flashT = 0;
      G.player.yaw = 0.9; G.player.pitch = 0.05; G.shake = 0; G.trauma = 0;
      W.mixer.stopAllAction(); W.acts = []; W.animName = null; W.action = null; W.anim(s, 'Idle', {});
      __step(45);
    }, [id, seed]);
    for (const id of HERO) {
      await liveEquip(id, 7);
      await pg.evaluate(() => { IB.Input.fire = true; IB.Input.firePressed = true; __step(1); IB.Input.fire = false; });
      let at = 1;
      for (const f of [1, 3, 8]) {
        if (f > at) { await pg.evaluate(n => __step(n), f - at); at = f; }
        const d = await pg.evaluate(() => __vmDump()); d.shot = { kind: 'live', id, act: 'Fire', frame: f };
        const name = id + '-fire-f' + f; await png(name); write(name, d); index.push(name);
      }
      await pg.evaluate(() => { __step(200, false, true); });
    }
    // katana live swing (with the drop-out tail): frames at 3 fractions of the swing
    await liveEquip('rivet', 7);
    const kd = await pg.evaluate(() => { const G = IB.Game, W = IB.Weapons; W.meleeStart(G.ws, 'katana'); return G.ws.melee.dur; });
    { let at = 0; for (const fr of [0.3, 0.6, 0.9]) { const f = Math.round(fr * kd * 60); await pg.evaluate(n => __step(n), f - at); at = f; const d = await pg.evaluate(() => __vmDump()); d.shot = { kind: 'live', id: 'katana', act: 'Strike', frame: f, dur: kd }; const name = 'katana-swing-f' + f; await png(name); write(name, d); index.push(name); } }
    await pg.evaluate(() => { __step(120, false, true); });
    write('index', index);
  }

  if (PART.includes('nums')) {
    await pg.evaluate(({ GUNS, MELEE }) => { window.__nums = function (part, arg) {
      const G = IB.Game, W = IB.Weapons, R = IB.Render, s = G.ws, q = window.__rq, out = { guns: {}, melee: {}, clips: {}, sights: {}, classes: {} };
      window.__VM = null;
      const DT = 1 / 60;
      if (part === 'static') Object.keys(W.clips).forEach(k => { out.clips[k] = [q(W.clips[k].duration), W.clips[k].tracks.length]; });
      out.bones = []; W.rig.traverse(o => { if (o.isBone) out.bones.push(o.name); });
      out.tracksOf = {}; ['RIVET_Idle', 'RIVET_Fire', 'PIP_Reload', 'KATANA_Strike'].forEach(k => { if (W.clips[k]) out.tracksOf[k] = W.clips[k].tracks.map(t => t.name + ':' + t.times.length); });
      GUNS.concat(MELEE).forEach(id => { const sp = W.sightOf(id); out.sights[id] = sp ? [q(sp.x), q(sp.y), q(sp.z)] : null; });
      ['rifle', 'pistol', 'revolver', 'smg', 'sniper', 'shotgun', 'rocket', 'melee'].forEach(c => { out.classes[c] = Object.assign({}, W.vmClass(c)); });
      out.restPos = { Weapon: W.restPos.Weapon.toArray().map(q), Mag: W.restPos.Mag.toArray().map(q) };
      // audio log
      let frame = 0, log = null; const play0 = IB.Audio.play;
      IB.Audio.play = function (n, o) { if (log) log.push([frame, n, o ? { pitch: o.pitch === undefined ? null : q(o.pitch), gain: o.gain === undefined ? null : q(o.gain) } : null]); };
      const boom0 = IB.Boom && IB.Boom.onFire; if (IB.Boom) IB.Boom.onFire = function () {};
      const P = () => ({ vx: 0, vz: 0, vy: 0, yaw: 0.9, onGround: true, sprinting: false, sliding: false, moving: false, bobT: 0, alive: true });
      const reset = (id, seed) => {
        __seed(seed);
        s.melee = null; s.throwing = null; s.pending = null; s.fx = {};
        W.equip(s, id, true); s.state = 'idle'; const g = W.current(s); g.mag = W.magSize(s, g.def); if (g.def.ammo) s.ammo.rocket = 40; else if (g.reserve !== Infinity) g.reserve = 999;
        s.recoilP = s.recoilY = 0; s.sinceShot = 9; s.shotsInRow = 0; s.next = 0; s.flashT = 0; s.burst = 0; s.aim = 0; s.aimT = 0; s.t = 0; s.comboT = 9; s.combo = 0; s.shoveT = 0;
        s.kickZ = s.kickZv = s.kickR = s.kickRv = s.kickL = s.kickLv = s.kickS = s.kickSv = s.kzT = s.kzTv = s.krT = s.krTv = s.klT = s.klTv = s.ksT = s.ksTv = 0;
        s.sprintK = 0; s.slideK = 0;
        W.mixer.stopAllAction(); W.acts = []; W.animName = null; W.action = null; W.fadeD = 0; W.anim(s, 'Idle', { fade: 0 });
        W.__poseOrig.call(W, s, 0, P(), 0, 0, true, 0);
        frame = 0; log = [];
        return g;
      };
      const root = () => [q(W.vmRoot.position.x), q(W.vmRoot.position.y), q(W.vmRoot.position.z), q(W.vmRoot.rotation.x), q(W.vmRoot.rotation.y), q(W.vmRoot.rotation.z)];
      const acts = () => W.acts.map(a => [a.getClip().name, q(a.time), q(a._w || 0)]);
      const run = (n, inputAt, each, pl) => {
        const p = pl || P(); let shots = [];
        for (let i = 0; i < n; i++) {
          frame = i;
          const inp = inputAt(i);
          const ctx = { player: p, cam: R.camera, input: inp, shoot: (o, d, def, k) => { shots.push([i, k]); }, rocket: () => { shots.push([i, 'rocket']); }, melee: (d, c, h) => { shots.push([i, 'melee', c, h]); return 0; }, onThrow: () => { shots.push([i, 'throw']); } };
          W.update(s, DT, ctx);
          W.__poseOrig.call(W, s, DT, p, inp.lookDX || 0, inp.lookDY || 0, true, i * DT);
          each(i, p);
        }
        return shots;
      };
      if (part === 'gun') [arg].forEach(id => {
        const o = out.guns[id] = {};
        // tap: one trigger pull, 60 frames
        let g = reset(id, 11), rows = [];
        o.tapShots = run(60, i => ({ fire: i === 0, firePressed: i === 0, aim: false }), i => { rows.push([q(s.recoilP), q(s.recoilY), q(s.kickZ), q(s.kickR), q(s.kickL), q(s.kickS), q(s.flashT), g.mag, q(s.next)].concat(root())); });
        o.tap = rows; o.tapAudio = log; o.tapActs0 = null;
        // hold: trigger held 150 frames
        g = reset(id, 12); rows = []; const actsLog = [];
        o.holdShots = run(150, i => ({ fire: true, firePressed: i === 0, aim: false }), i => { rows.push([q(s.recoilP), g.mag, s.state, s.shotsInRow]); if (i < 30) actsLog.push(acts()); });
        o.hold = rows; o.holdActs = actsLog; o.holdAudio = log;
        // reload from empty
        g = reset(id, 13); g.mag = 0; rows = []; let st = []; let last = '';
        W.reload(s); o.reloadT = q(s.reloadT);
        run(Math.ceil((g.def.reloadPerShell ? s.reloadT * W.magSize(s, g.def) : s.reloadT) * 60) + 30, i => ({ fire: false, firePressed: false, aim: false }), i => { if (s.state !== last) { st.push([i, s.state]); last = s.state; } rows.push([g.mag, q(s.t)].concat(i % 6 === 0 ? [acts(), root()] : [])); });
        o.reload = rows; o.reloadStates = st; o.reloadAudio = log; o.magSize = W.magSize(s, g.def);
        // swap to another gun and settle
        g = reset(id, 14); rows = []; st = []; last = '';
        const other = id === 'pip' ? 'rivet' : 'pip';
        W.equip(s, other, false);
        run(60, i => ({ fire: false, firePressed: false, aim: false }), i => { if (s.state + ':' + s.cur !== last) { last = s.state + ':' + s.cur; st.push([i, s.state, s.cur]); } rows.push([q(s.vm.stow)].concat(root()).concat([acts()])); });
        o.swap = rows; o.swapStates = st; o.swapAudio = log;
        // aim in 40 frames, out 40
        g = reset(id, 15); rows = [];
        run(80, i => ({ fire: false, firePressed: false, aim: i < 40 }), i => { rows.push([q(s.aim), q(s.vm.ads)].concat(root())); });
        o.ads = rows;
        // throw
        g = reset(id, 16); rows = [];
        W.throwStart(s); o.throwDur = q(s.throwing.dur);
        o.throwEvents = run(60, i => ({ fire: false, firePressed: false, aim: false }), i => { rows.push([!!s.throwing, W.held.Frag ? W.held.Frag.visible : false].concat(i % 4 === 0 ? [acts(), root()] : [])); });
        o.throwRows = rows; o.throwAudio = log;
        o.def = { cls: g.def.cls, fire: g.def.fire, cycle: g.def.cycle, rpm: g.def.rpm, reload: g.def.reload, mag: g.def.mag, burst: g.def.burst, burstGap: g.def.burstGap, pellets: g.def.pellets };
      });
      // motion: sprint in/out, move, jump/land, look sway (rivet + pip)
      out.motion = {};
      if (part === 'motion') ['rivet', 'pip', 'hothead'].forEach(id => {
        const g = reset(id, 21), rows = [], p = P();
        run(240, i => ({ fire: false, firePressed: false, aim: false, lookDX: i >= 180 && i < 200 ? 12 : 0, lookDY: i >= 190 && i < 200 ? -6 : 0 }), (i) => {
          rows.push(root().concat([q(s.sprintK), acts()]));
          // script: 0..30 still, 30..90 run forward 6 m/s, 60..90 sprinting 7.2, 90..120 stop, 120 jump (vy 6.5, g 22), land, 150.. strafe right 5 m/s, 180.. look turn
          const n = i + 1; let sp = 0, side = 0;
          if (n >= 30 && n < 60) sp = 6; else if (n >= 60 && n < 90) sp = 7.2; else if (n >= 150 && n < 180) side = 5;
          p.sprinting = n >= 60 && n < 90;
          const fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw), rx = Math.cos(p.yaw), rz = -Math.sin(p.yaw);
          p.vx = fx * sp + rx * side; p.vz = fz * sp + rz * side; p.moving = sp + side > 0;
          p.bobT += Math.hypot(p.vx, p.vz) * DT * 1.9;
          if (n === 120) { p.onGround = false; p.vy = 6.5; }
          if (!p.onGround) { p.vy -= 22 * DT; if (n > 121 && p.vy < -6.5) { p.onGround = true; } } else p.vy = 0;
        }, p);
        out.motion[id] = rows;
      });
      // slide (rivet)
      if (part === 'motion') { const g = reset('rivet', 22), rows = [], p = P(); run(90, i => ({ fire: false, firePressed: false, aim: false }), i => { rows.push(root().concat([q(s.slideK), acts()])); p.sliding = i + 1 >= 10 && i + 1 < 50; p.vx = p.sliding ? -Math.sin(p.yaw) * 8 : 0; p.vz = p.sliding ? -Math.cos(p.yaw) * 8 : 0; }, p); out.motion.rivetSlide = rows; }
      // melee: single swings and a full combo (press again 2 frames after each swing ends)
      if (part === 'melee') MELEE.forEach(id => {
        const o = out.melee[id] = {}, d = IB.WEAPONS[id];
        reset('rivet', 31); let rows = [], st = [], last = '';
        W.meleeStart(s, id); o.dur = q(s.melee.dur);
        let again = -1, swings = 1;
        o.events = run(260, i => { return { fire: false, firePressed: false, aim: false }; }, i => {
          const key = (s.melee ? 'melee' + s.melee.combo : s.state) + ':' + s.cur;
          if (key !== last) { last = key; st.push([i, key]); }
          rows.push([q(s.vm.out), q(s.vm.stow)].concat(root()).concat(i % 3 === 0 ? [acts()] : []));
          if (!s.melee && again < 0 && swings < 4) again = i + 2;
          if (i === again) { W.meleeStart(s, id); swings++; again = -1; }
        });
        o.rows = rows; o.states = st; o.audio = log; o.def = { swing: d.swing, hit: d.hit, hit2: d.hit2, clips: d.clips, comboWindow: d.comboWindow };
      });
      // shove
      if (part === 'melee') { reset('rivet', 41); const rows = []; W.shove(s); run(40, i => ({ fire: false, firePressed: false, aim: false }), i => { rows.push([q(s.kickZ), q(s.kickR), q(s.shoveT)].concat(root())); }); out.shove = rows; }
      // spread table
      out.spread = {};
      if (part === 'static') GUNS.forEach(id => { reset(id, 51); const p = P(), r = []; r.push(q(W.spread(s, p))); s.sinceShot = 0.1; s.shotsInRow = 3; r.push(q(W.spread(s, p))); p.moving = true; r.push(q(W.spread(s, p))); p.onGround = false; r.push(q(W.spread(s, p))); s.aim = 1; r.push(q(W.spread(s, p))); s.aim = 0; out.spread[id] = r; });
      IB.Audio.play = play0; if (IB.Boom) IB.Boom.onFire = boom0;

      // ---------------- projectiles ----------------
      const pj = out.proj = {};
      const fakeWorld = { ray: () => null, los: () => true, floorAt: () => 0, query: (a, b, c, d, o) => { o.length = 0; return o; } };
      // frag can on an empty flat world: flight, bounces, rest, fuse
      if (part === 'frag') { const T = IB.Throwables, def = IB.WEAPONS.frag, ex0 = IB.Projectiles.explode; let boom = null; IB.Projectiles.explode = function (x, y, z, Rr, D, Dr) { boom = [q(x), q(y), q(z), q(Rr), q(D), q(Dr)]; };
        __seed(61); T.clear(); const g = T.throw(0, 1.5, 0, 6, 5, -9, def, 1), rows = [];
        for (let i = 0; i < 200 && g.on; i++) { T.update(DT, fakeWorld); rows.push([q(g.x), q(g.y), q(g.z), q(g.vx), q(g.vy), q(g.vz), g.rest ? 1 : 0, g.bounces, q(g.rx), q(g.rz)]); }
        pj.frag = { start: [0, 1.5, 0, 6, 5, -9], rows, boom, spin0: null, def: { fuse: def.fuse, restitution: def.restitution, radius: def.radius, splash: def.splash, damage: def.damage, selfCap: def.selfCap, speed: def.speed, throwUp: def.throwUp } };
        // against a box wall
        __seed(62); T.clear(); const box = { x0: 3, x1: 4, y0: 0, y1: 3, z0: -20, z1: 20 }, w2 = { ray: () => null, query: (a, b, c, d, o) => { o.length = 0; if (c > box.x0 && a < box.x1) o.push(box); return o; } };
        const g2 = T.throw(0, 1.5, 0, 9, 4, -2, def, 1), rows2 = [];
        for (let i = 0; i < 200 && g2.on; i++) { T.update(DT, w2); rows2.push([q(g2.x), q(g2.y), q(g2.z), q(g2.vx), q(g2.vy), q(g2.vz), g2.rest ? 1 : 0, g2.bounces]); }
        pj.fragWall = { start: [0, 1.5, 0, 9, 4, -2], box, rows: rows2 };
        IB.Projectiles.explode = ex0; T.clear(); }
      // robot bolt
      if (part === 'bolt') { const Pj = IB.Projectiles; Pj.clear(); const b = Pj.fire(1, 2, 3, 0.3, -0.1, -1, 26, 9, null), rows = [];
        for (let i = 0; i < 200 && b.on; i++) { Pj.update(DT, { player: null, world: fakeWorld }); rows.push([q(b.x), q(b.y), q(b.z), q(b.t)]); }
        pj.bolt = { start: [1, 2, 3, 0.3, -0.1, -1, 26, 9], rows, life: rows.length }; Pj.clear();
        pj.blastDamage = [[0, 5, 100, false], [1, 5, 100, false], [2.5, 5, 100, true], [4.9, 5, 100, false], [5, 5, 100, false]].map(a => q(Pj.blastDamage.apply(null, a)));
        pj.segHits = [[0, 1, 0, 2, 1, 0, 1, 0, 2, 0.2, 0.35, 0.08], [0, 1, 0, 2, 1, 0, 1, 0, 2, 0.6, 0.35, 0.08], [0, 3, 0, 2, 3, 0, 1, 0, 2, 0, 0.35, 0.08]].map(a => !!Pj.segHitsCapsule.apply(null, a)); }
      // rockets: Hothead straight, Murmur salvo, Torpedo. Robots off, flat fake world for flight; the real world for the aim.
      if (part === 'hothead' || part === 'murmur') { const L = IB.Launchers, AI = IB.AI, cam = R.camera, robots0 = AI.robots; AI.robots = [];
        const ctx = { player: null, world: fakeWorld, onKill: () => { } };
        const snap = r => [q(r.x), q(r.y), q(r.z), q(r.vx), q(r.vy), q(r.vz), q(r.sp), q(r.t), r.on ? 1 : 0];
        const camInfo = () => { const d = new THREE.Vector3(); cam.getWorldDirection(d); return { pos: cam.position.toArray().map(q), quat: cam.quaternion.toArray().map(q), dir: d.toArray().map(q) }; };
        const flight = (n) => { const rows = []; for (let i = 0; i < n; i++) { L.update(DT, ctx); rows.push(L.rockets.filter(r => r.on || r.t > 0).slice(0, 8).map(snap)); if (!L.rockets.some(r => r.on) && !L.salvo.length) break; } return rows; };
        const hud0 = IB.HUD.hit; const blast0 = IB.Boom && IB.Boom.blast;
        if (part === 'hothead') { L.clear(); L.rockets.forEach(r => { r.t = 0; }); __seed(71);
        const mz = new THREE.Vector3(); W.muzzleWorld(cam, mz);
        L.fire(IB.WEAPONS.hothead, cam, 0);
        const r0 = L.rockets.find(r => r.on);
        pj.hothead = { cam: camInfo(), muzzle: mz.toArray().map(q), start: snap(r0), def: { speed: IB.WEAPONS.hothead.speed, life: IB.WEAPONS.hothead.life, projRadius: IB.WEAPONS.hothead.projRadius }, rows: flight(200) }; }
        if (part === 'murmur') { L.clear(); L.rockets.forEach(r => { r.t = 0; }); __seed(72);
        const locks = L.computeLocks(IB.WEAPONS.murmur, cam).map(k => ({ x: q(k.x), y: q(k.y), z: q(k.z), robot: !!k.robot }));
        __seed(72); L.fire(IB.WEAPONS.murmur, cam, 0);
        const sal = L.salvo.map(v => ({ t: q(v.t), x: q(v.x), y: q(v.y), z: q(v.z), dx: q(v.dx), dy: q(v.dy), dz: q(v.dz), lock: [q(v.lock.x), q(v.lock.y), q(v.lock.z)] }));
        pj.murmur = { cam: camInfo(), locks, salvo: sal, def: { speed: IB.WEAPONS.murmur.speed, life: IB.WEAPONS.murmur.life, turn: IB.WEAPONS.murmur.turn, missiles: IB.WEAPONS.murmur.missiles, locks: IB.WEAPONS.murmur.locks }, rows: flight(400) }; }
        L.clear(); AI.robots = robots0; }
      return out;
    }; }, { GUNS, MELEE });
    const nums = { guns: {} };
    const part = async (p, arg) => { const o = await pg.evaluate(([p, arg]) => window.__nums(p, arg), [p, arg]); S.log('nums', p, arg || ''); return o; };
    { const o = await part('static'); Object.assign(nums, { clips: o.clips, bones: o.bones, tracksOf: o.tracksOf, sights: o.sights, classes: o.classes, restPos: o.restPos, spread: o.spread }); write('nums', nums); }
    for (const id of GUNS) { const o = await part('gun', id); nums.guns[id] = o.guns[id]; }
    write('nums', nums);
    { const o = await part('motion'); nums.motion = o.motion; }
    { const o = await part('melee'); nums.melee = o.melee; nums.shove = o.shove; }
    write('nums', nums);
    nums.proj = {};
    for (const p of ['frag', 'bolt', 'hothead', 'murmur']) { try { const o = await Promise.race([part(p), new Promise((_, rej) => setTimeout(() => rej(new Error('timeout ' + p)), 240000))]); Object.assign(nums.proj, o.proj); write('nums', nums); } catch (e) { console.log('nums part failed:', e.message); break; } }

    write('nums', nums);
    S.log('nums written');
  }

  if (PART.includes('gear')) {
    // attachment mounts for every gun + two dressed viewmodels
    const gear = await pg.evaluate(({ GUNS }) => {
      const G = IB.Game, W = IB.Weapons, q = window.__rq, out = { mounts: {}, magMount: {} };
      GUNS.forEach(id => { const m = IB.Gear.mounts(id); if (m) out.mounts[id] = { muzzle: m.muzzle.toArray().map(q), scope: m.scope.toArray().map(q), sightZ: q(m.sightZ), grip: m.grip.toArray().map(q) }; });
      out.eye = IB.Assets.node.GEAR_Scope_EYE ? IB.Assets.node.GEAR_Scope_EYE.position.toArray().map(q) : null;
      out.tips = {}; ['GEAR_Acid', 'GEAR_Shock', 'GEAR_Blast', 'GEAR_Void'].forEach(n => { if (IB.Assets.node[n + '_TIP']) out.tips[n] = IB.Assets.node[n + '_TIP'].position.toArray().map(q); });
      return out;
    }, { GUNS });
    const dress = async (wid, types, name) => {
      const d = await pg.evaluate(([wid, types]) => {
        const G = IB.Game, W = IB.Weapons, s = G.ws, q = window.__rq;
        G.run.started = false; G.run.introT = 1e9; s.melee = null; s.throwing = null;
        W.equip(s, wid, true); s.state = 'idle';
        const got = {};
        types.forEach(t => { const iid = IB.GearTest.giveItem(t, 'rare', 5); got[t] = IB.GearTest.attach(iid, wid); });
        window.__VM = { act: 'Idle', at: 0 };
        __step(3);
        const m = W.models[wid], parts = {};
        Object.keys(m.gearParts || {}).forEach(k => { const p = m.gearParts[k]; if (p) { p.updateMatrixWorld(true); parts[k] = { visible: p.visible, pos: p.position.toArray().map(q), quat: p.quaternion.toArray().map(q), scale: p.scale.toArray().map(q), parent: p.parent === m.mag ? 'mag' : 'gun', m: Array.from(p.matrixWorld.elements).map(q) }; } });
        const mm = m.magMount ? { pos: m.magMount.pos.toArray().map(q), quat: m.magMount.quat.toArray().map(q), scale: m.magMount.scale.toArray().map(q) } : null;
        const g = W.current(s);
        const o = __vmDump(); o.parts = parts; o.magMount = mm; o.got = got; o.sight = m.sight ? m.sight.toArray().map(q) : null; o.adsDist = g.def.adsDist || null;
        o.defMods = { recoil: g.def.recoil, spreadHip: g.def.spreadHip, spreadAim: g.def.spreadAim, aimZoom: g.def.aimZoom, mag: g.def.mag, reload: g.def.reload, magSize: W.magSize(s, g.def) };
        return o;
      }, [wid, types]);
      d.shot = { kind: 'gear', id: wid, types };
      await png(name); write(name, d);
      // the same, aimed
      const d2 = await pg.evaluate(() => { window.__VM = { act: 'Idle', at: 0, aim: 1 }; __step(3); return __vmDump(); });
      d2.shot = { kind: 'gear', id: wid, types, aim: 1 }; d2.parts = d.parts; d2.sight = d.sight; d2.adsDist = d.adsDist;
      await png(name + '-ads'); write(name + '-ads', d2);
    };
    try { await dress('rivet', ['grip', 'scope', 'acid', 'mag'], 'gear-rivet'); await dress('pip', ['shock', 'mag'], 'gear-pip'); await dress('buzz', ['grip', 'blast', 'mag'], 'gear-buzz'); await dress('needle', ['void', 'mag'], 'gear-needle'); } catch (e) { console.log('gear shots failed:', e.message); gear.error = e.message; }
    write('gear', gear);
  }
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 20).join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
