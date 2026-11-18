class_name InkSaves
extends RefCounted
## Save slots and settings (core/saves.js, brief 5.14). Pure.
## The JS storage backend (localStorage-like) becomes a plain Dictionary String -> String (a memory backend);
## every function that touched it takes that Dictionary. `now_ms` replaces the JS clock.
## JS `null` returns map to null.

const PREFIX := "inkbolt."
const SLOTS := 3
const SETTINGS_KEY := "inkbolt.settings"
const DEFAULT_SETTINGS := {
	"sfx": true, "mouseSens": 1.0, "touchSens": 1.0, "fov": 100.0, "invertY": false, "graphics": "auto",
	"shake": true, "headBob": true, "reduceFlash": false,
}


static func _is_num(v: Variant) -> bool:
	return typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT


static func _clone(o: Variant) -> Variant:
	return JSON.parse_string(JSON.stringify(o))


static func slot_key(id: Variant) -> String:
	return PREFIX + "slot" + InkData.js_str(float(id))


static func default_gear() -> Dictionary:
	return {"inv": [], "shield": null, "armor": null, "attach": {}, "next": 1, "found": 0}


## JS `x >>> 0` for a number
static func _u32(x: float) -> int:
	return int(fmod(floorf(x), 4294967296.0) + 4294967296.0) % 4294967296 if x == x else 0


static func default_slot(id: Variant, seed_value: float, saved_at: Variant) -> Dictionary:
	return {
		"v": 1, "id": id, "level": 1, "highest": 0, "xp": 0, "gems": 0, "upgrades": {},
		"arsenal": [], "loadout": [], "skills": {},
		"stats": {"kills": 0, "deaths": 0, "time": 0, "coreHits": 0},
		"best": {},
		"gear": default_gear(),
		"seed": _u32(seed_value), "saved": saved_at,
	}


static func _truthy(v: Variant) -> bool:
	if v == null:
		return false
	if _is_num(v):
		return float(v) != 0.0
	if typeof(v) == TYPE_STRING:
		return v != ""
	if typeof(v) == TYPE_BOOL:
		return v
	return true


## Fill missing fields of a v:1 slot; unknown future versions are kept untouched. Returns null for a non-object.
static func migrate(obj: Variant) -> Variant:
	if not (obj is Dictionary):
		return null
	var o: Dictionary = obj
	var v: Variant = 1 if not o.has("v") else o["v"]
	if not _is_num(v) or float(v) > 1.0:
		return obj
	var d: Dictionary = default_slot(o["id"] if _truthy(o.get("id")) else 1, float(o["seed"]) if _is_num(o.get("seed")) and _truthy(o["seed"]) else 0.0,
		o["saved"] if _truthy(o.get("saved")) else 0)
	var out: Dictionary = {}
	for k: String in d.keys():
		out[k] = d[k]
	for k: String in o.keys():
		out[k] = o[k]
	out["v"] = 1
	for f: String in ["upgrades", "stats", "best"]:
		if not (o.get(f) is Dictionary):
			out[f] = d[f]
		elif f == "stats":
			var s: Dictionary = {}
			for sk: String in (d["stats"] as Dictionary).keys():
				s[sk] = d["stats"][sk]
			for sk: String in (o["stats"] as Dictionary).keys():
				s[sk] = o["stats"][sk]
			out["stats"] = s
	if not (o.get("gear") is Dictionary):
		out["gear"] = default_gear()
	else:
		var g: Dictionary = default_gear()
		for k: String in (o["gear"] as Dictionary).keys():
			g[k] = o["gear"][k]
		if not (g["inv"] is Array):
			g["inv"] = []
		if not (g["attach"] is Dictionary):
			g["attach"] = {}
		if not _is_num(g["next"]):
			g["next"] = 1
		out["gear"] = g
	if not _is_num(out["level"]) or float(out["level"]) < 1.0:
		out["level"] = 1
	if not _is_num(out["highest"]) or float(out["highest"]) < 0.0:
		out["highest"] = 0
	if not _is_num(out["gems"]) or float(out["gems"]) < 0.0:
		out["gems"] = 0
	if not _is_num(out["seed"]):
		out["seed"] = 0
	if not _is_num(out["saved"]):
		out["saved"] = 0
	# loadout: the brief's class map {pistol: 'pip'} (older saves) becomes the ordered list
	var lo: Array = []
	if o.get("loadout") is Array:
		lo = (o["loadout"] as Array).duplicate()
	else:
		if o.get("owned") is Array:
			lo = (o["owned"] as Array).duplicate()
		if o.get("loadout") is Dictionary:
			for c: String in (o["loadout"] as Dictionary).keys():
				lo.append(o["loadout"][c])
	lo = lo.filter(func(id: Variant) -> bool: return typeof(id) == TYPE_STRING)
	var ars: Array = []
	if o.get("arsenal") is Array:
		ars.append_array(o["arsenal"])
	if o.get("owned") is Array:
		ars.append_array(o["owned"])
	ars.append_array(lo)
	var ars_out: Array = []
	for id: Variant in ars:
		if typeof(id) == TYPE_STRING and not ars_out.has(id):
			ars_out.append(id)
	out["arsenal"] = ars_out
	var lo_out: Array = []
	for id: Variant in lo:
		if not lo_out.has(id) and ars_out.has(id):
			lo_out.append(id)
	out["loadout"] = lo_out
	if lo_out.is_empty() and not ars_out.is_empty():
		out["loadout"] = [ars_out[0]]
	# gun item levels, rocket pool
	InkGunLevel.fill(out)
	if not (out["skills"] is Dictionary):
		out["skills"] = {}
	# player XP: a save from before XP levelling starts at the LV its progress gave
	if not (_is_num(o.get("xp")) and float(o["xp"]) >= 0.0):
		out["xp"] = InkSkills.xp_for_level(1.0 + (float(out["highest"]) if _truthy(out["highest"]) else 0.0))
	var san: Dictionary = InkSkills.sanitize(out["skills"], InkSkills.gained(out))
	out["skills"] = san["skills"]
	if san["reset"]:
		out["skillsRefunded"] = true
	return out


