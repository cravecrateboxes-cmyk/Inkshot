// Inkbolt reference shots: FIELD KIT + MENUS (DOM screens over the paused game), real time, 1280x720.
//   node tools/ref/fieldkit.js <outdir>
// Env: VIEW=1920,1080 (other window size, suffix on the file names)   ONLY=inventory,card,skills,character,thumbs,pause,settings,title,loader,results,intro,firstrun,devtitle (default all)   PLAN (default mountains)
// The save used for the field kit is Inkbolt's own review kit (tests/e2e/gear-shots.js): level 12 cleared, 4120 gems,
// six guns, legendary Nova shield + epic vest worn, the rifle fully kitted, spares of every rarity in the backpack.
// thumbs: every item picture the field kit draws (IB.Thumbs: the real meshes rendered side-on with an ink contour) is
// saved as its own transparent PNG under <outdir>/thumbs/ (420x210 source size, cropped to the drawing) plus sheets.
const path = require('path'), fs = require('fs');
const { session } = require('./lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node fieldkit.js <outdir>'); process.exit(2); }
const PLAN = process.env.PLAN || 'mountains';
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const want = k => !ONLY || ONLY.includes(k);
// VIEW=1920,1080: the same screens at another window size; files get the size as a suffix (inventory-1920x1080.jpg)
const VIEW = process.env.VIEW ? process.env.VIEW.split(',').map(Number) : null, SUF = VIEW ? '-' + VIEW[0] + 'x' + VIEW[1] : '';

async function kit(pg) {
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
  });
}
const KIT_NOTE = 'review save: level 12 cleared, 4120 gems, arsenal pip buzz rivet handcannon needle whisk, loadout rivet buzz pip, legendary Nova shield + epic vest worn, rivet: legendary grip, rare scope, epic acid, legendary mag';
// the item pictures are drawn in the background, one at a time; a shot taken before they are all in shows placeholder
// silhouettes, so wait for every one (up to 15 min on a loaded box) and fail loudly if they never arrive
const thumbsReady = async pg => {
  const ok = await pg.waitForFunction(() => { const s = [...document.querySelectorAll('#tmGear [data-thumb]')]; return s.length > 10 && s.every(e => e.querySelector('img')); }, null, { timeout: 900000, polling: 1000 }).then(() => true, () => false);
  if (!ok) throw new Error('item pictures never finished drawing: not shooting a half-loaded inventory');
};

