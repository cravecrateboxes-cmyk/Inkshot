class_name InkSkills
extends RefCounted
## Skill tree logic, player level, respec, loadout size (core/skills.js). Pure.
## skills: {id: rank}. Available points are derived from progress (highest campaign level completed).
## JS `null` returns map to null (or -1 for ints, noted per function).


static func def(id: String) -> Dictionary:
	var s: Variant = InkData.skill_by_id().get(id)
	assert(s != null, "unknown skill " + id)
	return s


static func _is_num(v: Variant) -> bool:
	return typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT


static func rank(skills: Variant, id: String) -> int:
	if skills is Dictionary:
		var r: Variant = (skills as Dictionary).get(id)
		if _is_num(r) and float(r) > 0.0:
			return int(floorf(float(r)))
	return 0


static func clamp_level(h: Variant) -> int:
	return int(floorf(float(h))) if _is_num(h) and float(h) > 0.0 else 0


## total points earned once levels 1..highest have been completed
static func earned(highest: Variant) -> int:
	var n: int = 0
	var top: int = mini(clamp_level(highest), InkData.skill_last_level())
	var pts: Dictionary = InkData.skill_points_at()
	for lv in range(1, top + 1):
		n += int(pts.get(str(lv), 0))
	return n


static func total_points() -> int:
	return earned(InkData.skill_last_level())


static func spent(skills: Variant) -> int:
	var n: int = 0
	for s: Dictionary in InkData.skills():
		n += mini(rank(skills, s["id"]), int(s["max"])) * int(s["cost"])
	return n


static func available(skills: Variant, highest: Variant) -> int:
	return earned(highest) - spent(skills)


## points spent in the tiers below `tier` (what its gate counts)
static func spent_above(skills: Variant, tier: int) -> int:
	var n: int = 0
	for s: Dictionary in InkData.skills():
		if int(s["tier"]) < tier:
			n += mini(rank(skills, s["id"]), int(s["max"])) * int(s["cost"])
	return n


static func tier_info(tier: int) -> Dictionary:
	return InkData.skill_tiers()[tier - 1]


static func tier_unlocked(skills: Variant, tier: int) -> bool:
	return spent_above(skills, tier) >= int(tier_info(tier)["gate"])


## owner skill id of an exclusive group, or "" (JS null)
static func group_owner(skills: Variant, group: Variant) -> String:
	if group == null or str(group) == "":
		return ""
	for s: Dictionary in InkData.skills():
		if s.get("group") == group and rank(skills, s["id"]) > 0:
			return s["id"]
	return ""


## {ok, reason} reason: 'max' | 'tier' | 'exclusive' | 'points'
static func can_buy(skills: Variant, highest: Variant, id: String) -> Dictionary:
	var s: Dictionary = def(id)
	var r: int = rank(skills, id)
	if r >= int(s["max"]):
		return {"ok": false, "reason": "max"}
	if not tier_unlocked(skills, int(s["tier"])):
		return {"ok": false, "reason": "tier", "need": int(tier_info(int(s["tier"]))["gate"]) - spent_above(skills, int(s["tier"]))}
	var owner: String = group_owner(skills, s.get("group"))
	if owner != "" and owner != id:
		return {"ok": false, "reason": "exclusive", "owner": owner}
	if available(skills, highest) < int(s["cost"]):
		return {"ok": false, "reason": "points", "need": int(s["cost"]) - available(skills, highest)}
	return {"ok": true}


## returns a new skills Dictionary with one more rank, or null when the purchase is not allowed
static func buy(skills: Variant, highest: Variant, id: String) -> Variant:
	if not can_buy(skills, highest, id)["ok"]:
		return null
	var out: Dictionary = {}
	if skills is Dictionary:
		for k: String in (skills as Dictionary).keys():
			if rank(skills, k) > 0 and InkData.skill_by_id().has(k):
				out[k] = rank(skills, k)
	out[id] = rank(skills, id) + 1
	return out


