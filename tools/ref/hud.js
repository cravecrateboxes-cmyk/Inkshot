// Inkbolt reference shots: HUD in play (combat HUD, hurt + reload + pickup, enemy health bars, damage numbers, loot
// pickup card, weapon drop prompt, sniper scope). 1280x720, "mountains" map, viewmodel ON.
//   node tools/ref/hud.js <outdir>
// Env: ONLY=clean,fight,hurt,bars,dmgnums,loot,scope (default all)   PLAN (default mountains)
// The frame loop is stepped by hand (exactly 1/60 s per frame), so game-time driven HUD parts land on a known moment.
// CSS animations run on real time: where a shot needs one mid-flight (hit marker, damage flash, pop-in of a damage
// number) the page's animations are paused at a fixed time first (manifest: cssAnimationsPausedAtMs).
// Staging follows Inkbolt's own tests/e2e/hud-shots.js (robots lined up in front of the player, AI frozen, fixed HUD data).
const { session, takeOverLoop } = require('./lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node hud.js <outdir>'); process.exit(2); }
const PLAN = process.env.PLAN || 'mountains';
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const want = k => !ONLY || ONLY.includes(k);
const DEF_SPOTS = [[-1.6, 5, 'crawler', 0.55], [1.4, 8, 'gunner', 0.3], [-3.5, 12, 'bomber', 1], [3.2, 15, 'drone', 0.7], [0.2, 21, 'gunner', 0.45], [-6, 26, 'crawler', 0.8]];
const BAR_SPOTS = [[-1.1, 4.5, 'crawler', 0.35], [1.5, 7, 'gunner', 0.62], [-2.6, 10, 'bomber', 0.2], [2.6, 13, 'drone', 0.8], [0.4, 18, 'gunner', 0.5], [-4.5, 24, 'crawler', 0.9], [4.6, 9, 'crawler', 0.75, true]];

