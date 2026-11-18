// Inkbolt reference shots: MAPS. For each plan: four fixed camera spots with HUD + viewmodel hidden and no enemies, and
// one frame with everything on (level start, HUD, viewmodel, the first wave on the field).
//   node tools/ref/maps.js <outdir> [plan ...]        default plans: mountains greybox roboticslab
//     mountains    level 1 "Pine Ridge" (snowy mountain map; the default map of a new game and of the viewmodel shots)
//     greybox      "Toy Town" (themeId toytown: zones toytown_lot + toytown_yard)
//     roboticslab  map 67 "Robotics Research Lab" (one of the maps 46+)
// Env: ONLY=allon (just the everything-on frame)   SPOTS=<file.json>  { "<plan>": [{ "name": "a", "zone": 0, "x": 20, "z": 30, "yaw": 0, "pitch": 0, "eye": 1.55 }] }
//      (x / z in zone-local metres like Inkbolt's map-shots.js; or "wx" / "wz" world metres) replaces the automatic spots.
// Automatic spots (same recipe as Inkbolt's look-shots.js): z0-long (zone 0 entry looking at the zone centre), z0-back
// (centre looking back at the entry), z0-open (the quarter point + heading with the longest clear view), z1-long (zone 1 entry looking at its centre).
// The exact world camera of every shot is written to the manifest; reproduce from those numbers, not from the recipe.
const fs = require('fs');
const { session, takeOverLoop } = require('./lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node maps.js <outdir> [plan ...]'); process.exit(2); }
const PLANS = process.argv.length > 3 ? process.argv.slice(3) : ['mountains', 'greybox', 'roboticslab'];
const SPOTS = process.env.SPOTS ? JSON.parse(fs.readFileSync(process.env.SPOTS, 'utf8')) : {};

