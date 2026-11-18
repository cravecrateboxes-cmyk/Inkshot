class_name InkLootRules
extends RefCounted
## The game rules of Inkbolt's loot, ported from src/game/drops.js (collect: the bag side of a gear drop) and
## src/game/wdrops.js (roll, rollLauncher, melee, acquire, take, promptFor / useTarget, tierOf, ownLevel, levelOf,
## lateBoost, dmgMul, rollOf, skinName, nameOf, dropGun). The visuals (pods, beams, the guns on the floor) are the fx
## ports Drops / WeaponDrops; this file is installed into their logic hooks (Drops.collect_hook / free_spot_hook,
## WeaponDrops.take_hook) by the level.
##   G (the level) provides: profile (InkProfile: G.slot), weapons (weapon_system: G.ws, G.bank, InkGear), hud
##   (InkHud: HUD / LootHUD), map_level() (G.plan.level), player_dict() (G.player), world (LevelWorld).

const NO_GUN := {"crawler": 1, "bomber": 1}
const OTHER_GUN_CHANCE := 0.05     # 2.5 % doubled, for every robot except soldiers' own table
const LATE_BOOST := {"level": 21, "blue": 1.04, "purple": 1.07, "orange": 1.15}
const MELEE_COL := "#FFC23A"

var G: Object


func _init(game: Object) -> void:
	G = game


func _slot() -> Dictionary:
	return G.profile.slot


static func _rng() -> InkRng:
	return InkRng.mulberry32(randi())


func cur_level() -> float:
	return float(G.map_level())


func player_lv() -> float:
	return float(G.profile.level())


# ---------------------------------------------------------------- wdrops.js: tiers, levels, names
func tier_of(gun_id: String) -> Dictionary:
	return WeaponDrops.tier((_slot().get("gunTier", {}) as Dictionary).get(gun_id))


func own_level(gun_id: String) -> float:
	var v: Variant = (_slot().get("gunLevel", {}) as Dictionary).get(gun_id)
	return float(v) if InkData.truthy(v) else 1.0


func level_of(gun_id: String) -> float:
	return InkGunLevel.effective(own_level(gun_id), player_lv(), cur_level())


static func late_boost(tier_id: String, lv: float) -> float:
	return float(LATE_BOOST.get(tier_id, 1.0)) if lv >= float(LATE_BOOST["level"]) else 1.0


func dmg_mul(gun_id: Variant) -> float:
	var id := str(gun_id)
	if not InkWeapons.WEAPONS.has(id):
		return 1.0
	var r: Variant = roll_of(id)
	var t := tier_of(id)
	var m := 1.0
	if r is Dictionary and InkData.truthy((r as Dictionary).get("mult")):
		m = float(r["mult"])
	return late_boost(str(t["id"]), own_level(id)) * float(t["dmg"]) * InkGunLevel.mul(level_of(id)) * m


func roll_of(gun_id: String) -> Variant:
	var s := _slot()
	var def: Variant = InkWeapons.WEAPONS.get(gun_id)
	if not (def is Dictionary):
		return null
	if not (s.get("gunRoll") is Dictionary):
		s["gunRoll"] = {}
	var saved: Variant = (s["gunRoll"] as Dictionary).get(gun_id)
	if InkGunLevel.is_launcher(def):
		return InkGunLevel.fix_roll(def, saved)
	if InkData.truthy((def as Dictionary).get("magRange")):   # the Warden: rolled the first time it is needed, then kept
		if saved == null:
			saved = InkGunLevel.roll_mag_range(def, _rng())
			s["gunRoll"][gun_id] = saved
		return InkGunLevel.fix_mag_range(def, saved)
	return InkGunLevel.fix_wyrm(def, saved) if InkData.truthy((def as Dictionary).get("wyrm")) else null


func skin_name(gun_id: String, tier_id: String, roll: Variant) -> String:
	var def: Dictionary = InkWeapons.WEAPONS.get(gun_id, {"name": gun_id})
	var base := InkGunLevel.display_name(def, roll)
	return InkGunSkins.gun_name(gun_id, str(WeaponDrops.tier(tier_id)["id"]), base)


func name_of(gun_id: String) -> String:
	return skin_name(gun_id, str(tier_of(gun_id)["id"]), roll_of(gun_id))


