'use strict';
// A gun with a rolled magazine (the Warden) must stack an extended-mag attachment and the Overload skill, and
// the skill must drop away again on a respec (the base stays).
const test = require('node:test');
const assert = require('node:assert/strict');
const stub = () => new Proxy(function () { }, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : stub()), apply: () => stub(), construct: () => stub() });
globalThis.THREE = stub(); globalThis.window = globalThis;
['core/rng', 'data/weapons', 'data/upgrades', 'data/loot', 'core/loot', 'core/loadout', 'core/gunlevel', 'game/weapons']
  .forEach((f) => require('../../src/' + f + '.js'));
const IB = globalThis.IB, W = IB.Weapons, L = IB.Loot;
const ROLL = 45;
IB.WeaponDrops = { rollOf: (id) => (id === 'pip' ? { mag: ROLL } : null) };

test('Overload and an extended mag stack on a rolled magazine; respec restores the base', () => {
  const s = { fx: { magMul: 1, magLevel: 0 } }, plain = IB.WEAPONS.pip;
  assert.equal(W.magSize(s, plain), ROLL);
  s.fx.magMul = 1.2;
  assert.equal(W.magSize(s, plain), Math.ceil(ROLL * 1.2 - 1e-9), 'Overload +20%');
  const gear = L.defaultGear();
  gear.inv.push({ id: 'g1', type: 'mag', rarity: 'rare', stats: { mag: 0.3, reload: 0.1 } });
  gear.attach.pip = { mag: 'g1' };
  const modded = L.applyMods(plain, L.weaponItems(gear, 'pip'));
  assert.equal(W.magSize(s, modded), Math.ceil(Math.round(ROLL * 1.3) * 1.2 - 1e-9), 'mag mod and Overload stack');
  s.fx.magMul = 1;   // respec
  assert.equal(W.magSize(s, modded), Math.round(ROLL * 1.3), 'mag mod only');
  assert.equal(W.magSize(s, plain), ROLL, 'back to the rolled base');
});
