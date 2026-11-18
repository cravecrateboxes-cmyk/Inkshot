// Inkbolt reference shots: VIEWMODEL (arms + guns in the real game, snowy "mountains" map, HUD hidden, no robots).
//   node tools/ref/viewmodel.js <outdir> [W,H]
// Env:
//   SET=all|idle|actions|tiers|strips|fire   which part of the curated library to shoot (default all)
//   SHOTS=pip:Slide:0.3:slide,katana:Strike:0.42,rivet:Idle:0:ads,rivet:Idle:0::orange
//         explicit frozen frames: weapon:action:time[:sprint|slide|ads|][:tier]   (overrides SET)
//   STRIPS=rivet-fire,rivet-reload   only these motion strips (with SET=none);  FIRE=rivet,pip   explicit live firing frames (overrides SET);  YAW (default 0.9), PITCH (default 0.05), PLAN (default mountains)
// Two kinds of shot:
//   frozen  one frame of one arm clip <WEAPON>_<Action> at a fraction of its length with the game's own W.pose on top
//           (dt = 0: every spring at rest, idle-life clock t = 0). Same recipe as Inkbolt's tests/e2e/viewmodel-shots.js.
//   live    the real game loop stepped at exactly 1/60 s: trigger pulled on frame 0, screenshot after N frames.
//           Math.random is seeded per shot so the flash roll / kick are repeatable; the values are in the manifest.
const path = require('path'), fs = require('fs');
const { session, takeOverLoop, clearRobots, hideUI, strip } = require('./lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node viewmodel.js <outdir> [W,H]'); process.exit(2); }
const [VW, VH] = (process.argv[3] || '1280,720').split(',').map(Number);
const SET = process.env.SET || 'all';
const YAW = +(process.env.YAW || 0.9), PITCH = +(process.env.PITCH || 0.05), PLAN = process.env.PLAN || 'mountains';
const GUNS = ['pip', 'handcannon', 'twintap', 'buzz', 'whisk', 'hornet', 'rivet', 'triplet', 'longtom', 'brick', 'needle', 'scrapper', 'vanguard', 'thunder', 'railspike', 'hothead', 'murmur'];
const MELEE = ['dagger', 'nunchucks', 'katana', 'eaxe'];
const HERO = ['pip', 'buzz', 'rivet', 'scrapper', 'needle', 'hothead'];   // pistol, SMG, rifle, shotgun, sniper, launcher
const TIERS = ['gray', 'green', 'blue', 'purple', 'orange'];
const MODE = { sprint: { sprint: 1 }, slide: { slide: 1 }, ads: { aim: 1 } };

// [weapon, action, time 0..1, {sprint|slide|aim, tier, held}]
let FROZEN = [], LIVE = [], STRIPS = [];
if (process.env.SHOTS || process.env.FIRE) {
  for (const sp of (process.env.SHOTS || '').split(',').filter(Boolean)) { const [id, act, at, m, tier] = sp.split(':'); FROZEN.push([id, act, +(at || 0), Object.assign({}, MODE[m] || {}, tier ? { tier } : {})]); }
  for (const id of (process.env.FIRE || '').split(',').filter(Boolean)) LIVE.push([id, 'fire', 1, {}]);
} else {
  const want = k => SET === 'all' || SET.split(',').includes(k);
  if (want('idle')) {
    GUNS.forEach(id => FROZEN.push([id, 'Idle', 0, {}]));
    MELEE.forEach(id => { FROZEN.push([id, 'Idle', 0, {}]); FROZEN.push([id, 'Strike', 0.42, {}]); });
  }
  if (want('actions')) {
    HERO.forEach(id => FROZEN.push([id, 'Sprint', 0.25, { sprint: 1 }], [id, 'Reload', 0.53, {}], [id, 'Idle', 0, { aim: 1 }], [id, 'Slide', 0.3, { slide: 1 }]));
    FROZEN.push(['katana', 'Strike', 0.2, {}], ['katana', 'Strike', 0.6, {}], ['katana', 'Strike2', 0.42, {}], ['katana', 'Strike3', 0.42, {}]);
  }
  if (want('tiers')) { TIERS.slice(1).forEach(t => FROZEN.push(['rivet', 'Idle', 0, { tier: t }])); TIERS.slice(1).forEach(t => FROZEN.push(['pip', 'Idle', 0, { tier: t }])); }
  if (want('fire')) { HERO.forEach(id => LIVE.push([id, 'fire', 1, {}])); LIVE.push(['rivet', 'fire', 1, { tier: 'orange' }]); }
  if (process.env.STRIPS) STRIPS = process.env.STRIPS.split(',');
  else if (want('strips')) STRIPS = ['rivet-fire', 'rivet-reload', 'rivet-swap', 'rivet-sprint', 'pip-fire', 'pip-reload', 'scrapper-reload', 'katana-strike', 'rivet-throw', 'rivet-ads'];
}

