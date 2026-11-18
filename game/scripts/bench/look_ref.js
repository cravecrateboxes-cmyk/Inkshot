// Controlled Inkbolt reference shots for the look port: the real game runtime (materials, lights, post) with the
// world hidden, plus a JSON dump of every drawn toon mesh (asset name, world matrix, bones, instances, material
// parameters) and of the look / light / outline / post uniforms, so the Godot bench can rebuild the same frame.
//   cd /home/user/inkbolt_/Source && node /home/user/inkshot/game/scripts/bench/look_ref.js <outdir under scratchpad>   env: ONLY=vm|actors (default both)  TYPES=gunner,soldier  VMS=vm-pip,vm-rivet
const path = require('path'), fs = require('fs');
const { session, takeOverLoop, clearRobots, hideUI } = require('/home/user/inkshot/tools/ref/lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node look_ref.js <outdir>'); process.exit(2); }
const ONLY = (process.env.ONLY || 'vm,actors').split(',');
const BG = 0x7C8794;

(async () => {
  const S = await session(OUT, { category: 'look', script: 'look_ref.js', w: 1280, h: 720 });
  const pg = await S.open({ plan: 'mountains', extra: '&shadows=0' });
  await pg.waitForTimeout(2500);
  await clearRobots(pg);
  await hideUI(pg);
  const spot = await pg.evaluate(({ bg }) => {
    const G = IB.Game, AI = IB.AI, R = IB.Render, W = IB.Weapons, A = IB.Assets;
    while (!IB.LightGrid.idle()) IB.LightGrid.work(50);
    (G.pickups || []).forEach(pk => { pk.on = false; if (pk.mesh) pk.mesh.visible = false; });
    (G.weaponStands || []).forEach(w => { w.taken = true; w.group.visible = false; });
    window.__seed = (a) => { Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    // ground plane for the "over a mid-grey ground" shots
    const gm = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshBasicMaterial({ color: 0x808080, fog: false }));
    gm.rotation.x = -Math.PI / 2; gm.position.y = 0; gm.userData.keep = true; gm.visible = false; R.scene.add(gm); window.__ground = gm;
    window.__opt = { plain: true, ground: false, raw: false, vm: true, cam: null, rawId: true };
    const isActor = o => o.userData.keep || (o.material && o.material.userData && o.material.userData.look === 'actor');
    const draw0 = R.render;
    R.render = function (vm) {
      const o = window.__opt, c = o.cam, hidden = [];
      if (c) { R.camera.position.set(c.pos[0], c.pos[1], c.pos[2]); R.camera.rotation.set(0, 0, 0); R.camera.lookAt(c.at[0], c.at[1], c.at[2]); R.camera.updateMatrixWorld(); }
      window.__ground.visible = !!o.ground;
      window.__gsAtDraw = IB.GunSkins.time.value;   // the gun-skin time uniform this frame is drawn with
      if (window.__preDraw) window.__preDraw();
      if (o.plain) {
        R.scene.traverse(x => { if ((x.isMesh || x.isPoints || x.isLine || x.isSprite) && x.visible && !isActor(x)) { x.visible = false; hidden.push(x); } });
        R.renderer.setClearColor(bg, 1);
      }
      const P = IB.Post, on = P.on, g = P.M.comp.uniforms.uGrain.value;
      // raw = the post pipeline with an identity composite (the offscreen target written through unchanged), so the
      // look materials never compile with the in-material grade (their program is chosen at first draw)
      const ident = P.M.comp.uniforms.uIdentity.value; if (o.raw) P.M.comp.uniforms.uIdentity.value = 1;
      if (!o.grain) P.M.comp.uniforms.uGrain.value = 0;
      const gridOn = IB.Look.U.uGridOn.value; if (o.plain) IB.Look.U.uGridOn.value = 0;
      try { return draw0.call(this, o.vm ? vm : false); } finally {
        P.on = on; P.M.comp.uniforms.uIdentity.value = ident; P.M.comp.uniforms.uGrain.value = g; IB.Look.U.uGridOn.value = gridOn;
        hidden.forEach(x => { x.visible = true; });
      }
    };
    // ---- scene dump ----
    const sigOf = g => { const p = g.attributes.position; return p.count + ':' + Array.from(p.array.slice(0, 9)).map(v => v.toFixed(5)).join(','); };
    const sig = {}; Object.keys(A.geo).forEach(n => { sig[sigOf(A.geo[n])] = n; });
    const arr = m => Array.from(m.elements || m.toArray()).map(v => +v.toFixed(7));
    const val = v => v === null || v === undefined ? null : typeof v === 'number' ? v : v.isColor ? [v.r, v.g, v.b] : v.isVector2 ? [v.x, v.y] : v.isVector3 ? [v.x, v.y, v.z] : v.isVector4 ? [v.x, v.y, v.z, v.w] : Array.isArray(v) ? v.map(val) : (v.isTexture ? '[tex]' : (typeof v === 'object' ? null : v));
    const texInfo = t => {
      if (!t) return null;
      for (const f in A.palette) if (A.palette[f] === t) return { pal: f };
      const im = t.image;
      if (im && im.data) return { data: Array.from(im.data), w: im.width, h: im.height };
      if (im && im.toDataURL) return { png: im.toDataURL('image/png') };
      return { unknown: true };
    };
    window.__lookDump = () => {
      const out = { objects: [], materials: {} };
      const matInfo = mat => {
        if (out.materials[mat.uuid]) return mat.uuid;
        const pu = (R.renderer.properties.get(mat) || {}).uniforms || {}, u = {};
        ['uBaked', 'uOutMax', 'uHullK', 'uOutBase', 'uOutK', 'uInk', 'uTrFx', 'uSurfFlat', 'uPat', 'uPatS', 'uPatC', 'uGlowC', 'uShim', 'uShimC', 'uPatGlow', 'uGradC', 'uGradY', 'uTime', 'uVmAmbLo', 'uVmAmbHi', 'uVmFlash', 'uCloak', 'uEmBoost'].forEach(k => { if (pu[k]) u[k] = val(pu[k].value); });
        let kind = 'toon';
        const AIx = IB.AI;
        if (mat === AIx.mat) kind = 'ai'; else if (mat === AIx.lightMat) kind = 'ai-light'; else if (mat === AIx.keyMat) kind = 'ai-key'; else if (mat === AIx.keyMat2) kind = 'ai-key2';
        else if (mat.userData.skin) kind = 'gunskin'; else if (mat.userData.tactical) kind = 'tactical'; else if (mat.userData.fx) kind = 'trooper';
        const uni = pu.uInk ? (pu.uInk === R.vmOutline.uInk ? 'vm' : pu.uInk === R.robotOutline.uInk ? 'robot' : pu.uInk === R.worldOutline.uInk ? 'world' : 'other') : null;
        out.materials[mat.uuid] = { kind, uni, look: mat.userData.look || null, skin: mat.userData.skin ? { gun: mat.userData.skin.gun, tier: mat.userData.skin.tier, full: mat.userData.skin } : null,
          color: val(mat.color), emissive: val(mat.emissive), vertexColors: !!mat.vertexColors, skinning: !!mat.skinning, fog: !!mat.fog, side: mat.side, key: mat.customProgramCacheKey ? mat.customProgramCacheKey() : '',
          map: texInfo(mat.map), surf: pu.uSurf && pu.uSurf.value ? texInfo(pu.uSurf.value) : null, uniforms: u };
        return mat.uuid;
      };
      const vis = o => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
      [['world', R.scene], ['vm', R.vmScene]].forEach(([sn, sc]) => {
        sc.updateMatrixWorld(true);
        sc.traverse(o => {
          if (!o.isMesh || !o.geometry || !o.geometry.attributes.aHull || !vis(o)) return;
          if (sn === 'world' && !(o.material.userData && o.material.userData.look === 'actor')) return;
          const e = { scene: sn, name: o.name, asset: sig[sigOf(o.geometry)] || null, m: arr(o.matrixWorld), mat: matInfo(o.material), mask: !!o.geometry.attributes.aMask };
          if (o.isSkinnedMesh) { e.type = 'skinned'; e.bones = o.skeleton.bones.map(b => ({ name: b.name, m: arr(b.matrixWorld) })); e.bind = arr(o.bindMatrix); }
          else if (o.isInstancedMesh) {
            e.type = 'instanced'; e.inst = [];
            const im = o.instanceMatrix.array, g = o.geometry.attributes, ic = o.instanceColor;
            for (let i = 0; i < o.count; i++) {
              const k = i * 16; if (im[k] === 0 && im[k + 5] === 0 && im[k + 10] === 0) continue;
              const I = { m: Array.from(im.slice(k, k + 16)).map(v => +v.toFixed(7)) };
              if (ic) I.color = Array.from(ic.array.slice(i * 3, i * 3 + 3));
              if (g.aFx) I.fx = Array.from(g.aFx.array.slice(i * g.aFx.itemSize, (i + 1) * g.aFx.itemSize));
              if (g.aTint) I.tint = Array.from(g.aTint.array.slice(i * 3, i * 3 + 3));
              if (g.aTint2) I.tint2 = Array.from(g.aTint2.array.slice(i * 3, i * 3 + 3));
              e.inst.push(I);
            }
            if (!e.inst.length) return;
          } else e.type = 'mesh';
          out.objects.push(e);
        });
      });
      const cam = c => ({ m: arr(c.matrixWorld), proj: arr(c.projectionMatrix), fov: c.fov, near: c.near, far: c.far, aspect: c.aspect });
      const U = {}; Object.keys(IB.Look.U).forEach(k => { U[k] = val(IB.Look.U[k].value); });
      const ol = o => ({ ink: val(o.uInk.value), base: o.uOutBase.value, k: o.uOutK.value, px: o.px });
      const cu = {}; Object.keys(IB.Post.M.comp.uniforms).forEach(k => { cu[k] = val(IB.Post.M.comp.uniforms[k].value); });
      const cc = new THREE.Color(); R.renderer.getClearColor(cc);
      Object.assign(out, { camera: cam(R.camera), vmCam: cam(R.vmCam), sun: { color: val(R.sun.color), pos: val(R.sun.position), intensity: R.sun.intensity }, vmSun: { color: val(R.vmSun.color), pos: val(R.vmSun.position), intensity: R.vmSun.intensity },
        U, vmLight: { lo: val(IB.GunSkins.vmLight.uVmAmbLo.value), hi: val(IB.GunSkins.vmLight.uVmAmbHi.value), flash: val(IB.GunSkins.vmLight.uVmFlash.value) }, gsTime: IB.GunSkins.time.value, gsAtDraw: window.__gsAtDraw, wsT: G.ws.t,
        outline: { world: ol(R.worldOutline), robot: ol(R.robotOutline), vm: ol(R.vmOutline) }, cloak: R.cloak.value, robotHull: R.robotHull.value,
        post: { on: IB.Post.on, mode: IB.Post.mode, samples: IB.Post.samples, w: IB.Post.w, h: IB.Post.h, bloomAmt: IB.Post.bloomAmt, comp: cu, thr: IB.Post.M.bright.uniforms.uThr.value, knee: IB.Post.M.bright.uniforms.uKnee.value },
        look: IB.Look.cur, fog: { color: val(R.scene.fog.color), near: R.scene.fog.near, far: R.scene.fog.far }, clear: val(cc), size: [R.width, R.height], tier: R.tier, opt: Object.assign({}, window.__opt), gradient: Array.from(R.gradient.image.data) });
      return out;
    };
    // ---- viewmodel freeze (same recipe as tools/ref/viewmodel.js) ----
    G.player.yaw = 0.9; G.player.pitch = 0.05;
    IB.MODELLED_WEAPONS.forEach(id => W.give(G.ws, id));
    G.slot = G.slot || {}; G.slot.gunTier = G.slot.gunTier || {};
    const orig = W.pose;
    W.pose = function (s, dt, player) {
      const o = window.__VM; if (!o) return orig.apply(this, arguments);
      const fp = Object.assign({}, player, { vx: 0, vz: 0, vy: 0, onGround: true, sliding: false, sprinting: false, dip: 0, landKick: 0, bobT: 0 });
      Object.assign(s, { flashT: 0, aim: o.aim || 0, sprintK: 0, kickZ: 0, kickZv: 0, kickR: 0, kickRv: 0, kickL: 0, kickS: 0, kzT: 0, krT: 0, klT: 0, ksT: 0, swayX: 0, swayY: 0, strafe: 0, vert: 0, slideK: 0 });
      const clip = W.clips[W.models[s.cur].key + '_' + o.act];
      W.mixer.stopAllAction();
      const act = W.mixer.clipAction(clip); act.reset(); act.setEffectiveWeight(1); act.play(); act.time = o.at * clip.duration;
      W.action = act; W.animName = 'Idle'; W.animOnce = false;
      orig.call(this, s, 0, fp, 0, 0, true, 0);
      if (W.held) Object.keys(W.held).forEach(k => { W.held[k].visible = false; });
    };
    // an open spot (as tools/ref/enemies.js)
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
  }, { bg: BG });
  S.log('spot', JSON.stringify(spot));
  await takeOverLoop(pg);

  const shoot = async (name, opt) => {
    // opt: { ground, vm, grain, plain }  -> <name>-raw.png (no post), <name>.png (post), <name>.json
    const base = Object.assign({ plain: true, ground: false, vm: true, grain: false, cam: null }, opt || {});
    // One game step, drawn twice: with post (<name>.png), then the SAME state again through the identity composite
    // (<name>-raw.png). The dump is taken between the two, so post frame, raw frame and dump are one moment
    // (earlier versions stepped the game between the two screenshots: animated troopers moved by one frame).
    await pg.evaluate((o) => { Object.assign(window.__opt, o, { raw: false }); __step(1); }, base);
    await pg.screenshot({ path: path.join(OUT, name + '.png'), type: 'png', timeout: 300000 });
    const dump = await pg.evaluate(() => window.__lookDump());
    await pg.evaluate(() => { const G = IB.Game; window.__opt.raw = true; IB.Render.render(G.mode === 'play' ? !G.dead && !G.ws.hidden : G.mode === 'title'); });
    await pg.screenshot({ path: path.join(OUT, name + '-raw.png'), type: 'png', timeout: 300000 });
    await pg.evaluate(() => { window.__opt.raw = false; });
    fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(dump));
    S.log('shot', name, 'objects', dump.objects.length, pg.logs.slice(-2).join(' | '));
  };

  if (ONLY.includes('vm')) {
    const setFrozen = (id, act, at, o) => pg.evaluate(([id, act, at, o]) => {
      const G = IB.Game, W = IB.Weapons, s = G.ws;
      IB.Input.aim = !!o.aim; IB.Input.fire = false;
      G.slot.gunTier[id] = o.tier || 'gray';
      G.run.started = false; G.run.introT = 1e9;
      s.melee = null; s.throwing = null; W.equip(s, id, true); s.state = 'idle';
      window.__VM = Object.assign({ act: act, at: at }, o);
      __step(3, false, true);
    }, [id, act, at, o]);
    const VM = [['rivet', {}, 'vm-rivet'], ['pip', {}, 'vm-pip'], ['rivet', { aim: 1 }, 'vm-rivet-ads'], ['rivet', { tier: 'green' }, 'vm-rivet-green'], ['rivet', { tier: 'blue' }, 'vm-rivet-blue'],
      ['rivet', { tier: 'purple' }, 'vm-rivet-purple'], ['rivet', { tier: 'orange' }, 'vm-rivet-orange'], ['pip', { tier: 'orange' }, 'vm-pip-orange'], ['pip', { tier: 'purple' }, 'vm-pip-purple'],
      ['handcannon', {}, 'vm-handcannon'], ['railspike', { tier: 'orange' }, 'vm-railspike-orange'], ['hornet', { tier: 'orange' }, 'vm-hornet-orange'], ['whisk', { tier: 'orange' }, 'vm-whisk-orange'], ['triplet', { tier: 'orange' }, 'vm-triplet-orange'], ['needle', { tier: 'orange' }, 'vm-needle-orange']];
    const VMS = process.env.VMS ? process.env.VMS.split(',') : null;   // VMS=vm-pip,vm-hornet-orange: only these
    for (const [id, o, name] of VM) {
      if (VMS && !VMS.includes(name)) continue;
      await setFrozen(id, 'Idle', 0, o);
      await shoot(name, {});
      if (name === 'vm-rivet' || name === 'vm-pip') await shoot(name + '-ground', { ground: true });
      if (name === 'vm-rivet') await shoot(name + '-ground-grain', { ground: true, grain: true });
    }
    await pg.evaluate(() => { window.__VM = null; });
  }

  if (ONLY.includes('actors')) {
    const TYPES = process.env.TYPES ? process.env.TYPES.split(',') : await pg.evaluate(() => Object.keys(IB.AI.types));
    S.log('types', TYPES.join(','));
    const portrait = (type, dist, turn) => pg.evaluate(({ type, dist, turn, spot }) => {
      const G = IB.Game, AI = IB.AI, p = G.player, v = AI.VIS[type];
      AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); if (IB.Troops && IB.Troops.list) IB.Troops.list.forEach(t => { t.on = false; });
      __seed(5); AI.setLevel(1);
      G.run.started = false; G.run.introT = 1e9;
      const px = spot.x + Math.sin(spot.a) * dist, pz = spot.z + Math.cos(spot.a) * dist;
      const r = AI._spawnOrig(type, spot.x, spot.z, 0, px, pz, { pose: true });
      r.x = spot.x; r.z = spot.z; r.vx = r.vz = 0;
      if (v.flying) r.y = Math.min(r.hy, 1.2);
      r.yaw = Math.atan2(px - r.x, pz - r.z) + turn;
      const cy = r.y + (v.flying ? 0.1 : (v.y0 + v.y1) / 2);
      p.x = px; p.z = pz; p.y = 0; p.vx = p.vz = 0; p.yaw = Math.atan2(-(r.x - px), -(r.z - pz)); p.pitch = Math.atan2(cy - 1.55, dist);
      __step(4, false, true);
      return { type, state: r.state };
    }, { type, dist, turn, spot });
    for (const t of TYPES) {
      try {
        await portrait(t, 2.8, 40 * Math.PI / 180);
        await shoot('actor-' + t, { vm: false });
        if (t === 'gunner') {
          for (const [nm, fx] of [['flash', [0.7, 0, 0, 0]], ['rogue', [0, 0, 1, 1]], ['wet', [0, 0, 2, 1]], ['inked', [0, 0.6, 0, 0]]]) {
            await pg.evaluate((fx) => { window.__preDraw = () => { IB.AI.typeList.forEach(T => T.partList.forEach(P => { if (P.fx) { const a = P.fx.array; for (let i = 0; i < a.length; i += 4) { a[i] = fx[0]; a[i + 1] = fx[1]; a[i + 2] = fx[2]; a[i + 3] = fx[3]; } P.fx.needsUpdate = true; } })); }; }, fx);
            await shoot('actor-gunner-' + nm, { vm: false });
          }
          await pg.evaluate(() => { window.__preDraw = null; });
        }
        if (t === 'gunner' || t === 'soldier') { await shoot('actor-' + t + '-ground', { vm: false, ground: true }); await portrait(t, 2.8, 0); await shoot('actor-' + t + '-front', { vm: false }); }
      } catch (e) { S.log('FAILED', t, e.message.split('\n')[0]); }
    }
  }
  fs.writeFileSync(path.join(OUT, '_logs.txt'), pg.logs.join('\n'));
  await S.close();
  console.log('DONE');
})().catch(e => { console.error('FATAL', e); process.exit(1); });
