// Exports the Inkbolt data tables (reference/inkbolt-js/data) to JSON for Godot: game/data/inkbolt/*.json
// Run: node tools/export_inkbolt.js
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '../reference/inkbolt-js');
const OUT = path.join(__dirname, '../game/data/inkbolt');
globalThis.IB = {};
for (const f of ['data/weapons.js', 'data/loot.js', 'data/skills.js', 'data/upgrades.js', 'data/unlocks.js', 'data/enemies.js'])
  require(path.join(R, f));
// functions are dropped by JSON.stringify; keep plain data only
const pick = (keys) => Object.fromEntries(keys.map(k => [k, IB[k]]));
const files = {
  weapons: pick(['WEAPONS', 'WEAPON_ORDER', 'MELEE_WEAPONS', 'WEAPON_RULES', 'WEAPON_CLASSES', 'LAUNCHER_ELEMENTS']),
  loot: pick(['LOOT']),
  skills: pick(['SKILL_TIERS', 'SKILLS', 'SKILL_POINTS_AT', 'SKILL_POINTS_MAX', 'SKILL_LAST_LEVEL', 'PLAYER_LEVEL_CAP', 'XP', 'LOADOUT_RULES', 'RANK_TITLES']),
  upgrades: pick(['UPGRADES', 'BENCH_RULES']),
  unlocks: pick(['UNLOCKS']),
  enemies: pick(['ENEMIES', 'ENEMY_ORDER', 'BOSSES', 'BOSS_ORDER', 'BOSS_RULES', 'AI_RULES']),
};
fs.mkdirSync(OUT, { recursive: true });
for (const [n, d] of Object.entries(files)) {
  fs.writeFileSync(path.join(OUT, n + '.json'), JSON.stringify(d, null, 1));
  console.log(n, Object.keys(d).map(k => k + ':' + (Array.isArray(d[k]) ? d[k].length : typeof d[k] === 'object' && d[k] ? Object.keys(d[k]).length : d[k])).join(' '));
}
