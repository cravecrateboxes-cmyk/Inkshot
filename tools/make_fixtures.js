// Generates the parity fixtures for the GDScript port of the Inkbolt core logic.
// Run: node tools/make_fixtures.js   ->  game/tests/fixtures/*.json
// Loads the JS data tables and core modules (they attach to globalThis.IB) and records many input -> output cases per
// module. game/tests/run_core_tests.gd replays every case against game/scripts/core/ink/*.gd.
//
// Case shape: { name, fn, args, out, repeat?, mutates? }
//   fn       the JS function name (camelCase) on the module the fixture file is named after (one file per module)
//   args     positional arguments (JSON). Tagged objects are rebuilt on both sides:
//              {"$rng": {seed: n}} | {"$rng": {seq: [..]}}   a seeded / fixed-sequence RNG (one object per case)
//              {"$weapon": id}  IB.WEAPONS[id]      {"$enemy": id}  IB.ENEMIES[id]      {"$inf": 1}  Infinity
//   repeat   call the function n times with the same (stateful) arguments; out is the array of results
//   mutates  indexes of args that are mutated by the call; out is then {ret, after: [args...]}
//   out      JSON of the result (Infinity -> "Infinity", undefined -> null)
// Pseudo functions (applyModsView, shieldSim, gearSim, storeSim, mulberryN, ...) are implemented on both sides.
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '../reference/inkbolt-js');
const OUT = path.join(__dirname, '../game/tests/fixtures');
globalThis.IB = {};
for (const f of ['weapons', 'assets', 'loot', 'skills', 'upgrades', 'unlocks', 'enemies', 'levels', 'levelplans']) require(path.join(R, 'data', f + '.js'));
for (const f of ['rng', 'damage', 'loot', 'gems', 'gunlevel', 'gunskins', 'loadout', 'skills', 'upgrades', 'saves']) require(path.join(R, 'core', f + '.js'));
fs.mkdirSync(OUT, { recursive: true });

const W = IB.WEAPONS, WIDS = Object.keys(W), TYPES = Object.keys(IB.LOOT.types), RARS = IB.LOOT.rarities.map(r => r.id);
const ENEMIES = Object.keys(IB.ENEMIES), BOSSES = Object.keys(IB.BOSSES), SKILL_IDS = IB.SKILLS.map(s => s.id), UPG_IDS = IB.UPGRADES.map(u => u.id);
const clone = o => JSON.parse(JSON.stringify(o === undefined ? null : o));
const seqRng = vals => { let i = 0; return () => vals[i++ % vals.length]; };

// ---- argument tags ----
function build(v) {
  if (Array.isArray(v)) return v.map(build);
  if (v && typeof v === 'object') {
    if ('$rng' in v) return v.$rng.seed !== undefined ? IB.RNG.mulberry32(v.$rng.seed) : seqRng(v.$rng.seq);
    if ('$weapon' in v) return W[v.$weapon];
    if ('$enemy' in v) return IB.ENEMIES[v.$enemy];
    if ('$inf' in v) return Infinity;
    const o = {}; for (const k in v) o[k] = build(v[k]); return o;
  }
  return v;
}
const encode = x => JSON.parse(JSON.stringify(x === undefined ? null : x, (k, v) => v === Infinity ? 'Infinity' : v === -Infinity ? '-Infinity' : (typeof v === 'number' && v !== v) ? 'NaN' : v));

// ---- pseudo functions (module-specific helpers implemented identically in run_core_tests.gd) ----
const view = (o, keys) => { const r = {}; keys.forEach(k => { r[k] = o[k]; }); return r; };
const pseudo = {
  rng: {
    mulberryN: (seed, n) => { const r = IB.RNG.mulberry32(seed), a = []; for (let i = 0; i < n; i++) a.push(r()); return a; }
  },
  loot: {
    applyModsView: (def, mods) => {
      const d = IB.Loot.applyMods(def, mods), o = view(d, ['recoil', 'recoilH', 'spreadHip', 'spreadAim', 'aimZoom', 'optic', 'acid', 'acidDur', 'quiet', 'can', 'mag', 'reload', 'damage']);
      o.modKeys = Object.keys(d.mods).sort(); return o;
    },
    // steps: absorb {dmg} | tick {dt} | kill ; returns each step's result then the final state
    shieldSim: (item, steps) => {
      const L = IB.Loot, st = L.shieldState(item), res = [];
      steps.forEach(s => { res.push(s.op === 'absorb' ? L.absorb(st, s.dmg) : s.op === 'tick' ? L.tickShield(st, s.dt) : L.shieldKill(st)); });
      return { res, state: st };
    },
    // steps on a gear object: add {item, cap?} | attach {wid, id} | detach {wid, slot} | discard {id} | equip {slot, id} | prune {owned}
    gearSim: (gear, steps) => {
      const L = IB.Loot, res = [];
      steps.forEach(s => {
        if (s.op === 'add') res.push(L.addItem(gear, s.item, s.cap));
        else if (s.op === 'attach') res.push(L.attach(gear, s.wid, W[s.wid], s.id));
        else if (s.op === 'detach') res.push(L.detach(gear, s.wid, s.slot));
        else if (s.op === 'discard') res.push(L.discard(gear, s.id));
        else if (s.op === 'equip') res.push(L.equipWorn(gear, s.slot, s.id));
        else if (s.op === 'prune') res.push(L.prune(gear, s.owned));
        else if (s.op === 'weaponItems') res.push(L.weaponItems(gear, s.wid));
        else if (s.op === 'attachedTo') res.push(L.attachedTo(gear, s.id));
        else if (s.op === 'wornSlot') res.push(L.wornSlot(gear, s.id));
        else if (s.op === 'worn') res.push(L.worn(gear, s.slot));
        else if (s.op === 'find') res.push(L.find(gear, s.id));
      });
      return { res, gear };
    }
  },
  saves: {
    // steps on a memory backend: set {key, raw} | save {slot, now} | load {id} | listSlots | freeSlot | newest | loadSettings |
    // saveSettings {s} | remove {id} | resetAll | get {key} (parsed) | keys
    storeSim: (steps) => {
      const be = IB.Saves.memoryBackend(); let now = 0;
      const st = IB.Saves.create(be, () => now), res = [];
      steps.forEach(s => {
        if (s.op === 'set') { be.setItem(s.key, s.raw); res.push(null); }
        else if (s.op === 'save') { now = s.now; try { res.push(st.save(s.slot)); } catch (e) { res.push('throws'); } }
        else if (s.op === 'load') res.push(st.load(s.id));
        else if (s.op === 'listSlots') res.push(st.listSlots());
        else if (s.op === 'freeSlot') res.push(st.freeSlot());
        else if (s.op === 'newest') res.push(st.newest());
        else if (s.op === 'loadSettings') res.push(st.loadSettings());
        else if (s.op === 'saveSettings') res.push(st.saveSettings(s.s));
        else if (s.op === 'remove') { st.remove(s.id); res.push(null); }
        else if (s.op === 'resetAll') { st.resetAll(); res.push(null); }
        else if (s.op === 'get') { const raw = be.getItem(s.key); res.push(raw === null ? null : JSON.parse(raw)); }
        else if (s.op === 'keys') res.push(be.keys().sort());
      });
      return res;
    }
  },
  data: {
    ownedWeapons: h => IB.ownedWeapons(h), unlocksAt: l => IB.unlocksAt(l), unlockLevelOf: id => IB.unlockLevelOf(id),
    xpNeed: n => IB.XP.need(n), xpClear: L => IB.XP.clear(L), xpMapMul: L => IB.XP.mapMul(L), crawlerShare: L => IB.crawlerShare(L),
    bossForLevel: L => IB.LEVELS[L] ? IB.LEVELS[L].boss : null
  },
  loadout: {
    reserveCapMul: (def, mul) => { const old = IB.AMMO_MUL; IB.AMMO_MUL = mul; try { return IB.Loadout.reserveCap(def); } finally { IB.AMMO_MUL = old; } },
    ammoFullMul: (guns, mul) => { const old = IB.AMMO_MUL; IB.AMMO_MUL = mul; try { return IB.Loadout.ammoFull(guns); } finally { IB.AMMO_MUL = old; } }
  },
  gunlevel: {
    rocketCapMul: (torpedo, mul) => { const old = IB.AMMO_MUL; IB.AMMO_MUL = mul; try { return IB.GunLevel.rocketCap(torpedo); } finally { IB.AMMO_MUL = old; } }
  }
};
const MODS = { rng: IB.RNG, damage: IB.Damage, loot: IB.Loot, gems: IB.Gems, gunlevel: IB.GunLevel, gunskins: IB.GunSkinData, loadout: IB.Loadout, skills: IB.Skills, upgrades: IB.Upgrades, saves: IB.Saves, data: {} };