## "just now" / "5 min ago" / "3 h ago" / "1 day ago" / "N days ago"
static func ago(ms: float) -> String:
	var s: float = maxf(0.0, ms) / 1000.0
	if s < 60.0:
		return "just now"
	var m: int = int(floorf(s / 60.0))
	if m < 60:
		return "%d min ago" % m
	var h: int = int(floorf(float(m) / 60.0))
	if h < 24:
		return "%d h ago" % h
	var d: int = int(floorf(float(h) / 24.0))
	return "1 day ago" if d == 1 else "%d days ago" % d


# ---------------- store (backend: Dictionary String -> String) ----------------

static func _parse(raw: Variant) -> Variant:
	if raw == null:
		return null
	var j := JSON.new()
	if j.parse(str(raw)) != OK:
		return null
	return j.data if j.data is Dictionary else null


## Main key, falling back to .bak when the main value is corrupt. Missing main -> null.
static func read(backend: Dictionary, key: String) -> Variant:
	if not backend.has(key):
		return null
	var o: Variant = _parse(backend[key])
	if o != null:
		return o
	return _parse(backend.get(key + ".bak"))


## Keeps the previous (valid) value as .bak, then writes the new one.
static func write(backend: Dictionary, key: String, obj: Variant) -> void:
	if backend.has(key) and _parse(backend[key]) != null:
		backend[key + ".bak"] = backend[key]
	backend[key] = JSON.stringify(obj)


static func valid_id(id: Variant) -> bool:
	return _is_num(id) and (float(id) == 1.0 or float(id) == 2.0 or float(id) == 3.0)


static func load_slot(backend: Dictionary, id: Variant) -> Variant:
	if not valid_id(id):
		return null
	var s: Variant = migrate(read(backend, slot_key(id)))
	if s != null:
		(s as Dictionary)["id"] = id
	return s


## Returns the slot, or null for an invalid slot id (JS throws).
static func save_slot(backend: Dictionary, slot: Variant, now_ms: float) -> Variant:
	if not (slot is Dictionary) or not valid_id((slot as Dictionary).get("id")):
		return null
	(slot as Dictionary)["saved"] = now_ms
	write(backend, slot_key(slot["id"]), slot)
	return slot


static func new_slot(id: int, seed_value: float, now_ms: float) -> Dictionary:
	return default_slot(id, seed_value, now_ms)


static func list_slots(backend: Dictionary) -> Array:
	var out: Array = []
	for i in range(1, SLOTS + 1):
		out.append(load_slot(backend, i))
	return out


## first free slot id, or -1 (JS null)
static func free_slot(backend: Dictionary) -> int:
	for i in range(1, SLOTS + 1):
		if load_slot(backend, i) == null:
			return i
	return -1


static func remove_slot(backend: Dictionary, id: int) -> void:
	backend.erase(slot_key(id))
	backend.erase(slot_key(id) + ".bak")


## the most recently saved slot, or null
static func newest(backend: Dictionary) -> Variant:
	var best: Variant = null
	for s: Variant in list_slots(backend):
		if s != null and (best == null or float((s as Dictionary)["saved"]) > float((best as Dictionary)["saved"])):
			best = s
	return best


static func load_settings(backend: Dictionary) -> Dictionary:
	var s: Dictionary = DEFAULT_SETTINGS.duplicate()
	var o: Variant = read(backend, SETTINGS_KEY)
	if o is Dictionary:
		var od: Dictionary = o
		for k: String in DEFAULT_SETTINGS.keys():
			if od.has(k) and od[k] != null:
				var dv: Variant = DEFAULT_SETTINGS[k]
				var same: bool = (_is_num(dv) and _is_num(od[k])) or typeof(dv) == typeof(od[k])
				if same:
					s[k] = od[k]
		# settings v2: the old 85 default becomes the new 100 default
		if not _truthy(od.get("sv")) and _is_num(od.get("fov")) and float(od["fov"]) == 85.0:
			s["fov"] = DEFAULT_SETTINGS["fov"]
	s["fov"] = maxf(60.0, minf(130.0, float(s["fov"])))
	return s


static func save_settings(backend: Dictionary, s: Variant) -> Dictionary:
	var out: Dictionary = DEFAULT_SETTINGS.duplicate()
	for k: String in DEFAULT_SETTINGS.keys():
		if s is Dictionary and (s as Dictionary).get(k) != null:
			out[k] = s[k]
	out["sv"] = 2
	write(backend, SETTINGS_KEY, out)
	return out


static func reset_all(backend: Dictionary) -> void:
	for k: String in backend.keys():
		if k.begins_with(PREFIX):
			backend.erase(k)
	for i in range(1, SLOTS + 1):
		remove_slot(backend, i)
	backend.erase(SETTINGS_KEY)
	backend.erase(SETTINGS_KEY + ".bak")