# ---------------------------------------------------------------- wdrops.js: acquire / take
## a gun taken from the floor: joins the arsenal (carried at once when a loadout slot is free, else the backpack);
## a model already owned is swapped and the old one comes back as `old` for the caller to lay down.
func acquire(id: String, tier_id: String, level: float, roll: Variant) -> Dictionary:
	var s := _slot()
	var def: Dictionary = InkWeapons.WEAPONS[id]
	for k: String in ["gunTier", "gunLevel", "gunRoll"]:
		if not (s.get(k) is Dictionary):
			s[k] = {}
	if not (s.get("arsenal") is Array):
		s["arsenal"] = []
	var have: bool = (s["arsenal"] as Array).has(id)
	var nt := WeaponDrops.tier(tier_id)
	var lv := maxf(1.0, level if level > 0.0 else cur_level())
	var launcher := InkGunLevel.is_launcher(def)
	if launcher:
		roll = InkGunLevel.fix_roll(def, roll if roll != null else InkGunLevel.roll_launcher(def, _rng()))
	if InkData.truthy(def.get("wyrm")):
		roll = InkGunLevel.fix_wyrm(def, roll if roll != null else InkGunLevel.wyrm_roll(def, player_lv(), _rng()))
	var nm := skin_name(id, str(nt["id"]), roll)
	var old: Variant = null
	if have:
		old = {"id": id, "tier": str(tier_of(id)["id"]), "level": own_level(id), "roll": (s["gunRoll"] as Dictionary).get(id)}
	else:
		(s["arsenal"] as Array).append(id)
		s["owned"] = (s["arsenal"] as Array).duplicate()
	s["gunTier"][id] = nt["id"]
	s["gunLevel"][id] = lv
	if roll != null:
		s["gunRoll"][id] = roll
	else:
		(s["gunRoll"] as Dictionary).erase(id)
	var lo: Array = (s.get("loadout", []) as Array).duplicate()
	var mx: int = G.profile.loadout_max()
	var carried := false
	if not have and not lo.has(id) and lo.size() < mx:
		lo.append(id)
		s["loadout"] = lo
		carried = true
		(G.weapons.bank as Dictionary).erase(id)   # a fresh gun comes loaded
	var key := lo.find(id) + 1
	if key > 0:   # the carried guns follow at once (a swapped gun keeps its rounds, cut to its magazine)
		G.apply_loadout()
	if launcher:
		G.weapons.launchers.on_acquire(id, not have)
	var line: String
	if old != null:
		line = "Swapped for %s · %s Lv %d" % [nm, nt["name"], int(lv)]
	else:
		line = nm + (" · carried on key %d" % key if carried else " · in your backpack (Tab)")
	return {"line": line, "old": old, "carried": carried, "key": key}


## WeaponDrops.take_hook: E on a drop (the drop's own exit, sound and puff are in WeaponDrops.take)
func take(d: WeaponDrops.WDrop) -> void:
	var s := _slot()
	var def: Dictionary = InkWeapons.WEAPONS.get(d.id, {"name": d.id})
	if d.melee:
		if not (s.get("melee") is Array):
			s["melee"] = []
		if not (s["melee"] as Array).has(d.id):
			(s["melee"] as Array).append(d.id)
		s["meleeSel"] = d.id
		G.hud.pickup(str(def["name"]), "melee", 0)
		G.hud.toast(str(def["name"]) + " · on V", 1.8, "tick:gear")
		G.weapons.melee_id = d.id
	else:
		var r := acquire(d.id, d.tier, float(d.level), d.roll)
		if r["old"] != null:
			var o: Dictionary = r["old"]
			WeaponDrops.spawn(str(o["id"]), str(o["tier"]), d.x, d.z, false, d.y, int(o["level"]), o["roll"])
		G.hud.toast(str(r["line"]), 2.4, "tick:gear")   # the gun in hand stays in hand: the new one waits on its key
	G.profile.save()


## what E would do with drop d right now: {text, sub}
func prompt_for(d: WeaponDrops.WDrop) -> Dictionary:
	var s := _slot()
	var def: Dictionary = InkWeapons.WEAPONS.get(d.id, {"name": d.id})
	if d.melee:
		return {"text": "Take " + str(def["name"]), "sub": "Melee · goes on V"}
	var T := WeaponDrops.tier(d.tier)
	var nm := skin_name(d.id, d.tier, d.roll)
	var have: bool = (s.get("arsenal", []) as Array).has(d.id)
	var lo: Array = s.get("loadout", [])
	var mx: int = G.profile.loadout_max()
	var sub: String
	if have:
		sub = "Swap · your %s Lv %d stays here" % [tier_of(d.id)["name"], int(own_level(d.id))]
	else:
		sub = ("Carried on key %d" % (lo.size() + 1)) if lo.size() < mx else "Goes to your backpack"
	return {"text": ("Swap for " if have else "Take ") + nm, "sub": "%s · Lv %d · %s" % [T["name"], d.level, sub]}


