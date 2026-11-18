class_name LootManager
extends Node
## Kills -> XP, levels, gems and loot drops; pickups in the world; the worn shield / vest and skill numbers at runtime.
## Rules are Inkbolt's (ported core): InkSkills.kill_xp / level_from_xp, InkGems.robot_drop, InkLoot.roll_drop (5% per kill,
## type weights, rarity odds by level), InkLoadout.pickup, InkLoot shield / armour math.
##
## The level calls: setup(player, hud, profile) once, on_enemy_died(enemy) from its died handler.
## Campaign level: Inkshot has a single operation map, so the player's level stands in for the campaign level in the
## loot / XP formulas (rarity odds, minCleared gates = level - 1, kill XP map multiplier). Override with `map_level_override`.

const PEEK_R := 6.0          ## the loot card shows inside this range
const USE_R := 2.6           ## E picks up inside this range (IB.WeaponDrops USE_R 2.4)
const GEM_R := 2.6           ## gems are magnetised
const GUN_DROP_CHANCE := 0.03   ## per kill: a gun from the arsenal table (Inkbolt dropped guns from stands / racks; this is Inkshot's kill drop)

var player: CharacterBody3D
var hud: InkHud
var profile: InkProfile
var rng: InkRng
var map_level_override := 0
var peek: LootPickup = null
var can_take := false
var shield: Variant = null           ## InkLoot shield state (see loot.gd shield_state) or null
var shield_item_id: Variant = null
var _fx_applied := {"dmgMul": 1.0, "magMul": 1.0, "rateMul": 1.0, "reloadMul": 1.0, "maxHpMul": 1.0}
var _armor_hp := 0.0
var _tank := 1.0


func setup(p: CharacterBody3D, h: InkHud, prof: InkProfile) -> void:
	player = p
	hud = h
	profile = prof
	rng = InkRng.mulberry32(randi())
	player.damage_filter = Callable(self, "_filter_damage")
	_check_starters(false)
	refresh_gear()


func map_level() -> int:
	return map_level_override if map_level_override > 0 else maxi(1, profile.level())


# ------------------------------------------------------------------ gear at runtime

## Pushes loadout, attachments, skills and worn gear onto the player. Call after any change in the profile.
func refresh_gear() -> void:
	profile.sync_progress()
	profile.apply_to_player(player)
	var w: Node = player.weapons
	var fx: Dictionary = profile.skill_fx()
	# skill multipliers stack on top of run cards, so apply the change since last time
	w.dmg_mul *= float(fx["dmgMul"]) / float(_fx_applied["dmgMul"])
	w.mag_mul *= float(fx["magMul"]) / float(_fx_applied["magMul"])
	w.rof_mul *= float(fx["rateMul"]) / float(_fx_applied["rateMul"])
	w.reload_mul *= float(fx["reloadMul"]) / float(_fx_applied["reloadMul"])
	_tank = float(fx["dmgTakenMul"])
	var armor: Dictionary = InkLoot.armor_of(profile.worn("armor"))
	var old_max: float = player.max_hp
	var base_hp: float = (old_max - _armor_hp) / float(_fx_applied["maxHpMul"])
	player.max_hp = base_hp * float(fx["maxHpMul"]) + float(armor["hp"])
	if player.max_hp > old_max:
		player.hp += player.max_hp - old_max
	player.hp = minf(player.hp, player.max_hp)
	_armor_hp = float(armor["hp"])
	for k: String in _fx_applied.keys():
		_fx_applied[k] = fx[k]
	player.health_changed.emit(player.hp, player.max_hp)
	# shield: a fresh state whenever the worn cell changes
	var sh: Variant = profile.worn("shield")
	var sid: Variant = (sh as Dictionary).get("id") if sh != null else null
	if sid != shield_item_id:
		shield_item_id = sid
		shield = InkLoot.shield_state(sh) if sh != null else null
	w.ammo_changed.emit()


func _filter_damage(amount: float) -> float:
	var a: float = amount * _tank
	a = InkLoot.armor_cut(profile.worn("armor"), a)
	if shield != null:
		var r: Dictionary = InkLoot.absorb(shield, a)
		a = float(r["through"])
	return a


## Inkbolt's starter gear: the first shield cell once LV 3 is reached, the first vest at LV 5 (loot.starters).
func _check_starters(announce: bool) -> void:
	var g: Dictionary = profile.gear()
	for s: Dictionary in InkLoot.T()["starters"]:
		if profile.level() >= int(s["cleared"]) and not (g.has(s["flag"]) and g[s["flag"]]):
			var item: Dictionary = InkLoot.make_item(str(s["type"]), "common", float(profile.level()), rng)
			var r: Dictionary = profile.add_item(item, "")
			g[s["flag"]] = true
			if announce and hud:
				hud.ticker(str(s["note"]), "gear")
			if not r["ok"]:
				g.erase(s["flag"])