const files = {};
function add(mod, fn, args, extra) {
  const spec = clone(args), o = extra || {};
  const f = (pseudo[mod] && pseudo[mod][fn]) || MODS[mod][fn];
  if (typeof f !== 'function') throw new Error('no function ' + mod + '.' + fn);
  const a = build(clone(spec));
  const call = () => f.apply(MODS[mod], a);
  let out;
  if (o.repeat) { out = []; for (let i = 0; i < o.repeat; i++) out.push(call()); }
  else out = call();
  const c = { name: mod + '.' + fn + (o.label ? '[' + o.label + ']' : ''), fn, args: spec };
  if (o.repeat) c.repeat = o.repeat;
  if (o.mutates) { c.mutates = o.mutates; out = { ret: out, after: o.mutates.map(i => a[i]) }; }
  c.out = encode(out);
  (files[mod] = files[mod] || []).push(c);
  return out;
}
const seeds = [1, 7, 42, 99, 2024, 123456789, 4294967295];
const R_ = seed => ({ $rng: { seed } }), S_ = vals => ({ $rng: { seq: vals } });
const rangeN = (a, b) => { const o = []; for (let i = a; i <= b; i++) o.push(i); return o; };

// ================= rng =================
for (const s of [0, 1, 7, 42, 12345, 2147483648, 3735928559, 4294967295, -1, 4294967296 + 5]) add('rng', 'mulberryN', [s, 64]);
for (const s of seeds) {
  add('rng', 'pick', [R_(s), ['a', 'b', 'c', 'd', 'e']], { repeat: 20 });
  add('rng', 'pick', [R_(s), []], { label: 'empty' });
  add('rng', 'range', [R_(s), 3, 7.5], { repeat: 10 });
  add('rng', 'range', [R_(s), -2, 2], { repeat: 10 });
  add('rng', 'int', [R_(s), 1, 6], { repeat: 30 });
  add('rng', 'int', [R_(s), -5, 5], { repeat: 30 });
  add('rng', 'int', [R_(s), 4, 4], { repeat: 5, label: 'single' });
  add('rng', 'shuffle', [R_(s), rangeN(1, 10)], { repeat: 5 });
  add('rng', 'shuffle', [R_(s), []], { label: 'empty' });
  add('rng', 'shuffle', [R_(s), ['x']], { label: 'one' });
}

// ================= damage =================
for (const L of [0, 1, 2, 5, 10, 20, 21, 30, 39, 40, 41, 45, 50, 51, 52, 60, 72]) {
  add('damage', 'enemyHpMul', [L]); add('damage', 'enemyDmgMul', [L]); add('damage', 'enemyTempo', [L]);
  add('damage', 'levelRegenPct', [L]); add('damage', 'enemyPressure', [L]); add('damage', 'attackTokens', [L]);
  add('damage', 'closeCap', [L]); add('damage', 'crowdCap', [L]); add('damage', 'lateBoom', [L || 1]);
  for (const e of ENEMIES) add('damage', 'enemyAt', [{ $enemy: e }, L || 1], { label: e + ' L' + L });
  for (const zi of [0, 1, 2, 3]) add('damage', 'lateChunk', [L, zi]);
}
for (let lv = 0; lv <= 60; lv++) add('damage', 'playerMaxHp', [lv]);
for (let i = 0; i < 60; i++) add('damage', 'sloppyAim', [i]);
for (const f of [0, 0.1, 0.29, 0.3, 0.54, 0.55, 0.79, 0.8, 1]) add('damage', 'healthPlan', [f]);
for (const cls of ['pistol', 'smg', 'rifle', 'shotgun', 'sniper', 'melee', 'launcher'])
  for (const d of [0, 5, 8, 10, 15, 20, 25, 30, 35, 45, 60, 100]) add('damage', 'falloff', [cls, d], { label: cls + ' ' + d });
for (const id of WIDS) for (const zone of ['body', 'core', 'head']) for (const dist of [0, 12, 40]) {
  add('damage', 'hit', [{ weapon: { $weapon: id }, dist, zone, dmgLevel: 2, coreLevel: 1, critLevel: 0 }], { label: id + ' ' + zone + ' ' + dist });
}
for (const id of ['pip', 'buzz', 'longtom', 'brick']) for (const zone of ['body', 'core', 'head']) for (const crit of [0, 1, 3, 5]) for (const vals of [[0.0], [0.5], [0.99]])
  add('damage', 'hit', [{ weapon: { $weapon: id }, dist: 18, zone, dmgLevel: 3, coreLevel: 2, critLevel: crit, rng: S_(vals), blinded: crit % 2 === 1, pierceIndex: crit }], { label: 'crit ' + id + zone + crit + vals[0] });
add('damage', 'hit', [{ weapon: { $weapon: 'rivet' }, dist: 30, zone: 'body', critLevel: 2, rng: R_(5) }], { repeat: 40, label: 'seeded crits' });
add('damage', 'hit', [{ weapon: { $weapon: 'pip' }, pierceIndex: 2 }], { label: 'pierce' });
for (const [mx, rad, d, ex, cov] of [[120, 4, 0, 0.7, false], [120, 4, 2, 0.7, true], [150, 5, 5, 1, false], [150, 5, 4.99, 1, true], [100, 3, 1, 0, false], [100, 3, 1, 2, false], [100, 0, 0, 1, false], [100, 3, -1, 1, false], [100, 3, 3, 1, false]])
  add('damage', 'splash', [mx, rad, d, ex, cov]);
add('damage', 'splash', [100, 4, 1], { label: 'defaults' });
add('damage', 'splash', [100, 4, 1, null, true], { label: 'undefined exponent' });
for (const bl of [0, 1, 2, 3]) { add('damage', 'blastRadius', [4, bl]); for (const d of [0, 1, 2.5, 4, 4.8, 5.5, 6, 7]) for (const cov of [false, true]) { add('damage', 'rocketSplash', [d, bl, cov]); add('damage', 'frag', [d, bl, cov]); } }
for (const d of [0, 5, 10, 10.1, 20]) for (const cov of [false, true]) add('damage', 'flashDamage', [d, cov]);
for (const s of [0, 10, 99, 100, 200]) add('damage', 'selfDamage', [s]);
for (const d of [0, 2, 5, 6, 8, -1]) for (const R2 of [0, 6, 8]) add('damage', 'knockback', [d, R2]);
add('damage', 'knockback', [2, 6, 12], { label: 'max' });
add('damage', 'blindDuration', [true]); add('damage', 'blindDuration', [false]);
for (const d of [0, 3, 6, 11.9, 12, 13]) for (const ang of [0, 20, 69, 70, 71]) for (const [los, fm, rf] of [[true, 1, false], [true, 0.7, false], [true, 0.4, true], [false, 1, false]])
  add('damage', 'flashPlayer', [d, ang, los, fm, rf]);
add('damage', 'flashPlayer', [3, 10, true], { label: 'defaults' });
for (const [hp, dmg, br] of [[0, 10, false], [-5, 10, false], [50, 20, false], [50, 50, false], [50, 80, false], [50, 5, true], [0, 5, true]]) add('damage', 'shield', [hp, dmg, br]);
for (const open of [false, true]) for (const sn of [false, true]) add('damage', 'bossShell', [100, open, sn]);
for (const id of ['dagger', 'nunchucks', 'katana', 'eaxe', 'pip'])
  for (const combo of [0, 1, 2]) for (const charged of [false, true]) for (const first of [true, false]) for (const edge of [0, 2]) add('damage', 'melee', [{ weapon: { $weapon: id }, combo, charged, first, edgeLevel: edge, blinded: edge > 0 }], { label: id + combo + charged + first + edge });
