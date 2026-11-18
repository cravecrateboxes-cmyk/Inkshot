// Shared helpers for the Inkbolt reference capture scripts (tools/ref/*.js).
// Every script serves the READ-ONLY Inkbolt checkout over http, opens Source/dev.html in headless Chromium
// (software GL), drives the IB.* / __TEST__ globals and writes JPEG screenshots plus a manifest fragment
// (<outdir>/_manifest.json) that records how to reproduce each shot in Godot.
// Nothing is ever written inside the Inkbolt checkout.
const path = require('path'), http = require('http'), fs = require('fs');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const INKBOLT = path.resolve(process.env.INKBOLT || '/home/user/inkbolt_');
// IB_GPU=1 (the AWS GPU box, tools/aws/farm.py exec --gpu): hardware GL through EGL instead of software GL
const ARGS = process.env.IB_GPU ? ['--use-gl=angle', '--use-angle=gl-egl', '--ignore-gpu-blocklist', '--enable-gpu']
  : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.json': 'application/json', '.svg': 'image/svg+xml', '.glb': 'model/gltf-binary' };

function serve() {
  return new Promise(res => {
    const s = http.createServer((req, r) => {
      const f = path.join(INKBOLT, decodeURIComponent(req.url.split('?')[0]));
      if (!f.startsWith(INKBOLT)) { r.writeHead(403); return r.end(); }
      fs.readFile(f, (e, d) => {
        if (e) { r.writeHead(404); return r.end(); }
        r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(d);
      });
    }).listen(0, () => res(s));
  });
}