# ------------------------------------------------------------------ kills

func on_enemy_died(e: Node) -> void:
	var type_id: String = str(e.type_id)
	var lvl: float = float(map_level())
	var gem_type: String = type_id if InkData.enemies().has(type_id) else "soldier"
	var xp: int = InkSkills.kill_xp(type_id, lvl)
	var gems: Dictionary = InkGems.robot_drop(gem_type, lvl)
	var at: Vector3 = (e as Node3D).global_position
	hud.hit_marker("kill")
	hud.xp_gain(xp)
	var w: Node = player.weapons
	var cls_name: String = InkCard.CLS_NAMES.get(str(w.def().get("cls", "")), "Gun")
	hud.kill_feed(cls_name, str(e.t.get("name", type_id)), int(gems["total"]))
	InkLoot.shield_kill(shield)
	# gems
	var gn: int = int(gems["total"])
	if gn > 0:
		var parts: int = 1 if gn < 4 else (2 if gn < 12 else 3)
		for i in parts:
			var n: int = gn / parts + (gn % parts if i == 0 else 0)
			drop_gems(n, at)
	# gear: the 5% roll (armour never drops from nothing: the vest has its own minCleared gate)
	var ctx: Dictionary = {"level": lvl, "cleared": maxf(0.0, lvl - 1.0)}
	var item: Variant = InkLoot.roll_drop(rng, ctx)
	if item != null:
		drop_item(item, at)
	# a gun
	if rng.next_float() < GUN_DROP_CHANCE:
		_roll_gun_drop(at)
	var up: int = profile.add_xp(xp)
	if up > 0:
		_on_level_up(up)
	hud.gems_changed()


## Operation complete: Inkbolt's level-clear XP (InkSkills.clear_xp).
func award_clear() -> void:
	var xp: int = InkSkills.clear_xp(float(map_level()))
	hud.xp_gain(xp)
	var up: int = profile.add_xp(xp)
	profile.save()
	if up > 0:
		_on_level_up(up)


func _on_level_up(lv: int) -> void:
	refresh_gear()
	var sub: String = "+1 skill point · TAB"
	var rules: Dictionary = InkData.loadout_rules()
	if lv == int(rules["extraAfter"]):
		sub = "Third weapon slot unlocked · +1 skill point"
	hud.banner("Level up · LV %d" % lv, sub, 3.4, "yl")
	_check_starters(true)
	refresh_gear()


func _roll_gun_drop(at: Vector3) -> void:
	var lv: int = map_level()
	var list: Array = []
	for id: String in InkData.weapons().keys():
		var d: Dictionary = InkData.weapons()[id]
		if str(d["cls"]) in ["melee", "grenade"] or str(d.get("fire", "")) == "throw" or int(d.get("unlock", 0)) <= 0 or int(d["unlock"]) > lv + 1:
			continue
		list.append({"id": id, "weight": 1.0 if not profile.arsenal().has(id) else 0.25})
	if list.is_empty():
		return
	var gid: String = str(InkLoot.pick_weighted(list, rng)["id"])
	var tl: Array = []
	for t: String in InkGunLevel.LAUNCHER_TIERS.keys():
		tl.append({"id": t, "weight": float(InkGunLevel.LAUNCHER_TIERS[t])})
	var tier: String = str(InkLoot.pick_weighted(tl, rng)["id"])
	drop_gun(gid, tier, at)


# ------------------------------------------------------------------ spawning

func _ground_y(p: Vector3) -> float:
	var space: PhysicsDirectSpaceState3D = (player as Node3D).get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.5, p + Vector3.DOWN * 30.0, 1)
	var hit: Dictionary = space.intersect_ray(q)
	return float((hit["position"] as Vector3).y) if not hit.is_empty() else p.y


func _place(pk: LootPickup, at: Vector3, spread: float) -> void:
	var a: float = rng.next_float() * TAU
	var r: float = rng.next_float() * spread
	var pos: Vector3 = at + Vector3(cos(a) * r, 0.0, sin(a) * r)
	pos.y = _ground_y(pos)
	add_child(pk)
	pk.global_position = pos


func drop_item(item: Dictionary, at: Vector3) -> LootPickup:
	var d: Dictionary = item.duplicate(true)
	var pk: LootPickup = LootPickup.make("item", d, InkUI.rarity_color(str(item["rarity"])), str(item["rarity"]))
	_place(pk, at, 1.0)
	return pk


