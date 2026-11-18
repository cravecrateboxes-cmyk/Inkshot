class_name InkGems
extends RefCounted
## Gem economy (core/gems.js, brief 5.7, 5.8, 5.10). Pure.

const VALUES := {"chip": 1, "shard": 5, "core": 25}
const EXPECTED_INCOME := {1: 45, 5: 150, 10: 280, 20: 600}


static func _i(d: Dictionary, k: String) -> int:
	var v: Variant = d.get(k)
	return 0 if v == null else int(v)


static func value(g: Dictionary) -> int:
	return _i(g, "chip") * 1 + _i(g, "shard") * 5 + _i(g, "core") * 25


static func is_shard_tier(type_id: String) -> bool:
	var e: Variant = InkData.enemies().get(type_id)
	return e != null and _i((e as Dictionary)["gems"], "shard") > 0


static func robot_drop(type_id: String, level: float, press_level: float = 0.0) -> Dictionary:
	var e: Variant = InkData.enemies().get(type_id)
	assert(e != null, "unknown robot " + type_id)
	var gems: Dictionary = (e as Dictionary)["gems"]
	var chip: int = _i(gems, "chip")
	var shard: int = _i(gems, "shard")
	var core: int = _i(gems, "core")
	var shard_tier: bool = shard > 0
	if shard_tier:
		chip += int(floorf((level if level != 0.0 else 1.0) / 4.0))
	if press_level > 0.0:
		var base: int = value({"chip": chip, "shard": shard, "core": core})
		var extra: int = int(floorf(float(base) * 0.1 * press_level + 1e-9))
		if shard_tier:
			extra = maxi(1, extra)
		chip += extra
	return {"chip": chip, "shard": shard, "core": core, "total": value({"chip": chip, "shard": shard, "core": core})}


static func boss_drop(boss_id: String, press_level: float = 0.0) -> Dictionary:
	var b: Variant = InkData.bosses().get(boss_id)
	assert(b != null, "unknown boss " + boss_id)
	var gems: Dictionary = (b as Dictionary)["gems"]
	var chip: int = _i(gems, "chip")
	var shard: int = _i(gems, "shard")
	var core: int = _i(gems, "core")
	if press_level > 0.0:
		chip += int(floorf(float(value(gems)) * 0.1 * press_level + 1e-9))
	return {"chip": chip, "shard": shard, "core": core, "total": value({"chip": chip, "shard": shard, "core": core})}


static func clear_bonus(level: float) -> float:
	return 15.0 + 5.0 * level


static func no_death_bonus(earned: float) -> int:
	return int(floorf(0.25 * earned))


static func replay(n: float) -> int:
	return int(floorf(n / 2.0))


## Count robots in generated zones: [{spawns:[{type}]}] -> {crawler: n, ...}
static func mix_from_zones(zones: Array) -> Dictionary:
	var m: Dictionary = {}
	for z: Dictionary in zones:
		for s: Dictionary in z["spawns"]:
			var t: String = s["type"]
			m[t] = int(m.get(t, 0)) + 1
	return m


## Estimated gems for one full clear of level L.
## opts: {mix (required: the JS level table data/levels.js is not ported), boss (id, "" or absent = boss of the level),
## noDeath (default true), pressLevel (0), replay (false)}
static func level_income(level: int, opts: Dictionary = {}) -> Dictionary:
	var mix: Dictionary
	if opts.has("mix"):
		mix = opts["mix"]
	elif opts.has("level"):
		mix = mix_from_zones((opts["level"] as Dictionary)["zones"])
	else:
		assert(false, "levelIncome: no enemy mix for level %d" % level)
		return {}
	var boss: String
	if opts.has("boss"):
		boss = "" if opts["boss"] == null else str(opts["boss"])
	else:
		boss = InkData.boss_for_level(level)
	var press: float = float(opts.get("pressLevel", 0))
	var robots: int = 0
	for id: String in mix.keys():
		robots += int(robot_drop(id, level, press)["total"]) * int(mix[id])
	var boss_gems: int = int(boss_drop(boss, press)["total"]) if boss != "" else 0
	var earned: int = robots + boss_gems
	var clear: float = clear_bonus(level)
	var nd: int = 0 if (typeof(opts.get("noDeath")) == TYPE_BOOL and not opts["noDeath"]) else no_death_bonus(earned)
	var total: float = float(earned) + clear + float(nd)
	if opts.get("replay", false):
		total = float(replay(total))
	return {"robots": robots, "boss": boss_gems, "earned": earned, "clear": clear, "noDeath": nd, "total": total}