add('damage', 'melee', [{ weapon: { $weapon: 'katana' }, combo: 2 }], { label: 'first undefined' });
for (const [d, m, c] of [[24, 100, false], [25, 100, false], [26, 100, false], [1, 100, true], [0, 0, false]]) add('damage', 'staggers', [d, m, c]);
add('damage', 'staggers', [10, 100], { label: 'charged default' });

// ================= gems =================
add('gems', 'value', [{ chip: 3, shard: 2, core: 1 }]); add('gems', 'value', [{}]); add('gems', 'value', [{ core: 2 }]);
for (const e of ENEMIES) {
  add('gems', 'isShardTier', [e]);
  for (const L of [1, 3, 4, 5, 10, 20, 33, 50]) for (const p of [0, 1, 2, 3, 5]) add('gems', 'robotDrop', [e, L, p], { label: e + ' L' + L + ' p' + p });
}
add('gems', 'isShardTier', ['nope']);
for (const b of BOSSES) for (const p of [0, 1, 2, 3, 5]) add('gems', 'bossDrop', [b, p], { label: b + ' p' + p });
for (const L of [0, 1, 5, 10, 20, 50]) add('gems', 'clearBonus', [L]);
for (const n of [0, 3, 18, 100, 1001]) { add('gems', 'noDeathBonus', [n]); add('gems', 'replay', [n]); }
add('gems', 'mixFromZones', [[{ spawns: [{ type: 'crawler' }, { type: 'drone' }] }, { spawns: [{ type: 'crawler' }] }]]);
for (let L = 1; L <= 20; L++) {
  const info = IB.LEVELS[L];
  for (const [nd, press, rep] of [[true, 0, false], [false, 0, false], [true, 2, false], [true, 0, true], [false, 4, true]])
    add('gems', 'levelIncome', [L, { mix: info.mix, boss: info.boss, noDeath: nd, pressLevel: press, replay: rep }], { label: 'L' + L + ' ' + nd + press + rep });
}
add('gems', 'levelIncome', [33, { mix: { crawler: 10 }, boss: null }], { label: 'explicit mix' });
add('gems', 'levelIncome', [5, { mix: IB.LEVELS[5].mix }], { label: 'boss from level' });
add('gems', 'levelIncome', [10, { mix: IB.LEVELS[10].mix }], { label: 'boss from level 10' });
add('gems', 'levelIncome', [2, { level: { zones: [{ spawns: [{ type: 'crawler' }, { type: 'gunner' }] }], boss: null } }], { label: 'generated level' });
for (const L of [1, 5, 10, 15, 20, 25]) add('data', 'bossForLevel', [L]);

// ================= loot =================
for (const kind of ['shield', 'mod', 'nope']) for (let L = 0; L <= 60; L += (L < 30 ? 1 : 5)) add('loot', 'levelMul', [kind, L]);
for (let L = 0; L <= 80; L++) add('loot', 'rarityOdds', [L]);
for (const L of [1, 4, 8, 10, 14, 20, 21, 30, 40, 50, 70]) for (const s of seeds.slice(0, 4)) add('loot', 'rollRarity', [R_(s), L], { repeat: 60, label: 'L' + L + ' seed' + s });
for (const c of [0, 1, 2, 3, 4, 5, 6, 12]) {
  add('loot', 'allowedTypes', [{ cleared: c }]);
  add('loot', 'rollType', [R_(c + 3), { cleared: c }], { repeat: 60, label: 'cleared' + c });
}
add('loot', 'rollType', [R_(9), { cleared: 9, exclude: ['shield', 'armor', 'mag'] }], { repeat: 60, label: 'exclude' });
add('loot', 'allowedTypes', [{}], { label: 'empty ctx' });
for (const type of ['shield', 'grip', 'armor']) for (const rar of RARS) for (const L of [1, 8, 20, 30, 50]) for (const s of [3, 8])
  add('loot', 'rollPerk', [type, rar, L, R_(s)], { repeat: 5, label: type + rar + L });
for (const type of TYPES) for (const rar of RARS) for (const L of [0, 1, 3, 5, 10, 20, 21, 30, 40, 50, 60]) {
  add('loot', 'makeItem', [type, rar, L, R_(L * 31 + 5)], { label: type + ' ' + rar + ' L' + L });
}
for (const type of TYPES) for (const rar of RARS) for (const v of [0, 0.5, 0.999]) add('loot', 'makeItem', [type, rar, 25, S_([v])], { label: 'seq ' + type + rar + v });
add('loot', 'makeItem', ['shield', 'epic', 1, S_([0, 0, 0, 0.1, 0.5])], { label: 'epic overcharge' });
add('loot', 'makeItem', ['shield', 'legendary', 6, S_([0, 0, 0, 0.9, 0.5])], { label: 'legendary nova' });
for (const rar of RARS) for (let i = 0; i < 12; i++) add('loot', 'makeItem', ['shield', rar, 8, S_([0.5, 0.5, 0.5, i / 11, 0.5])], { label: 'perk sweep ' + rar + i });
for (const L of [1, 4, 10, 20, 35, 50]) for (const ctx of [{ level: L, cleared: 0 }, { level: L, cleared: 4 }, { level: L, cleared: 10 }, { level: L, cleared: 10, chance: 1 }, { level: L, cleared: 10, chance: 1, exclude: ['shield'] }, { chance: 1 }])
  add('loot', 'rollDrop', [R_(L * 7 + 1), ctx], { repeat: 120, label: JSON.stringify(ctx) });
