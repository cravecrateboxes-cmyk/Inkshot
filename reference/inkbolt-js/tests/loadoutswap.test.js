'use strict';
// Swapping a gun for a loot drop (WeaponDrops.acquire -> Weapons.setLoadout) must leave every other carried gun's
// magazine and reserve exactly as it was; a gun swapped out and picked back up keeps its exact rounds.
const test = require('node:test');
const assert = require('node:assert/strict');
// weapons.js builds three.js objects at load: a permissive stub is enough, no scene is created here
const stub = () => new Proxy(function () { }, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : stub()), apply: () => stub(), construct: () => stub() });
globalThis.THREE = stub(); globalThis.window = globalThis;
['core/rng', 'data/weapons', 'data/upgrades', 'data/loot', 'core/loot', 'core/loadout', 'core/gunlevel', 'game/weapons']
  .forEach((f) => require('../../src/' + f + '.js'));
const IB = globalThis.IB, W = IB.Weapons, L = IB.Loot;

function setup() {
  const node = {}; ['twintap', 'whisk', 'buzz'].forEach((id) => { node['WPN_' + id.toUpperCase()] = {}; });
  IB.Assets = { node };
  W.models = { twintap: {}, whisk: {}, buzz: {} };
  const gear = L.defaultGear();
  gear.inv.push({ id: 'g1', type: 'mag', rarity: 'rare', stats: { mag: 0.3, reload: 0.1 } });
  gear.attach.buzz = { mag: 'g1' };   // an extended mag on the Buzzsaw
  IB.Game = { slot: { gear, _gearOk: true } };
  IB.Gear = { gear: (G) => G.slot.gear };
  const ws = W.create(['twintap', 'buzz'], {}), bank = {};
  ws.cur = 'twintap';
  // what Gear.refresh does for carried guns: the modded def, and the magazine filled to its size
  ['twintap', 'buzz'].forEach((id) => { const g = ws.guns[id]; g.def = L.applyMods(IB.WEAPONS[id], L.weaponItems(gear, id)); g.mag = W.magSize(ws, g.def); });
  return { ws, bank };
}
const snap = (ws, id) => ({ mag: ws.guns[id].mag, reserve: ws.guns[id].reserve });

test('swapping a carried gun keeps the other guns\' magazines and reserves (mag-mod gun not cut)', () => {
  const { ws, bank } = setup();
  const base = IB.WEAPONS.buzz.mag;
  assert.ok(ws.guns.buzz.mag > base, 'the modded magazine is bigger than the base one');
  ws.guns.twintap.mag -= 3; ws.guns.buzz.mag -= 4; ws.guns.buzz.reserve -= 7;
  const before = { twintap: snap(ws, 'twintap'), buzz: snap(ws, 'buzz') };
  W.setLoadout(ws, ['twintap', 'buzz'], bank);   // the swap: same model, new drop
  assert.deepEqual(snap(ws, 'buzz'), before.buzz);
  assert.deepEqual(snap(ws, 'twintap'), before.twintap);
});

test('a swapped-out gun keeps its exact rounds when it is picked back up', () => {
  const { ws, bank } = setup();
  ws.guns.twintap.mag -= 5; ws.guns.buzz.mag -= 2; ws.guns.buzz.reserve -= 11;
  const before = { twintap: snap(ws, 'twintap'), buzz: snap(ws, 'buzz') };
  ws.cur = 'buzz';
  W.setLoadout(ws, ['whisk', 'buzz'], bank);     // twintap laid on the floor
  assert.deepEqual(snap(ws, 'buzz'), before.buzz, 'the other slot is unchanged');
  W.setLoadout(ws, ['twintap', 'buzz'], bank);   // and taken back
  assert.deepEqual(snap(ws, 'twintap'), before.twintap);
  assert.deepEqual(snap(ws, 'buzz'), before.buzz);
});
