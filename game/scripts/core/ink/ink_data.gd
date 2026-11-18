class_name InkData
extends RefCounted
## Loads the Inkbolt data tables exported to res://data/inkbolt/*.json and the small helpers that lived beside
## the tables in the JS data files (XP curve, unlock lookups, crawler share). Everything is cached after first load.
## Note: JSON turns JS Infinity into null; weapon `reserve` null means an infinite reserve.

const DIR := "res://data/inkbolt/"
const SCOPED_WEAPONS: Array = ["longtom", "needle", "railspike"]  # data/assets.js IB.SCOPED_WEAPONS

static var _files: Dictionary = {}


static func _load(name: String) -> Dictionary:
	if _files.has(name):
		return _files[name]
	var f := FileAccess.open(DIR + name + ".json", FileAccess.READ)
	assert(f != null, "InkData: cannot open " + name)
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	assert(parsed is Dictionary, "InkData: bad json " + name)
	_files[name] = parsed
	return parsed


## JS Math.round: halves round toward +infinity (GDScript round() rounds halves away from zero).
static func js_round(x: float) -> float:
	return floorf(x + 0.5)


## JS truthiness of a JSON value.
static func truthy(v: Variant) -> bool:
	if v == null:
		return false
	match typeof(v):
		TYPE_BOOL:
			return v
		TYPE_INT, TYPE_FLOAT:
			return float(v) != 0.0 and not is_nan(float(v))
		TYPE_STRING:
			return v != ""
	return true


## JS String(number): integers print without ".0".
static func js_str(x: float) -> String:
	if x == floorf(x) and absf(x) < 1e15:
		return str(int(x))
	return str(x)


static func js_trunc(x: float) -> int:
	return int(x)  # same as `x | 0` for the ranges used here


static func clampf_js(x: float, a: float, b: float) -> float:
	return a if x < a else (b if x > b else x)


# ---- weapons.json ----
static func weapons() -> Dictionary:
	return _load("weapons")["WEAPONS"]

static func weapon_order() -> Array:
	return _load("weapons")["WEAPON_ORDER"]

static func melee_weapons() -> Array:
	return _load("weapons")["MELEE_WEAPONS"]

static func weapon_rules() -> Dictionary:
	return _load("weapons")["WEAPON_RULES"]

static func launcher_elements() -> Dictionary:
	return _load("weapons")["LAUNCHER_ELEMENTS"]


# ---- loot.json ----
static func loot() -> Dictionary:
	return _load("loot")["LOOT"]


# ---- skills.json ----
static func skills() -> Array:
	return _load("skills")["SKILLS"]

static func skill_by_id() -> Dictionary:
	if not _files.has("_skill_by_id"):
		var m: Dictionary = {}
		for s: Dictionary in skills():
			m[s["id"]] = s
		_files["_skill_by_id"] = m
	return _files["_skill_by_id"]

static func skill_tiers() -> Array:
	return _load("skills")["SKILL_TIERS"]

static func skill_points_at() -> Dictionary:
	return _load("skills")["SKILL_POINTS_AT"]  # keys are strings "1".."29"

static func skill_last_level() -> int:
	return int(_load("skills")["SKILL_LAST_LEVEL"])

static func skill_points_max() -> int:
	return int(_load("skills")["SKILL_POINTS_MAX"])

static func player_level_cap() -> int:
	return int(_load("skills")["PLAYER_LEVEL_CAP"])

static func xp_table() -> Dictionary:
	return _load("skills")["XP"]  # kill / killDefault / levelMul (need, clear, mapMul are the funcs below)

static func loadout_rules() -> Dictionary:
	return _load("skills")["LOADOUT_RULES"]

## Inkshot rank titles (military, data/inkshot/ranks.json) replace Inkbolt's junk-themed ones in the game UI.
## inkbolt_rank_titles() keeps the original table for the parity tests.
static var parity_mode := false   ## the core parity tests set this to compare against Inkbolt's titles

static func rank_titles() -> Array:
	if not parity_mode and FileAccess.file_exists("res://data/inkshot/ranks.json"):
		var f := FileAccess.open("res://data/inkshot/ranks.json", FileAccess.READ)
		var d: Dictionary = JSON.parse_string(f.get_as_text())
		return d["RANK_TITLES"]
	return inkbolt_rank_titles()

static func inkbolt_rank_titles() -> Array:
	return _load("skills")["RANK_TITLES"]

## IB.XP.need(n): total XP to reach LV n.
static func xp_need(n: int) -> int:
	var k: float = maxf(0.0, float(n - 1))
	return int(js_round(900.0 * k + 49.3 * pow(k, 2.73)))

## IB.XP.clear(L)
static func xp_clear(level: int) -> float:
	return 150.0 + 60.0 * maxf(1.0, float(level))

## IB.XP.mapMul(L)
static func xp_map_mul(level: int) -> float:
	return 1.0 if level <= 26 else 1.0 / (1.0 + 0.085 * float(level - 26))

## IB.crawlerShare(L) (data/levelplans.js)
static func crawler_share(level: int) -> float:
	if level < 30:
		return 1.0
	var c: Array = [0.85, 0.76, 0.67, 0.58, 0.49, 0.4]
	return c[mini(c.size() - 1, level - 30)]


# ---- upgrades.json ----
static func upgrades() -> Array:
	return _load("upgrades")["UPGRADES"]

static func upgrade_by_id() -> Dictionary:
	if not _files.has("_upgrade_by_id"):
		var m: Dictionary = {}
		for u: Dictionary in upgrades():
			m[u["id"]] = u
		_files["_upgrade_by_id"] = m
	return _files["_upgrade_by_id"]

static func bench_rules() -> Dictionary:
	return _load("upgrades")["BENCH_RULES"]


# ---- unlocks.json (data/unlocks.js helpers) ----
static func unlocks() -> Dictionary:
	return _load("unlocks")["UNLOCKS"]  # keys are strings

static func _unlock_levels() -> Array:
	var ks: Array = []
	for k: String in unlocks().keys():
		ks.append(int(k))
	ks.sort()
	return ks

static func owned_weapons(highest_level: int) -> Array:
	var out: Array = []
	for lv: int in _unlock_levels():
		if lv <= highest_level:
			out.append_array(unlocks()[str(lv)])
	return out

static func unlocks_at(level: int) -> Array:
	var u: Dictionary = unlocks()
	return (u[str(level)] as Array).duplicate() if u.has(str(level)) else []

## Level that unlocks weapon `id`, or -1 (JS: null).
static func unlock_level_of(id: String) -> int:
	for lv: int in _unlock_levels():
		if (unlocks()[str(lv)] as Array).has(id):
			return lv
	return -1


# ---- enemies.json ----
static func enemies() -> Dictionary:
	return _load("enemies")["ENEMIES"]

static func enemy_order() -> Array:
	return _load("enemies")["ENEMY_ORDER"]

static func bosses() -> Dictionary:
	return _load("enemies")["BOSSES"]

static func boss_order() -> Array:
	return _load("enemies")["BOSS_ORDER"]

static func boss_rules() -> Dictionary:
	return _load("enemies")["BOSS_RULES"]

static func ai_rules() -> Dictionary:
	return _load("enemies")["AI_RULES"]

## Boss id of the level, or "" (data/levels.js lists a boss on levels 5, 10, 15, 20; BOSSES carry that `level`).
static func boss_for_level(level: int) -> String:
	var b: Dictionary = bosses()
	for id: String in b.keys():
		if int((b[id] as Dictionary).get("level", -1)) == level:
			return id
	return ""