## {ok, errors}
static func validate(skills: Variant, highest: Variant) -> Dictionary:
	var errors: Array = []
	if not (skills is Dictionary):
		return {"ok": false, "errors": ["not an object"]}
	var sk: Dictionary = skills
	var by_id: Dictionary = InkData.skill_by_id()
	for k: String in sk.keys():
		var v: Variant = sk[k]
		if not by_id.has(k):
			errors.append("unknown " + k)
			continue
		var s: Dictionary = by_id[k]
		if not _is_num(v) or float(v) != floorf(float(v)) or float(v) < 0.0:
			errors.append("bad rank " + k)
			continue
		if float(v) > float(s["max"]):
			errors.append("over max " + k)
		if float(v) > 0.0 and spent_above(skills, int(s["tier"])) < int(tier_info(int(s["tier"]))["gate"]):
			errors.append("tier gate " + k)
	var groups: Dictionary = {}
	for s: Dictionary in InkData.skills():
		if s.get("group") != null and rank(skills, s["id"]) > 0:
			groups[s["group"]] = int(groups.get(s["group"], 0)) + 1
	for g: String in groups.keys():
		if int(groups[g]) > 1:
			errors.append("exclusive " + g)
	if spent(skills) > earned(highest):
		errors.append("overspent")
	return {"ok": errors.is_empty(), "errors": errors}


## load-time guard: an invalid tree is reset, refunding every point. {skills, reset, errors?}
static func sanitize(skills: Variant, highest: Variant) -> Dictionary:
	var sk: Variant = skills if skills != null else {}
	var v: Dictionary = validate(sk, highest)
	if v["ok"]:
		var out: Dictionary = {}
		for k: String in (sk as Dictionary).keys():
			if _is_num(sk[k]) and float(sk[k]) > 0.0:
				out[k] = sk[k]
		return {"skills": out, "reset": false}
	return {"skills": {}, "reset": skills is Dictionary and not (skills as Dictionary).is_empty(), "errors": v["errors"]}


## RESPEC: 40% of the expected gem income per level at the player's progress, rounded to 5, at least 25.
static func expected_income(level: float) -> float:
	var t: Dictionary = InkGems.EXPECTED_INCOME
	var ks: Array = t.keys()
	ks.sort()
	if level <= float(ks[0]):
		return float(t[ks[0]])
	for i in range(1, ks.size()):
		if level <= float(ks[i]):
			var a: float = ks[i - 1]
			var b: float = ks[i]
			return float(t[ks[i - 1]]) + (float(t[ks[i]]) - float(t[ks[i - 1]])) * (level - a) / (b - a)
	var p: float = ks[ks.size() - 2]
	var q: float = ks[ks.size() - 1]
	return float(t[ks[ks.size() - 1]]) + (float(t[ks[ks.size() - 1]]) - float(t[ks[ks.size() - 2]])) / (q - p) * (level - q)


static func respec_cost(highest: Variant) -> float:
	var l: float = maxf(1.0, float(clamp_level(highest)))
	return maxf(25.0, InkData.js_round(0.4 * expected_income(l) / 5.0) * 5.0)


## slot: {skills, gems, highest}. Mutates on success. {ok, cost, reason: 'empty' | 'gems'}
static func respec(slot: Dictionary) -> Dictionary:
	var cost: float = respec_cost(slot.get("highest"))
	if spent(slot.get("skills", {})) == 0:
		return {"ok": false, "reason": "empty", "cost": cost}
	if (float(slot["gems"]) if _is_num(slot.get("gems")) else 0.0) < cost:
		return {"ok": false, "reason": "gems", "cost": cost}
	slot["gems"] = float(slot["gems"]) - cost
	slot["skills"] = {}
	return {"ok": true, "cost": cost}


static func value(skills: Variant, id: String) -> float:
	var s: Dictionary = def(id)
	var r: int = mini(rank(skills, id), int(s["max"]))
	return float((s["ranks"] as Array)[r - 1]) if r > 0 else 0.0