## WD.useTarget(G): {d, text, sub, color, gun} or null
func use_target(p: Dictionary) -> Variant:
	var u: Variant = WeaponDrops.use_target(p)
	if u == null:
		return null
	var pr := prompt_for(u["d"])
	u["text"] = pr["text"]
	u["sub"] = pr["sub"]
	return u


# ---------------------------------------------------------------- wdrops.js: rolls on a player kill
## the guns that can drop on this level: every gun unlocked up to it (falls back to the arsenal)
func pool() -> Array:
	var out: Array = []
	for id: Variant in InkData.owned_weapons(int(cur_level())):
		if G.weapons.vm.playable(str(id)):
			out.append(str(id))
	if out.is_empty():
		out = (_slot().get("arsenal", []) as Array).duplicate()
	return out


## a robot was wrecked by the player: maybe drop a gun (soldiers' own table; every other robot 5 % in all, split
## like the soldiers' table; crawlers and bombers never)
func roll(r: Variant) -> Variant:
	var type := str(FxEnv.g(r, "type", ""))
	var row: Variant = InkData.enemies().get(type)
	var odds: Variant = (row as Dictionary).get("weaponDrops") if row is Dictionary else null
	if not (odds is Dictionary):
		if NO_GUN.has(type):
			return null
		var sold: Dictionary = (InkData.enemies().get("soldier", {}) as Dictionary).get("weaponDrops", {})
		var tot := 0.0
		for t: String in sold:
			tot += float(sold[t])
		odds = {}
		for t: String in sold:
			odds[t] = float(sold[t]) * OTHER_GUN_CHANCE / tot if tot > 0.0 else 0.0
	var x := randf()
	var acc := 0.0
	var tier := ""
	for i in range(WeaponDrops.TIERS.size() - 1, -1, -1):
		var tid: String = WeaponDrops.TIERS[i]["id"]
		acc += float((odds as Dictionary).get(tid, 0.0))
		if x < acc:
			tier = tid
			break
	if tier == "":
		return null
	var p := pool()
	if p.is_empty():
		return null
	return WeaponDrops.spawn(p[int(floor(randf() * p.size()))], tier, float(FxEnv.g(r, "x")), float(FxEnv.g(r, "z")), false, float(FxEnv.g(r, "y")), int(cur_level()))


static func roll_tier(w: Dictionary) -> String:
	var tot := 0.0
	for k: String in w:
		tot += float(w[k])
	var x := randf() * tot
	for k: String in w:
		x -= float(w[k])
		if x < 0.0:
			return k
	return "gray"


## from campaign level 14: maybe a launcher (RL-3 Hothead 60 %, ML-6 Murmur 40 %)
func roll_launcher(r: Variant) -> Variant:
	if randf() >= InkGunLevel.launcher_drop_chance(str(FxEnv.g(r, "type", "")), cur_level()):
		return null
	var id := "hothead" if randf() < 0.6 else "murmur"
	var def: Variant = InkWeapons.WEAPONS.get(id)
	if not (def is Dictionary) or not G.weapons.vm.playable(id):
		return null
	return WeaponDrops.spawn(id, roll_tier(InkGunLevel.LAUNCHER_TIERS), float(FxEnv.g(r, "x")), float(FxEnv.g(r, "z")), false, float(FxEnv.g(r, "y")), int(cur_level()), InkGunLevel.roll_launcher(def, _rng()))


## a blade bot was wrecked: maybe drop the melee weapon it wields
func melee(r: Variant, id: String) -> Variant:
	var row: Variant = InkData.enemies().get(str(FxEnv.g(r, "type", "")))
	var ch: float = float((row as Dictionary).get("meleeDrop", 0.07)) if row is Dictionary else 0.07
	if id == "" or not InkWeapons.WEAPONS.has(id) or randf() >= ch:
		return null
	if (_slot().get("melee", []) as Array).has(id):   # you carry it already: nothing to take
		return null
	return WeaponDrops.spawn(id, "gray", float(FxEnv.g(r, "x")), float(FxEnv.g(r, "z")), true, float(FxEnv.g(r, "y")))