// One capture session: a browser, a static server and a manifest fragment.
//   const S = await session(outDir, { script: 'viewmodel.js', category: 'viewmodel', w: 1280, h: 720 });
//   const pg = await S.open({ plan: 'mountains', extra: '&look=classic' });   // waits for play mode
//   await S.shot(pg, 'pip-idle', { weapon: 'pip', action: 'Idle', time: 0 });
//   await S.close();
async function session(outDir, o) {
  o = Object.assign({ w: 1280, h: 720, category: 'misc', script: path.basename(process.argv[1]) }, o || {});
  outDir = path.resolve(outDir);
  if (outDir.startsWith(INKBOLT + path.sep)) throw new Error('refusing to write inside the Inkbolt checkout: ' + outDir);
  fs.mkdirSync(outDir, { recursive: true });
  const server = await serve();
  const browser = await chromium.launch({ args: ARGS });
  const base = 'http://localhost:' + server.address().port + '/Source/dev.html';
  const mfPath = path.join(outDir, '_manifest.json');
  let entries = [];
  try { entries = JSON.parse(fs.readFileSync(mfPath, 'utf8')); } catch (e) { /* new */ }
  const S = { outDir, browser, server, base, entries, opts: o, t0: Date.now() };
  const save = () => fs.writeFileSync(mfPath, JSON.stringify(S.entries, null, 1));
  S.log = (...a) => console.log('[' + ((Date.now() - S.t0) / 1000).toFixed(0) + 's]', ...a);

  S.open = async (q) => {
    q = Object.assign({ plan: '', extra: '', mode: 'play', tier: 'high', bootTimeout: 900000, w: o.w, h: o.h, touch: false }, q || {});
    const ctx = await browser.newContext({ viewport: { width: q.w, height: q.h }, deviceScaleFactor: 1, hasTouch: q.touch });
    const pg = await ctx.newPage();
    pg.logs = [];
    pg.on('pageerror', e => pg.logs.push('pageerror: ' + e.message));
    pg.on('console', m => { if (m.type() === 'error') pg.logs.push('console: ' + m.text()); });
    // q.block: script names answered with an empty file (e.g. ['devmax.js'], the dev-build helper that plants a maxed save)
    if (q.block) await pg.route(u => q.block.some(b => u.pathname.endsWith('/' + b)), route => route.fulfill({ status: 200, contentType: 'text/javascript', body: '/* blocked by the capture script */' }));
    const url = base + (q.mode === 'title' ? '?' : '?autotest=1') + (q.plan ? '&plan=' + q.plan : '') + (q.extra || '');
    pg.refUrl = url.replace(/^http:\/\/localhost:\d+\//, '');
    pg.refQ = q;
    await pg.goto(url, { timeout: q.bootTimeout });
    if (q.mode === 'title') {
      await pg.waitForFunction(() => window.IB && IB.Game && IB.Game.mode === 'title' && !document.getElementById('boot'), null, { timeout: q.bootTimeout });
    } else {
      await pg.waitForFunction(() => window.__TEST__ && IB.Game.mode === 'play' && IB.Game.run && !document.getElementById('boot'), null, { timeout: q.bootTimeout });
      // fixed quality tier, no automatic step-down on the CPU renderer, player cannot die
      await pg.evaluate((t) => { const G = IB.Game; G.guard.on = false; __TEST__.setTier(t); G.player.protect = 1e9; G.settings.shake = false; }, q.tier);
    }
    S.log('booted', pg.refUrl);
    return pg;
  };

  // camera + game state read from the page at shot time (three.js conventions, see manifest "conventions")
  S.readState = (pg) => pg.evaluate(() => {
    const G = IB.Game, R = IB.Render, c = R.camera, r3 = v => Math.round(v * 1000) / 1000;
    if (!G || !R || !c) return {};
    const out = {
      mode: G.mode, plan: G.plan && G.plan.id, level: G.plan && G.plan.level, planName: G.plan && G.plan.name, themeId: G.plan && G.plan.themeId,
      zone: G.zone, tier: R.tier,
      camera: { pos: [r3(c.position.x), r3(c.position.y), r3(c.position.z)], yaw: r3(c.rotation.y), pitch: r3(c.rotation.x), roll: r3(c.rotation.z),
        fovVertical: r3(c.fov), aspect: r3(c.aspect), near: c.near, far: c.far, fovSettingHorizontal: R.baseFov, fovMul: r3(R.fovMul) },
      vmCamera: { fovVertical: r3(R.vmCam.fov), near: R.vmCam.near, far: R.vmCam.far }
    };
    if (G.player) out.player = { pos: [r3(G.player.x), r3(G.player.y), r3(G.player.z)], yaw: r3(G.player.yaw), pitch: r3(G.player.pitch) };
    if (G.level && G.level.zones && G.level.zones[G.zone]) { const z = G.level.zones[G.zone]; out.zoneInfo = { map: z.plan && z.plan.map, ox: z.ox, oz: z.oz, w: z.w, h: z.h }; }
    if (G.ws) out.weaponInHand = G.ws.cur;
    return out;
  });

  // take one JPEG (quality 90) and record it; meta = whatever identifies the shot (weapon, action, enemy, ...)
  S.shot = async (pg, name, meta, so) => {
    so = so || {};
    const file = name + '.jpg';
    const st = so.noState ? {} : await S.readState(pg);
    await pg.screenshot(Object.assign({ path: path.join(outDir, file), type: 'jpeg', quality: 90, timeout: 300000 }, so.clip ? { clip: so.clip } : {}));
    const e = Object.assign({ file: (o.category ? o.category + '/' : '') + file, category: o.category, script: 'tools/ref/' + o.script,
      env: so.env || o.env || {}, url: pg.refUrl, viewport: [pg.viewportSize().width, pg.viewportSize().height] }, st, meta || {});
    S.entries = S.entries.filter(x => x.file !== e.file); S.entries.push(e); save();
    S.log('shot', file);
    return e;
  };
  // record an image made outside S.shot (a joined strip)
  S.record = (file, meta) => { const e = Object.assign({ file: (o.category ? o.category + '/' : '') + file, category: o.category, script: 'tools/ref/' + o.script }, meta || {}); S.entries = S.entries.filter(x => x.file !== e.file); S.entries.push(e); save(); return e; };

  S.close = async () => { save(); await browser.close(); server.close(); };
  return S;
}

// Take over the frame loop: afterwards __step(n) runs n game frames of exactly 1/60 s each, so a shot lands on an exact
// moment and nothing moves between screenshots (same trick as Inkbolt's vfx-shots.js). Only the LAST frame of a
// __step call is drawn (a software-GL frame costs seconds); __step(n, true) draws every frame, __step(n, false, true) none.
async function takeOverLoop(pg) {
  await pg.evaluate(() => { window.__q = null; window.requestAnimationFrame = cb => { window.__q = cb; return 1; }; });
  await pg.waitForFunction(() => !!window.__q, null, { timeout: 300000 });
  await pg.evaluate(() => {
    window.__now = performance.now();
    const R = IB.Render, draw = R.render;
    window.__step = (n, drawAll, noDraw) => {
      n = n || 1;
      for (let i = 0; i < n; i++) {
        const cb = window.__q; window.__q = null; if (!cb) break;
        window.__now += 1000 / 60;
        R.render = (!noDraw && (drawAll || i === n - 1)) ? draw : function () {};
        try { cb(window.__now); } finally { R.render = draw; }
      }
    };
  });
}

// no robots, no waves (map / viewmodel shots)
async function clearRobots(pg, keepSpawn) {
  await pg.evaluate((keepSpawn) => {
    const G = IB.Game, AI = IB.AI;
    if (!keepSpawn && !AI._spawnOrig) { AI._spawnOrig = AI.spawn; AI.spawn = function () { return null; }; }
    AI.robots.forEach(r => { if (r.on) { r.on = false; r.state = 'off'; } });
    if (IB.Troops && IB.Troops.list) IB.Troops.list.forEach(t => { t.on = false; });
    G.level.zones.forEach(z => { z.queue.length = 0; z.plan = Object.assign({}, z.plan, { waves: [[]] }); z.wave = 0; });
    G.run.started = false; G.run.introT = 1e9;
  }, !!keepSpawn);
}

async function hideUI(pg, hide) {
  await pg.evaluate((hide) => { ['hud', 'touch', 'menuBtn', 'pauseBtn'].forEach(id => { const el = document.getElementById(id); if (el) el.style.visibility = hide ? 'hidden' : ''; }); }, hide !== false);
}

// join images left to right into one JPEG strip (python + PIL); labels are drawn under each frame
// crop (optional): { x, y, width, height } in source pixels, applied to every frame first
function strip(files, out, labels, height, crop) {
  const { execFileSync } = require('child_process');
  const code = `
import sys, json
from PIL import Image, ImageDraw, ImageFont
files, out, labels, H, crop = json.loads(sys.argv[1])
ims = [Image.open(f).convert('RGB') for f in files]
if crop: ims = [im.crop((crop['x'], crop['y'], crop['x'] + crop['width'], crop['y'] + crop['height'])) for im in ims]
ims = [im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS) for im in ims]
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception: font = ImageFont.load_default()
W = sum(i.width for i in ims) + 4 * (len(ims) - 1)
sheet = Image.new('RGB', (W, H + 24), (18, 18, 20)); d = ImageDraw.Draw(sheet); x = 0
for im, lab in zip(ims, labels):
    sheet.paste(im, (x, 0)); d.text((x + 4, H + 3), lab, font=font, fill=(235, 235, 235)); x += im.width + 4
sheet.save(out, 'JPEG', quality=90)
`;
  execFileSync('python3', ['-c', code, JSON.stringify([files, out, labels || files.map(() => ''), height || 360, crop || null])]);
}

module.exports = { session, takeOverLoop, clearRobots, hideUI, strip, INKBOLT, ARGS };