func drop_gun(id: String, tier: String, at: Vector3) -> LootPickup:
	var rar: String = {"gray": "common", "green": "common", "blue": "rare", "purple": "epic", "orange": "legendary"}[tier]
	var pk: LootPickup = LootPickup.make("gun", {"id": id, "tier": tier}, InkUI.tier_color(tier), rar)
	_place(pk, at, 1.0)
	return pk


func drop_gems(n: int, at: Vector3) -> LootPickup:
	var pk: LootPickup = LootPickup.make("gems", {"n": n}, LootPickup.GEM_COL, "common")
	_place(pk, at, 1.6)
	return pk


# ------------------------------------------------------------------ pickups

func _process(dt: float) -> void:
	if player == null:
		return
	if shield != null:
		InkLoot.tick_shield(shield, dt)
	var best: LootPickup = null
	var bd: float = PEEK_R
	var pp: Vector3 = player.global_position + Vector3.UP * 0.9
	for n: Node in get_tree().get_nodes_in_group("loot_pickups"):
		var pk: LootPickup = n as LootPickup
		if pk == null or pk.arm > 0.0:
			continue
		var d: float = pk.global_position.distance_to(pp)
		if pk.kind == "gems":
			if d < GEM_R:
				_collect(pk)
			continue
		if d < bd:
			bd = d
			best = pk
	peek = best
	can_take = best != null and bd <= USE_R


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("interact") and can_take and peek != null and is_instance_valid(peek) and not get_tree().paused:
		_collect(peek)
		get_viewport().set_input_as_handled()


func peek_card() -> Dictionary:
	if peek == null or not is_instance_valid(peek):
		return {}
	var w: Node = player.weapons
	match peek.kind:
		"gun":
			var id: String = str(peek.data["id"])
			var tier: String = str(peek.data["tier"])
			# compare against the gun in hand: show the dropped gun at its tier
			var saved: Variant = (profile.slot["gunTier"] as Dictionary).get(id)
			(profile.slot["gunTier"] as Dictionary)[id] = tier
			var card: Dictionary = InkCard.gun_card(id, profile, str(w.cur) if w.cur != id else "", "OWNED" if profile.arsenal().has(id) else "NEW")
			if saved == null:
				(profile.slot["gunTier"] as Dictionary).erase(id)
			else:
				(profile.slot["gunTier"] as Dictionary)[id] = saved
			return card
		"gems":
			return InkCard.gem_card(int(peek.data["n"]))
	var item: Dictionary = peek.data
	var vs: Variant = null
	var sl: String = InkLoot.slot_of(item)
	if InkLoot.is_worn(item):
		vs = profile.worn(sl)
	elif InkLoot.is_attachment(item) and w.cur != "":
		vs = profile.attached(str(w.cur)).get(sl)
	return InkCard.item_card(item, vs, "", profile)


func _collect(pk: LootPickup) -> void:
	var w: Node = player.weapons
	match pk.kind:
		"gems":
			var n: int = int(pk.data["n"])
			profile.add_gems(n)
			hud.ticker("+%d gems" % n, "ammo")
			hud.gems_changed()
		"gun":
			var id: String = str(pk.data["id"])
			var tier: String = str(pk.data["tier"])
			var name: String = str(InkData.weapons()[id]["name"])
			var r: Dictionary = profile.add_gun(id, tier, str(w.cur))
			if r["new"]:
				refresh_gear()
				w.switch_to(id)
				hud.ticker("%s · %s" % [name, InkUI.tier_name(tier)], "gear")
				hud.banner(name, "New weapon · %s" % InkUI.tier_name(tier), 2.4, "yl")
			elif r["upgraded"]:
				hud.ticker("%s upgraded · %s" % [name, InkUI.tier_name(tier)], "gear")
			else:
				var g: Dictionary = w.guns.get(id, {})
				if not g.is_empty():
					g["reserve"] = int(g["reserve"]) + int(w.mag_size(w.defs[id]))
				hud.ticker("%s ammo" % name, "ammo")
		_:
			var item: Dictionary = pk.data
			var r2: Dictionary = profile.add_item(item, str(w.cur))
			if not r2["ok"]:
				hud.toast("%s\nDrop or scrap gear in the field kit (TAB)" % str(r2["note"]), 2.6)
				return
			hud.ticker("%s · %s" % [str(item["name"]), str(r2["note"])], "gear" if r2["note"] != "In your bag" else "item")
			refresh_gear()
	pk.queue_free()
	if pk == peek:
		peek = null
		can_take = false