(async () => {
  const S = await session(OUT, Object.assign({ category: 'fieldkit', script: 'fieldkit.js', env: Object.assign({ PLAN }, VIEW ? { VIEW: VIEW.join(',') } : {}) }, VIEW ? { w: VIEW[0], h: VIEW[1] } : {}));
  const pg = await S.open({ plan: PLAN });
  await pg.waitForTimeout(2000);
  const shot = (name, meta) => S.shot(pg, name + SUF, Object.assign({ screen: name }, meta), {});

  await kit(pg);
  // A software-GL game frame takes seconds and blocks the page. Menus sit over a paused game, so once a menu is up
  // the 3D view is frozen on its last frame (the canvas keeps it); the item pictures use the renderer directly and
  // still draw. freeze(false) lets the game draw again (title scene).
  await pg.evaluate(() => { const R = IB.Render, draw = R.render; window.__freeze = (on) => { R.render = on ? function () {} : draw; }; });
  const freeze = async (on) => { if (on) await pg.waitForTimeout(3500); await pg.evaluate((on) => __freeze(on), on); };
  if (want('inventory') || want('card') || want('skills') || want('character') || want('thumbs')) {
    await pg.evaluate(() => __TEST__.tabMenu('inventory'));
    await freeze(true);
    await thumbsReady(pg); await pg.waitForTimeout(1200);
  }
  if (want('inventory')) {
    await pg.mouse.move(5, 5); await pg.waitForTimeout(400);
    await shot('inventory', { tab: 'inventory', note: KIT_NOTE });
    await pg.hover('#tmGear .inv-worn.filled[data-item] >> nth=0').catch(e => console.log('hover failed', e.message.slice(0, 80)));
    await pg.waitForTimeout(600);
    await shot('inventory-worn-shield-card', { tab: 'inventory', hover: 'worn legendary Nova shield', note: KIT_NOTE });
    await pg.mouse.move(5, 5);
  }
  if (want('card')) {
    await pg.evaluate(() => { const G = IB.Game, g = IB.Gear.gear(G), m = g.inv.find(i => i.type === 'mag' && i.rarity === 'epic'); IB.GearUI.state.slot = 0; IB.GearUI.state.sel = { k: 'item', id: m.id }; IB.GearUI.render(document.getElementById('tmGear'), G); });
    await pg.mouse.move(5, 5); await thumbsReady(pg); await pg.waitForTimeout(700);
    await shot('item-card-epic-mag', { tab: 'inventory', selected: 'backpack epic extended mag, compared with the legendary mag on the rifle', note: KIT_NOTE });
    const box = await pg.evaluate(() => { const c = document.querySelector('#tmGear .inv-card, #tmGear .it-card, #tmGear .card'); if (!c) return null; const r = c.getBoundingClientRect(); return { x: Math.max(0, Math.floor(r.left - 6)), y: Math.max(0, Math.floor(r.top - 6)), width: Math.ceil(r.width + 12), height: Math.ceil(r.height + 12), cls: c.className }; });
    if (box && box.width > 40 && box.height > 40) { await S.shot(pg, 'item-card-epic-mag-crop' + SUF, { screen: 'item card (cropped at native pixels)', cropPx: box, note: KIT_NOTE }, { clip: { x: box.x, y: box.y, width: Math.min(box.width, pg.viewportSize().width - box.x), height: Math.min(box.height, pg.viewportSize().height - box.y) } }); }
    else console.log('  no card element found for the crop');
    await pg.evaluate(() => { const G = IB.Game, g = IB.Gear.gear(G), v = g.inv.find(i => i.type === 'armor' && i.rarity === 'legendary'); IB.GearUI.state.sel = { k: 'item', id: v.id }; IB.GearUI.render(document.getElementById('tmGear'), G); });
    await thumbsReady(pg); await pg.waitForTimeout(700);
    await shot('item-card-legendary-vest', { tab: 'inventory', selected: 'backpack legendary vest', note: KIT_NOTE });
    // a gun selected (weapon card)
    const gunSel = await pg.evaluate(() => { const el = document.querySelector('#tmGear .inv-wslot, #tmGear [data-gun]'); if (el) { el.click(); return el.className; } return null; });
    await pg.waitForTimeout(900);
    if (gunSel) await shot('item-card-gun', { tab: 'inventory', selected: 'first loadout gun (' + gunSel + ')', note: KIT_NOTE });
  }
  if (want('thumbs')) {
    // every picture the field kit can draw: guns at every rarity, melee, gear of every rarity
    const dir = path.join(S.outDir, 'thumbs'); fs.mkdirSync(dir, { recursive: true });
    const list = await pg.evaluate(async () => {
      const T = IB.Thumbs, keys = [];
      const tiers = ['gray', 'green', 'blue', 'purple', 'orange'];
      IB.MODELLED_WEAPONS.forEach(id => { keys.push(['gun', id]); tiers.slice(1).forEach(t => keys.push(['gun', id + '@' + t])); });
      IB.MODELLED_MELEE.forEach(id => keys.push(['gun', id]));
      ['shield', 'grip', 'scope', 'acid', 'shock', 'blast', 'void', 'mag', 'armor'].forEach(t => keys.push(['gear', t]));
      ['common', 'rare', 'epic', 'legendary'].forEach(r => keys.push(['gear', 'shield.' + r]));
      const host = document.createElement('div'); host.style.cssText = 'position:fixed;left:-9999px;top:0'; document.body.appendChild(host);
      host.innerHTML = keys.map(k => T.pic(k[0], k[1], 'x', '')).join('');
      const t0 = performance.now();
      while (performance.now() - t0 < 200000 && keys.some(k => !T.url(k[0], k[1]))) { await new Promise(r => setTimeout(r, 400)); host.innerHTML = keys.map(k => T.pic(k[0], k[1], 'x', '')).join(''); }
      host.remove();
      return keys.map(k => ({ kind: k[0], id: k[1], url: T.url(k[0], k[1]) }));
    });
    const made = [];
    for (const t of list) {
      if (!t.url) { console.log('  no thumb for', t.kind, t.id); continue; }
      const f = t.kind + '-' + t.id.replace('@', '-').replace('.', '-') + '.png';
      fs.writeFileSync(path.join(dir, f), Buffer.from(t.url.split(',')[1], 'base64')); made.push({ file: f, kind: t.kind, id: t.id });
    }
    fs.writeFileSync(path.join(dir, 'index.json'), JSON.stringify(made, null, 1));
    S.log('thumbs', made.length, 'of', list.length);
    // sheets on the field kit's panel blue so the ink contour reads
    const { execFileSync } = require('child_process');
    execFileSync('python3', ['-c', `
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]
idx = json.load(open(os.path.join(d, 'index.json')))
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
def sheet(items, name, cols, cw=250, ch=150):
    rows = (len(items) + cols - 1) // cols
    im = Image.new('RGB', (cols * cw, rows * ch), (24, 44, 78)); dr = ImageDraw.Draw(im)
    for i, it in enumerate(items):
        t = Image.open(os.path.join(d, it['file'])).convert('RGBA'); t.thumbnail((cw - 16, ch - 34), Image.LANCZOS)
        x = (i % cols) * cw; y = (i // cols) * ch
        im.paste(t, (x + (cw - t.width) // 2, y + (ch - 22 - t.height) // 2), t); dr.text((x + 6, y + ch - 19), it['id'], font=font, fill=(235, 240, 250))
    im.save(os.path.join(out, name), 'JPEG', quality=90)
guns = [i for i in idx if i['kind'] == 'gun' and '@' not in i['id']]
sheet(guns, 'thumbs-guns.jpg', 5)
tiers = [i for i in idx if i['kind'] == 'gun' and i['id'].split('@')[0] in ('rivet', 'pip', 'scrapper', 'needle', 'hothead')]
tiers.sort(key=lambda i: (['rivet', 'pip', 'scrapper', 'needle', 'hothead'].index(i['id'].split('@')[0]), ['gray', 'green', 'blue', 'purple', 'orange'].index((i['id'].split('@') + ['gray'])[1])))
sheet(tiers, 'thumbs-gun-tiers.jpg', 5)
sheet([i for i in idx if i['kind'] == 'gear'], 'thumbs-gear.jpg', 5)
`, dir, S.outDir]);
    const src = 'IB.Thumbs (src/ui/thumbs.js): the real meshes, toon material + ink shell, orthographic side view, 420x210 px picture supersampled 2x, cropped to the drawing, transparent';
    S.record('thumbs-guns.jpg', { kind: 'sheet', screen: 'item thumbnails: every gun (common tier) and melee weapon', source: src, files: made.filter(m => m.kind === 'gun' && !m.id.includes('@')).map(m => 'fieldkit/thumbs/' + m.file) });
    S.record('thumbs-gun-tiers.jpg', { kind: 'sheet', screen: 'item thumbnails: five guns at the five rarity tiers (gray green blue purple orange)', source: src, note: 'every gun x every tier is in fieldkit/thumbs/gun-<id>-<tier>.png' });
    S.record('thumbs-gear.jpg', { kind: 'sheet', screen: 'item thumbnails: gear', source: src, files: made.filter(m => m.kind === 'gear').map(m => 'fieldkit/thumbs/' + m.file) });
  }
  if (want('skills')) {
    await pg.evaluate(() => {
      const G = IB.Game; G.slot.xp = (IB.Skills.xpForLevel ? IB.Skills.xpForLevel(14) : 20000);
      IB.TabMenu.setTab('skills');
    });
    await pg.waitForTimeout(1500);
    await shot('skills', { tab: 'skills', note: 'no points spent. ' + KIT_NOTE });
    // spend a few points the way a player would (click a node, Enter spends)
    const spent = await pg.evaluate(() => {
      const G = IB.Game, out = [];
      try {
        const ids = IB.SKILLS.filter(s => (s.tier || 1) <= 2).slice(0, 4).map(s => s.id), sk = {};
        ids.forEach((id, i) => { sk[id] = i === 0 ? 2 : 1; out.push(id); });
        G.slot.skills = sk; G.applyProgress(); IB.TabMenu.sel = ids[0]; IB.TabMenu.setTab('skills');
      } catch (e) { out.push('ERR ' + e.message); }
      return out;
    });
    await pg.waitForTimeout(1500);
    await shot('skills-spent', { tab: 'skills', skills: spent, note: 'points put into the first tier-1/2 skills, first one selected (detail card). ' + KIT_NOTE });
  }
  if (want('character')) {
    await pg.evaluate(() => IB.TabMenu.setTab('character'));
    await pg.waitForTimeout(1500);
    await shot('character', { tab: 'character', note: KIT_NOTE });
  }
  await pg.evaluate(() => { if (IB.TabMenu.isOpen()) __TEST__.closeTabMenu(); });
  await pg.waitForTimeout(600);

  if (want('pause')) {
    await freeze(false); await pg.waitForTimeout(4000);
    await pg.evaluate(() => __TEST__.pause()); await freeze(true); await pg.waitForTimeout(800);
    await shot('pause', { menu: 'pause' });
    if (want('settings')) {
      await pg.evaluate(() => __TEST__.menu('settings')); await pg.waitForTimeout(1500);
      await shot('settings', { menu: 'settings (opened from pause)' });
      await pg.evaluate(() => { IB.Menus.act('back'); });
      await pg.waitForTimeout(500);
    }
    await pg.evaluate(() => { if (IB.Game.mode !== 'play') __TEST__.resume(); });
    await pg.waitForTimeout(500);
  }
  if (want('results')) {
    await pg.evaluate(() => { IB.HUD.show(false); IB.Game.mode = 'results'; IB.Input.enabled = false;
      IB.Menus.results({ time: 192, kills: 24, corePct: 31, deaths: 0, gemsRobots: 48, gemsClear: 25, gemsNoDeath: 13, gemsTotal: 86, xp: 1240, levelUp: true, playerLevel: 3, pointsUp: 1 }); });
    await pg.waitForTimeout(1500);
    await shot('results', { menu: 'level cleared', data: { time: 192, kills: 24, corePct: 31, deaths: 0, gemsRobots: 48, gemsClear: 25, gemsNoDeath: 13, gemsTotal: 86, xp: 1240, levelUp: true, playerLevel: 3, pointsUp: 1 } });
    await pg.evaluate(() => { IB.Menus.fail(); }); await pg.waitForTimeout(1200);
    await shot('fail', { menu: 'out of retries' });
    await pg.evaluate(() => { IB.Menus.hide(); });
  }
  if (want('intro')) {
    // the level intro banner (shown for 2.2 s over the first frames of a level); held here so the shot cannot miss it
    await pg.evaluate(() => { const G = IB.Game; IB.Menus.hide(); IB.HUD.show(true); IB.Menus.intro({ level: G.plan.level, name: G.plan.name, zones: G.level.zones.length, line: G.plan.intro }, 600); });
    await pg.waitForTimeout(1500);
    // headless Chromium does not repaint the new banner over the WebGL canvas until its layer changes: give it one
    // (it is the last child of <body>, so nothing moves in front of or behind it)
    await pg.evaluate(() => { document.querySelectorAll('.intro').forEach(e => { e.style.zIndex = 60; }); });
    await pg.waitForTimeout(1500);
    await shot('level-intro', { menu: 'level intro banner (IB.Menus.intro: level number + zone count, name, one line), over the HUD at level start' });
    await pg.evaluate(() => { document.querySelectorAll('.intro').forEach(e => e.remove()); });
  }
  if (want('loader')) {
    await pg.evaluate(() => { IB.HUD.dim(1); IB.Menus.loading({ level: 2, name: 'Backyard', line: 'Level 1 cleared · 24 robots · 03:12 · +86 gems' }); IB.Menus.loadingProgress(0.7); });
    await pg.waitForTimeout(6000);
    await shot('loader', { menu: 'between-levels loader', data: { level: 2, name: 'Backyard', line: 'Level 1 cleared · 24 robots · 03:12 · +86 gems', progress: 0.7 }, note: 'its own WebGL canvas: a toon-metal gear + pinion turning on black (src/ui/loader.js)' }, { noState: true });
    await pg.waitForTimeout(2500);
    await shot('loader-2', { menu: 'between-levels loader, 2.5 s later (the gear has turned)', data: { progress: 0.7 } }, { noState: true });
    await pg.evaluate(() => new Promise(r => IB.Menus.loadingHide(r, 60)));
    await pg.evaluate(() => { IB.HUD.dim(0); });
  }
  if (want('title')) {
    await freeze(false);
    await pg.evaluate(() => __TEST__.title());
    await pg.waitForFunction(() => IB.Game.mode === 'title', null, { timeout: 300000 });
    await pg.waitForTimeout(6000);
    await shot('title-continue', { menu: 'main menu with a save slot (Continue card)' });
  }
  if (pg.logs.length) console.log('page errors:', pg.logs.slice(0, 8).join(' | '));
  await pg.context().close();

  if (want('firstrun')) {
    // a real first run: no save, and the dev-build helper (src/game/devmax.js: maxed save + level picker) kept out.
    // The page opens on the title screen (no autotest).
    const p2 = await S.open({ plan: '', mode: 'title', block: ['devmax.js'] });
    await p2.waitForTimeout(6000);
    await S.shot(p2, 'title-first-run', { screen: 'title-first-run', menu: 'main menu, first run (no save): Play / Settings', note: 'devmax.js blocked so the shipped first-run title shows' });
    if (p2.logs.length) console.log('page errors:', p2.logs.slice(0, 8).join(' | '));
    await p2.context().close();
  }
  if (want('devtitle')) {
    // what dev.html shows without autotest: the dev helper's maxed save (player level 50) and its level picker
    const p3 = await S.open({ plan: '', mode: 'title' });
    await p3.waitForTimeout(6000);
    await S.shot(p3, 'title-dev-build', { screen: 'title-dev-build', menu: 'main menu of the dev build: maxed dev save + "start on level" picker (devmax.js; not in the shipped game)' });
  }
  await S.close();
})().catch(e => { console.error(e); process.exit(1); });