add('loot', 'rollDrop', [S_([0.9]), { level: 5 }], { label: 'no drop' });
add('loot', 'rollDrop', [S_([0.01, 0.5, 0.99]), { level: 5, cleared: 9 }], { label: 'forced' });
for (const type of TYPES) for (const rar of RARS) for (const vals of [[0.0], [0.2], [0.34], [0.6], [0.9]]) add('loot', 'dropRarity', [type, rar, S_(vals)], { label: type + rar + vals[0] });
for (let lv = 0; lv <= 30; lv++) add('loot', 'bagCap', [lv]);
add('loot', 'bagCap', [2.7]);
// item display / model helpers on generated items
const SAMPLE = [];
{ const r = IB.RNG.mulberry32(77); for (const type of TYPES) for (const rar of RARS) for (const L of [1, 12, 30]) SAMPLE.push(IB.Loot.makeItem(type, rar, L, r)); }
SAMPLE.forEach((it, i) => {
  add('loot', 'modelOf', [it], { label: 'item' + i }); add('loot', 'statLines', [it], { label: 'item' + i }); add('loot', 'summary', [it], { label: 'item' + i });
  add('loot', 'slotOf', [it], { label: 'item' + i }); add('loot', 'isAttachment', [it], { label: 'item' + i }); add('loot', 'isWorn', [it], { label: 'item' + i });
  add('loot', 'armorOf', [it], { label: 'item' + i }); add('loot', 'armorCut', [it, 40], { label: 'item' + i });
  if (it.perk) { add('loot', 'perkLine', [it], { label: 'item' + i, mutates: [0] }); add('loot', 'novaBuff', [it], { label: 'item' + i, mutates: [0] }); }
});
add('loot', 'modelOf', [null], { label: 'null' }); add('loot', 'slotOf', [null], { label: 'null' }); add('loot', 'armorOf', [null], { label: 'null' }); add('loot', 'armorCut', [null, 33], { label: 'null' });
add('loot', 'perkLine', [{ type: 'shield', rarity: 'legendary', stats: {}, perk: { id: 'nova', v: 40, radius: 6 } }], { label: 'old nova', mutates: [0] });
add('loot', 'perkLine', [{ type: 'shield', rarity: 'epic', stats: {}, perk: { id: 'overcharge', v: 0.5 } }], { label: 'overcharge default secs', mutates: [0] });
add('loot', 'statLines', [{ type: 'acid', rarity: 'common', stats: { acid: 0.2, dur: 2 } }], { label: 'old acid' });
add('loot', 'statLines', [{ type: 'unknown', rarity: 'common', stats: {} }], { label: 'unknown' });
for (const sl of ['grip', 'scope', 'muzzle', 'mag', 'shield', 'armor', 'zzz']) add('loot', 'typeForSlot', [sl]);
for (const id of WIDS) {
  add('loot', 'slotsFor', [id, { $weapon: id }]);
  for (const type of TYPES) add('loot', 'compatible', [{ type }, id, { $weapon: id }], { label: type + ' on ' + id });
}
add('loot', 'slotsFor', ['sg', { cls: 'shotgun', mag: 6, reload: 0.5 }], { label: 'shotgun' });
add('loot', 'slotsFor', ['blade', { cls: 'melee', mag: 0 }], { label: 'melee' });
add('loot', 'compatible', [null, 'pip', { $weapon: 'pip' }], { label: 'null item' });
add('loot', 'compatible', [{ type: 'grip' }, 'pip', null], { label: 'null def' });
{
  const r = IB.RNG.mulberry32(5), mk = (t, rar, L) => IB.Loot.makeItem(t, rar, L, r);
  const combos = [
    {}, { grip: mk('grip', 'rare', 1) }, { scope: mk('scope', 'rare', 1) }, { muzzle: mk('acid', 'epic', 1) }, { mag: mk('mag', 'legendary', 8) },
    { grip: mk('grip', 'epic', 20), scope: mk('scope', 'legendary', 20), muzzle: mk('acid', 'common', 20), mag: mk('mag', 'common', 20) },
    { muzzle: mk('shock', 'rare', 5) }, { muzzle: mk('blast', 'epic', 5) }, { muzzle: mk('void', 'legendary', 5) },
    { muzzle: { type: 'acid', stats: { acid: 0.2, dur: 2 } } }, { mag: { type: 'mag', stats: { mag: 0.01, reload: 0.1 } } }
  ];
  for (const id of ['pip', 'rivet', 'buzz', 'longtom', 'brick', 'hornet', 'katana', 'frag', 'hothead', 'twintap', 'whisk', 'needle'])
    combos.forEach((m, i) => add('loot', 'applyModsView', [{ $weapon: id }, m], { label: id + i }));
  add('loot', 'applyModsView', [{ mag: 5, reload: 2, recoil: 1, spreadHip: 1, spreadAim: 1 }, { mag: mk('mag', 'common', 1) }], { label: 'small mag' });
  add('loot', 'applyModsView', [{ $weapon: 'rivet' }, null], { label: 'null mods' });
}
// shield simulations (the loot.test.js scenarios)
for (const rar of RARS) for (const L of [1, 10, 30]) {
  const it = IB.Loot.makeItem('shield', rar, L, IB.RNG.mulberry32(L + rar.length));
  const steps = [{ op: 'absorb', dmg: 17 }, { op: 'absorb', dmg: 9 }, { op: 'absorb', dmg: 7 }, { op: 'kill' }];
  for (let i = 0; i < 70; i++) steps.push({ op: 'tick', dt: 0.1 });
  steps.push({ op: 'absorb', dmg: 5 }, { op: 'tick', dt: 1 }, { op: 'kill' }, { op: 'absorb', dmg: 999 }, { op: 'kill' });
  for (let i = 0; i < 90; i++) steps.push({ op: 'tick', dt: 0.2 });
  add('loot', 'shieldSim', [it, steps], { label: rar + L });
}
{
  const ov = IB.Loot.makeItem('shield', 'epic', 1, seqRng([0, 0, 0, 0.1, 0.5])), nv = IB.Loot.makeItem('shield', 'legendary', 6, seqRng([0, 0, 0, 0.9, 0.5]));
  const steps = [{ op: 'absorb', dmg: 20 }, { op: 'kill' }, { op: 'tick', dt: 0.1 }, { op: 'tick', dt: 0.1 }];
  for (let i = 0; i < 50; i++) steps.push({ op: 'tick', dt: 0.1 });
  steps.push({ op: 'tick', dt: 99 }, { op: 'kill' }, { op: 'absorb', dmg: 5 });
  add('loot', 'shieldSim', [ov, steps], { label: 'overcharge' });
  add('loot', 'shieldSim', [nv, [{ op: 'absorb', dmg: 10 }, { op: 'absorb', dmg: 999 }, ...rangeN(1, 40).map(() => ({ op: 'tick', dt: 0.1 })), { op: 'absorb', dmg: 1 }, ...rangeN(1, 400).map(() => ({ op: 'tick', dt: 0.5 })), { op: 'absorb', dmg: 5000 }]], { label: 'nova' });
  add('loot', 'shieldSim', [{ type: 'grip', stats: {} }, [{ op: 'absorb', dmg: 5 }, { op: 'tick', dt: 1 }, { op: 'kill' }]], { label: 'not a shield' });
  add('loot', 'shieldSim', [null, [{ op: 'absorb', dmg: 5 }, { op: 'tick', dt: 1 }, { op: 'kill' }]], { label: 'null shield' });
}
// gear inventory
{
  const r = IB.RNG.mulberry32(11), mk = (t, rar, L) => IB.Loot.makeItem(t, rar, L, r);
  const G = () => IB.Loot.defaultGear();
  add('loot', 'migrateGear', [null], { label: 'null' }); add('loot', 'migrateGear', [[]], { label: 'array' }); add('loot', 'migrateGear', [{}], { label: 'empty' });
  const good = [Object.assign(mk('mag', 'rare', 3), { id: 'g1' }), Object.assign(mk('shield', 'epic', 5), { id: 'g2' }), Object.assign(mk('armor', 'common', 2), { id: 'g7' }), Object.assign(mk('grip', 'rare', 4), { id: 'g4' }), Object.assign(mk('scope', 'rare', 4), { id: 'g5' })];
  add('loot', 'migrateGear', [{ inv: good, shield: 'g2', armor: 'g7', attach: { rivet: { grip: 'g4', scope: 'g5', mag: 'g1' }, pip: { mag: 'g1', muzzle: 'nope' } }, next: 3, found: 9, starter: true, starterVest: true, junk: 1 }], { label: 'full' });
  add('loot', 'migrateGear', [{ inv: good, shield: 'g7', armor: 'g2', attach: { rivet: { grip: 'g1', mag: 'g1' }, x: 5, y: null } }], { label: 'wrong slots' });
  add('loot', 'migrateGear', [{ inv: [good[0], good[0], { id: 'g9', type: 'zzz', rarity: 'rare', stats: {} }, { id: 'g10', type: 'mag', rarity: 'mythic', stats: {} }, { id: 'g11', type: 'mag', rarity: 'rare' }, 5, null, { id: 'g12', type: 'mag', rarity: 'rare', stats: {}, perk: { id: 'bogus', v: 1 } }, { id: 'g13', type: 'shield', rarity: 'epic', stats: {}, perk: { id: 'nova', v: 'x' } }, { id: 'g14', type: 'shield', rarity: 'epic', stats: {}, perk: { id: 'nova', v: 30, radius: 5 } }, { type: 'mag', rarity: 'rare', stats: {} }, { id: 'g99', type: 'mag', rarity: 'rare', stats: {} }, { id: 'abc', type: 'mag', rarity: 'rare', stats: {} }], next: 'x', found: 'y', starter: 1 }], { label: 'dirty' });
  add('loot', 'migrateGear', [{ inv: 'no', attach: [] }], { label: 'bad containers' });
  // gear scenarios
  const items = [Object.assign(mk('mag', 'rare', 3), {}), mk('grip', 'common', 1), mk('scope', 'epic', 5), mk('acid', 'rare', 2), mk('shield', 'rare', 4), mk('armor', 'epic', 6), mk('shield', 'legendary', 9), mk('mag', 'common', 1)];
  const adds = items.map(item => ({ op: 'add', item }));
  const steps = [...adds,
    { op: 'attach', wid: 'rivet', id: 'g1' }, { op: 'attach', wid: 'rivet', id: 'g2' }, { op: 'attach', wid: 'rivet', id: 'g3' }, { op: 'attach', wid: 'rivet', id: 'g4' },
    { op: 'attach', wid: 'pip', id: 'g2' }, { op: 'attach', wid: 'pip', id: 'g5' }, { op: 'attach', wid: 'pip', id: 'g1' }, { op: 'attach', wid: 'longtom', id: 'g3' }, { op: 'attach', wid: 'rivet', id: 'nope' },
    { op: 'weaponItems', wid: 'rivet' }, { op: 'weaponItems', wid: 'pip' }, { op: 'weaponItems', wid: 'zzz' }, { op: 'attachedTo', id: 'g1' }, { op: 'attachedTo', id: 'g5' },
    { op: 'detach', wid: 'rivet', slot: 'grip' }, { op: 'detach', wid: 'rivet', slot: 'grip' }, { op: 'detach', wid: 'zzz', slot: 'grip' },
    { op: 'equip', slot: 'shield', id: 'g5' }, { op: 'equip', slot: 'shield', id: 'g6' }, { op: 'equip', slot: 'armor', id: 'g6' }, { op: 'equip', slot: 'armor', id: 'g5' }, { op: 'equip', slot: 'muzzle', id: 'g4' }, { op: 'equip', slot: 'shield', id: 'g99' },
    { op: 'wornSlot', id: 'g6' }, { op: 'wornSlot', id: 'g1' }, { op: 'worn', slot: 'shield' }, { op: 'worn', slot: 'armor' }, { op: 'find', id: 'g3' }, { op: 'find', id: 'g99' },
    { op: 'discard', id: 'g5' }, { op: 'discard', id: 'g1' }, { op: 'discard', id: 'g99' }, { op: 'worn', slot: 'shield' },
    { op: 'prune', owned: ['rivet'] }, { op: 'equip', slot: 'shield', id: null }];
  add('loot', 'gearSim', [G(), steps], { label: 'full run' });
  add('loot', 'gearSim', [G(), [...adds, { op: 'add', item: mk('mag', 'rare', 1), cap: 8 }, { op: 'add', item: mk('mag', 'rare', 1), cap: 100 }, { op: 'add', item: mk('mag', 'rare', 1), cap: 0 }]], { label: 'caps' });
  const full = G(); for (let i = 0; i < 41; i++) { }
  add('loot', 'gearSim', [G(), rangeN(1, 43).map(() => ({ op: 'add', item: mk('mag', 'common', 1) }))], { label: 'bag full at invCap' });
}

