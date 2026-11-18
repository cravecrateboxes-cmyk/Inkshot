class_name InkProfile
extends RefCounted
## The player's persistent progress, held in one Inkbolt save slot (core/saves.gd schema): XP / level, skills, gems,
## arsenal + loadout, gun tiers, and the gear bag. All rules come from the ported core (InkSkills, InkLoot, InkLoadout,
## InkGunLevel, InkSaves); this class only glues them together and writes user://inkshot_save.json.
##
## Level and progress: Inkbolt gated skill points / the 3rd slot on campaign levels cleared. Inkshot has one operation
## map, so the PLAYER level stands in: skill points follow `gained = LV - 1` (InkSkills.gained) and the loadout
## size is InkSkills.loadout_max(LV) (3rd slot at LV 10).

signal changed
signal leveled(level: int)

const SAVE_PATH := "user://inkshot_save.json"
const SLOT_ID := 1
const STARTER_ARSENAL: Array = ["pip", "rivet"]

var backend: Dictionary = {}
var slot: Dictionary = {}
var persist: bool = true
var dirty: bool = false
var base_defs: Dictionary = {}     ## weapon defs before attachments, captured by apply_to_player


func _init(persist_to_disk: bool = true) -> void:
	persist = persist_to_disk


func load_or_new() -> void:
	backend = {}
	if persist and FileAccess.file_exists(SAVE_PATH):
		var f: FileAccess = FileAccess.open(SAVE_PATH, FileAccess.READ)
		if f != null:
			var parsed: Variant = JSON.parse_string(f.get_as_text())
			if parsed is Dictionary:
				backend = parsed
	var s: Variant = InkSaves.load_slot(backend, SLOT_ID)
	if s == null:
		slot = InkSaves.new_slot(SLOT_ID, float(randi()), _now_ms())
		slot["arsenal"] = STARTER_ARSENAL.duplicate()
		slot["loadout"] = STARTER_ARSENAL.duplicate()
		slot["gunTier"] = {}
		InkGunLevel.fill(slot)
	else:
		slot = s
	if not (slot.get("gunTier") is Dictionary):
		slot["gunTier"] = {}
	slot["gear"] = InkLoot.migrate_gear(slot["gear"])
	sync_progress()


func _now_ms() -> float:
	return Time.get_unix_time_from_system() * 1000.0


func save() -> void:
	if not persist:
		return
	InkSaves.save_slot(backend, slot, _now_ms())
	var f: FileAccess = FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(backend))
	dirty = false


# ------------------------------------------------------------------ level / xp / skills

func xp() -> int:
	return int(slot.get("xp", 0))


func level() -> int:
	return InkSkills.level_from_xp(xp())


## Keeps the fields the Inkbolt formulas read ("highest" = progress) in step with the player level.
func sync_progress() -> void:
	slot["highest"] = level()


func progress() -> Dictionary:
	return InkSkills.xp_progress(xp())


func gained() -> int:
	return level() - 1


func points() -> int:
	return InkSkills.available(slot["skills"], gained())


func skills() -> Dictionary:
	return slot["skills"]


func loadout_max() -> int:
	return InkSkills.loadout_max(level())


func gems() -> int:
	return int(slot.get("gems", 0))


func add_gems(n: int) -> void:
	slot["gems"] = gems() + n
	dirty = true
	changed.emit()


## Adds XP; returns the new level when it rose, else 0.
func add_xp(n: int) -> int:
	var before: int = level()
	slot["xp"] = xp() + maxi(0, n)
	var after: int = level()
	sync_progress()
	dirty = true
	if after > before:
		leveled.emit(after)
		save()
		changed.emit()
		return after
	changed.emit()
	return 0


func buy_skill(id: String) -> bool:
	var ns: Variant = InkSkills.buy(slot["skills"], gained(), id)
	if ns == null:
		return false
	slot["skills"] = ns
	save()
	changed.emit()
	return true


## RESPEC for gems (InkSkills.respec mutates the slot). Returns {ok, cost, reason}.
func respec() -> Dictionary:
	var r: Dictionary = InkSkills.respec(slot)
	if r["ok"]:
		save()
		changed.emit()
	return r


func skill_fx() -> Dictionary:
	return InkSkills.effects(slot["skills"])


# ------------------------------------------------------------------ guns

func arsenal() -> Array:
	return slot["arsenal"]


func loadout() -> Array:
	return slot["loadout"]


func tier_of(id: String) -> String:
	var t: Variant = (slot["gunTier"] as Dictionary).get(id, "gray")
	return str(t) if TIER_IDS.has(str(t)) else "gray"


const TIER_IDS: Array = ["gray", "green", "blue", "purple", "orange"]


func gun_level(id: String) -> float:
	return float((slot["gunLevel"] as Dictionary).get(id, 1))


