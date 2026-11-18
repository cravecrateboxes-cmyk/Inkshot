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
  const dump = async (name, keep) => {
    try {
      if (!keep) await pg.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) { try { a.currentTime = 0; a.pause(); } catch (e2) {} } }); });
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

  // ---- HUD state variants: JSON only (no screenshot), one CSS state per dump: <name>.json in OUT
  await takeOverLoop(pg);
  await pg.evaluate(() => { __step(3, false, true); });
  const ev = (fn, arg) => pg.evaluate(fn, arg);
  const jdump = async (name) => {
    try {
      await pg.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) { try { a.currentTime = 0; a.pause(); } catch (e2) {} } }); });
      const d = await pg.evaluate(DUMP); fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(d)); S.log('vdump', name, d.els.length);
      if (process.env.PNG) { await pg.evaluate(() => { const st = document.createElement('style'); st.id = '__flat'; st.textContent = '#c { visibility: hidden !important; } html, body { background: #5A7896 !important; }'; document.head.appendChild(st); });
        await pg.screenshot({ path: path.join(OUT, name + '.png'), type: 'png', timeout: 300000 }); await pg.evaluate(() => { const st = document.getElementById('__flat'); if (st) st.remove(); }); }
    } catch (e) { console.log('DUMP FAIL', name, e.message.slice(0, 200)); }
  };
  await ev(() => { const G = IB.Game, W = IB.Weapons; ['rivet', 'buzz'].forEach(id => W.give(G.ws, id)); W.equip(G.ws, 'rivet', true); G.ws.state = 'idle';
    window.__base = () => { const H = IB.HUD, LH = IB.LootHUD; H.tick(200); LH.tick(100); LH.tick(100); H.use(null); H.peek('drop', null); H.peek('gear', null); H.elim(false); H.dim(0); H.damageFlash(0); LH.scope(0); H.kit(null, -1);
      H.health(100, 100); H.health(64, 100); H.weapon({ id: 'rivet', name: 'AR-22 Rivet', cls: 'rifle', level: 0, mag: 22, magSize: 30, reserve: 150, reloading: false, reloadFrac: 0 }); H.stamina(0.55, false);
      LH.shield({ cur: 23, max: 34, charging: false, rarity: 'common' }); H.level(1, 0, { lv: 1, into: 0, span: 949, frac: 0 }, 0); H.score(1, 3, 0, 28); H.pips(3, 0, 0); H.gems(4120);
      H.slots([{ slot: 1, cls: 'pistol', name: 'P-12 Warden', on: false }, { slot: 2, cls: 'smg', name: 'KV-9 Buzzsaw', on: false }, { slot: 3, cls: 'rifle', name: 'AR-22 Rivet', on: true }]);
      const c = IB.SkillHUD && IB.SkillHUD.el; if (c) c.hidden = true; document.getElementById('hitmark').setAttribute('class', 'hitmark'); };
    __base(); });
  const V = {
    'v-base': () => {},
    'v-shield-rare': () => IB.LootHUD.shield({ cur: 23, max: 34, charging: false, rarity: 'rare' }),
    'v-shield-epic': () => IB.LootHUD.shield({ cur: 23, max: 34, charging: false, rarity: 'epic', perk: { id: 'overcharge' }, boostT: 0 }),
    'v-shield-epic-lit': () => IB.LootHUD.shield({ cur: 23, max: 34, charging: false, rarity: 'epic', perk: { id: 'overcharge' }, boostT: 1 }),
    'v-shield-legendary': () => IB.LootHUD.shield({ cur: 23, max: 34, charging: false, rarity: 'legendary', perk: { id: 'nova' }, nova: false }),
    'v-shield-legendary-lit': () => IB.LootHUD.shield({ cur: 23, max: 34, charging: false, rarity: 'legendary', perk: { id: 'nova' }, nova: true }),
    'v-shield-empty': () => IB.LootHUD.shield({ cur: 0, max: 34, charging: false, rarity: 'common' }),
    'v-shield-charging': () => IB.LootHUD.shield({ cur: 12, max: 34, charging: true, rarity: 'common' }),
    'v-shield-none': () => IB.LootHUD.shield(null),
    'v-hp-low': () => IB.HUD.health(22, 100),
    'v-hp-full': () => IB.HUD.health(100, 100),
    'v-st-full': () => IB.HUD.stamina(1, false),
    'v-st-slide': () => IB.HUD.stamina(0.55, true),
    'v-st-low': () => IB.HUD.stamina(0.1, false),
    'v-wp-low': () => IB.HUD.weapon({ mag: 6 }),
    'v-wp-empty': () => IB.HUD.weapon({ mag: 0 }),
    'v-wp-out': () => IB.HUD.weapon({ mag: 0, reserve: 0 }),
    'v-wp-reload': () => IB.HUD.weapon({ mag: 0, reloading: true, reloadFrac: 0.6 }),
    'v-wp-melee': () => IB.HUD.weapon({ id: 'dagger', name: 'Field Dagger', cls: 'melee', mag: 0, magSize: 0, reserve: 0, reloading: false }),
    'v-wp-inf': () => IB.HUD.weapon({ id: 'pip', name: 'P-12 Warden', cls: 'pistol', mag: 12, magSize: 12, reserve: Infinity }),
    'v-xp-pts': () => IB.HUD.level(5, 2, { lv: 5, into: 460, span: 949, frac: 0.485 }, 0),
    'v-xp-gain': () => { IB.HUD.level(5, 0, { lv: 5, into: 340, span: 949, frac: 0.358 }, 0); IB.HUD.level(5, 0, { lv: 5, into: 460, span: 949, frac: 0.485 }, 120); },
    'v-xp-max': () => IB.HUD.level(30, 0, { lv: 30, into: 0, span: 0, frac: 0 }, 0),
    'v-hit-hit': () => IB.HUD.hit('hit'),
    'v-hit-core': () => IB.HUD.hit('core'),
    'v-hit-kill': () => IB.HUD.hit('kill'),
    'v-score-zero': () => { IB.HUD.score(3, 3, 0, 0); IB.HUD.pips(3, 2, 2); },
    'v-toast-yl': () => IB.HUD.toast('Zone 2 clear · Gate open', 99),
    'v-toast-plain': () => IB.HUD.toast('Shield broken · Find cover', 99),
    'v-toast-level': () => IB.HUD.toast('LEVEL UP · LV 6 · +1 skill point (Tab)', 99),
    'v-ticker': () => { const H = IB.HUD; H.toast('+25 HP', 99, 'tick:hp'); H.toast('+30 ammo', 99, 'tick:ammo'); H.toast('Tin Cell · Shield equipped', 99, 'tick:gear'); H.toast('Field Dagger (V)', 99, 'tick'); },
    'v-calls': () => { const H = IB.HUD; H.toast('Winded', 99, 'call'); H.toast('Fast reload · Tap (R) early', 99, 'call'); },
    'v-call-one': () => IB.HUD.toast('Shield charging', 99, 'call'),
    'v-note': () => IB.HUD.toast('Bag full (12/12) · drop or scrap gear in the Inventory (Tab)', 99, 'note'),
    'v-pickup': () => IB.HUD.pickup('KV-9 Buzzsaw', 'smg'),
    'v-pickup-melee': () => IB.HUD.pickup('Katana', 'melee'),
    'v-use': () => IB.HUD.use({ key: 'E', text: 'Take AR-22 Rivet', sub: 'Rare · LV 4', color: '#3D8BFF' }),
    'v-kit': () => IB.HUD.kit('Field Dagger', 3),
    'v-kit-none': () => IB.HUD.kit('Katana', 0),
    'v-kit-gren': () => IB.HUD.kit(null, 2),
    'v-elim': () => IB.HUD.elim(true, 'CRAWLER', 3, 2),
    'v-cloak-ready': () => { const c = IB.SkillHUD && IB.SkillHUD.el; if (c) { c.hidden = false; c.className = 'cloakhud ready'; c.style.setProperty('--k', '1'); IB.SkillHUD.txt.textContent = 'UNDERCOVER'; } },
    'v-cloak-on': () => { const c = IB.SkillHUD && IB.SkillHUD.el; if (c) { c.hidden = false; c.className = 'cloakhud on'; c.style.setProperty('--k', '0.5'); IB.SkillHUD.txt.textContent = '6s'; } },
    'v-cloak-cool': () => { const c = IB.SkillHUD && IB.SkillHUD.el; if (c) { c.hidden = false; c.className = 'cloakhud cool'; c.style.setProperty('--k', '0.3'); IB.SkillHUD.txt.textContent = '12'; } },
    'v-scope': () => IB.LootHUD.scope(1),
    'v-hurt': () => IB.HUD.damageFlash(1),
    'v-dim': () => IB.HUD.dim(0.5),
    'v-slots-2': () => IB.HUD.slots([{ slot: 1, cls: 'pistol', on: true }, { slot: 2, cls: 'sniper', on: false }]),
    'v-slots-shotgun': () => IB.HUD.slots([{ slot: 1, cls: 'shotgun', on: false }, { slot: 2, cls: 'rocket', on: true }, { slot: 3, cls: 'sniper', on: false }]),
  };
  for (const k of Object.keys(V)) { if (ONLY && !ONLY.includes(k) && !ONLY.includes('hudv')) continue; await ev(() => __base()); await ev(V[k]); await jdump(k); }
  // loot cards: every rarity x type
  const cards = [['mag', 'legendary', 'Fitted to AR-22 Rivet'], ['shield', 'epic', 'In your bag'], ['shield', 'rare', 'Shield equipped'], ['shield', 'common', 'In your bag'], ['armor', 'legendary', 'Vest equipped'], ['scope', 'legendary', 'In your bag'], ['grip', 'rare', 'In your bag'], ['acid', 'epic', 'In your bag'], ['armor', 'epic', 'In your bag'], ['mag', 'common', 'In your bag'], ['acid', 'rare', 'In your bag']];
  const items = {};
  for (const [t, r, note] of cards) {
    const it = await ev(([t, r, note]) => { __base(); const G = IB.Game, g = IB.Gear.gear(G), LH = IB.LootHUD; LH.tick(100); LH.tick(100);
      const it = g.inv.find(i => i.type === t && i.rarity === r); if (!it) return null; LH.loot(it, note); return it; }, [t, r, note]);
    if (!it) { console.log('no item', t, r); continue; }
    items[t + '-' + r] = it; await jdump('v-loot-' + r + '-' + t);
  }
  fs.writeFileSync(path.join(OUT, 'v-loot-items.json'), JSON.stringify(items, null, 1));
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