(async () => {
  const S = await session(OUT, { category: 'viewmodel', script: 'viewmodel.js', w: VW, h: VH, env: { PLAN, YAW, PITCH } });
  const pg = await S.open({ plan: PLAN });
  await pg.waitForTimeout(2500);
  await clearRobots(pg);
  await hideUI(pg);
  await pg.evaluate(({ yaw, pitch, melee }) => {
    const G = IB.Game, W = IB.Weapons;
    G.player.yaw = yaw; G.player.pitch = pitch;
    IB.MODELLED_WEAPONS.forEach(id => W.give(G.ws, id));
    G.slot = G.slot || {}; G.slot.gunTier = G.slot.gunTier || {};
    G.ws.ammo.rocket = 40;
    // seeded random (mulberry32) so live shots repeat
    window.__seed = (a) => { Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    const orig = W.pose; W.__poseOrig = orig;
    W.pose = function (s, dt, player) {
      const o = window.__VM; if (!o) return orig.apply(this, arguments);
      const sp = o.sprint ? 7.2 : 0;
      const fp = Object.assign({}, player, { vx: -Math.sin(player.yaw) * sp, vz: -Math.cos(player.yaw) * sp, vy: 0, onGround: true, sliding: !!o.slide, sprinting: !!o.sprint, dip: 0, landKick: 0, bobT: 0 });
      Object.assign(s, { flashT: 0, aim: o.aim || 0, sprintK: o.sprint ? 1 : 0, kickZ: 0, kickZv: 0, kickR: 0, kickRv: 0, kickL: 0, kickS: 0, kzT: 0, krT: 0, klT: 0, ksT: 0, swayX: 0, swayY: 0, strafe: 0, vert: 0, slideK: o.slide ? 1 : 0 });
      const clip = W.clips[(o.key || W.models[s.cur].key) + '_' + o.act];
      W.mixer.stopAllAction();
      const act = W.mixer.clipAction(clip); act.reset(); act.setEffectiveWeight(1); act.play(); act.time = o.at * clip.duration;
      W.action = act; W.animName = o.slide ? 'Slide' : o.sprint ? 'Sprint' : 'Idle'; W.animOnce = false;
      orig.call(this, s, 0, fp, 0, 0, true, 0);
      if (W.held) Object.keys(W.held).forEach(k => { W.held[k].visible = o.held === k; });
    };
    // read back what the viewmodel is doing (for the manifest)
    window.__vmInfo = () => {
      const s = G.ws, r = W.vmRoot, q = v => Math.round(v * 10000) / 10000, g = W.current(s);
      const a = W.action, clip = a && a.getClip();
      return { vmRoot: { pos: [q(r.position.x), q(r.position.y), q(r.position.z)], rot: [q(r.rotation.x), q(r.rotation.y), q(r.rotation.z)], scale: q(r.scale.x) },
        clip: clip ? clip.name : null, clipTime: a ? q(a.time) : null, clipDuration: clip ? q(clip.duration) : null,
        gunState: s.state, aim: q(s.aim), sprintK: q(s.sprintK || 0), slideK: q(s.slideK || 0),
        flash: W.flash.visible ? { rotZ: q(W.flash.rotation.z), scale: q(W.flash.scale.x), side: W.flashSide.visible, cone: W.flashCone.visible, flashT: q(s.flashT), cls: s.flashCls } : null,
        kick: { z: q(s.kickZ), r: q(s.kickR), l: q(s.kickL || 0), s: q(s.kickS || 0) }, recoilP: q(s.recoilP), recoilY: q(s.recoilY),
        rarity: g && IB.GunSkins ? IB.GunSkins.tierOf(g.id) : null, weaponClass: g ? g.def.cls : (s.melee ? 'melee' : null), weaponName: g ? g.def.name : (s.melee ? s.melee.def.name : null) };
    };
  }, { yaw: YAW, pitch: PITCH, melee: MELEE });
  await takeOverLoop(pg);

  const setFrozen = (id, act, at, o) => pg.evaluate(([id, act, at, o]) => {
    const G = IB.Game, W = IB.Weapons, s = G.ws;
    IB.Input.aim = !!o.aim; IB.Input.fire = false;
    G.slot.gunTier[id] = o.tier || 'gray';
    G.run.started = false; G.run.introT = 1e9;
    if (IB.WEAPONS[id].cls === 'melee') {
      // freeze one frame of a swing: start it, then make it last forever (no hit, no re-draw of the gun)
      s.melee = null; W.meleeStart(s, id); s.melee.dur = 1e9; s.melee.hits = 2; o = Object.assign({ key: id.toUpperCase() }, o);
    } else { s.melee = null; s.throwing = null; W.equip(s, id, true); s.state = 'idle'; }
    window.__VM = Object.assign({ act: act, at: at }, o);
    __step(3);
  }, [id, act, at, o]);

  for (const [id, act, at, o] of FROZEN) {
    await setFrozen(id, act, at, o);
    const name = o.name || [id, act.toLowerCase() + (at ? Math.round(at * 100) : ''), o.aim ? 'ads' : o.sprint ? 'sprint' : o.slide ? 'slide' : '', o.tier || ''].filter(Boolean).join('-');
    const vm = await pg.evaluate(() => __vmInfo());
    await S.shot(pg, name, { kind: 'frozen', weapon: id, action: act, clipName: vm.clip, timeFraction: at, mode: o.aim ? 'ads' : o.sprint ? 'sprint' : o.slide ? 'slide' : 'hip',
      rarity: o.tier || 'gray', held: o.held || null, hud: false, robots: false, viewmodel: vm,
      note: 'frozen review frame: clip sampled at timeFraction, W.pose with dt=0 (springs at rest, idle-life t=0)' + (o.sprint ? ', sprint blend 1, bob phase 0, speed 7.2 m/s' : '') + (o.aim ? ', aim blend 1' : '') + (o.slide ? ', slide blend 1' : '') });
  }

  // ---- live helpers ----
  const liveEquip = (id, tier, seed) => pg.evaluate(([id, tier, seed]) => {
    const G = IB.Game, W = IB.Weapons, s = G.ws;
    window.__VM = null; __seed(seed);
    Object.keys(W.held || {}).forEach(k => { W.held[k].visible = false; });
    IB.Input.aim = false; IB.Input.fire = false; IB.Input.keys = {};
    G.slot.gunTier[id] = tier || 'gray';
    G.run.started = true; G.run.introT = 0;
    s.melee = null; s.throwing = null;
    if (IB.WEAPONS[id].cls !== 'melee') { W.equip(s, id, true); s.state = 'idle'; const g = W.current(s); g.mag = W.magSize(s, g.def); if (g.def.ammo) s.ammo.rocket = 40; }
    s.recoilP = s.recoilY = 0; s.sinceShot = 9; s.shotsInRow = 0; s.next = 0; s.flashT = 0;
    G.player.yaw = window.__yaw0; G.player.pitch = window.__pitch0; G.shake = 0; G.trauma = 0;
    W.mixer.stopAllAction(); W.acts = []; W.animName = null; W.action = null; W.anim(s, 'Idle', {});
    __step(45);   // settle
  }, [id, tier, seed]);
  await pg.evaluate(([y, p]) => { window.__yaw0 = y; window.__pitch0 = p; }, [YAW, PITCH]);
  const pull = (hold) => pg.evaluate((hold) => { IB.Input.fire = true; IB.Input.firePressed = true; __step(1); if (!hold) IB.Input.fire = false; }, !!hold);
  const step = n => pg.evaluate(n => __step(n), n);
  const vmInfo = () => pg.evaluate(() => __vmInfo());

  for (const [id, , , o] of LIVE) {
    await liveEquip(id, o.tier, 7);
    await pull(false);
    const vm = await vmInfo();
    await S.shot(pg, [id, 'fire', o.tier || ''].filter(Boolean).join('-'), { kind: 'live', weapon: id, action: 'Fire', frameAfterTrigger: 1, timeFraction: null, mode: 'hip', rarity: o.tier || 'gray', hud: false, robots: false, randomSeed: 7, viewmodel: vm,
      note: 'real game loop, 45 settle frames then the trigger frame (frame 1 of the shot: full muzzle flash, kick springs just pushed). Flash roll and scale are random per shot in the game; this frame used the values in viewmodel.flash.' });
  }

  // let rockets, blasts and smoke from the live shots finish before anything else is shot
  if (LIVE.length) await pg.evaluate(() => { IB.Input.fire = false; __step(420, false, true); });

  // the frag can (weapon id 'frag'): thrown by the support hand while the gun dips; one live frame at 40% of the throw
  if (!process.env.SHOTS && !process.env.FIRE && (SET === 'all' || SET.split(',').includes('idle'))) {
    await liveEquip('pip', 'gray', 7);
    const T = await pg.evaluate(() => { const G = IB.Game, W = IB.Weapons; G.grenades = 3; W.throwStart(G.ws); const d = G.ws.throwing.dur; __step(Math.round(d * 60 * 0.4)); return d; });
    await S.shot(pg, 'frag-throw40', { kind: 'live', weapon: 'frag', heldBy: 'pip', action: 'Throw', clipName: 'PIP_Throw', timeFraction: 0.4, throwSeconds: T, mode: 'hip', hud: false, robots: false, viewmodel: await vmInfo(),
      note: 'frag can: no viewmodel of its own; the support hand throws it over the gun in hand (<GUN>_Throw clip, can visible 16%..52%). Live frame at 40% of the throw.' });
    await pg.evaluate(() => { __step(420, false, true); });   // the can lands and bursts off camera before the strips
  }

  // ---- motion strips (each frame is also kept under strips/ for a closer look) ----
  const tmp = path.join(S.outDir, 'strip-frames'); if (STRIPS.length) fs.mkdirSync(tmp, { recursive: true });
  const CROP = { x: Math.round(VW * 0.28), y: Math.round(VH * 0.12), width: Math.round(VW * 0.72), height: Math.round(VH * 0.88) };
  const frame = async (tag, i) => { const f = path.join(tmp, tag + '-' + i + '.png'); await pg.screenshot({ path: f, clip: CROP, timeout: 300000 }); return f; };
  for (const tag of STRIPS) {
    const [id, kind] = tag.split('-'); const files = [], labels = [], frames = []; let meta = {};
    if (kind === 'fire') {
      await liveEquip(id, 'gray', 11); await pull(false); let at = 1;
      for (const f of [1, 2, 3, 5, 8, 12]) { if (f > at) { await step(f - at); at = f; } files.push(await frame(tag, f)); labels.push('frame ' + f + ' (' + (f / 60).toFixed(3) + ' s)'); frames.push(Object.assign({ frame: f }, await vmInfo())); }
      meta = { action: 'Fire', frames60: [1, 2, 3, 5, 8, 12], note: 'live: single shot, frames counted from the trigger frame at 60 fps' };
    } else if (kind === 'reload') {
      await liveEquip(id, 'gray', 11);
      const T = await pg.evaluate(() => { const G = IB.Game, W = IB.Weapons, s = G.ws, g = W.current(s); g.mag = Math.max(0, W.magSize(s, g.def) - (g.def.reloadPerShell ? 1 : 99)); if (g.mag < 0) g.mag = 0; IB.Input.reloadPressed = true; __step(1); return s.reloadT; });
      const n = Math.round(T * 60); let at = 1;
      for (const fr of [0.08, 0.25, 0.42, 0.58, 0.75, 0.92]) { const f = Math.max(1, Math.round(fr * n)); if (f > at) { await step(f - at); at = f; } files.push(await frame(tag, Math.round(fr * 100))); labels.push(Math.round(fr * 100) + '% (' + (f / 60).toFixed(2) + ' s)'); frames.push(Object.assign({ fraction: fr, frame: f }, await vmInfo())); }
      meta = { action: 'Reload', reloadSeconds: T, fractions: [0.08, 0.25, 0.42, 0.58, 0.75, 0.92], note: 'live: R pressed on frame 0 with an empty (or one-short, for shell-fed guns) magazine; fractions of the reload time' };
    } else if (kind === 'swap') {
      await liveEquip(id, 'gray', 11);
      await pg.evaluate(() => { const G = IB.Game, W = IB.Weapons; W.equip(G.ws, 'pip', false); });   // holster rivet (0.2 s) then draw pip (0.3 s)
      let at = 0;
      for (const f of [3, 9, 13, 18, 24, 34]) { await step(f - at); at = f; files.push(await frame(tag, f)); labels.push('frame ' + f + ' (' + (f / 60).toFixed(2) + ' s)'); frames.push(Object.assign({ frame: f }, await vmInfo())); }
      meta = { action: 'Holster+Draw', to: 'pip', frames60: [3, 9, 13, 18, 24, 34], note: 'live: swap rivet -> pip (holster 0.2 s, then draw 0.3 s)' };
    } else if (kind === 'sprint') {
      for (const fr of [0, 0.17, 0.33, 0.5, 0.67, 0.83]) { await setFrozen(id, 'Sprint', fr, { sprint: 1 }); files.push(await frame(tag, Math.round(fr * 100))); labels.push('Sprint clip ' + Math.round(fr * 100) + '%'); frames.push(Object.assign({ fraction: fr }, await vmInfo())); }
      meta = { action: 'Sprint', fractions: [0, 0.17, 0.33, 0.5, 0.67, 0.83], note: 'frozen: Sprint loop sampled over one cycle (in game the loop is phased by distance run: 2 steps per loop), sprint blend 1, bob phase 0' };
    } else if (kind === 'strike') {
      for (const fr of [0.05, 0.2, 0.35, 0.5, 0.65, 0.8]) { await setFrozen(id, 'Strike', fr, {}); files.push(await frame(tag, Math.round(fr * 100))); labels.push('Strike clip ' + Math.round(fr * 100) + '%'); frames.push(Object.assign({ fraction: fr }, await vmInfo())); }
      meta = { action: 'Strike', fractions: [0.05, 0.2, 0.35, 0.5, 0.65, 0.8], note: 'frozen: swing clip sampled; the procedural drop-out over the tail of a swing (VM_TUNE.meleeOut) is NOT applied in frozen frames' };
    } else if (kind === 'throw') {
      await liveEquip(id, 'gray', 11);
      const T = await pg.evaluate(() => { const G = IB.Game, W = IB.Weapons; G.grenades = 3; W.throwStart(G.ws); return G.ws.throwing.dur; });
      const n = Math.round(T * 60); let at = 0;
      for (const fr of [0.1, 0.25, 0.4, 0.5, 0.65, 0.9]) { const f = Math.max(1, Math.round(fr * n)); await step(f - at); at = f; files.push(await frame(tag, Math.round(fr * 100))); labels.push(Math.round(fr * 100) + '% (' + (f / 60).toFixed(2) + ' s)'); frames.push(Object.assign({ fraction: fr, frame: f }, await vmInfo())); }
      meta = { action: 'Throw', throwSeconds: T, fractions: [0.1, 0.25, 0.4, 0.5, 0.65, 0.9], note: 'live: frag can throw (G). The can shows from 16% and leaves the hand at 52% of the clip' };
    } else if (kind === 'ads') {
      await liveEquip(id, 'gray', 11);
      await pg.evaluate(() => { IB.Input.aim = true; }); let at = 0;
      for (const f of [2, 4, 7, 10, 14, 20]) { await step(f - at); at = f; files.push(await frame(tag, f)); labels.push('frame ' + f + ' (' + (f / 60).toFixed(2) + ' s)'); frames.push(Object.assign({ frame: f }, await vmInfo())); }
      await pg.evaluate(() => { IB.Input.aim = false; __step(30); });
      meta = { action: 'ADS in', frames60: [2, 4, 7, 10, 14, 20], note: 'live: aim held from frame 0 (rifle adsIn 0.22 s); the world camera zooms with it (fovMul)' };
    }
    strip(files, path.join(S.outDir, 'strip-' + tag + '.jpg'), labels, 330);
    const st = await S.readState(pg);
    S.record('strip-' + tag + '.jpg', Object.assign({ kind: 'strip', weapon: id, viewport: [VW, VH], cropPx: CROP, url: pg.refUrl, plan: st.plan, camera: st.camera, vmCamera: st.vmCamera, player: st.player, hud: false, robots: false, frames }, meta));
    S.log('strip', tag);
  }
  if (STRIPS.length) fs.rmSync(tmp, { recursive: true, force: true });
  if (pg.logs.length) console.log('page errors:', pg.logs.join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
