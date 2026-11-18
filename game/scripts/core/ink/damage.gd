class_name InkDamage
extends RefCounted
## Damage math (core/damage.js, brief 5.2-5.8). Pure. Damage values are unrounded floats.

const HEAD_MUL := 2.0
const HOLD := {"ringIn": 6.0, "ringOut": 8.5}
const CROWD_R := 10.0
const SPAWN_WAIT_MAX := 3.5
const SPAWN_GAP := 0.26
const SLOPPY := {"share": 0.4, "spreadMul": 1.9, "spreadAdd": 0.02, "leadMul": 0.6}
const HEALTH_CRIT := 0.3
const REGEN_TOP := 45
const LATE := {
	"level": 20,
	"CHUNK": {"base": 22.0, "perLevel": 1.0, "perZone": 5.0, "max": 44.0, "openFrac": 0.25, "maxWait": 35.0},
	"BOOM": {"dmg": 0.85, "cool": 1.4},
}
const FALLOFF := {
	"pistol": [15.0, 35.0, 0.6],
	"smg": [10.0, 25.0, 0.5],
	"rifle": [30.0, 60.0, 0.7],
	"shotgun": [8.0, 20.0, 0.4],
}


static func _n(d: Dictionary, key: String, default: float = 0.0) -> float:
	var v: Variant = d.get(key)
	if v == null:
		return default
	return float(v)


static func clamp01(x: float) -> float:
	return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


static func ramp(d: float, near: float, far: float, min_mul: float) -> float:
	if d <= near:
		return 1.0
	if d >= far:
		return min_mul
	return 1.0 - (1.0 - min_mul) * (d - near) / (far - near)


static func enemy_hp_mul(level: float) -> float:
	if level <= 40.0:
		return 1.0 + 0.06 * (level - 1.0)
	return 3.34 + 0.03 * (level - 40.0)


static func enemy_dmg_mul(level: float) -> float:
	return 1.0 + 0.04 * (level - 1.0) if level <= 51.0 else 3.0 + 0.02 * (level - 51.0)


## one robot row (enemies.json) at campaign level L
static func enemy_at(row: Dictionary, level: float) -> Dictionary:
	var h: float = enemy_hp_mul(level)
	var d: float = enemy_dmg_mul(level)
	var shield_pool: bool = bool(row.get("shieldPool", false))
	return {
		"hp": _n(row, "hp") * h,
		"shield": (_n(row, "shield") if shield_pool else 0.0) * h,
		"damage": _n(row, "damage") * d,
		"grenade": _n(row, "grenadeDamage") * d,
		"melee": _n(row, "meleeDamage") * d,
		"spin": _n(row, "spinDamage") * d,
	}


static func enemy_tempo(level: float) -> Dictionary:
	var lv: float = level if level != 0.0 else 1.0
	var k: float = maxf(0.0, lv - 1.0)
	return {
		"coolMul": maxf(0.75, 1.0 - 0.015 * k),
		"aimMul": maxf(0.6, 1.0 - 0.025 * k),
		"leadAdd": minf(0.3, 0.016 * k),
		"tellMul": maxf(0.85, 1.0 - 0.008 * k),
		"speedMul": minf(1.15, 1.0 + 0.008 * k),
	}


static func player_max_hp(lv: float) -> float:
	var l: float = lv if lv != 0.0 else 1.0
	var k: float = maxf(1.0, minf(50.0, l)) - 1.0
	var x: float = maxf(0.0, k - 29.0)
	return InkData.js_round(100.0 + 9.0 * k + 0.3 * k * k + x * x + 0.01 * x * x * x)


static func level_regen_pct(level: float) -> float:
	if level == 0.0 or level < 21.0:
		return 0.0
	var k: float = minf(level, float(REGEN_TOP)) - 21.0
	return 0.6 + 0.15 * k + 0.0125 * k * k


static func enemy_pressure(level: float) -> float:
	var t: Dictionary = enemy_tempo(level)
	return enemy_dmg_mul(level) / float(t["coolMul"]) / sqrt(float(t["aimMul"]))


static func attack_tokens(level: float) -> int:
	return 3 + int(floorf(level / 5.0))


static func close_cap(level: float) -> int:
	var l: float = level if level != 0.0 else 1.0
	return 5 + int(floorf(maxf(1.0, l) / 10.0))


static func crowd_cap(level: float) -> int:
	var l: float = level if level != 0.0 else 1.0
	return 8 + int(floorf(maxf(1.0, l) / 6.0))


static func sloppy_aim(seq: float) -> bool:
	var f: float = fmod(seq * 0.6180339887498949, 1.0)
	return f < float(SLOPPY["share"])


static func health_plan(frac: float) -> Dictionary:
	var want: int
	if frac >= 0.8:
		want = 1
	elif frac >= 0.55:
		want = 2
	elif frac >= HEALTH_CRIT:
		want = 3
	else:
		want = 4
	if frac < HEALTH_CRIT:
		return {"want": want * 2, "every": 1.25, "dMin": 4, "dMax": 12, "critical": true}
	return {"want": want, "every": 2.5, "dMin": 7, "dMax": 22, "critical": false}


static func falloff(cls: String, d: float) -> float:
	if not FALLOFF.has(cls):
		return 1.0
	var f: Array = FALLOFF[cls]
	return ramp(d, f[0], f[1], f[2])