// ================= gunlevel =================
for (let L = -2; L <= 60; L++) { add('gunlevel', 'mul', [L]); add('gunlevel', 'defaultLevel', [L]); }
add('gunlevel', 'mul', [3.5]); add('gunlevel', 'mul', [2.5]); add('gunlevel', 'mul', [null]); add('gunlevel', 'defaultLevel', [null]);
for (const own of [0, 1, 7, 14, 30, 60]) for (const pl of [0, 1, 10, 20, 50]) for (const plan of [0, 1, 5, 25, 60]) add('gunlevel', 'effective', [own, pl, plan], { label: [own, pl, plan].join(',') });
for (const t of [0, 1, 1.12, 1.32]) for (const L of [1, 14, 21, 30, 50]) add('gunlevel', 'power', [t, L]);
add('gunlevel', 'fill', [{ highest: 12, arsenal: ['pip', 'buzz'], gunLevel: { pip: 5, buzz: 'x' } }], { label: 'partial', mutates: [0] });
add('gunlevel', 'fill', [{ highest: 0, arsenal: ['pip'], gunLevel: [], gunRoll: [], rockets: -1 }], { label: 'bad types', mutates: [0] });
add('gunlevel', 'fill', [{ highest: 99, arsenal: ['a', 'b'], gunLevel: { a: 0.5, b: 3 }, gunRoll: { a: { mag: 3 } }, rockets: 4 }], { label: 'ok', mutates: [0] });
add('gunlevel', 'fill', [{}], { label: 'empty', mutates: [0] });
add('gunlevel', 'fill', [null], { label: 'null' });
for (const id of WIDS) {
  add('gunlevel', 'isLauncher', [{ $weapon: id }], { label: id }); add('gunlevel', 'shotDamage', [{ $weapon: id }], { label: id });
  if (W[id].mag > 0 && (W[id].rpm || W[id].cycle)) { add('gunlevel', 'sustainedDps', [{ $weapon: id }], { label: id }); add('gunlevel', 'sustainedDps', [{ $weapon: id }, 12], { label: id + ' mag12' }); }
}
add('gunlevel', 'launchers', []);
for (const id of ['none', 'boom', 'shock', 'acid', 'zzz']) add('gunlevel', 'element', [id]);
for (const id of ['hothead', 'murmur']) for (const s of seeds) add('gunlevel', 'rollLauncher', [{ $weapon: id }, R_(s)], { repeat: 25, label: id + s });
add('gunlevel', 'rollLauncher', [{ $weapon: 'pip' }, R_(3)], { repeat: 5, label: 'no magRoll' });
for (const s of seeds) for (const lv of [0, 1, 15, 30, 99]) add('gunlevel', 'wyrmRoll', [{ $weapon: 'handcannon' }, lv, R_(s)], { repeat: 6, label: 'lv' + lv + 's' + s });
for (const s of seeds) add('gunlevel', 'rollMagRange', [{ $weapon: 'pip' }, R_(s)], { repeat: 20 });
for (const roll of [null, {}, { mag: 0 }, { mag: 5 }, { mag: 45.4 }, { mag: 45.5 }, { mag: 99 }]) add('gunlevel', 'fixMagRange', [{ $weapon: 'pip' }, roll], { label: JSON.stringify(roll) });
for (const roll of [null, {}, { mag: 5, mult: 3 }, { mag: 99, mult: 2 }, { mag: 24, mult: '3' }, { mag: 24, mult: 2.5 }]) add('gunlevel', 'fixWyrm', [{ $weapon: 'handcannon' }, roll], { label: JSON.stringify(roll) });
for (const id of ['hothead', 'murmur', 'pip']) for (const roll of [null, {}, { mag: 1, elem: 'boom' }, { mag: 9, elem: 'acid' }, { mag: 4, elem: 'nope' }, { mag: 3, elem: 'none' }]) add('gunlevel', 'fixRoll', [{ $weapon: id }, roll], { label: id + JSON.stringify(roll) });
for (const id of ['hothead', 'murmur', 'pip']) for (const roll of [null, { mag: 5 }, { mag: 3 }, {}]) for (const t of [1, 1.3]) add('gunlevel', 'score', [{ $weapon: id }, t, 20, roll], { label: id + JSON.stringify(roll) + t });
for (const id of ['hothead', 'murmur', 'pip', 'rivet']) for (const roll of [null, { elem: 'boom' }, { elem: 'none' }, { elem: 'shock' }, { elem: 'acid' }]) add('gunlevel', 'displayName', [{ $weapon: id }, roll], { label: id + JSON.stringify(roll) });
add('gunlevel', 'displayName', [null]);
for (const t of ['soldier', 'grenadier', 'rocketeer', 'crawler', 'blader']) for (const L of [0, 13, 14, 30]) add('gunlevel', 'launcherDropChance', [t, L], { label: t + L });
for (const t of ['soldier', 'grenadier', 'rocketeer', 'blader', 'crawler', 'zzz']) add('gunlevel', 'rocketDropWeight', [t]);
for (const t of [false, true]) { add('gunlevel', 'rocketCap', [t]); for (const m of [1, 1.25, 1.5]) add('gunlevel', 'rocketCapMul', [t, m]); }
for (const owned of [false, true]) for (const carried of [false, true]) for (const ammo of [0, 3, 8, 11, 12, 16]) for (const pending of [0, 4]) for (const used of [0, 3, 6, 20])
  add('gunlevel', 'rocketNeed', [{ owned, carried, ammo, pending, used }], { label: [owned, carried, ammo, pending, used].join(',') });