(async () => {
  const S = await session(OUT, { category: 'hud', script: 'hud.js', env: { PLAN } });
  const pg = await S.open({ plan: PLAN });
  await pg.waitForTimeout(2500);
  await pg.evaluate(() => {
    const G = IB.Game, AI = IB.AI;
    window.__seed = (a) => { Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    while (!IB.LightGrid.idle()) IB.LightGrid.work(50);
    // no waves: the scene is staged by hand
    AI.robots.forEach(r => { if (r.on) { r.on = false; r.state = 'off'; } });
    G.level.zones.forEach(z => { z.queue.length = 0; z.plan = Object.assign({}, z.plan, { waves: [[]] }); z.wave = 0; });
    window.__keys = {}; ['health', 'ammo', 'weapon', 'slots', 'stamina', 'tick', 'score', 'kit', 'gems'].forEach(k => { window.__keys[k] = IB.HUD[k]; });
    window.__aiUpdate = AI.update; window.__pjUpdate = IB.Projectiles.update;
    window.__restore = () => { Object.keys(window.__keys).forEach(k => { IB.HUD[k] = window.__keys[k]; }); if (IB.LootHUD && window.__lhShield) IB.LootHUD.shield = window.__lhShield; };
    window.__lhShield = IB.LootHUD && IB.LootHUD.shield;
    // stage robots in front of the player: [side m, forward m, type, health fraction, rogue]
    window.__arena = (spots) => {
      const p = G.player; __seed(3);
      AI.robots.forEach(r => { if (r.on) { r.on = false; r.state = 'off'; } });
      const fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw), rx = Math.cos(p.yaw), rz = -Math.sin(p.yaw), out = [];
      spots.forEach(([side, fwd, type, frac, rogue]) => {
        const x = p.x + fx * fwd + rx * side, z = p.z + fz * fwd + rz * side;
        const r = AI.spawn(type, x, z, G.zone || 0, p.x, p.z); if (!r) return;
        r.state = 'chase'; r.st = 0; r.y = r.hy || 0; r.yaw = Math.atan2(p.x - x, p.z - z); r.can = null;
        if (frac < 1) r.hp = r.maxHp * Math.min(1, frac + 0.25);
        r._shot = { frac };
        if (rogue && AI.makeRogue) { AI.makeRogue(r, 9); r.state = 'chase'; }
        out.push({ enemy: type, pos: [+x.toFixed(2), +r.y.toFixed(2), +z.toFixed(2)], side, forward: fwd, healthFraction: frac, rogue: !!rogue });
      });
      AI.update = () => {}; IB.Projectiles.update = () => {};
      const zn = G.level.zones[G.zone]; zn.state = 'active'; zn.clearT = -1; G.run.started = true; G.run.introT = 0;
      return out;
    };
    window.__chip = () => { AI.robots.forEach(r => { if (r.on && r._shot && r._shot.frac < 1) r.hp = r.maxHp * r._shot.frac; }); };
    window.__hudData = (o) => {
      const H = IB.HUD, noop = () => {}, hp = o.hp || 64;
      H.health(100, 100); H.health(hp, 100); H.health = noop; H.ammo = noop;
      H.weapon({ id: 'rivet', name: 'AR-22 Rivet', cls: 'rifle', mag: o.mag, magSize: 30, reserve: 150, reloading: !!o.reloading, reloadFrac: o.reloadFrac || 0 });
      if (o.mag !== undefined) H.weapon = noop;
      H.slots([{ slot: 1, cls: 'pistol', name: 'P-12 Warden', on: false }, { slot: 2, cls: 'smg', name: 'KV-9 Buzzsaw', on: false }, { slot: 3, cls: 'rifle', name: 'AR-22 Rivet', on: true }]); H.slots = noop;
      H.stamina(0.55, false); H.stamina = noop;
      H.feed('pistol', 'Crawler', 1, 'P-12 Warden'); H.feed('smg', 'Crawler', 1, 'KV-9 Buzzsaw'); H.feed('rifle', 'Gunner', 2, 'AR-22 Rivet');
      if (o.shield && IB.LootHUD) { IB.LootHUD.shield({ cur: 23, max: 34, charging: false }); IB.LootHUD.shield = noop; }
      if (o.hit) { H.hit('kill'); H.arc(0.9); H.arc(-2.2); H.damageFlash(0.45); }
    };
    window.__pauseCss = (ms) => { let n = 0; document.getAnimations().forEach(a => { try { a.currentTime = ms; a.pause(); n++; } catch (e) { /* not seekable */ } }); return n; };
    window.__playCss = () => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) { /* infinite */ } }); };
  });
  await takeOverLoop(pg);
  const step = (n) => pg.evaluate(n => __step(n), n);
  const base = { viewmodelShown: true, hud: true };

  if (want('clean')) {
    await pg.evaluate(() => { IB.Game.run.started = false; IB.Game.run.introT = 1e9; __step(20); });
    await S.shot(pg, 'hud-clean', Object.assign({ state: 'start of level 1, nothing staged: the HUD exactly as the game fills it (P-12 Warden in hand, full health, radar, zone counter, level badge)' }, base));
  }
  // give the rifle so the viewmodel matches the staged weapon plate
  await pg.evaluate(() => { const G = IB.Game, W = IB.Weapons; ['rivet', 'buzz'].forEach(id => W.give(G.ws, id)); W.equip(G.ws, 'rivet', true); G.ws.state = 'idle'; G.player.pitch = -0.03; __step(30); });   // the run starts with the first staged robots (an empty active zone would be called cleared)

  if (want('fight')) {
    const robots = await pg.evaluate((sp) => { const r = __arena(sp); __step(20); __chip(); __step(14); __hudData({ mag: 22, shield: true, hit: true }); __step(2); return r; }, DEF_SPOTS);
    const paused = await pg.evaluate(() => __pauseCss(90));
    await S.shot(pg, 'hud-fight', Object.assign({ state: 'combat: six robots, kill feed, hit marker (kill), two damage direction arcs, damage flash 0.45, shield 23/34, health 64/100, mag 22/30 reserve 150, stamina 0.55', robots, cssAnimationsPausedAtMs: 90, cssAnimationsPaused: paused,
      hudData: { health: [64, 100], shield: [23, 34], weapon: { id: 'rivet', name: 'AR-22 Rivet', mag: 22, magSize: 30, reserve: 150 }, slots: ['P-12 Warden', 'KV-9 Buzzsaw', 'AR-22 Rivet (on)'], stamina: 0.55, feed: [['pistol', 'Crawler', 1], ['smg', 'Crawler', 1], ['rifle', 'Gunner', 2]], arcs: [0.9, -2.2], damageFlash: 0.45 } }, base));
    await pg.evaluate(() => { __playCss(); __step(50); });
    await S.shot(pg, 'hud-fight-settled', Object.assign({ state: 'the same fight 0.85 s later: transient marks gone (hit marker, flash), bars and plates at rest', robots }, base));
    await pg.evaluate(() => __restore());
  }
  if (want('hurt')) {
    const robots = await pg.evaluate((sp) => { const r = __arena(sp); __step(20); __chip(); __step(14); __hudData({ mag: 0, reloading: true, reloadFrac: 0.6, hp: 22, shield: true }); IB.HUD.pickup('KV-9 Buzzsaw', 'smg'); IB.HUD.stamina = window.__keys.stamina; IB.HUD.stamina(0.3, true); IB.HUD.stamina = () => {}; __step(20); return r; }, DEF_SPOTS);
    await S.shot(pg, 'hud-hurt', Object.assign({ state: 'low health 22/100 (red vignette), empty mag reloading at 60%, weapon pickup toast "KV-9 Buzzsaw", stamina 0.3 while sliding', robots }, base));
    await pg.evaluate(() => __restore());
  }
  if (want('bars')) {
    const robots = await pg.evaluate((sp) => { const r = __arena(sp); __step(20); __chip(); __step(10); __hudData({ mag: 18, shield: true }); __step(6); return r; }, BAR_SPOTS);
    const bars = await pg.evaluate(() => IB.HPBars ? IB.HPBars.stats() : null);
    await S.shot(pg, 'hud-enemy-bars', Object.assign({ state: 'enemy health bars at 4.5 to 24 m, each just hit (the chip segment trails the fill); the last crawler is a rogue ally (teal bar)', robots, hpBars: bars }, base));
    // close on the nearest bars (native pixels)
    await S.shot(pg, 'hud-enemy-bars-crop', Object.assign({ state: 'enemy health bars, crop of the screen centre at native pixels', cropPx: { x: 320, y: 150, width: 640, height: 360 } }, base), { clip: { x: 320, y: 150, width: 640, height: 360 } });
    await pg.evaluate(() => __restore());
  }
  if (want('dmgnums')) {
    const info = await pg.evaluate((sp) => {
      const robots = __arena(sp); __step(20); __chip(); __step(10);
      const AI = IB.AI, FX = IB.FX, on = AI.robots.filter(r => r.on), nums = [];
      const add = (r, dy, amt, kind) => { FX.damageNumber(r.x, r.y + dy, r.z, amt, kind); nums.push({ at: [+r.x.toFixed(2), +(r.y + dy).toFixed(2), +r.z.toFixed(2)], amount: amt, kind }); };
      if (on[0]) add(on[0], 0.9, 18, 'hit');
      if (on[1]) add(on[1], 1.3, 46, 'core');
      if (on[2]) add(on[2], 1.2, 132, 'crit');
      if (on[3]) add(on[3], 0.3, 7, 'shock');
      if (on[4]) add(on[4], 1.3, 5, 'acid');
      if (on[6]) add(on[6], 0.9, 24, 'hit');
      __step(9);
      return { robots, nums };
    }, BAR_SPOTS);
    const paused = await pg.evaluate(() => __pauseCss(150));
    await S.shot(pg, 'hud-damage-numbers', Object.assign({ state: 'damage numbers 0.15 s after the hits: hit 18, core 46, CRIT 132, shock 7, acid 5 (IB.FX.damageNumber, kinds hit/core/crit/shock/acid)', robots: info.robots, numbers: info.nums, framesAfterHit: 9, cssAnimationsPausedAtMs: 150, cssAnimationsPaused: paused }, base));
    await S.shot(pg, 'hud-damage-numbers-crop', Object.assign({ state: 'damage numbers, crop at native pixels', cropPx: { x: 256, y: 120, width: 768, height: 432 } }, base), { clip: { x: 256, y: 120, width: 768, height: 432 } });
    await pg.evaluate(() => { __playCss(); __step(24); });
    await S.shot(pg, 'hud-damage-numbers-late', Object.assign({ state: 'the same numbers 0.55 s after the hits (risen, fading)', framesAfterHit: 33 }, base));
    await pg.evaluate(() => { __step(60); __restore(); });
  }
  if (want('loot')) {
    // a legendary extended mag dropped 2.2 m ahead (beam + glow), then walked onto: the pickup card
    const drop = await pg.evaluate(() => {
      const G = IB.Game, AI = IB.AI; G.run.started = false; G.run.introT = 1e9; AI.robots.forEach(r => { if (r.on) { r.on = false; r.state = 'off'; } });
      G.player.yaw = 0.9; G.player.pitch = -0.25; __seed(9);   // turned to open snow (straight ahead of the spawn stands a weapon crate)
      if (IB.Drops && IB.Drops.clear) IB.Drops.clear();
      const it = __TEST__.forceDrop('mag', 'legendary', 2.2, 12);
      const it2 = __TEST__.forceDrop('shield', 'rare', 4.5, 12);
      __step(50);
      return { a: it && { type: it.type, rarity: it.rarity, name: it.name }, b: it2 && { type: it2.type, rarity: it2.rarity, name: it2.name }, drops: __TEST__.drops() };
    });
    await S.shot(pg, 'loot-drop-world', Object.assign({ state: 'loot on the ground: legendary extended mag 2.2 m ahead, rare shield cell 4.5 m ahead (drop pod, rarity beam + floor glow; the card top right is the peek card of the one looked at), yaw 0.9, looking down 0.25 rad', drop }, base));
    const card = await pg.evaluate(() => {
      const G = IB.Game, p = G.player; let n = 0, shown = false;
      __TEST__.forceDrop('mag', 'legendary', 0.4, 12);
      while (n < 240 && !shown) { __step(1, false, true); n++; const c = document.getElementById('lootCard'); shown = !!(c && !c.hidden); }
      IB.LootHUD.tick = () => {};
      __step(2);
      const c = document.getElementById('lootCard'), r = c ? c.getBoundingClientRect() : null;
      return { shown, frames: n, rect: r ? { x: Math.max(0, Math.floor(r.left - 8)), y: Math.max(0, Math.floor(r.top - 8)), width: Math.ceil(r.width + 16), height: Math.ceil(r.height + 16) } : null, text: c ? c.innerText.replace(/\s+/g, ' ').slice(0, 300) : '' };
    });
    await pg.waitForTimeout(600);
    await S.shot(pg, 'loot-pickup-card', Object.assign({ state: 'loot pickup HUD: the card shown when an item is picked up (legendary extended mag)', card }, base));
    if (card.rect && card.rect.width > 40) await S.shot(pg, 'loot-pickup-card-crop', Object.assign({ state: 'loot pickup card, crop at native pixels', cropPx: card.rect }, base), { clip: { x: card.rect.x, y: card.rect.y, width: Math.min(card.rect.width, 1280 - card.rect.x), height: Math.min(card.rect.height, 720 - card.rect.y) } });
    // gun drops: one per rarity tier in a row (tier beam + floor glow + motes), the nearest in E reach (use prompt + card)
    const wd = await pg.evaluate(() => {
      const G = IB.Game, p = G.player, WD = IB.WeaponDrops; __seed(21);
      if (IB.Drops && IB.Drops.clear) IB.Drops.clear();
      document.getElementById('lootCard') && (document.getElementById('lootCard').hidden = true);
      p.pitch = -0.18;
      const fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw), rx = Math.cos(p.yaw), rz = -Math.sin(p.yaw), out = [];
      [['rivet', 'orange', 0, 2.0], ['buzz', 'gray', -2.4, 4.2], ['whisk', 'green', -1.2, 5.0], ['hornet', 'blue', 1.2, 5.0], ['scrapper', 'purple', 2.4, 4.2]].forEach(([id, tier, side, fwd]) => {
        const x = p.x + fx * fwd + rx * side, z = p.z + fz * fwd + rz * side;
        WD.layDown({ id, tier, level: 1, roll: null }, x, z, p.y); out.push({ weapon: id, tier, pos: [+x.toFixed(2), 0, +z.toFixed(2)] });
      });
      __step(70);
      const u = document.getElementById('usePrompt');
      return { drops: out, live: WD.live(), prompt: u && !u.hidden ? u.innerText.replace(/\s+/g, ' ') : null };
    });
    await pg.waitForTimeout(400);
    await S.shot(pg, 'weapon-drops-tiers', Object.assign({ state: 'gun drops of every tier on the snow (orange rivet 2 m ahead in E reach: use prompt + compare card; gray, green, blue, purple behind)', drop: wd }, base));
    await pg.evaluate(() => { IB.WeaponDrops.clear(); __step(4, false, true); });
    await pg.evaluate(() => { IB.Game.player.pitch = -0.03; });
  }
  if (want('scope')) {
    await pg.evaluate(() => { const G = IB.Game, W = IB.Weapons; G.run.started = false; G.run.introT = 1e9; IB.AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); W.give(G.ws, 'needle'); W.equip(G.ws, 'needle', true); G.ws.state = 'idle'; G.player.pitch = 0; IB.Input.aim = true; __step(40); });
    await pg.waitForTimeout(500);
    await S.shot(pg, 'hud-sniper-scope', Object.assign({ state: 'SR-160 Needle aimed: scope overlay, world camera zoomed (fovMul = 1/scopeZoom)' }, base));
    await pg.evaluate(() => { IB.Input.aim = false; __step(30); });
  }
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 8).join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
