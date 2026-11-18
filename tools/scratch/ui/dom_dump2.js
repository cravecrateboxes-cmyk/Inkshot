// DOM + PNG dump of every Inkbolt UI screen (ground truth for the Godot UI port). node dom_dump.js <outdir>
const path = require('path'), fs = require('fs');
const { session, takeOverLoop } = require('/home/user/inkshot/tools/ref/lib.js');
const OUT = process.argv[2];
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const want = k => !ONLY || ONLY.includes(k);
const DUMP = () => {
  const P = ['color', 'backgroundColor', 'backgroundImage', 'backgroundSize', 'backgroundPosition', 'backgroundRepeat', 'fontFamily', 'fontSize', 'fontWeight', 'fontStyle', 'letterSpacing', 'lineHeight', 'textTransform', 'textAlign',
    'borderTopWidth', 'borderRightWidth', 'borderBottomWidth', 'borderLeftWidth', 'borderTopColor', 'borderRightColor', 'borderBottomColor', 'borderLeftColor', 'borderTopStyle', 'borderRadius', 'boxShadow', 'textShadow', 'opacity', 'clipPath', 'filter', 'webkitTextStrokeWidth', 'webkitTextStrokeColor',
    'paintOrder', 'paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft', 'display', 'position', 'overflowX', 'overflowY', 'zIndex', 'mixBlendMode', 'backdropFilter', 'outlineStyle', 'outlineWidth', 'outlineColor', 'outlineOffset', 'maskImage', 'webkitMaskImage', 'animationName', 'objectFit', 'objectPosition', 'whiteSpace', 'textOverflow', 'flexDirection', 'justifyContent', 'alignItems', 'gap', 'verticalAlign', 'isolation', 'fontStretch', 'fontVariantNumeric', 'fontFeatureSettings', 'fontVariationSettings', 'backgroundClip', 'backgroundOrigin', 'borderRightStyle', 'textDecorationLine', 'wordSpacing', 'textIndent'];
  const DEF = { backgroundColor: 'rgba(0, 0, 0, 0)', backgroundImage: 'none', fontStyle: 'normal', letterSpacing: 'normal', textTransform: 'none', borderTopWidth: '0px', borderRightWidth: '0px', borderBottomWidth: '0px', borderLeftWidth: '0px', borderTopStyle: 'none', borderRadius: '0px', boxShadow: 'none', textShadow: 'none', opacity: '1', clipPath: 'none', filter: 'none', webkitTextStrokeWidth: '0px', paintOrder: 'normal', paddingTop: '0px', paddingRight: '0px', paddingBottom: '0px', paddingLeft: '0px', overflowX: 'visible', overflowY: 'visible', zIndex: 'auto', mixBlendMode: 'normal', backdropFilter: 'none', outlineStyle: 'none', outlineWidth: '0px', maskImage: 'none', webkitMaskImage: 'none', animationName: 'none', objectFit: 'fill', objectPosition: '50% 50%', whiteSpace: 'normal', textOverflow: 'clip', backgroundSize: 'auto', backgroundPosition: '0% 0%', backgroundRepeat: 'repeat', position: 'static', flexDirection: 'row', justifyContent: 'normal', alignItems: 'normal', gap: 'normal', verticalAlign: 'baseline', isolation: 'auto', fontStretch: '100%', fontVariantNumeric: 'normal', fontFeatureSettings: 'normal', fontVariationSettings: 'normal', backgroundClip: 'border-box', backgroundOrigin: 'padding-box', borderRightStyle: 'none', textDecorationLine: 'none', wordSpacing: '0px', textIndent: '0px' };
  window.__imgs = window.__imgs || {};
  const keepUrl = (v) => v.replace(/url\("data:image\/png;base64,[^"]+"\)/g, (m) => { let h = 0; for (let i = 0; i < m.length; i += 37) h = (h * 31 + m.charCodeAt(i)) | 0; const k = 'png' + (h >>> 0).toString(36); window.__imgs[k] = m.slice(5, -2); return 'url("@' + k + '")'; });
  const sty = (cs, pseudo) => { const o = {}; P.forEach(p => { let v = cs[p]; if (v == null || v === '' || DEF[p] === v) return; if (p === 'outlineWidth' && cs.outlineStyle === 'none') return; if (typeof v === 'string' && v.indexOf('data:image/png') >= 0) v = keepUrl(v); o[p] = v; }); if (pseudo) { ['content', 'left', 'top', 'right', 'bottom', 'width', 'height', 'flexGrow', 'marginLeft', 'marginRight', 'marginTop'].forEach(p => { o[p] = cs[p]; }); } return o; };
  const all = [...document.querySelectorAll('body *')].filter(e => e.tagName !== 'SCRIPT' && e.tagName !== 'STYLE');
  // phase A: as shown (transforms on)
  const A = new Map();
  all.forEach(el => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); const a = { r: [+r.left.toFixed(2), +r.top.toFixed(2), +r.width.toFixed(2), +r.height.toFixed(2)], tf: cs.transform, to: cs.transformOrigin, persp: cs.perspective, po: cs.perspectiveOrigin };
    ['::before', '::after'].forEach(ps => { const pc = getComputedStyle(el, ps); if (pc.content && pc.content !== 'none' && pc.transform !== 'none') a[ps] = [pc.transform, pc.transformOrigin]; });
    A.set(el, a); });
  // phase B: every transform off: pure layout boxes
  const st = document.createElement('style'); st.textContent = '*, *::before, *::after { transform: none !important; }'; document.head.appendChild(st);
  const out = [];
  const svgInline = (el) => {   // serialise with the CSS-computed paint inlined
    const c = el.cloneNode(true), src = [el, ...el.querySelectorAll('*')], dst = [c, ...c.querySelectorAll('*')];
    src.forEach((s, i) => { const cs = getComputedStyle(s), d = dst[i]; if (i === 0) { d.setAttribute('color', cs.color); d.removeAttribute('class'); d.removeAttribute('style'); return; }
      ['fill', 'stroke', 'strokeWidth', 'strokeLinejoin', 'strokeLinecap', 'opacity', 'fillOpacity', 'strokeOpacity', 'strokeDasharray', 'strokeDashoffset'].forEach(p => { const v = cs[p]; if (v != null && v !== '') d.setAttribute(p.replace(/[A-Z]/g, m => '-' + m.toLowerCase()), v); });
      if (cs.color) d.setAttribute('color', cs.color); if (cs.display === 'none') d.setAttribute('display', 'none'); if (cs.vectorEffect && cs.vectorEffect !== 'none') d.setAttribute('vector-effect', cs.vectorEffect); if (cs.filter && cs.filter !== 'none') d.setAttribute('data-filter', cs.filter); d.removeAttribute('class'); d.removeAttribute('style'); });
    return c.outerHTML;
  };
  const walk = (el, depth, parentIdx) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || el.hidden) return;
    const a = A.get(el), l = el.getBoundingClientRect();
    const rec = { i: out.length, p: parentIdx, d: depth, tag: el.tagName.toLowerCase(), id: el.id || undefined, cls: (el.getAttribute('class') || '') || undefined,
      r: a ? a.r : [0, 0, 0, 0], l: [+l.left.toFixed(2), +l.top.toFixed(2), +l.width.toFixed(2), +l.height.toFixed(2)], vis: cs.visibility === 'hidden' ? 0 : undefined, s: sty(cs) };
    if (a && a.tf !== 'none') { rec.tf = a.tf; rec.to = a.to; }
    if (a && a.persp !== 'none') { rec.persp = a.persp; rec.po = a.po; }
    if (el.scrollTop || el.scrollHeight > el.clientHeight + 1) rec.scroll = [el.scrollLeft, el.scrollTop, el.scrollWidth, el.scrollHeight, el.clientWidth, el.clientHeight];
    let own = ''; el.childNodes.forEach(n => { if (n.nodeType === 3) own += n.textContent; }); own = own.replace(/\s+/g, ' ').trim();
    if (own) { rec.t = own; const tr = [], parts = []; el.childNodes.forEach(n => { if (n.nodeType === 3 && n.textContent.trim()) { const rg = document.createRange(); rg.selectNodeContents(n); const qs = []; for (const q of rg.getClientRects()) qs.push([+q.left.toFixed(2), +q.top.toFixed(2), +q.width.toFixed(2), +q.height.toFixed(2)]); tr.push(qs); let txt = n.textContent; if (qs.length > 1) { const ls = []; let cur = '', top = null; for (let ci = 0; ci < txt.length; ci++) { const r1 = document.createRange(); r1.setStart(n, ci); r1.setEnd(n, ci + 1); const b = r1.getBoundingClientRect(); if (b.width === 0 && b.height === 0) { cur += txt[ci]; continue; } if (top !== null && Math.abs(b.top - top) > 3) { ls.push(cur); cur = ''; } top = b.top; cur += txt[ci]; } ls.push(cur); rec.lines = (rec.lines || []).concat([ls.map(x => x.replace(/\s+/g, ' '))]); } else rec.lines = (rec.lines || []).concat([[txt.replace(/\s+/g, ' ')]]); parts.push(txt.replace(/\s+/g, ' ')); } }); rec.tr = tr; rec.tp = parts; }
    if (el.tagName === 'IMG') { rec.src = (el.getAttribute('src') || '').slice(0, 40) + '|' + el.naturalWidth + 'x' + el.naturalHeight; }
    if (el.tagName === 'INPUT') { rec.input = { type: el.type, value: el.value, min: el.min, max: el.max, checked: el.checked }; }
    if (el.dataset) { const ds = {}; for (const k in el.dataset) ds[k] = el.dataset[k]; if (Object.keys(ds).length) rec.data = ds; if (el.dataset.thumb) rec.thumb = el.dataset.thumb; }
    ['aria-selected', 'aria-pressed', 'disabled', 'aria-label', 'role'].forEach(k => { if (el.hasAttribute && el.hasAttribute(k)) { rec.attr = rec.attr || {}; rec.attr[k] = el.getAttribute(k); } });
    if (el.getAttribute('style')) rec.style = el.getAttribute('style').slice(0, 300);
    if (el.tagName.toLowerCase() === 'svg') { rec.svg = svgInline(el); out.push(rec); return; }
    ['::before', '::after'].forEach(ps => { const pc = getComputedStyle(el, ps); if (pc.content && pc.content !== 'none' && pc.content !== 'normal' && pc.display !== 'none') { const o = sty(pc, true); o.color = pc.color; o.fontSize = pc.fontSize; o.fontFamily = pc.fontFamily; if (a && a[ps]) { o.tf = a[ps][0]; o.to = a[ps][1]; } rec[ps === '::before' ? 'bf' : 'af'] = o; } });
    out.push(rec);
    const me = rec.i;
    if (el.tagName === 'CANVAS') { rec.canvas = [el.width, el.height]; return; }
    for (const c of el.children) walk(c, depth + 1, me);
  };
  try { for (const c of document.body.children) { if (c.tagName === 'SCRIPT' || c.tagName === 'STYLE') continue; walk(c, 0, -1); } } finally { st.remove(); }
  return { w: innerWidth, h: innerHeight, els: out };
};
const IMGS = () => { const o = window.__imgs || {}; const g = getComputedStyle(document.documentElement).getPropertyValue('--grunge'); if (g) o.grunge = g.trim().replace(/^url\(["']?/, '').replace(/["']?\)$/, ''); return o; };
(async () => {
  const S = await session(OUT, { category: 'ui', script: 'dom_dump.js', w: +(process.env.W || 1280), h: +(process.env.H || 720) });
  const pg = await S.open({ plan: 'mountains' });
  await pg.waitForTimeout(2000);
  const dump = async (name) => {
    try {
      await pg.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) { try { a.currentTime = 0; a.pause(); } catch (e2) {} } }); });
      const d = await pg.evaluate(DUMP);
      fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(d));
      await pg.evaluate(() => { const st = document.createElement('style'); st.id = '__flat'; st.textContent = '#c { visibility: hidden !important; } html, body { background: #5A7896 !important; }'; document.head.appendChild(st); });
      await pg.screenshot({ path: path.join(OUT, name + '.png'), type: 'png', timeout: 300000 });
      await pg.evaluate(() => { const st = document.getElementById('__flat'); if (st) st.remove(); });
      const im = await pg.evaluate(IMGS); for (const k in im) { const f = path.join(OUT, 'img_' + k + '.png'); if (!fs.existsSync(f) && im[k].startsWith('data:image/png;base64,')) fs.writeFileSync(f, Buffer.from(im[k].split(',')[1], 'base64')); }
      S.log('dump', name, d.els.length);
    } catch (e) { console.log('DUMP FAIL', name, e.message.slice(0, 200)); }
  };
  const stage = async (name, fn) => { if (!want(name)) return; try { await fn(); } catch (e) { console.log('STAGE FAIL', name, e.message.slice(0, 300)); } };
  await pg.evaluate(() => __TEST__.start());
  await pg.waitForFunction(() => IB.Game.run && IB.Game.run.started, null, { timeout: 300000 });
  await pg.evaluate(() => {
    const G = IB.Game, L = IB.Loot, g = IB.Gear.gear(G), T = __TEST__;
    G.slot.highest = 12; G.slot.gems = 4120;
    G.slot.arsenal = ['pip', 'buzz', 'rivet', 'handcannon', 'needle', 'whisk']; G.slot.loadout = ['rivet', 'buzz', 'pip'];
    G.applyProgress();
    g.starter = g.starterVest = true; g.inv.length = 0; g.shield = g.armor = null; g.attach = {};
    const give = (t, r, lv, perk) => T.giveItem(t, r, lv, perk);
    L.equipShield(g, give('shield', 'legendary', 12, 'nova'));
    L.equipWorn(g, 'armor', give('armor', 'epic', 11));
    [['grip', 'legendary'], ['scope', 'rare'], ['acid', 'epic'], ['mag', 'legendary']].forEach(([t, r]) => L.attach(g, 'rivet', IB.WEAPONS.rivet, give(t, r, 12)));
    L.attach(g, 'buzz', IB.WEAPONS.buzz, give('mag', 'common', 9));
    L.attach(g, 'pip', IB.WEAPONS.pip, give('acid', 'rare', 8));
    give('shield', 'epic', 11, 'overcharge'); give('shield', 'rare', 10); give('shield', 'common', 6);
    give('armor', 'legendary', 12); give('armor', 'rare', 7);
    give('mag', 'epic', 10); give('grip', 'rare', 9); give('scope', 'legendary', 12);
    IB.Gear.refresh(G, true); IB.Gear.save(G);
    G.player.protect = 1e9; IB.AI.update = () => {};
    window.__save = JSON.parse(JSON.stringify({ slot: G.slot, gear: g, progress: G.progress(), plan: { id: G.plan.id, level: G.plan.level, name: G.plan.name, intro: G.plan.intro }, run: G.run, maxHp: G.player.maxHp, shield: G.player.shield }, (k, v) => v === Infinity ? 'Infinity' : v));
    const R = IB.Render, draw = R.render; window.__freeze = (on) => { R.render = on ? function () {} : draw; };
  });
  fs.writeFileSync(path.join(OUT, 'save.json'), JSON.stringify(await pg.evaluate(() => window.__save), null, 1));
  const freeze = async (on) => { if (on) await pg.waitForTimeout(3500); await pg.evaluate((on) => __freeze(on), on); };
  // ---- HUD in play (real time; fixed data like tools/ref/hud.js)
  await stage('hud', async () => {
    await pg.waitForTimeout(3000);
    await dump('hud-clean');
    await pg.evaluate(() => {
      const G = IB.Game, W = IB.Weapons; ['rivet', 'buzz'].forEach(id => W.give(G.ws, id)); W.equip(G.ws, 'rivet', true); G.ws.state = 'idle';
      const H = IB.HUD, noop = () => {};
      window.__keys = {}; ['health', 'ammo', 'weapon', 'slots', 'stamina', 'tick', 'score', 'kit', 'gems'].forEach(k => { window.__keys[k] = IB.HUD[k]; });
      window.__lhShield = IB.LootHUD && IB.LootHUD.shield;
      H.health(100, 100); H.health(64, 100); H.health = noop; H.ammo = noop;
      H.weapon({ id: 'rivet', name: 'AR-22 Rivet', cls: 'rifle', mag: 22, magSize: 30, reserve: 150, reloading: false, reloadFrac: 0 }); H.weapon = noop;
      H.slots([{ slot: 1, cls: 'pistol', name: 'P-12 Warden', on: false }, { slot: 2, cls: 'smg', name: 'KV-9 Buzzsaw', on: false }, { slot: 3, cls: 'rifle', name: 'AR-22 Rivet', on: true }]); H.slots = noop;
      H.stamina(0.55, false); H.stamina = noop;
      H.feed('pistol', 'Crawler', 1, 'P-12 Warden'); H.feed('smg', 'Crawler', 1, 'KV-9 Buzzsaw'); H.feed('rifle', 'Gunner', 2, 'AR-22 Rivet');
      IB.LootHUD.shield({ cur: 23, max: 34, charging: false }); IB.LootHUD.shield = noop;
    });
    await pg.waitForTimeout(2500);
    await dump('hud-fight');
    await pg.evaluate(() => { const H = IB.HUD; H.hit('kill'); H.arc(0.9); H.arc(-2.2); H.damageFlash(0.45); document.getAnimations().forEach(a => { try { a.currentTime = 90; a.pause(); } catch (e) {} }); });
    await dump('hud-fight-hit');
    await pg.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }); });
    await pg.evaluate(() => { const H = IB.HUD; Object.keys(window.__keys).forEach(k => { H[k] = window.__keys[k]; });
      H.health(22, 100); H.weapon({ id: 'rivet', name: 'AR-22 Rivet', cls: 'rifle', mag: 0, magSize: 30, reserve: 150, reloading: true, reloadFrac: 0.6 }); H.pickup('KV-9 Buzzsaw', 'smg'); H.stamina(0.3, true);
      ['health', 'weapon', 'stamina', 'ammo'].forEach(k => { H[k] = () => {}; }); });
    await pg.waitForTimeout(2000);
    await dump('hud-hurt');
    await pg.evaluate(() => { const H = IB.HUD; Object.keys(window.__keys).forEach(k => { H[k] = window.__keys[k]; }); IB.LootHUD.shield = window.__lhShield; });
    // loot pickup card + peek card
    await pg.evaluate(() => { const G = IB.Game; G.player.yaw = 0.9; G.player.pitch = -0.25; if (IB.Drops && IB.Drops.clear) IB.Drops.clear(); __TEST__.forceDrop('mag', 'legendary', 2.2, 12); __TEST__.forceDrop('shield', 'rare', 4.5, 12); });
    await pg.waitForTimeout(5000);
    await dump('loot-drop-world');
    await pg.evaluate(() => { __TEST__.forceDrop('mag', 'legendary', 0.4, 12); });
    await pg.waitForFunction(() => { const c = document.getElementById('lootCard'); return c && !c.hidden; }, null, { timeout: 20000 }).catch(() => console.log('no lootCard'));
    await pg.evaluate(() => { IB.LootHUD.tick = () => {}; });
    await pg.waitForTimeout(1500);
    await dump('loot-pickup-card');
    await pg.evaluate(() => { const G = IB.Game, p = G.player, WD = IB.WeaponDrops; if (IB.Drops && IB.Drops.clear) IB.Drops.clear(); const c = document.getElementById('lootCard'); if (c) c.hidden = true; p.pitch = -0.18;
      const fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw); WD.layDown({ id: 'rivet', tier: 'orange', level: 1, roll: null }, p.x + fx * 2, p.z + fz * 2, p.y); });
    await pg.waitForTimeout(6000);
    await dump('weapon-drop-peek');
    await pg.evaluate(() => { IB.WeaponDrops.clear(); IB.Game.player.pitch = -0.03; });
  });
  // ---- field kit
  const thumbsReady = async () => { await pg.waitForFunction(() => { const s = [...document.querySelectorAll('#tmGear [data-thumb]')]; return s.length > 10 && s.every(e => e.querySelector('img')); }, null, { timeout: 900000, polling: 1000 }).catch(() => console.log('thumbs not ready')); };
  await stage('kit', async () => {
    await pg.evaluate(() => __TEST__.tabMenu('inventory'));
    await freeze(true); await thumbsReady(); await pg.waitForTimeout(1200);
    await pg.mouse.move(5, 5); await pg.waitForTimeout(400);
    await dump('inventory');
    await pg.hover('#tmGear .inv-worn.filled[data-item] >> nth=0').catch(e => console.log('hover failed', e.message.slice(0, 80)));
    await pg.waitForTimeout(600); await dump('inventory-worn-shield-card'); await pg.mouse.move(5, 5);
    await pg.keyboard.press('ArrowRight').catch(() => {}); await pg.waitForTimeout(400); await dump('inventory-key-right');
    await pg.keyboard.press('ArrowDown').catch(() => {}); await pg.waitForTimeout(400); await dump('inventory-key-down');
    const sel = async (name, type, rar) => {
      await pg.evaluate(([type, rar]) => { const G = IB.Game, g = IB.Gear.gear(G), m = g.inv.find(i => i.type === type && i.rarity === rar); IB.GearUI.state.slot = 0; IB.GearUI.state.sel = { k: 'item', id: m.id }; IB.GearUI.render(document.getElementById('tmGear'), G); }, [type, rar]);
      await pg.mouse.move(5, 5); await thumbsReady(); await pg.waitForTimeout(700); await dump(name);
    };
    await sel('card-epic-mag', 'mag', 'epic');
    await sel('card-legendary-vest', 'armor', 'legendary');
    await sel('card-common-shield', 'shield', 'common');
    await sel('card-rare-shield', 'shield', 'rare');
    await sel('card-epic-shield', 'shield', 'epic');
    await sel('card-legendary-shield', 'shield', 'legendary');
    await sel('card-legendary-scope', 'scope', 'legendary');
    await sel('card-rare-grip', 'grip', 'rare');
    await pg.evaluate(() => { const G = IB.Game; IB.GearUI.state.sel = { k: 'gun', id: 'handcannon' }; IB.GearUI.render(document.getElementById('tmGear'), G); });
    await thumbsReady(); await pg.waitForTimeout(700); await dump('card-gun-backpack');
    await pg.evaluate(() => { const G = IB.Game; IB.GearUI.state.slot = 0; IB.GearUI.state.sel = { k: 'slot', i: 0 }; IB.GearUI.render(document.getElementById('tmGear'), G); });
    await thumbsReady(); await pg.waitForTimeout(700); await dump('card-gun-slot0');
    await pg.evaluate(() => { const G = IB.Game; IB.GearUI.state.sel = { k: 'empty', w: 'buzz', slot: 'grip' }; IB.GearUI.render(document.getElementById('tmGear'), G); });
    await thumbsReady(); await pg.waitForTimeout(700); await dump('card-empty-chip');
    await pg.evaluate(() => { const G = IB.Game; G.slot.xp = (IB.Skills.xpForLevel ? IB.Skills.xpForLevel(14) : 20000); IB.TabMenu.setTab('skills'); });
    await pg.waitForTimeout(1500); await dump('skills');
    await pg.evaluate(() => { const G = IB.Game; const ids = IB.SKILLS.filter(s => (s.tier || 1) <= 2).slice(0, 4).map(s => s.id), sk = {}; ids.forEach((id, i) => { sk[id] = i === 0 ? 2 : 1; }); G.slot.skills = sk; G.applyProgress(); IB.TabMenu.sel = ids[0]; IB.TabMenu.setTab('skills'); window.__save2 = JSON.parse(JSON.stringify({ slot: G.slot, progress: G.progress() })); });
    await pg.waitForTimeout(1500); await dump('skills-spent');
    // every skill icon on one sheet (exactly as the game builds them)
    const icons = await pg.evaluate(() => { const keys = Object.keys(IB.SkillIcons.P || IB.SkillIcons.paths || {}); const all = {}; IB.SKILLS.forEach(s => { all[s.icon] = IB.SkillIcons.svg(s.icon); }); return { keys, all, api: Object.keys(IB.SkillIcons) }; });
    fs.writeFileSync(path.join(OUT, 'skillicons.json'), JSON.stringify(icons, null, 1));
    await pg.evaluate(() => IB.TabMenu.setTab('character'));
    await pg.waitForTimeout(1500); await dump('character');
    fs.writeFileSync(path.join(OUT, 'save2.json'), JSON.stringify(await pg.evaluate(() => window.__save2), null, 1));
    await pg.evaluate(() => { if (IB.TabMenu.isOpen()) __TEST__.closeTabMenu(); });
    await pg.waitForTimeout(600);
  });
  await stage('menus', async () => {
    await freeze(false); await pg.waitForTimeout(4000);
    await pg.evaluate(() => __TEST__.pause()); await freeze(true); await pg.waitForTimeout(800);
    await dump('pause');
    await pg.evaluate(() => __TEST__.menu('settings')); await pg.waitForTimeout(1500);
    await dump('settings');
    await pg.evaluate(() => { const o = document.getElementById('overlay'); o.scrollTop = o.scrollHeight; const s = document.querySelector('.screen'); if (s) s.scrollTop = s.scrollHeight; }); await pg.waitForTimeout(500);
    await dump('settings-bottom');
    await pg.evaluate(() => { IB.Menus.act('back'); }); await pg.waitForTimeout(500);
    await pg.evaluate(() => { if (IB.Game.mode !== 'play') __TEST__.resume(); }); await pg.waitForTimeout(500);
    await pg.evaluate(() => { IB.HUD.show(false); IB.Game.mode = 'results'; IB.Input.enabled = false;
      IB.Menus.results({ time: 192, kills: 24, corePct: 31, deaths: 0, gemsRobots: 48, gemsClear: 25, gemsNoDeath: 13, gemsTotal: 86, xp: 1240, levelUp: true, playerLevel: 3, pointsUp: 1 }); });
    await pg.waitForTimeout(2500); await dump('results');
    await pg.evaluate(() => { IB.Menus.fail(); }); await pg.waitForTimeout(1500); await dump('fail');
    await pg.evaluate(() => { IB.Menus.hide(); });
    await pg.evaluate(() => { const G = IB.Game; IB.Menus.hide(); IB.HUD.show(true); IB.Menus.intro({ level: G.plan.level, name: G.plan.name, zones: G.level.zones.length, line: G.plan.intro }, 600); });
    await pg.waitForTimeout(1500); await pg.evaluate(() => { document.querySelectorAll('.intro').forEach(e => { e.style.zIndex = 60; }); }); await pg.waitForTimeout(1500);
    await dump('level-intro');
    await pg.evaluate(() => { document.querySelectorAll('.intro').forEach(e => e.remove()); });
    await pg.evaluate(() => { IB.HUD.dim(1); IB.Menus.loading({ level: 2, name: 'Backyard', line: 'Level 1 cleared · 24 robots · 03:12 · +86 gems' }); IB.Menus.loadingProgress(0.7); });
    await pg.waitForTimeout(6000); await dump('loader');
    await pg.evaluate(() => new Promise(r => IB.Menus.loadingHide(r, 60)));
    await pg.evaluate(() => { IB.HUD.dim(0); });
    await freeze(false);
    await pg.evaluate(() => __TEST__.title());
    await pg.waitForFunction(() => IB.Game.mode === 'title', null, { timeout: 300000 });
    await pg.waitForTimeout(6000); await dump('title-continue');
  });
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 8).join(' | '));
  await pg.context().close();
  await stage('firstrun', async () => {
    const p2 = await S.open({ plan: '', mode: 'title', block: ['devmax.js'] });
    await p2.waitForTimeout(6000);
    const d = await p2.evaluate(DUMP); fs.writeFileSync(path.join(OUT, 'title-first-run.json'), JSON.stringify(d));
    await p2.screenshot({ path: path.join(OUT, 'title-first-run.png'), type: 'png', timeout: 300000 });
    await p2.context().close();
  });
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
