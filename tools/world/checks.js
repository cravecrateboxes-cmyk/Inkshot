// Check values computed by Inkbolt's own code on a built level: nav grids, flow fields, flow directions, floorAt,
// groundAt, box queries, rays, sight lines, zoneAt. Self-contained (no closure), so the same function runs in Node
// (export_world.js, on the level built there) and inside the real game's page (browser_dump.js: ibChecks.toString()).
// Typed arrays are returned raw under *Data keys; pack() turns them into base64 blocks and / or SHA-256 digests.
'use strict';
function ibChecks(IB, level) {
  function rng(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const Z = IB.Zones;
  const world = level.world, R = rng(0x1B0C + level.zones.length * 7 + world.boxes.length), C = { zones: [], floor: [], ground: [], rays: [], query: [] };
  level.zones.forEach(function (z) {
    const N = z.nav, NC = N.nx * N.nz, NL = N.layers || 1, zc = { nx: N.nx, nz: N.nz, layers: N.layers || 0, blockedData: N.blocked.slice(), open: [] };
    for (let L = 0; L < NL; L++) { let n = 0; for (let c = 0; c < NC; c++) if (!N.blocked[L * NC + c]) n++; zc.open.push(n); }
    if (N.h) zc.hData = N.h.slice();
    // flow fields: the zone entry, the exit gate's inner side, and (layered zones) the highest pickup / spawn
    const targets = [[z.entry.x, z.entry.z, 0], [z.exitGate.x, z.exitGate.z + 1.5, 0]];
    let hi = null; z.spawns.concat(z.pickups).forEach(function (s) { if (s.y > 0.5 && (!hi || s.y > hi.y)) hi = s; });
    if (hi) targets.push([hi.x, hi.z, hi.y]);
    targets.push([z.ox + z.w * (0.2 + 0.6 * R()), z.oz + z.h * (0.2 + 0.6 * R()), 0]);
    zc.flow = targets.map(function (t) {
      Z.flowField(z, t[0], t[1], t[2]);
      const d = N.dist, f = { t: t, distData: d.slice(), reach: 0, max: 0, samples: [], dirs: [] };
      for (let i = 0; i < d.length; i++) if (d[i] < 32767) { f.reach++; if (d[i] > f.max) f.max = d[i]; }
      for (let k = 0; k < 50; k++) { const n = Math.floor(R() * d.length); f.samples.push(n, d[n]); }
      for (let k = 0; k < 40; k++) {
        const x = z.ox + R() * z.w, zz = z.oz + R() * z.h, y = N.layers ? world.floorAt(x, zz, k % 3 ? 1e9 : 0.3) : 0, o = { x: 0, z: 0 };
        const ok = Z.flowDir(z, x, zz, o, y);
        f.dirs.push(x, zz, y, ok ? 1 : 0, ok ? o.x : 0, ok ? o.z : 0);
      }
      return f;
    });
    zc.navNode = []; zc.isOpen = [];
    for (let k = 0; k < 60; k++) {
      const x = z.ox - 1 + R() * (z.w + 2), zz = z.oz - 1 + R() * (z.h + 2), y = [0, 0, 1.2, 3, 4.5][k % 5];
      zc.navNode.push(x, zz, y, Z.navNode(z, x, zz, y)); zc.isOpen.push(Z.isOpen(z, x, zz) ? 1 : 0);
    }
    C.zones.push(zc);
  });
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  level.zones.forEach(function (z) { x0 = Math.min(x0, z.ox); x1 = Math.max(x1, z.ox + z.w); z0 = Math.min(z0, z.oz); z1 = Math.max(z1, z.oz + z.h); });
  z0 -= 26; x0 -= 3; x1 += 3; z1 += 2;
  const YS = [1e9, 0.3, 1.0, 2.5, 4.2, 8];
  for (let k = 0; k < 200; k++) {
    const x = x0 + R() * (x1 - x0), z = z0 + R() * (z1 - z0), y = YS[k % YS.length];
    C.floor.push(x, z, y, world.floorAt(x, z, y));
    if (k < 80) { C.ground.push(x, z, world.groundAt(x, z)); const n = world.groundNormal(x, z); C.ground.push(n.x, n.y, n.z); }
  }
  const tmp = [];
  for (let k = 0; k < 60; k++) {
    const x = x0 + R() * (x1 - x0), z = z0 + R() * (z1 - z0), r = 0.3 + R() * 3;
    world.query(x - r, z - r, x + r, z + r, tmp);
    C.query.push(x - r, z - r, x + r, z + r, tmp.length, tmp.reduce(function (s, b) { return s + b.id; }, 0), tmp.length ? tmp[0].id : -1);
  }
  for (let k = 0; k < 160; k++) {
    // directions without trigonometry: Math.sin / cos may differ in the last bit between JS engines, sqrt may not
    const ox = x0 + R() * (x1 - x0), oz = z0 + R() * (z1 - z0), oy = 0.2 + R() * 4;
    let dx = R() * 2 - 1, dy = (R() * 2 - 1) * 0.7, dz = R() * 2 - 1; const dl = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1; dx /= dl; dy /= dl; dz /= dl;
    const maxT = 5 + R() * 80, skip = k % 9 === 0 ? 'gate' : null;
    const h = world.ray(ox, oy, oz, dx, dy, dz, maxT, skip);
    C.rays.push(ox, oy, oz, dx, dy, dz, maxT, skip ? 1 : 0, h ? h.t : -1, h ? (h.box ? h.box.id : -1) : -2, h ? h.nx : 0, h ? h.ny : 0, h ? h.nz : 0);
    if (k < 60) { const bx = ox + dx * maxT * 0.5, by = Math.max(0.2, oy + dy * maxT * 0.5), bz2 = oz + dz * maxT * 0.5; C.rays.push(world.los(ox, oy, oz, bx, by, bz2) ? 1 : 0); } else C.rays.push(-1);
  }
  // gates: the exit gate of zone 0 opened then shut again leaves the nav grid as built (gate boxes never block it)
  C.zoneAt = [];
  for (let k = 0; k < 40; k++) { const x = x0 + R() * (x1 - x0), z = z0 + R() * (z1 - z0); C.zoneAt.push(x, z, Z.zoneAt(level, x, z)); }
  return C;
}

// *Data typed arrays -> digest under the bare key (+ the block itself when `full`)
ibChecks.pack = function (C, full, blk, sha) {
  (function walk(o) {
    if (!o || typeof o !== 'object') return;
    if (Array.isArray(o)) { o.forEach(walk); return; }
    Object.keys(o).forEach(function (k) {
      const v = o[k];
      if (/Data$/.test(k) && ArrayBuffer.isView(v)) { o[k.slice(0, -4)] = sha(v); if (full) o[k] = blk(v); else delete o[k]; }
      else walk(v);
    });
  })(C);
  return C;
};
module.exports = ibChecks;