## the player drops a gun (Inventory): it lands with its tier, level and roll and leaves the arsenal
func drop_gun(id: String, x: float, z: float, y: float) -> bool:
	var s := _slot()
	var ars: Array = s.get("arsenal", [])
	if not ars.has(id):
		return false
	var lo: Array = s.get("loadout", [])
	var at := lo.find(id)
	if at >= 0 and lo.size() <= 1:
		return false
	var d := WeaponDrops.spawn(id, str(tier_of(id)["id"]), x, z, false, y, int(own_level(id)), (s.get("gunRoll", {}) as Dictionary).get(id))
	if d == null:
		return false
	if at >= 0:
		lo.remove_at(at)
	ars.erase(id)
	s["owned"] = ars.duplicate()
	for k: String in ["gunTier", "gunLevel", "gunRoll"]:
		if s.get(k) is Dictionary:
			(s[k] as Dictionary).erase(id)
	(G.weapons.bank as Dictionary).erase(id)
	return true


# ---------------------------------------------------------------- drops.js: the bag side of a gear drop
## Drops.collect_hook: put the item in the bag (auto-wear into an empty shield / vest slot, auto-fit an empty
## compatible slot of the gun in hand), the HUD card; false = it stays on the floor (bag full)
func collect(d: Drops.Drop) -> bool:
	var g: Dictionary = G.profile.gear()
	var item: Dictionary = d.it
	var wsl := InkLoot.slot_of(item) if InkLoot.is_worn(item) else ""
	var cap: float = INF if (wsl != "" and g.get(wsl) == null) else float(G.profile.bag_cap())
	if InkLoot.add_item(g, item, cap) == null:
		if d.full_t <= 0.0:
			d.full_t = 3.0
			G.hud.toast("Bag full (%d/%d) · drop or scrap gear in the Inventory (Tab)" % [(g["inv"] as Array).size(), G.profile.bag_cap()], 2.4, "note")
		return false
	var note := "In your bag"
	var cur: Variant = G.weapons.ws.get("cur")
	if wsl != "" and g.get(wsl) == null:
		InkLoot.equip_worn(g, wsl, item["id"])
		note = "Shield equipped" if wsl == "shield" else "Vest equipped"
	elif InkLoot.is_attachment(item) and cur != null:
		var wid := str(cur)
		var def: Dictionary = InkWeapons.WEAPONS[wid]
		var sl := InkLoot.slot_of(item)
		if InkLoot.compatible(item, wid, def) and not InkLoot.weapon_items(g, wid).has(sl):
			InkLoot.attach(g, wid, def, item["id"])
			note = "Fitted to " + str(def["name"])
	G.refresh_gear(item["type"] == "shield" and g.get("shield") == item["id"])
	G.profile.save()
	G.hud.loot(item, note)
	return true


## Drops.free_spot_hook (drops.js freeSpot): nudge a drop out of a box toward the player
func free_spot(x: float, z: float) -> Vector2:
	var w: LevelWorld = G.world
	if w == null:
		return Vector2(x, z)
	var blocked := func(px: float, pz: float) -> bool:
		for b: Dictionary in w.query(px - 0.35, pz - 0.35, px + 0.35, pz + 0.35):
			if b["noRay"]:
				continue
			var f := w.ground_at(px, pz)
			if float(b["y0"]) - f < 0.6 and float(b["y1"]) - f > 0.15 and px > float(b["x0"]) - 0.35 and px < float(b["x1"]) + 0.35 and pz > float(b["z0"]) - 0.35 and pz < float(b["z1"]) + 0.35:
				return true
		return false
	if not blocked.call(x, z):
		return Vector2(x, z)
	var p: Dictionary = G.player_dict()
	var dx: float = float(p.get("x", x)) - x
	var dz: float = float(p.get("z", z)) - z
	var dl := sqrt(dx * dx + dz * dz)
	if dl == 0.0:
		dl = 1.0
	var s := 0.4
	while s <= 4.0:
		var nx := x + dx / dl * s
		var nz := z + dz / dl * s
		if not blocked.call(nx, nz):
			return Vector2(nx, nz)
		s += 0.4
	return Vector2(x, z)
