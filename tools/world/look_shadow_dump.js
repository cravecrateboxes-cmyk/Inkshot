// The REAL game's sun shadow map (shadows.js), read back from the GPU, for checking ZoneShadows.
//   node tools/world/look_shadow_dump.js <outdir> [plan ...]
// Writes <outdir>/<plan>-shadow-ref.png: every 4th texel of the 4096 x 4096 map at level start (player at the spawn
// point), depth d (0 near .. 1 far) drawn as grey = clamp(d * 2 - 0.5), top row = the light camera's up side: the
// same picture tools/gd.sh shot zones_bench.tscn -- --shadow-dump=<dir> saves for Godot.
'use strict';
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { session } = require('../ref/lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node look_shadow_dump.js <outdir> [plan ...]'); process.exit(2); }
const PLANS = process.argv.length > 3 ? process.argv.slice(3) : ['mountains'];
(async () => {
  const S = await session(OUT, { category: 'lookdump', script: 'look_shadow_dump.js' });
  for (const plan of PLANS) {
    const pg = await S.open({ plan });
    await pg.waitForTimeout(3000);
    const d = await pg.evaluate(() => {
      const R = IB.Render, s = R.sun.shadow, rt = s.map, N = rt.width, r = R.renderer, M = 1024, K = N / M;
      const out = new Uint8Array(M * M), row = new Uint8Array(N * 4);
      for (let j = 0; j < M; j++) {
        r.readRenderTargetPixels(rt, 0, N - 1 - j * K, N, 1, row);   // GL rows are bottom-up: row N - 1 is the top
        for (let i = 0; i < M; i++) { const o = i * K * 4, v = (row[o] / 255 / 16777216 + row[o + 1] / 255 / 65536 + row[o + 2] / 255 / 256 + row[o + 3] / 255) * 255 / 256; out[j * M + i] = Math.max(0, Math.min(255, Math.round((v * 2 - 0.5) * 255))); }
      }
      let s2 = ''; for (let i = 0; i < out.length; i += 0x8000) s2 += String.fromCharCode.apply(null, out.subarray(i, i + 0x8000));
      return { n: N, m: M, px: btoa(s2), player: [IB.Game.player.x, IB.Game.player.y, IB.Game.player.z], matrix: s.matrix.elements.slice(), renders: IB.Shadows.renders };
    });
    const raw = path.join(OUT, plan + '-shadow-ref.raw');
    fs.writeFileSync(raw, Buffer.from(d.px, 'base64'));
    execFileSync('python3', ['-c', 'import sys\nfrom PIL import Image\nImage.frombytes("L", (1024, 1024), open(sys.argv[1], "rb").read()).save(sys.argv[2])', raw, path.join(OUT, plan + '-shadow-ref.png')]);
    fs.unlinkSync(raw);
    S.log(plan, 'shadow map', d.n, 'player', d.player.join(','), 'renders', d.renders);
    await pg.context().close();
  }
  await S.close();
})().catch((e) => { console.error(e); process.exit(1); });
