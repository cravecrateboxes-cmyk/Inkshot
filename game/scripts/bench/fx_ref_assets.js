// Dumps the canvas-drawn effect textures, the code-built effect geometry and a few runtime tables from the running
// Inkbolt page, so the Godot port uses the very same pixels and vertices (game/assets/textures/fx, game/data/fx).
//   node game/scripts/bench/fx_ref_assets.js <outdir>      (PLAN env: plan id, default greybox)
const path = require('path'), fs = require('fs');
const { session } = require('/home/user/inkshot/tools/ref/lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node fx_ref_assets.js <outdir>'); process.exit(2); }
(async () => {
  const S = await session(OUT, { category: 'fx', script: 'fx_ref_assets.js' });
  const pg = await S.open({ plan: process.env.PLAN || 'greybox' });
  await pg.waitForTimeout(1500);
  const dump = await pg.evaluate(() => {
    const B = IB.Boom, FX = IB.FX, D = IB.Drops, WD = IB.WeaponDrops, R = IB.Render;
    const png = (cv) => cv.toDataURL('image/png');
    const tex = {};
    tex.fx_atlas = png(FX.atlas.image);
    tex.boom_cards = png(B.cardMesh.material.uniforms.map.value.image);
    tex.boom_words = png(B.wordTex.image);
    if (D && D.pool && D.pool[0]) { const d = D.pool[0]; tex.drop_wisp = png(D.wispTex.image); tex.drop_fade = png(d.beamMat.alphaMap.image); tex.drop_disc = png(d.discMat.map.image); }
    if (WD && WD.tex) { tex.wd_shaft = png(WD.tex.shaft.image); tex.wd_spark = png(WD.tex.spark.image); }
    B.Screen.spr.forEach((cv, i) => { tex['scr_splat' + i] = png(cv); });
    const geo = (g) => { const o = { attrs: {}, index: g.index ? Array.from(g.index.array) : null }; for (const k in g.attributes) { const a = g.attributes[k]; if (a.isInstancedBufferAttribute) continue; o.attrs[k] = { size: a.itemSize, data: Array.from(a.array).map(v => Math.round(v * 1e6) / 1e6) }; } return o; };
    const kids = B.scene.children, i0 = kids.indexOf(B.puffMesh);
    const geos = { puff: geo(B.puffMesh.geometry), gear: geo(kids[i0 + 1].geometry), bolt: geo(kids[i0 + 2].geometry), plate: geo(kids[i0 + 3].geometry), spring: geo(kids[i0 + 4].geometry), casing: geo(B.caseMesh.geometry), canister: geo(B.canMesh.geometry) };
    const binNames = []; for (let k = i0 + 1; k < kids.length && kids[k] !== B.canMesh; k++) binNames.push(kids[k].isInstancedMesh ? kids[k].count + ':' + kids[k].instanceMatrix.count : '?');
    const parts = {}; Object.keys(B.FLAV).forEach(k => { const f = B.FLAV[k]; parts[k] = { parts: f.parts, bins: f.binList ? f.binList.map(b => b.name) : null }; });
    const tables = { VIS: IB.AI.VIS, LOOT: { maxWorld: IB.LOOT.maxWorld, pickupRadius: IB.LOOT.pickupRadius, armTime: IB.LOOT.armTime, dropChance: IB.LOOT.dropChance, rarity: IB.LOOT.rarityById },
      feel: ['gray', 'green', 'blue', 'purple', 'orange'].map(t => IB.GunSkins.feel(t)), parts, binNames, words: B.WORDS,
      pixelRatio: R.pixelRatio, tier: R.tier, post: IB.Post ? { on: IB.Post.on, w: IB.Post.w, h: IB.Post.h, mode: IB.Post.mode } : null,
      gearMatOutMax: IB.Assets.mat.gear && IB.Assets.mat.gear.userData.outMax ? IB.Assets.mat.gear.userData.outMax.value : null,
      gearGlow: IB.Gear && IB.Gear.glowMat ? { color: IB.Gear.glowMat.color.getHex(), type: IB.Gear.glowMat.type } : null,
      css: (() => { const out = {}; ['hit', 'core', 'crit', 'shock', 'acid'].forEach(k => { const el = document.createElement('b'); el.className = 'dmgn ' + k; el.textContent = k === 'crit' ? 'CRIT 128!' : '128'; document.getElementById('dmgNums') ? document.getElementById('dmgNums').appendChild(el) : (document.getElementById('hud') || document.body).appendChild(el); const cs = getComputedStyle(el); out[k] = { fontSize: cs.fontSize, fontFamily: cs.fontFamily, fontStretch: cs.fontStretch, fontWeight: cs.fontWeight, letterSpacing: cs.letterSpacing, color: cs.color, w: el.offsetWidth, h: el.offsetHeight, lineHeight: cs.lineHeight }; el.remove(); }); return out; })() };
    return { tex, geos, tables };
  });
  fs.mkdirSync(path.join(OUT, 'tex'), { recursive: true });
  for (const k in dump.tex) fs.writeFileSync(path.join(OUT, 'tex', k + '.png'), Buffer.from(dump.tex[k].split(',')[1], 'base64'));
  fs.writeFileSync(path.join(OUT, 'fx_geo.json'), JSON.stringify(dump.geos));
  fs.writeFileSync(path.join(OUT, 'fx_tables.json'), JSON.stringify(dump.tables, null, 1));
  S.log('dumped', Object.keys(dump.tex).join(' '));
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 8).join(' | '));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
