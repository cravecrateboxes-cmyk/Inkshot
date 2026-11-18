class_name InkUpgrades
extends RefCounted
## Upgrade Bench logic (core/upgrades.js, brief 5.11). Pure.


static func round5(x: float) -> float:
	return InkData.js_round(x / 5.0) * 5.0


static func def(id: String) -> Dictionary:
	var u: Variant = InkData.upgrade_by_id().get(id)
	assert(u != null, "unknown upgrade " + id)
	return u


## Price of buying the next level when the card is at current_level; -1 when already at max (JS null).
static func cost(id: String, current_level: float = 0.0) -> float:
	var u: Dictionary = def(id)
	if current_level >= float(u["max"]):
		return -1.0
	return round5(float(u["base"]) * pow(1.5, current_level))


static func level_of(owned: Variant, id: String) -> float:
	var v: Variant = (owned as Dictionary).get(id) if owned is Dictionary else null
	return 0.0 if v == null else float(v)


## n distinct card ids that are not at max level (fewer if not enough remain).
static func draw(owned: Variant, rng: InkRng, n: int = 3) -> Array:
	var pool: Array = []
	for u: Dictionary in InkData.upgrades():
		if level_of(owned, u["id"]) < float(u["max"]):
			pool.append(u["id"])
	return InkRng.shuffle(rng, pool).slice(0, n)


static func reroll_cost(rerolls_so_far: float = 0.0) -> float:
	return 10.0 + 10.0 * rerolls_so_far


static func mag_size(base_mag: float, lvl: float = 0.0) -> float:
	if is_inf(base_mag):
		return INF
	return ceilf(base_mag * (1.0 + 0.2 * lvl) - 1e-9)


static func effects(owned: Variant) -> Dictionary:
	var jump: float = 1.0 + 0.15 * level_of(owned, "jump")
	var g := func(id: String) -> float: return level_of(owned, id)
	return {
		"dmgLevel": g.call("dmg"),
		"reloadMul": 1.0 / (1.0 + 0.15 * float(g.call("reload"))),
		"recoilMul": 1.0 - 0.15 * float(g.call("recoil")),
		"spreadMul": 1.0 - 0.12 * float(g.call("spread")),
		"magLevel": g.call("mag"),
		"magMul": 1.0 + 0.2 * float(g.call("mag")),
		"coreLevel": g.call("core"),
		"critLevel": g.call("crit"),
		"critChance": 0.06 * float(g.call("crit")),
		"blastLevel": g.call("blast"),
		"blastMul": 1.0 + 0.2 * float(g.call("blast")),
		"edgeLevel": g.call("edge"),
		"meleeMul": 1.0 + 0.2 * float(g.call("edge")),
		"maxHp": 100.0 + 20.0 * float(g.call("hp")),
		"regen": 1.5 * float(g.call("regen")),
		"regenDelay": 3.0,
		"speedMul": 1.0 + 0.08 * float(g.call("speed")),
		"jumpMul": jump,
		"jumpVelMul": sqrt(jump),
		"doubleJump": float(g.call("jump")) >= 3.0,
		"leech": 3.0 * float(g.call("leech")),
		"magnetRadius": 2.5 * (1.0 + 0.5 * float(g.call("magnet"))),
		"pressLevel": g.call("press"),
		"extraCans": g.call("cans"),
		"flashMul": 1.0 - 0.3 * float(g.call("flash")),
		"staminaMul": 1.0 + 0.25 * float(g.call("stamina")),
	}


static func fmt(v: float, unit: String) -> String:
	var r: float = InkData.js_round(v * 100.0) / 100.0
	return InkData.js_str(r) + unit


## {effect, stat, from, to, text, maxed, level, max}
static func card_text(id: String, current_level: float = 0.0) -> Dictionary:
	var u: Dictionary = def(id)
	var lv: float = current_level
	var maxed: bool = lv >= float(u["max"])
	var from_s: String = fmt(float(u["start"]) + float(u["step"]) * lv, str(u["unit"]))
	var to_s: String = fmt(float(u["start"]) + float(u["step"]) * minf(float(u["max"]), lv + 1.0), str(u["unit"]))
	if id == "jump" and lv + 1.0 == 3.0:
		to_s += " + double jump"
	var text: String = (str(u["stat"]) + " " + from_s + " (max)") if maxed else (str(u["stat"]) + " " + from_s + " to " + to_s)
	return {"effect": u["effect"], "stat": u["stat"], "from": from_s, "to": to_s, "text": text, "maxed": maxed, "level": lv, "max": u["max"]}