add('gunlevel', 'rocketNeed', [null]); add('gunlevel', 'rocketNeed', [{ owned: true, carried: true, ammo: 5, cap: 24 }], { label: 'cap' });
for (const s of [0, 1, 5, 14, 50, 100, 200]) add('gunlevel', 'rocketBudget', [s]);
for (const carried of [true, false]) for (const ammo of [0, 1, 5, 9]) for (const dry of [0, 2, 3]) for (const w of [undefined, 1, 0.5, 0]) for (const dropped of [0, 13])
  for (const seed of [3, 9]) add('gunlevel', 'rocketDrop', [{ owned: true, carried, ammo, pending: 0, used: 6, per: 3, dry, dropped, budget: 14, w }, R_(seed)], { repeat: 8, label: [carried, ammo, dry, w, dropped, seed].join(',') });
add('gunlevel', 'rocketDrop', [{ owned: true, carried: true, ammo: 0, used: 6, per: 1 }, R_(4)], { repeat: 20, label: 'no budget' });

// ================= gunskins =================
for (const g of [...WIDS, 'zzz']) for (const t of IB.GunSkinData.TIER_IDS) {
  add('gunskins', 'skin', [g, t], { label: g + ' ' + t });
  add('gunskins', 'word', [g, t], { label: g + ' ' + t });
  add('gunskins', 'name', [g, t, g === 'zzz' ? 'Mystery' : W[g].name], { label: g + ' ' + t });
}
add('gunskins', 'skin', ['pip', 'bogus']); add('gunskins', 'word', ['pip', 'bogus']); add('gunskins', 'name', ['pip', 'bogus', 'P-12 Warden']);
add('gunskins', 'name', ['pip', 'green', 'Warden']); add('gunskins', 'name', ['pip', 'green', 'AR 22 Rivet Mk 2']);
for (const t of [...IB.GunSkinData.TIER_IDS, 'zzz']) { add('gunskins', 'feel', [t]); add('gunskins', 'rank', [t]); }
for (const [a, b, t] of [['#000000', '#FFFFFF', 0.5], ['#4C5A78', '#4FB04A', 0.72], ['#FFB21E', '#2B5FC9', 0.84], ['#123456', '#abcdef', 0.333], ['#B7BDC9', '#000000', 0.16]]) add('gunskins', 'mix', [a, b, t]);
for (const h of ['#000000', '#FFFFFF', '#4C5A78', '#D88A1E', '#E6E4EE']) { add('gunskins', 'lum', [h]); add('gunskins', 'rgb', [h]); }

// ================= loadout =================
add('loadout', 'uniq', [['a', 'b', 'a', 3, null, 'c', 'b']]); add('loadout', 'uniq', [null]); add('loadout', 'uniq', [[]]);
add('loadout', 'fixArsenal', [['pip', 'zzz', 'pip', 'buzz', 7, 'katana']]); add('loadout', 'fixArsenal', [null]);
for (const [lo, ars, max] of [[['pip', 'buzz'], ['pip', 'buzz', 'rivet'], 2], [['pip', 'buzz', 'rivet'], ['pip', 'buzz', 'rivet'], 2], [['x'], ['pip', 'buzz', 'rivet'], 2], [[], ['pip', 'buzz', 'rivet'], 3], [['rivet', 'rivet', 'pip'], ['pip', 'rivet'], 3], [null, ['pip'], 0], [['pip'], [], 2], [[], [], 2]])
  add('loadout', 'fix', [lo, ars, max]);
for (const lo of [['pip'], ['pip', 'buzz'], ['pip', 'buzz', 'rivet'], []]) for (const max of [2, 3]) for (const si of [-1, 0, 1, 2, 3, 5]) for (const id of ['pip', 'buzz', 'rivet', 'katana'])
  add('loadout', 'assign', [lo, max, si, id], { label: lo.join('+') + ' max' + max + ' si' + si + ' ' + id });
add('loadout', 'assign', [['pip', 'buzz'], 3, 1.9, 'rivet'], { label: 'fractional slot' });
for (const lo of [[], ['pip'], ['pip', 'buzz'], ['pip', 'buzz', 'rivet']]) for (const max of [2, 3]) for (const id of ['pip', 'rivet', 'katana']) for (const cur of ['pip', 'buzz', 'zzz'])
  add('loadout', 'pickup', [lo, ['pip', 'buzz'], max, id, cur], { label: lo.join('+') + ' max' + max + ' ' + id + ' cur' + cur });
for (const id of WIDS) {
  add('loadout', 'classReserve', [{ $weapon: id }], { label: id }); add('loadout', 'reserveCap', [{ $weapon: id }], { label: id }); add('loadout', 'reserveCapMul', [{ $weapon: id }, 1.5], { label: id });
}
add('loadout', 'classReserve', [{ cls: 'pistol', reserve: 10 }], { label: 'custom' }); add('loadout', 'classReserve', [{ cls: 'pistol', reserve: { $inf: 1 } }], { label: 'infinite' });
add('loadout', 'classReserve', [{ cls: 'zzz', reserve: 7 }], { label: 'unknown class' }); add('loadout', 'classReserve', [null], { label: 'null' });
add('loadout', 'reserveCap', [{ cls: 'pistol', reserve: { $inf: 1 } }], { label: 'infinite' });
const gunsFull = mul => ({ pip: { def: { $weapon: 'pip' }, reserve: Math.floor(250 * 1.5 * mul) }, buzz: { def: { $weapon: 'buzz' }, reserve: 10 } });
add('loadout', 'ammoFull', [{ pip: { def: { $weapon: 'pip' }, reserve: 375 }, buzz: { def: { $weapon: 'buzz' }, reserve: 270 } }]);
add('loadout', 'ammoFull', [{ pip: { def: { $weapon: 'pip' }, reserve: 375 }, buzz: { def: { $weapon: 'buzz' }, reserve: 269 } }], { label: 'one short' });
add('loadout', 'ammoFull', [{ pip: { def: { $weapon: 'pip' }, reserve: { $inf: 1 } }, hothead: { def: { $weapon: 'hothead' }, reserve: 0 } }], { label: 'infinite + launcher' });
add('loadout', 'ammoFull', [{}], { label: 'empty' });
add('loadout', 'ammoFullMul', [{ pip: { def: { $weapon: 'pip' }, reserve: 375 } }, 1.5], { label: 'mul 1.5 short' });
add('loadout', 'ammoFullMul', [{ pip: { def: { $weapon: 'pip' }, reserve: 562 } }, 1.5], { label: 'mul 1.5 full' });
add('loadout', 'ammoFullMul', [{ pip: { def: { $weapon: 'pip' }, reserve: 563 } }, 1.5], { label: 'mul 1.5 over' });