## o: {weapon, dist, zone:'core'|'body'|'head', dmgLevel, coreLevel, critLevel, rng:InkRng, blinded, pierceIndex}
static func hit(o: Dictionary) -> Dictionary:
	var w: Dictionary = o["weapon"]
	var dmg: float = _n(w, "damage") * (1.0 + 0.15 * _n(o, "dmgLevel"))
	dmg *= falloff(str(w.get("cls", "")), _n(o, "dist"))
	var zone: String = str(o.get("zone", ""))
	if zone == "core":
		var cm: float = _n(w, "coreMul")
		dmg *= (cm if cm != 0.0 else 1.75) * (1.0 + 0.15 * _n(o, "coreLevel"))
	var crit: bool = false
	if zone == "head":
		var hm: float = _n(w, "headMul")
		dmg *= hm if hm != 0.0 else HEAD_MUL
		crit = true
	var chance: float = 0.06 * _n(o, "critLevel")
	var rng: Variant = o.get("rng")
	if chance > 0.0 and rng != null and (rng as InkRng).next_float() < chance:
		crit = true
		dmg *= 2.0
	if o.get("blinded", false):
		dmg *= 1.25
	var pi: float = _n(o, "pierceIndex")
	if pi != 0.0:
		dmg *= pow(_n(w, "pierceMul", 0.7), pi)
	return {"damage": dmg, "crit": crit}


## default exponent 1 (JS undefined); an explicit 0 or null gives no falloff (JS Math.pow(t, null) == 1).
static func splash(max_dmg: float, radius: float, d: float, exponent: Variant = 1.0, covered: bool = false) -> float:
	if not (radius > 0.0) or d >= radius:
		return 0.0
	var t: float = 1.0 - maxf(0.0, d) / radius
	var ex: float = 0.0 if exponent == null else float(exponent)
	var dmg: float = max_dmg * (1.0 if ex == 0.0 else pow(t, ex))
	return dmg * 0.5 if covered else dmg


static func blast_radius(base_r: float, blast_level: float) -> float:
	return base_r * (1.0 + 0.2 * blast_level)


static func rocket_splash(d: float, blast_level: float, covered: bool = false) -> float:
	return splash(120.0, blast_radius(4.0, blast_level), d, 0.7, covered)


static func frag(d: float, blast_level: float, covered: bool = false) -> float:
	return splash(150.0, blast_radius(5.0, blast_level), d, 1.0, covered)


static func flash_damage(d: float, covered: bool = false) -> float:
	if d > 10.0:
		return 0.0
	return 5.0 if covered else 10.0


static func self_damage(splash_dmg: float) -> float:
	return minf(35.0, 0.35 * splash_dmg)


static func knockback(d: float, r: float, max_v: float = 9.0) -> float:
	if not (r > 0.0) or d >= r:
		return 0.0
	return max_v * (1.0 - maxf(0.0, d) / r)


static func blind_duration(facing_away: bool) -> float:
	return 1.5 if facing_away else 3.5


static func flash_player(d: float, angle_deg: float, los: bool, flash_mul: float = 1.0, reduce_flash: bool = false) -> Dictionary:
	if not los or d > 12.0 or angle_deg > 70.0:
		return {"opacity": 0.0, "hold": 0.0, "fade": 0.0}
	var opacity: float = clamp01((1.0 - d / 12.0) * (1.0 - maxf(0.0, angle_deg) / 70.0))
	if reduce_flash:
		opacity = minf(0.6, opacity)
	return {"opacity": opacity, "hold": 1.6 * opacity * flash_mul, "fade": 1.5 * flash_mul}


static func shield(shield_hp: float, dmg: float, breaks: bool = false) -> Dictionary:
	if shield_hp <= 0.0:
		return {"shieldHp": 0.0, "through": dmg}
	if breaks:
		return {"shieldHp": 0.0, "through": 0.0}
	if dmg <= shield_hp:
		return {"shieldHp": shield_hp - dmg, "through": 0.0}
	return {"shieldHp": 0.0, "through": dmg - shield_hp}


static func boss_shell(dmg: float, open: bool, is_sniper: bool = false) -> float:
	if not open:
		return dmg * 0.25
	return dmg * (2.5 if is_sniper else 1.5)


## o: {weapon, combo (0..2), charged, edgeLevel, first (default true), blinded}
static func melee(o: Dictionary) -> float:
	var w: Dictionary = o["weapon"]
	var dmg: float = _n(w, "damage")
	if o.get("charged", false) and _n(w, "charged") != 0.0:
		dmg = _n(w, "charged")
	elif _n(w, "combo") > 1.0 and _n(o, "combo") >= _n(w, "combo") - 1.0:
		dmg *= _n(w, "comboMul")
	if typeof(o.get("first")) == TYPE_BOOL and not o["first"]:
		dmg *= 0.6
	dmg *= 1.0 + 0.2 * _n(o, "edgeLevel")
	if o.get("blinded", false):
		dmg *= 1.25
	return dmg


static func staggers(dmg: float, max_hp: float, charged: bool = false) -> bool:
	return charged or dmg >= 0.25 * max_hp


## IB.Damage.lateBoom(L) (the JS default level comes from the running game; here L defaults to 1)
static func late_boom(level: float = 1.0) -> Dictionary:
	var l: float = level if level != 0.0 else 1.0
	return (LATE["BOOM"] as Dictionary).duplicate() if l >= float(LATE["level"]) else {"dmg": 1.0, "cool": 1.0}


## {size, openAt, maxWait} or an empty Dictionary (JS null) below level 20
static func late_chunk(level: float, zi: float = 0.0) -> Dictionary:
	if level < float(LATE["level"]):
		return {}
	var c: Dictionary = LATE["CHUNK"]
	var n: float = minf(float(c["max"]), InkData.js_round(float(c["base"]) + float(c["perLevel"]) * (level - float(LATE["level"])) + float(c["perZone"]) * zi))
	return {"size": n, "openAt": maxf(5.0, InkData.js_round(n * float(c["openFrac"]))), "maxWait": c["maxWait"]}