## runtime numbers for the skill tree. Every multiplier is 1 and every chance 0 with no skills.
static func effects(skills: Variant) -> Dictionary:
	var sk: Variant = skills if skills != null else {}
	var v := func(id: String) -> float: return value(sk, id)
	var has := func(id: String) -> bool: return value(sk, id) > 0.0
	var rk := func(id: String) -> int: return mini(rank(sk, id), int(def(id)["max"]))
	var stamina: bool = has.call("stamina")
	return {
		"magMul": 1.0 + float(v.call("overload")) / 100.0,
		"dmgMul": 1.0 + float(v.call("heavyink")) / 100.0,
		"pierce": float(v.call("stream")) / 100.0, "pierceMul": 2.0,
		"shock": has.call("electrify"), "shockFrac": 0.25, "shockTime": 5.0,
		"rateMul": 1.0 + float(v.call("rapid")) / 100.0,
		"pool": float(v.call("hazard")) / 100.0, "poolTime": 5.0, "poolRadius": 1.3, "poolFrac": 0.5, "poolMin": 4.0, "poolMax": 30.0, "poolBurn": 5.0,
		"ricochet": float(v.call("ricochet")) / 100.0, "ricochetRange": 10.0, "ricochetFrac": 0.6,
		"maxHpMul": 1.0 + float(v.call("healthy")) / 100.0,
		"regenPct": 0.5 * float(rk.call("healthy")),
		"boomMul": 1.0 + float(v.call("boom")) / 100.0, "grenadeCount": 1 if has.call("boom") else 0,
		"dartMul": 1.0 + float(v.call("dart")) / 100.0,
		"surgeMul": float(v.call("surge")) / 100.0, "surgeTime": 4.0,
		"sprintMul": 1.15 if stamina else 1.0, "moveMul": 1.15 if stamina else 1.0, "staminaMul": 2.5 if stamina else 1.0, "staminaRechargeMul": 0.5 if stamina else 1.0,
		"coat": float(v.call("hydrate")) / 100.0, "coatTime": 6.0, "coatRadius": 3.0, "coatFrac": 0.3, "coatMin": 2.0, "coatMax": 18.0, "coatBurn": 5.0,
		"cloak": has.call("undercover"), "cloakTime": 7.0, "cloakCooldown": 25.0,
		"dmgTakenMul": 1.0 - float(v.call("tank")) / 100.0,
		"regenFlat": rk.call("tank"),
		"regenDelay": 4.0,
		"reloadMul": 1.0 / (1.0 + float(v.call("fastfingers")) / 100.0),
		"swapMul": 1.0 / (1.0 + float(v.call("fastfingers")) / 100.0),
		"rogue": 0.08 if has.call("handyhelpers") else 0.0, "rogueTime": INF, "rogueDmgMul": 1.5, "rogueHpMul": [3.0, 5.0],
		"torpedo": has.call("torpedo"), "torpedoMul": 3.0, "torpedoRocketMul": 2.0, "torpedoRadius": 4.5, "torpedoSlow": 0.25, "torpedoSlowTime": 5.0,
		"chain": 0.1 if has.call("chainreaction") else 0.0, "chainMin": 2.0, "chainRadius": 4.0, "chainFrac": 0.4, "chainCooldown": 1.0,
		"recoilMul": 1.0, "spreadMul": 1.0, "magnetMul": 1.0, "coreMul": 1.0, "leech": 0.0, "maxHpAdd": 0.0,
		"regen": float(rk.call("tank")) + 0.5 * float(rk.call("healthy")),
	}


static func shock_dps(fx: Dictionary, hit_damage: float) -> float:
	return maxf(0.0, hit_damage) * float(fx["shockFrac"]) / float(fx["shockTime"])


static func pool_dps(fx: Dictionary, hit_damage: float) -> float:
	return maxf(float(fx["poolMin"]), minf(float(fx["poolMax"]), hit_damage * float(fx["poolFrac"])))


static func coat_dps(fx: Dictionary, hit_damage: float) -> float:
	return maxf(float(fx["coatMin"]), minf(float(fx["coatMax"]), hit_damage * float(fx["coatFrac"])))


static func regen_rate(fx: Dictionary, max_hp: float) -> float:
	return float(fx.get("regenPct", 0.0)) / 100.0 * max_hp + float(fx.get("regenFlat", 0.0))