// ================= skills / data =================
for (const h of [...rangeN(0, 35), -3, 1.7, 100]) { add('skills', 'earned', [h]); add('skills', 'loadoutMax', [h]); add('skills', 'respecCost', [h]); }
add('skills', 'totalPoints', []);
for (const [h, ] of [[1], [9], [10], [50]]) add('skills', 'loadoutMax', [h], { label: 'brief ' + h });
for (let n = 1; n <= 55; n++) add('data', 'xpNeed', [n]);
add('data', 'xpNeed', [0]); add('data', 'xpNeed', [-4]);
for (let L = 0; L <= 80; L++) { add('data', 'xpClear', [L]); add('data', 'xpMapMul', [Math.max(1, L)]); add('data', 'crawlerShare', [L]); }
for (let h = -1; h <= 14; h++) { add('data', 'ownedWeapons', [h]); add('data', 'unlocksAt', [h]); }
for (const id of [...WIDS, 'nope']) add('data', 'unlockLevelOf', [id]);
for (let g = 0; g <= 60; g++) { add('skills', 'playerLevel', [g]); add('skills', 'rankTitle', [g]); add('skills', 'xpForLevel', [g]); }
add('skills', 'playerLevel', [null]); add('skills', 'xpForLevel', [0]); add('skills', 'xpForLevel', [7.9]); add('skills', 'rankTitle', [0]);
for (const xp of [-5, 0, 1, 899, 900, 901, 2500, 28000, 100000, 170000, 510000, 1e6, 5e6, 9e9, null]) { add('skills', 'levelFromXp', [xp]); add('skills', 'xpProgress', [xp]); add('skills', 'gained', [{ xp }]); }
add('skills', 'gained', [null]);
{
  const xs = []; for (let lv = 2; lv <= 50; lv++) { const n = IB.XP.need(lv); xs.push(n - 1, n, n + 1); } xs.forEach(x => add('skills', 'levelFromXp', [x]));
}
for (const type of [...ENEMIES, ...BOSSES, 'zzz']) for (const L of [0, 1, 5, 10, 20, 26, 27, 30, 31, 35, 40, 50, 72]) add('skills', 'killXp', [type, L], { label: type + ' L' + L });
for (const L of [0, 1, 5, 10, 20, 26, 27, 35, 50, 72]) add('skills', 'clearXp', [L]);
for (const id of SKILL_IDS) for (let r = 0; r <= IB.SKILL_BY_ID[id].max; r++) { add('skills', 'rankText', [id, r], { label: id + r }); }
for (const id of SKILL_IDS) for (let r = 0; r <= 4; r++) add('skills', 'value', [{ [id]: r }, id], { label: id + r });
add('skills', 'value', [null, 'overload']);
// skill trees: build a few valid ones by buying greedily, plus broken ones
{
  const trees = [{}, null, { overload: 3 }, { overload: 3, heavyink: 3, stream: 2, rapid: 1 }, { overload: 1 }, { zzz: 1 }, { overload: -1 }, { overload: 1.5 }, { overload: 9 }, { overload: '2' }, { stream: 1 },
    { overload: 3, heavyink: 3, handyhelpers: 1, torpedo: 1 }, { handyhelpers: 1 }, [], 5, { overload: 0, heavyink: 0 }];
  let t = {}; const order = SKILL_IDS;
  for (let round = 0; round < 4; round++) for (const id of order) { const n = IB.Skills.buy(t, 30, id); if (n) { t = n; trees.push(JSON.parse(JSON.stringify(t))); } }
  let t2 = {}; for (let i = 0; i < 40; i++) for (const id of SKILL_IDS.slice().reverse()) { const n = IB.Skills.buy(t2, 30, id); if (n) { t2 = n; } } trees.push(t2);
  const seen = new Set(); const uniqTrees = trees.filter(x => { const k = JSON.stringify(x); if (seen.has(k)) return false; seen.add(k); return true; });
  for (const tr of uniqTrees) for (const h of [0, 3, 10, 30]) {
    add('skills', 'spent', [tr], { label: JSON.stringify(tr).slice(0, 40) });
    add('skills', 'available', [tr, h], { label: h + JSON.stringify(tr).slice(0, 40) });
    add('skills', 'validate', [tr, h], { label: h + JSON.stringify(tr).slice(0, 40) });
    add('skills', 'sanitize', [tr, h], { label: h + JSON.stringify(tr).slice(0, 40) });
  }
  for (const tr of uniqTrees.filter(x => x && typeof x === 'object')) {
    add('skills', 'effects', [tr], { label: JSON.stringify(tr).slice(0, 40) });
    for (const id of SKILL_IDS) add('skills', 'canBuy', [tr, 30, id], { label: id + JSON.stringify(tr).slice(0, 30) });
    for (const id of ['overload', 'stream', 'hazard', 'boom', 'handyhelpers']) for (const h of [0, 2, 5, 12]) { add('skills', 'canBuy', [tr, h, id], { label: h + id + JSON.stringify(tr).slice(0, 30) }); add('skills', 'buy', [tr, h, id], { label: h + id + JSON.stringify(tr).slice(0, 30) }); }
    for (const id of ['stream', 'handyhelpers', 'overload']) add('skills', 'groupOwner', [tr, id === 'handyhelpers' ? 'endgame' : null], { label: id });
  }
  add('skills', 'effects', [null]); 
  add('skills', 'groupOwner', [{ torpedo: 1 }, 'endgame']);
  add('skills', 'groupOwner', [{}, 'endgame']);
  for (let h = 0; h <= 30; h++) { let tt = {}; for (let k = 0; k < 40; k++) for (const id of SKILL_IDS) { const n = IB.Skills.buy(tt, h, id); if (n) tt = n; } add('skills', 'spent', [tt], { label: 'greedy' + h }); add('skills', 'validate', [tt, h], { label: 'greedy' + h }); }
  // respec
  for (const [highest, gems, skills] of [[1, 100, { overload: 1 }], [5, 59, { overload: 2 }], [5, 60, { overload: 2 }], [10, 1000, {}], [20, 5000, { overload: 3, heavyink: 3 }], [0, 30, { overload: 1 }], [3, 25, { overload: 1 }]])
    add('skills', 'respec', [{ skills, gems, highest }], { mutates: [0], label: highest + ',' + gems });
  const fx = IB.Skills.effects({ electrify: 1, hazard: 3, hydrate: 2, healthy: 2, tank: 3, chainreaction: 1 });
  for (const hit of [-5, 0, 3, 10, 40, 100, 200]) { add('skills', 'shockDps', [fx, hit]); add('skills', 'poolDps', [fx, hit]); add('skills', 'coatDps', [fx, hit]); }
  for (const hp of [0, 100, 379, 613]) { add('skills', 'regenRate', [fx, hp]); add('skills', 'regenRate', [{}, hp], { label: 'empty fx' }); }
  for (const [hp, max] of [[[10, 20, 30], [100, 100, 100]], [[100, 100], [100, 100]], [[50, 100], [100, 100]], [[], []], [[5, 50, 20], [10, 60, 20]], [[100, 60], [100, 200]], [[30, 30, 30], [60, 60, 60]]])
    add('skills', 'chainDamage', [fx, hp, max], { label: JSON.stringify(hp) });
}

// ================= upgrades =================
for (const id of UPG_IDS) {
  const u = IB.UPGRADE_BY_ID[id];
  for (let l = 0; l <= u.max + 1; l++) { add('upgrades', 'cost', [id, l], { label: id + l }); add('upgrades', 'cardText', [id, l], { label: id + l }); }
}
add('upgrades', 'cost', ['dmg']); add('upgrades', 'cardText', ['dmg']);
for (const x of [202.5, 67.5, 101.25, 12, 0, 2.5, 7.5, 4.99, 5, 1234.4]) add('upgrades', 'round5', [x]);
for (let n = 0; n < 12; n++) add('upgrades', 'rerollCost', [n]);
add('upgrades', 'rerollCost', []);
for (const b of [1, 5, 6, 12, 30, 40, 50, 100, { $inf: 1 }]) for (let l = 0; l <= 4; l++) add('upgrades', 'magSize', [b, l], { label: JSON.stringify(b) + 'l' + l });
for (const s of seeds) {
  const r = IB.RNG.mulberry32(s), owned = {}; UPG_IDS.forEach(id => { owned[id] = Math.floor(r() * (IB.UPGRADE_BY_ID[id].max + 1)); });
  add('upgrades', 'effects', [owned], { label: 'seed' + s }); add('upgrades', 'draw', [owned, R_(s)], { repeat: 8, label: 'seed' + s });
  add('upgrades', 'draw', [owned, R_(s), 5], { repeat: 4, label: 'n5 seed' + s }); add('upgrades', 'draw', [owned, R_(s), 0], { label: 'n0' });
}
add('upgrades', 'effects', [{}]); add('upgrades', 'effects', [null]);
{ const all = {}; UPG_IDS.forEach(id => { all[id] = IB.UPGRADE_BY_ID[id].max; }); add('upgrades', 'effects', [all], { label: 'maxed' }); add('upgrades', 'draw', [all, R_(1)], { label: 'all maxed' });
  const almost = Object.assign({}, all, { dmg: 0, hp: 2 }); add('upgrades', 'draw', [almost, R_(1)], { repeat: 4, label: 'two open' }); }
for (let j = 0; j <= 4; j++) add('upgrades', 'effects', [{ jump: j }], { label: 'jump' + j });