(async () => {
  const S = await session(OUT, { category: 'maps', script: 'maps.js', env: {} });
  for (const plan of PLANS) {
    let pg;
    try {
      pg = await S.open({ plan });
      await pg.waitForTimeout(3000);
      const info = await pg.evaluate(() => {
        const G = IB.Game, AI = IB.AI, R = IB.Render;
        window.__seed = (a) => { Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
        __seed(4);
        const th = IB.THEME_DEFS && IB.THEME_DEFS[G.plan.themeId], env = (th && th.env) || {}, f = R.scene.fog;
        return { planName: G.plan.name, level: G.plan.level, themeId: G.plan.themeId, zones: G.level.zones.map(z => ({ map: z.plan && z.plan.map, ox: z.ox, oz: z.oz, w: z.w, h: z.h, entry: [z.entry.x, z.entry.z] })),
          spawn: { pos: [G.player.x, G.player.y, G.player.z], yaw: G.player.yaw },
          env: { fogColor: '#' + f.color.getHexString(), fogNear: f.near, fogFar: f.far, clear: env.clear || null, sky: env.sky || null, sun: env.sun || [0.42, 0.82, 0.38], sunColor: env.sunColor || '#FFFFFF', cameraFar: R.camera.far, ceiling: env.ceiling || null },
          look: IB.Look && IB.Look.cur ? JSON.parse(JSON.stringify(IB.Look.cur)) : null,
          post: (function () { const P = IB.Post, o = { on: !!(P && P.on), mode: P && P.mode, bloomAmt: P && P.bloomAmt }; try { const u = P.M.comp.uniforms; ['uExpo', 'uBloom', 'uSat', 'uCon', 'uVig', 'uGrain'].forEach(k => { o[k] = +u[k].value.toFixed(4); }); o.uLo = u.uLo.value.toArray().map(v => +v.toFixed(4)); o.uHi = u.uHi.value.toArray().map(v => +v.toFixed(4)); } catch (e) { o.err = String(e.message); } return o; })(),
          lookUniforms: (function () { const o = {}; try { const U = IB.Look.U; Object.keys(U).forEach(k => { const v = U[k].value; if (typeof v === 'number') o[k] = +v.toFixed(4); else if (v && v.toArray && v.toArray().length <= 4) o[k] = v.toArray().map(x => +x.toFixed(4)); }); } catch (e) { o.err = String(e.message); } return o; })() };
      });
      S.log(plan, JSON.stringify(info).slice(0, 400));
      await takeOverLoop(pg);
      const common = { mapInfo: info };

      // ---- everything on: the level start with the first wave on the field ----
      const on = await pg.evaluate(() => {
        const G = IB.Game, p = G.player; p.protect = 1e9; p.health = p.maxHp;
        G.run.started = true; G.run.introT = 0;
        __TEST__.forceWaves();
        // run until the fight has reached the player: a robot within 5 m (or 15 s)
        const sx = p.x, sz = p.z; let n = 0;
        const nearest = () => IB.AI.robots.filter(r => r.on && r.state !== 'spawn').reduce((m, r) => Math.min(m, Math.hypot(r.x - p.x, r.z - p.z)), 1e9);
        while (n < 900 && !(n > 120 && nearest() < 5)) { p.health = p.maxHp; p.x = sx; p.z = sz; __step(1, false, true); n++; }
        // face the nearest robot so the frame shows a fight
        const rs = IB.AI.robots.filter(r => r.on); let yaw = p.yaw;
        if (rs.length) { rs.sort((a, b) => Math.hypot(a.x - p.x, a.z - p.z) - Math.hypot(b.x - p.x, b.z - p.z)); const w = G.level.world, seen = rs.filter(r => w.los(p.x, 1.55, p.z, r.x, r.y + 0.6, r.z)), r = seen[0] || rs[0]; yaw = Math.atan2(-(r.x - p.x), -(r.z - p.z)); }
        p.yaw = yaw; p.pitch = 0; p.vx = p.vz = 0;
        __step(3);
        return { frames: n, robots: rs.map(r => ({ enemy: r.type, state: r.state, pos: [+r.x.toFixed(2), +r.y.toFixed(2), +r.z.toFixed(2)] })) };
      });
      await S.shot(pg, plan + '-all-on', Object.assign({ kind: 'everything on', hud: true, viewmodelShown: true, robots: on.robots, framesAfterWaveStart: on.frames,
        note: 'level start + ' + (on.frames / 60).toFixed(1) + ' s standing at the spawn point: first wave has reached the player, who is turned to face the nearest robot in sight; HUD and viewmodel on (starting pistol)' }, common));

      if (process.env.ONLY === 'allon') { await pg.context().close(); pg = null; continue; }
      // ---- clean spots ----
      await pg.evaluate(() => {
        const G = IB.Game, AI = IB.AI;
        AI.spawn = function () { return null; }; AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); if (AI.clear) AI.clear(); if (IB.Projectiles.clear) IB.Projectiles.clear();
        G.level.zones.forEach(z => { if (z.queue) z.queue.length = 0; z.plan = Object.assign({}, z.plan, { waves: [[]] }); z.wave = 0; });
        G.run.started = false; G.run.introT = 1e9;
        ['hud', 'touch', 'menuBtn', 'pauseBtn'].forEach(id => { const el = document.getElementById(id); if (el) el.style.visibility = 'hidden'; });
        G.ws.hidden = true; if (IB.Render.vmScene) IB.Render.vmScene.visible = false;   // no viewmodel
        __step(90, false, true);   // wreck smoke and corpses gone
      });
      let spots = SPOTS[plan];
      if (!spots) spots = await pg.evaluate(() => {
        const G = IB.Game, Z = IB.Zones, out = [], yawTo = (dx, dz) => Math.atan2(-dx, -dz);
        const recipe = [['z0', 0, 'long'], ['z0', 0, 'back'], ['z0', 0, 'open'], ['z1', 1, 'long']];
        for (const [tag, zi0, kind0] of recipe) {
          let kind = kind0, zi = zi0; if (zi >= G.level.zones.length) { zi = 0; kind = 'mid'; }
          const z = G.level.zones[zi], open = (x, zz) => Z.isOpen(z, x, zz);
          const roomy = (x, zz) => open(x, zz) && open(x + 0.6, zz) && open(x - 0.6, zz) && open(x, zz + 0.6) && open(x, zz - 0.6);
          const near = (tx, tz) => { for (let r = 0; r < 18; r++) for (let a = 0; a < 16; a++) { const x = tx + Math.cos(a / 16 * 6.283) * r, zz = tz + Math.sin(a / 16 * 6.283) * r; if (roomy(x, zz)) return [x, zz]; } return [tx, tz]; };
          const m = near(z.ox + z.w / 2, z.oz + z.h / 2), e = z.entry, s = { name: tag + '-' + kind, zone: zi, pitch: -0.04 };
          if (kind === 'long') { const p = near(e.x, e.z); s.wx = p[0]; s.wz = p[1]; s.yaw = yawTo(m[0] - p[0], m[1] - p[1]); }
          else if (kind === 'mid') { s.wx = m[0]; s.wz = m[1]; s.yaw = 0.7; }
          else if (kind === 'back') { s.wx = m[0]; s.wz = m[1]; s.yaw = yawTo(e.x - m[0], e.z - m[1]); }
          else if (kind === 'open') {
            // the quarter point + heading with the longest clear line of sight at eye height (never a face full of tree)
            const w = G.level.world; let best = null;
            for (const [fx, fz] of [[0.25, 0.3], [0.75, 0.3], [0.25, 0.72], [0.75, 0.72]]) {
              const q = near(z.ox + z.w * fx, z.oz + z.h * fz);
              for (let k = 0; k < 16; k++) {
                const yaw = k / 16 * Math.PI * 2 - Math.PI; let d = 60;
                for (const off of [-0.25, 0, 0.25]) { const dx = -Math.sin(yaw + off), dz = -Math.cos(yaw + off), h = w.ray(q[0], 1.5, q[1], dx, 0, dz, 60); d = Math.min(d, h ? h.t : 60); }
                if (!best || d > best.d + 0.01) best = { d, x: q[0], z: q[1], yaw };
              }
            }
            s.wx = best.x; s.wz = best.z; s.yaw = +best.yaw.toFixed(4); s.clearLine = +best.d.toFixed(1);
          }
          out.push(s);
        }
        return out;
      });
      let cur = -1;
      for (const s of spots) {
        if ((s.zone || 0) !== cur) {
          cur = s.zone || 0;
          await pg.evaluate(i => { __TEST__.teleport(i); __step(30, false, true); if (IB.LightGrid && IB.LightGrid.ready && IB.LightGrid.bakeZoneNow) IB.LightGrid.bakeZoneNow(i); }, cur);
        }
        const placed = await pg.evaluate((a) => {
          const G = IB.Game, p = G.player, z = G.level.zones[a.zone || 0];
          const put = () => {
            p.protect = 1e9; G.trauma = 0; G.shake = 0;
            IB.Zones.setVisible(G.level, a.zone || 0);
            const x = a.wx !== undefined ? a.wx : z.ox + a.x, zw = a.wz !== undefined ? a.wz : z.oz + a.z;
            p.x = x; p.z = zw; p.vx = p.vz = p.vy = 0; p.yaw = a.yaw || 0; p.pitch = a.pitch || 0;
            p.y = a.y !== undefined ? a.y : (IB.Zones.floorY ? (IB.Zones.floorY(x, zw, 1.2) || 0) : 0);
            if (!IB.Player._eye0) IB.Player._eye0 = IB.Player.eyeY;
            IB.Player.eyeY = a.eye ? () => a.eye : IB.Player._eye0;
          };
          put(); __step(40, false, true); put(); __step(3);
          return { feetY: p.y };
        }, s);
        await pg.waitForTimeout(300);
        await S.shot(pg, plan + '-' + s.name, Object.assign({ kind: 'clean spot', spot: s.name, hud: false, viewmodelShown: false, robots: false, feetY: placed.feetY }, common));
      }
      if (pg.logs.length) console.log(plan, 'page errors:', pg.logs.slice(0, 6).join(' | '));
    } catch (e) { console.log(plan, 'FAIL', e.message.slice(0, 300)); }
    if (pg) await pg.context().close();
  }
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