## Chain Reaction: damage per robot of a group blast. hp / max_hp: arrays of current / max health.
static func chain_damage(fx: Dictionary, hp: Array, max_hp: Array) -> Array:
	var out: Array = []
	for i in hp.size():
		out.append(float(max_hp[i]) * float(fx["chainFrac"]))
	var all_dead: bool = hp.size() > 0
	for i in hp.size():
		if not (float(out[i]) >= float(hp[i])):
			all_dead = false
	if all_dead:
		var k: int = 0
		for i in hp.size():
			if float(hp[i]) > float(hp[k]):
				k = i
		out[k] = maxf(0.0, float(hp[k]) - 1.0)
	return out


## player level from level-ups gained (g = LV - 1)
static func player_level(g: Variant) -> int:
	return mini(InkData.player_level_cap(), 1 + clamp_level(g))


static func xp_for_level(lv: float) -> int:
	return InkData.xp_need(maxi(1, mini(InkData.player_level_cap(), int(lv))))


static func level_from_xp(xp: Variant) -> int:
	var lv: int = 1
	var x: float = float(xp) if _is_num(xp) and float(xp) > 0.0 else 0.0
	while lv < InkData.player_level_cap() and x >= float(InkData.xp_need(lv + 1)):
		lv += 1
	return lv


static func map_mul(level: float) -> float:
	return InkData.xp_map_mul(int(maxf(1.0, level if level != 0.0 else 1.0)))


static func kill_xp(type: String, level: float) -> int:
	var table: Dictionary = InkData.xp_table()
	var kills: Dictionary = table["kill"]
	var b: float = float(kills[type]) if _is_num(kills.get(type)) and float(kills[type]) != 0.0 else float(table["killDefault"])
	var l: float = level if level != 0.0 else 1.0
	if type == "crawler":
		b /= InkData.crawler_share(int(l))
	return int(InkData.js_round(b * (1.0 + float(table["levelMul"]) * (maxf(1.0, l) - 1.0)) * map_mul(level)))


static func clear_xp(level: float) -> int:
	return int(InkData.js_round(InkData.xp_clear(int(level)) * map_mul(level)))


## a save slot's level-ups gained
static func gained(slot: Variant) -> int:
	return level_from_xp((slot as Dictionary).get("xp") if slot is Dictionary else null) - 1


## {lv, into, span, frac}: progress through the current player level (span 0 at the cap)
static func xp_progress(xp: Variant) -> Dictionary:
	var lv: int = level_from_xp(xp)
	var a: float = float(InkData.xp_need(lv))
	var b: float = float(InkData.xp_need(lv + 1)) if lv < InkData.player_level_cap() else a
	var x: float = float(xp) if _is_num(xp) else 0.0
	return {"lv": lv, "into": maxf(0.0, x - a), "span": b - a, "frac": minf(1.0, (x - a) / (b - a)) if b > a else 1.0}


static func rank_title(level: float) -> String:
	var titles: Array = InkData.rank_titles()
	return str(titles[maxi(1, mini(InkData.player_level_cap(), int(level)))])


static func loadout_max(highest: Variant) -> int:
	var r: Dictionary = InkData.loadout_rules()
	return int(r["extra"]) if clamp_level(highest) >= int(r["extraAfter"]) else int(r["base"])


## UI line for a skill at a rank: {now, next, maxed}; next is null when there is nothing further
static func rank_text(id: String, r: int) -> Dictionary:
	var s: Dictionary = def(id)
	if s["kind"] != "rank":
		return {"now": "Owned" if r > 0 else "Not owned", "next": null if r > 0 else "Unlock", "maxed": r > 0}
	var ranks: Array = s["ranks"]
	var prefix: String = "+"
	var unit: String = str(s["unit"])
	var now_s: String = (str(s["stat"]) + " " + prefix + InkData.js_str(float(ranks[r - 1])) + unit) if r > 0 else "Not learned yet"
	var next_s: Variant = (str(s["stat"]) + " " + prefix + InkData.js_str(float(ranks[r])) + unit) if r < int(s["max"]) else null
	return {"now": now_s, "next": next_s, "maxed": r >= int(s["max"])}