// ================= saves =================
{
  const st = (v) => v;
  const migs = [null, 5, 'x', [], {}, { v: 2, foo: 1 }, { v: 'x' }, { v: 1 }, { id: 2, seed: 77, saved: 5 }, { id: 3, seed: -5, saved: 'x', level: 0, highest: -2, gems: -4 },
    { level: 'a', highest: 'b', gems: 'c', seed: 'd', saved: null, xp: 'z' }, { v: 1, upgrades: 5, stats: 5, best: [], gear: 5 }, { stats: { kills: 4, extra: 1 } }, { stats: { kills: 4 }, upgrades: { dmg: 2 }, best: { 1: 4 } },
    { gear: { inv: 5, attach: 5, next: 'x', shield: 'g1' } }, { gear: { inv: [{ id: 'g3', type: 'mag', rarity: 'rare', stats: { mag: 0.1, reload: 0.1 } }], next: 1, attach: { pip: { mag: 'g3' } } } },
    { loadout: { pistol: 'pip', smg: 'buzz' } }, { owned: ['pip', 'buzz', 'pip'], loadout: { pistol: 'pip' } }, { owned: ['pip'], loadout: ['buzz', 'pip', 3] }, { arsenal: ['pip', 'pip', 'rivet', 7], loadout: ['rivet', 'zzz', 'rivet'] },
    { arsenal: ['pip', 'buzz'], loadout: [] }, { arsenal: ['pip', 'buzz'], loadout: ['zzz'] }, { arsenal: [], loadout: [] }, { arsenal: 'x', loadout: 'y', owned: 'z' },
    { highest: 7, arsenal: ['pip', 'buzz'], gunLevel: { pip: 3 }, rockets: 'x' }, { highest: 0, arsenal: ['pip'], gunLevel: 5, gunRoll: 4 }, { highest: 12 }, { highest: 40 }, { highest: 5, xp: 0 }, { highest: 5 }, { highest: 5, xp: 100 }, { highest: 5, xp: -1 },
    { highest: 30, xp: 100000, skills: { overload: 3, heavyink: 3 } }, { xp: 1e6, skills: { overload: 3, heavyink: 3, stream: 3, rapid: 3, electrify: 1 } }, { xp: 0, skills: { overload: 1 } }, { xp: 900, skills: { overload: 2 } }, { xp: 900, skills: { zzz: 1 } },
    { xp: 5000, skills: { overload: 'x' } }, { xp: 5000, skills: [1, 2] }, { xp: 5000, skills: null }, { xp: 5000, skills: {} }, { xp: 28000, skills: { overload: 3, heavyink: 3, stream: 3 } },
    { id: 1, seed: 4294967296 + 9, saved: 123456 }, { seed: 1.9 }, { seed: 3000000000 }, { seed: 0 }, { seed: -1 }, { seed: 2147483648 }, { extra: { deep: [1, 2] }, unknownField: 'keep' }];
  migs.forEach((m, i) => add('saves', 'migrate', [m], { label: 'case' + i }));
  for (const ms of [-5, 0, 500, 59999, 60000, 61000, 3599999, 3600000, 7200000, 86399999, 86400000, 172800000, 400000000, 1e10]) add('saves', 'ago', [ms]);
  add('saves', 'slotKey', [1]); add('saves', 'slotKey', [3]);
  add('saves', 'defaultGear', []);
  const settingsRaw = JSON.stringify;
  const rawSettings = [{ fov: 85 }, { fov: 85, sv: 2 }, { fov: 90 }, { fov: 200 }, { fov: 10 }, { fov: '90' }, { sfx: false, mouseSens: 2.5, touchSens: 0.5, invertY: true, graphics: 'low', shake: false, headBob: false, reduceFlash: true },
    { sfx: 'no', mouseSens: '2', graphics: 5, invertY: 1, extra: 3 }, { sfx: null, fov: null }, {}, { sv: 2, fov: 85 }, { sv: 1, fov: 85 }];
  const mk = [];
  rawSettings.forEach((o, i) => add('saves', 'storeSim', [[{ op: 'set', key: 'inkbolt.settings', raw: settingsRaw(o) }, { op: 'loadSettings' }]], { label: 'settings' + i }));
  add('saves', 'storeSim', [[{ op: 'loadSettings' }]], { label: 'settings none' });
  add('saves', 'storeSim', [[{ op: 'set', key: 'inkbolt.settings', raw: '{broken' }, { op: 'loadSettings' }]], { label: 'settings corrupt' });
  add('saves', 'storeSim', [[{ op: 'set', key: 'inkbolt.settings', raw: '{broken' }, { op: 'set', key: 'inkbolt.settings.bak', raw: settingsRaw({ fov: 70, sfx: false }) }, { op: 'loadSettings' }]], { label: 'settings bak' });
  add('saves', 'storeSim', [[{ op: 'set', key: 'inkbolt.settings', raw: '[1,2]' }, { op: 'loadSettings' }]], { label: 'settings array' });
  add('saves', 'storeSim', [[{ op: 'saveSettings', s: { fov: 80, sfx: false, zzz: 1 } }, { op: 'loadSettings' }, { op: 'saveSettings', s: { fov: 90 } }, { op: 'get', key: 'inkbolt.settings' }, { op: 'get', key: 'inkbolt.settings.bak' }, { op: 'keys' }]], { label: 'save settings' });
  add('saves', 'storeSim', [[{ op: 'saveSettings', s: null }, { op: 'get', key: 'inkbolt.settings' }]], { label: 'save settings null' });
  const slotA = { v: 1, id: 1, level: 3, highest: 4, xp: 4000, gems: 120, arsenal: ['pip', 'buzz'], loadout: ['pip'], skills: { overload: 2 } };
  add('saves', 'storeSim', [[
    { op: 'freeSlot' }, { op: 'load', id: 1 }, { op: 'load', id: 7 }, { op: 'load', id: 1.5 }, { op: 'save', slot: Object.assign({}, slotA), now: 1000 }, { op: 'freeSlot' }, { op: 'load', id: 1 },
    { op: 'save', slot: Object.assign({}, slotA, { id: 3, gems: 5 }), now: 3000 }, { op: 'save', slot: Object.assign({}, slotA, { id: 2, gems: 9 }), now: 2000 },
    { op: 'newest' }, { op: 'freeSlot' }, { op: 'listSlots' }, { op: 'save', slot: Object.assign({}, slotA, { gems: 77 }), now: 4000 }, { op: 'get', key: 'inkbolt.slot1' }, { op: 'get', key: 'inkbolt.slot1.bak' }, { op: 'load', id: 1 },
    { op: 'set', key: 'inkbolt.slot2', raw: 'garbage' }, { op: 'load', id: 2 }, { op: 'set', key: 'inkbolt.slot3', raw: 'garbage' }, { op: 'load', id: 3 }, { op: 'freeSlot' },
    { op: 'remove', id: 1 }, { op: 'freeSlot' }, { op: 'keys' }, { op: 'resetAll' }, { op: 'keys' }, { op: 'newest' }
  ]], { label: 'slots lifecycle' });
  add('saves', 'storeSim', [[{ op: 'set', key: 'inkbolt.slot2', raw: JSON.stringify({ v: 1, id: 9, loadout: { pistol: 'pip' }, owned: ['pip'] }) }, { op: 'load', id: 2 }, { op: 'set', key: 'inkbolt.slot1', raw: JSON.stringify({ v: 5, x: 1 }) }, { op: 'load', id: 1 }, { op: 'set', key: 'inkbolt.other', raw: 'x' }, { op: 'keys' }, { op: 'resetAll' }, { op: 'keys' }]], { label: 'legacy and future' });
  add('saves', 'storeSim', [[{ op: 'save', slot: { id: 4 }, now: 5 }]], { label: 'bad slot id throws' });
}

// ---- write ----
let total = 0;
for (const [mod, cases] of Object.entries(files)) {
  fs.writeFileSync(path.join(OUT, mod + '.json'), JSON.stringify({ module: mod, cases }));
  console.log(mod.padEnd(10), cases.length); total += cases.length;
}
console.log('total fixture cases:', total);