## A gun found or bought: joins the arsenal; takes a free slot, else replaces the gun in hand. A better tier of a gun
## already owned upgrades it. Returns {new, slot, upgraded}.
func add_gun(id: String, tier: String, cur_id: String) -> Dictionary:
	var had: bool = (slot["arsenal"] as Array).has(id)
	var upgraded: bool = false
	if had:
		if TIER_IDS.find(tier) > TIER_IDS.find(tier_of(id)):
			(slot["gunTier"] as Dictionary)[id] = tier
			upgraded = true
		dirty = true
		changed.emit()
		return {"new": false, "slot": -1, "upgraded": upgraded}
	var r: Dictionary = InkLoadout.pickup(slot["loadout"], slot["arsenal"], loadout_max(), id, cur_id)
	slot["arsenal"] = r["arsenal"]
	slot["loadout"] = r["loadout"]
	(slot["gunTier"] as Dictionary)[id] = tier
	(slot["gunLevel"] as Dictionary)[id] = maxf(1.0, float(level()) - 2.0)
	InkLoot.prune(slot["gear"], slot["loadout"])
	save()
	changed.emit()
	return {"new": true, "slot": int(r["slot"]), "upgraded": false}


## Equip arsenal gun `id` into slot index `si` (InkLoadout.assign rules).
func equip_gun(si: int, id: String) -> void:
	if not (slot["arsenal"] as Array).has(id):
		return
	slot["loadout"] = InkLoadout.fix(InkLoadout.assign(slot["loadout"], loadout_max(), si, id), slot["arsenal"], loadout_max())
	save()
	changed.emit()


# ------------------------------------------------------------------ gear

func gear() -> Dictionary:
	return slot["gear"]


func bag_cap() -> int:
	return InkLoot.bag_cap(float(level()))


func worn(sl: String) -> Variant:
	return InkLoot.worn(slot["gear"], sl)


func attached(wid: String) -> Dictionary:
	return InkLoot.weapon_items(slot["gear"], wid)


## Adds a rolled item to the bag (auto-wears into an empty shield / armour slot, fits an empty compatible attachment slot
## on `cur_id`). Returns {ok, note}.
func add_item(item: Dictionary, cur_id: String) -> Dictionary:
	var g: Dictionary = slot["gear"]
	var ws: String = InkLoot.slot_of(item) if InkLoot.is_worn(item) else ""
	var cap: float = INF if (ws != "" and g.get(ws) == null) else float(bag_cap())
	var it: Variant = InkLoot.add_item(g, item, cap)
	if it == null:
		return {"ok": false, "note": "Bag full (%d/%d)" % [(g["inv"] as Array).size(), bag_cap()]}
	var note: String = "In your bag"
	if ws != "" and g.get(ws) == null:
		InkLoot.equip_worn(g, ws, item["id"])
		note = "Shield equipped" if ws == "shield" else "Vest equipped"
	elif InkLoot.is_attachment(item) and cur_id != "":
		var def: Dictionary = InkData.weapons()[cur_id]
		var sl: String = InkLoot.slot_of(item)
		if InkLoot.compatible(item, cur_id, def) and not InkLoot.weapon_items(g, cur_id).has(sl):
			InkLoot.attach(g, cur_id, def, item["id"])
			note = "Fitted to " + str(def["name"])
	save()
	changed.emit()
	return {"ok": true, "note": note}


func wear(sl: String, id: Variant) -> void:
	InkLoot.equip_worn(slot["gear"], sl, id)
	save()
	changed.emit()


func fit(wid: String, id: Variant) -> bool:
	var ok: bool = InkLoot.attach(slot["gear"], wid, InkData.weapons()[wid], id)
	if ok:
		save()
		changed.emit()
	return ok


func unfit(wid: String, sl: String) -> void:
	InkLoot.detach(slot["gear"], wid, sl)
	save()
	changed.emit()


func scrap(id: Variant) -> void:
	InkLoot.discard(slot["gear"], id)
	save()
	changed.emit()


# ------------------------------------------------------------------ applying to the live player

## Pushes loadout size, loadout, attachments (weapon def mods), skills and gear onto the player's WeaponSystem / health.
func apply_to_player(p: Node) -> void:
	var w: Node = p.weapons
	if w == null:
		return
	if base_defs.is_empty():
		base_defs = (w.defs as Dictionary).duplicate(true)
	w.slot_max = loadout_max()
	var keep: String = w.cur
	var wanted: Array = InkLoadout.fix(slot["loadout"], slot["arsenal"], w.slot_max)
	slot["loadout"] = wanted
	w.loadout.clear()
	for id: String in wanted:
		w.give(id)
		var d: Dictionary = base_defs[id]
		var mods: Dictionary = InkLoot.weapon_items(slot["gear"], id)
		w.defs[id] = InkLoot.apply_mods(d, mods) if not mods.is_empty() else d
	w.cur = ""
	w.switch_to(keep if wanted.has(keep) else wanted[0])
	w.ammo_changed.emit()
