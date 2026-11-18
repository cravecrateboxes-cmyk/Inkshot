class_name InkLoot
extends RefCounted
## Loot logic (core/loot.js): drop rolls, item stats, shield perks, attachment compatibility, weapon modifiers,
## shield / vest math and the gear inventory (slot.gear). Items, gear and weapon defs are plain Dictionaries
## (reference semantics, like the JS objects). rng is an InkRng.
##
## JS `null` returns map to null; JS `undefined` / missing optional ctx fields are simply absent keys.


static func T() -> Dictionary:
	return InkData.loot()


static func clamp_n(x: float, a: float, b: float) -> float:
	return a if x < a else (b if x > b else x)


static func _n(d: Variant, key: String, default: float = 0.0) -> float:
	if not (d is Dictionary):
		return default
	var v: Variant = (d as Dictionary).get(key)
	if v == null:
		return default
	return float(v)


static func _truthy_n(v: Variant) -> bool:
	return InkData.truthy(v)


## JS Number -> String (integers print without ".0").
static func num_str(x: float) -> String:
	return InkData.js_str(x)


## JS Number.prototype.toFixed (ties round up, like the exact-decimal rule).
static func to_fixed(x: float, digits: int) -> String:
	var p: float = pow(10.0, digits)
	var y: float = x * p
	if y - floorf(y) == 0.5 and y / p == x:
		return ("%." + str(digits) + "f") % ((floorf(y) + 1.0) / p)
	return ("%." + str(digits) + "f") % x


static func round_to(x: float, step: float) -> float:
	if step == 0.0:
		return x
	var k: float = InkData.js_round(x / step) * step
	var decimals: int = 0
	if step < 1.0:
		var parts: PackedStringArray = str(step).split(".")
		decimals = parts[1].length() if parts.size() > 1 else 0
	return (("%." + str(decimals) + "f") % k).to_float()


static func pick_weighted(list: Array, rng: InkRng) -> Dictionary:
	var sum: float = 0.0
	for it: Dictionary in list:
		sum += float(it["weight"])
	var r: float = rng.next_float() * sum
	for it: Dictionary in list:
		r -= float(it["weight"])
		if r < 0.0 and float(it["weight"]) > 0.0:
			return it
	for i in range(list.size() - 1, -1, -1):
		if float((list[i] as Dictionary)["weight"]) > 0.0:
			return list[i]
	return list[list.size() - 1]


## campaign-level stat growth: x(1 + k (min(L, knee) - 1) + k2 max(0, L - knee)), capped (data/loot.js)
static func level_mul(kind: String, level: float) -> float:
	var scales: Dictionary = T()["levelScale"]
	if not scales.has(kind):
		return 1.0
	var s: Dictionary = scales[kind]
	var l: float = maxf(1.0, level if level != 0.0 else 1.0)
	return minf(float(s["cap"]), 1.0 + float(s["k"]) * (minf(l, float(s["knee"])) - 1.0) + float(s["k2"]) * maxf(0.0, l - float(s["knee"])))


## a scaled stat's level growth: level_mul, but a stat with a hard ceiling (max) grows on a gentler slope
static func growth(s: Dictionary, level: float) -> float:
	var m: float = level_mul(str(s["scale"]), level)
	if not s.has("max") or s["max"] == null or not _truthy_n(s.get("legendary")):
		return m
	var cap: float = float(((T()["levelScale"] as Dictionary)[s["scale"]] as Dictionary)["cap"])
	var g: float = minf(1.0, (float(s["max"]) / float((s["legendary"] as Array)[1]) - 1.0) / (cap - 1.0))
	return 1.0 + (m - 1.0) * g


## ctx: {cleared, exclude}
static func allowed_types(ctx: Dictionary = {}) -> Array:
	var cleared: float = _n(ctx, "cleared")
	var ex: Array = ctx.get("exclude", [])
	var out: Array = []
	var types: Dictionary = T()["types"]
	for k: String in types.keys():
		var t: Dictionary = types[k]
		if ex.has(k):
			continue
		if not _truthy_n(t.get("minCleared")) or cleared >= float(t["minCleared"]):
			out.append(t)
	return out


static func roll_type(rng: InkRng, ctx: Dictionary = {}) -> String:
	return str(pick_weighted(allowed_types(ctx), rng)["id"])


## rarity odds (percent per rarity) for campaign level L: the rarityOdds row with the highest `from` <= L
static func rarity_odds(level: float) -> Array:
	var rows: Array = T()["rarityOdds"]
	var w: Array = (rows[0] as Dictionary)["w"]
	var l: float = maxf(1.0, level if level != 0.0 else 1.0)
	for row: Dictionary in rows:
		if float(row["from"]) <= l:
			w = row["w"]
	return w


static func roll_rarity(rng: InkRng, level: float = 1.0) -> String:
	var w: Array = rarity_odds(level)
	var list: Array = []
	var rars: Array = T()["rarities"]
	for i in rars.size():
		list.append({"id": (rars[i] as Dictionary)["id"], "weight": float(w[i]) if i < w.size() else 0.0})
	return str(pick_weighted(list, rng)["id"])


## the perk of a shield item, rolled now (Epic / Legendary only): {id, v, radius?, secs?} or null
static func roll_perk(type: String, rarity: String, level: float, rng: InkRng) -> Variant:
	var td: Variant = T()["types"].get(type)
	if td == null or (td as Dictionary).get("perks") == null or not (T()["perkFrom"] as Array).has(rarity):
		return null
	var perks: Array = (td as Dictionary)["perks"]
	var idx: int = mini(perks.size() - 1, int(floorf(rng.next_float() * perks.size())))
	var pd: Dictionary = (T()["perks"] as Dictionary)[perks[idx]]
	var r: Array = (pd["v"] as Dictionary)[rarity]
	var v: float = float(r[0]) + (float(r[1]) - float(r[0])) * rng.next_float()
	if pd.get("scale") != null:
		v *= level_mul(str(pd["scale"]), level)
	var p: Dictionary = {"id": pd["id"], "v": round_to(v, _n(pd, "round"))}
	if pd.get("radius") != null:
		p["radius"] = (pd["radius"] as Dictionary)[rarity]
	if pd.get("secs") != null:
		p["secs"] = pd["secs"]
	return p


## one item, stats generated now: type id, rarity id, campaign level
static func make_item(type: String, rarity: String, level: float, rng: InkRng) -> Dictionary:
	var td: Dictionary = T()["types"][type]
	var l: float = maxf(1.0, level if level != 0.0 else 1.0)
	var item: Dictionary = {"type": type, "rarity": rarity, "level": l, "name": (td["names"] as Dictionary)[rarity], "stats": {}}
	var stats: Dictionary = td["stats"]
	for k: String in stats.keys():
		var s: Dictionary = stats[k]
		var r: Array = s[rarity]
		var v: float = float(r[0]) + (float(r[1]) - float(r[0])) * rng.next_float()
		var scaled: bool = s.get("scale") != null
		if scaled:
			v *= growth(s, l)
		if scaled and l >= 21.0:
			var mulr: Dictionary = {"rare": 1.03, "epic": 1.05, "legendary": 1.1}
			v *= float(mulr.get(rarity, 1.0))
		if s.get("curve") != null:
			var lc: float = minf(l, 50.0) - 1.0
			v *= 1.0 + float(s["curve"]) * lc * lc
		if s.get("max") != null:
			v = minf(float(s["max"]), v)
		(item["stats"] as Dictionary)[k] = round_to(v, _n(s, "round"))
	if type == "scope":
		item["name"] = str(item["name"]) + " " + to_fixed(float(item["stats"]["zoom"]), 1) + "x"
	var perk: Variant = roll_perk(type, rarity, l, rng)
	if perk != null:
		item["perk"] = perk
	return item


## ctx: {level, cleared, chance?, exclude?}; returns a new item or null (no drop)
static func roll_drop(rng: InkRng, ctx: Dictionary = {}) -> Variant:
	var chance: float = float(ctx["chance"]) if ctx.get("chance") != null else float(T()["dropChance"])
	if rng.next_float() >= chance:
		return null
	var type: String = roll_type(rng, ctx)
	var level: float = _n(ctx, "level")
	return make_item(type, drop_rarity(type, roll_rarity(rng, level), rng), level, rng)


## the rarity a rolled drop really has: a Legendary gun attachment stays Legendary one time in three
static func drop_rarity(type: String, rarity: String, rng: InkRng) -> String:
	var td: Variant = T()["types"].get(type)
	var keep: Variant = T().get("legendaryAttachKeep")
	if rarity != "legendary" or td == null or not (T()["slots"] as Array).has((td as Dictionary).get("slot")) or keep == null or float(keep) >= 1.0:
		return rarity
	if rng.next_float() < float(keep):
		return rarity
	return "epic" if rng.next_float() < 0.5 else "rare"


## bag size at player level lv
static func bag_cap(lv: float) -> int:
	var t: Dictionary = T()
	var a: float = float(t["invStart"]) if t.get("invStart") != null else float(t["invCap"])
	var top: float = maxf(2.0, float(t["invCapLevel"]) if _truthy_n(t.get("invCapLevel")) else 20.0)
	var k: float = (clamp_n(floorf(lv if lv != 0.0 else 1.0), 1.0, top) - 1.0) / (top - 1.0)
	return int(InkData.js_round(a + (float(t["invCap"]) - a) * k))


## Blender model node for an item ({type, rarity}), or "" (JS null)
static func model_of(item: Variant) -> String:
	if not (item is Dictionary):
		return ""
	var td: Variant = T()["types"].get((item as Dictionary).get("type"))
	if td == null:
		return ""
	var d: Dictionary = td
	if d.get("models") != null:
		var m: Dictionary = d["models"]
		if m.get((item as Dictionary).get("rarity")) != null:
			return str(m[(item as Dictionary)["rarity"]])
		if m.get("common") != null:
			return str(m["common"])
	return str(d["model"]) if d.get("model") != null else ""


static func pct(x: float) -> String:
	return str(int(InkData.js_round(x * 100.0))) + "%"


## acid muzzles from saves made before the long burn read as the new ones
static func acid_stats(st: Dictionary) -> Dictionary:
	if float(st["dur"]) < 4.0:
		return {"acid": InkData.js_round(float(st["acid"]) * 1.2 * 100.0) / 100.0, "dur": float(st["dur"]) * 2.0 + 1.0}
	return {"acid": st["acid"], "dur": st["dur"]}


## display lines [{k, v}] for HUD toasts and the gear panel
static func stat_lines(item: Dictionary) -> Array:
	var s: Dictionary = item["stats"]
	match str(item["type"]):
		"shield":
			return [{"k": "Capacity", "v": num_str(float(s["capacity"]))}, {"k": "Recharge", "v": num_str(float(s["rate"])) + "/s"}, {"k": "Delay", "v": to_fixed(float(s["delay"]), 1) + " s"}]
		"grip":
			return [{"k": "Recoil", "v": "-" + pct(float(s["recoil"]))}, {"k": "Spread", "v": "-" + pct(float(s["spread"]))}]
		"scope":
			return [{"k": "Zoom", "v": to_fixed(float(s["zoom"]), 1) + "x"}, {"k": "Aim spread", "v": "-" + pct(float(s["aimSpread"]))}]
		"acid":
			var ac: Dictionary = acid_stats(s)
			var quiet: float = float(((T()["types"] as Dictionary)["acid"] as Dictionary)["quiet"])
			return [{"k": "Acid", "v": "+" + pct(float(ac["acid"])) + " over " + to_fixed(float(ac["dur"]), 1) + " s"}, {"k": "Noise", "v": "-" + pct(1.0 - quiet)}]
		"shock":
			return [{"k": "Arc chance", "v": pct(float(s["chance"]))}, {"k": "Shock", "v": "+" + pct(float(s["arc"])) + ", jumps 5 m"}]
		"blast":
			return [{"k": "Blast chance", "v": pct(float(s["chance"]))}, {"k": "Blast", "v": "x" + to_fixed(float(s["power"]), 2) + " hit, 2.4 m"}]
		"void":
			return [{"k": "Pull chance", "v": pct(float(s["chance"]))}, {"k": "Pull radius", "v": to_fixed(float(s["radius"]), 1) + " m"}]
		"mag":
			return [{"k": "Magazine", "v": "+" + pct(float(s["mag"]))}, {"k": "Reload", "v": "-" + pct(float(s["reload"]))}]
		"armor":
			return [{"k": "Armour", "v": "-" + pct(float(s["dr"])) + " dmg"}, {"k": "Max health", "v": "+" + num_str(float(s["hp"]))}]
	return []


static func summary(item: Dictionary) -> String:
	var parts: PackedStringArray = []
	for l: Dictionary in stat_lines(item):
		parts.append(str(l["k"]) + " " + str(l["v"]))
	return " · ".join(parts)


## legendary Nova cells rolled before the buff get it once: x5 damage, x3 reach (18 m). Mutates and returns the item.
static func nova_buff(item: Variant) -> Variant:
	if not (item is Dictionary):
		return item
	var it: Dictionary = item
	var p: Variant = it.get("perk")
	if not (p is Dictionary) or (p as Dictionary).get("id") != "nova" or it.get("rarity") != "legendary" or _truthy_n((p as Dictionary).get("nova5")):
		return item
	var pd: Dictionary = p
	pd["nova5"] = 1
	if _n(pd, "radius") < 18.0:
		pd["v"] = InkData.js_round(float(pd["v"]) * 5.0 * 10.0) / 10.0
		pd["radius"] = 18
	return item


## the shield perk as {id, name, short, text}, or null
static func perk_line(item: Dictionary) -> Variant:
	nova_buff(item)
	var p: Variant = item.get("perk")
	if not (p is Dictionary):
		return null
	var perks: Dictionary = T()["perks"]
	var pd: Variant = perks.get((p as Dictionary).get("id"))
	if pd == null:
		return null
	var pp: Dictionary = p
	var d: Dictionary = pd
	if pp["id"] == "overcharge":
		var secs: String = num_str(float(pp["secs"]) if _truthy_n(pp.get("secs")) else float(d["secs"]))
		return {"id": pp["id"], "name": d["name"], "short": "+" + pct(float(pp["v"])) + " recharge on kill", "text": "A kill starts the recharge at once, " + pct(float(pp["v"])) + " faster for " + secs + " s"}
	if pp["id"] == "nova":
		return {"id": pp["id"], "name": d["name"], "short": num_str(float(pp["v"])) + " shock burst, " + num_str(float(pp["radius"])) + " m", "text": "When the cell breaks: a shock burst, " + num_str(float(pp["v"])) + " damage to robots within " + num_str(float(pp["radius"])) + " m and a stagger (once per charge)"}
	return {"id": pp["id"], "name": d["name"], "short": "", "text": ""}


# ---------------- attachments ----------------

## slot of an item, or "" (JS null)
static func slot_of(item: Variant) -> String:
	if not (item is Dictionary):
		return ""
	var td: Variant = T()["types"].get((item as Dictionary).get("type"))
	return str((td as Dictionary)["slot"]) if td != null else ""


static func is_attachment(item: Variant) -> bool:
	return (T()["slots"] as Array).has(slot_of(item))


static func is_worn(item: Variant) -> bool:
	return (T()["worn"] as Array).has(slot_of(item))


## the item type that fills a slot (the first one: muzzle -> acid)
static func type_for_slot(sl: String) -> String:
	var types: Dictionary = T()["types"]
	for k: String in types.keys():
		if (types[k] as Dictionary)["slot"] == sl:
			return k
	return sl


## can this attachment go on weapon `id` with def?
static func compatible(item: Variant, id: String, def: Variant) -> bool:
	if not (item is Dictionary) or not (def is Dictionary) or not is_attachment(item):
		return false
	var td: Dictionary = (T()["types"] as Dictionary)[(item as Dictionary)["type"]]
	var dd: Dictionary = def
	if td.get("classes") != null and not (td["classes"] as Array).has(dd.get("cls")):
		return false
	if InkData.truthy(td.get("noScoped")) and (_n(dd, "scopeZoom") > 0.0 or InkData.SCOPED_WEAPONS.has(id)):
		return false
	if td.get("noActions") != null and dd.get("action") != null and (td["noActions"] as Array).has(dd["action"]):
		return false
	return true


static func slots_for(id: String, def: Dictionary) -> Array:
	var out: Array = []
	var types: Dictionary = T()["types"]
	for sl: String in T()["slots"]:
		for k: String in types.keys():
			var td: Dictionary = types[k]
			if td["slot"] == sl and compatible({"type": k}, id, def):
				out.append(sl)
				break
	return out


## weapon def with attachments applied (a new Dictionary; the table entry is left alone). mods: {grip?, scope?, muzzle?, mag?}
static func apply_mods(def: Dictionary, mods: Dictionary = {}) -> Dictionary:
	var d: Dictionary = def.duplicate()
	d["base"] = def
	d["mods"] = {}
	var g: Variant = mods.get("grip")
	var s: Variant = mods.get("scope")
	var m: Variant = mods.get("muzzle")
	var mg: Variant = mods.get("mag")
	if g is Dictionary and (g as Dictionary).get("type") == "grip":
		var gs: Dictionary = (g as Dictionary)["stats"]
		var rk: float = 1.0 - float(gs["recoil"])
		var sk: float = 1.0 - float(gs["spread"])
		d["recoil"] = _n(def, "recoil") * rk
		d["recoilH"] = _n(def, "recoilH") * rk
		d["spreadHip"] = _n(def, "spreadHip") * sk
		d["spreadAim"] = _n(def, "spreadAim") * sk
		(d["mods"] as Dictionary)["grip"] = g
	if s is Dictionary and (s as Dictionary).get("type") == "scope":
		var ss: Dictionary = (s as Dictionary)["stats"]
		d["spreadAim"] = _n(d, "spreadAim") * (1.0 - float(ss["aimSpread"]))
		d["aimZoom"] = minf(_n(def, "aimZoom") if _truthy_n(def.get("aimZoom")) else 0.85, 1.0 / float(ss["zoom"]))
		d["optic"] = true
		(d["mods"] as Dictionary)["scope"] = s
	if m is Dictionary and (m as Dictionary).get("type") == "acid":
		var a: Dictionary = acid_stats((m as Dictionary)["stats"])
		if float(a["acid"]) >= _n(d, "acid"):
			d["acid"] = a["acid"]
			d["acidDur"] = a["dur"]
		d["quiet"] = ((T()["types"] as Dictionary)["acid"] as Dictionary)["quiet"]
		(d["mods"] as Dictionary)["muzzle"] = m
	if m is Dictionary and ["shock", "blast", "void"].has((m as Dictionary).get("type")):
		d["can"] = {"type": (m as Dictionary)["type"], "stats": (m as Dictionary)["stats"]}
		(d["mods"] as Dictionary)["muzzle"] = m
	# extended mag: more rounds (always at least one more), shorter reload
	if mg is Dictionary and (mg as Dictionary).get("type") == "mag" and _n(def, "mag") > 0.0:
		var ms: Dictionary = (mg as Dictionary)["stats"]
		d["mag"] = maxf(_n(def, "mag") + 1.0, InkData.js_round(_n(def, "mag") * (1.0 + float(ms["mag"]))))
		d["reload"] = _n(def, "reload") * (1.0 - float(ms["reload"]))
		(d["mods"] as Dictionary)["mag"] = mg
	return d


# ---------------- player shield ----------------

## state from an equipped shield item (or null): starts full.
static func shield_state(item: Variant) -> Variant:
	if not (item is Dictionary) or (item as Dictionary).get("type") != "shield":
		return null
	var it: Dictionary = item
	nova_buff(it)
	var st: Dictionary = it["stats"]
	var perk: Variant = it.get("perk")
	return {"max": st["capacity"], "cur": st["capacity"], "delay": st["delay"], "rate": st["rate"], "since": 99.0, "charging": false,
		"rarity": it["rarity"], "perk": perk, "nova": perk is Dictionary and (perk as Dictionary).get("id") == "nova", "boostT": 0.0, "boost": 0.0}


## damage hits the shield first; returns {through, absorbed, broke, nova} and resets the recharge delay
static func absorb(st: Variant, dmg: float) -> Dictionary:
	if not (st is Dictionary) or dmg <= 0.0:
		return {"through": dmg, "absorbed": 0.0, "broke": false, "nova": false}
	var s: Dictionary = st
	s["since"] = 0.0
	s["charging"] = false
	s["boostT"] = 0.0
	var a: float = minf(float(s["cur"]), dmg)
	var had: bool = float(s["cur"]) > 0.0
	s["cur"] = float(s["cur"]) - a
	var broke: bool = had and float(s["cur"]) <= 0.0
	var nova: bool = broke and typeof(s["nova"]) == TYPE_BOOL and s["nova"]
	if nova:
		s["nova"] = false
	return {"through": dmg - a, "absorbed": a, "broke": broke, "nova": nova}


## Overcharge: a kill starts the recharge at once and speeds it up for a few seconds. True when it did something.
static func shield_kill(st: Variant) -> bool:
	if not (st is Dictionary):
		return false
	var s: Dictionary = st
	var perk: Variant = s.get("perk")
	if not (perk is Dictionary) or (perk as Dictionary).get("id") != "overcharge" or float(s["cur"]) >= float(s["max"]):
		return false
	s["since"] = maxf(float(s["since"]), float(s["delay"]))
	var pk: Dictionary = perk
	s["boostT"] = float(pk["secs"]) if _truthy_n(pk.get("secs")) else float(((T()["perks"] as Dictionary)["overcharge"] as Dictionary)["secs"])
	s["boost"] = pk["v"]
	return true


## advance time: returns "start" when recharging begins, "full" when it tops up, else null
static func tick_shield(st: Variant, dt: float) -> Variant:
	if not (st is Dictionary):
		return null
	var s: Dictionary = st
	s["since"] = float(s["since"]) + dt
	if float(s["boostT"]) > 0.0:
		s["boostT"] = maxf(0.0, float(s["boostT"]) - dt)
	var perk: Variant = s.get("perk")
	var nova_cell: bool = perk is Dictionary and (perk as Dictionary).get("id") == "nova"
	if float(s["cur"]) >= float(s["max"]):
		s["cur"] = s["max"]
		if nova_cell:
			s["nova"] = true
		var was: bool = s["charging"]
		s["charging"] = false
		return "full" if was else null
	if float(s["since"]) < float(s["delay"]):
		return null
	var ev: Variant = null if s["charging"] else "start"
	s["charging"] = true
	var boost_mul: float = 1.0 + _n(s, "boost") if float(s["boostT"]) > 0.0 else 1.0
	s["cur"] = minf(float(s["max"]), float(s["cur"]) + float(s["rate"]) * boost_mul * dt)
	if float(s["cur"]) >= float(s["max"]):
		s["charging"] = false
		if nova_cell:
			s["nova"] = true
		return "full"
	return ev


# ---------------- vest ----------------

## {dr, hp} of a worn vest (zeros without one)
static func armor_of(item: Variant) -> Dictionary:
	if not (item is Dictionary) or (item as Dictionary).get("type") != "armor":
		return {"dr": 0.0, "hp": 0.0}
	var st: Dictionary = (item as Dictionary)["stats"]
	var dr_max: float = float((((T()["types"] as Dictionary)["armor"] as Dictionary)["stats"]["dr"] as Dictionary)["max"])
	return {"dr": clamp_n(_n(st, "dr"), 0.0, dr_max), "hp": maxf(0.0, _n(st, "hp"))}


static func armor_cut(item: Variant, dmg: float) -> float:
	return dmg * (1.0 - float(armor_of(item)["dr"]))


# ---------------- inventory (slot.gear) ----------------

static func default_gear() -> Dictionary:
	return {"inv": [], "shield": null, "armor": null, "attach": {}, "next": 1, "found": 0}


static func _is_num(v: Variant) -> bool:
	return typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT


## repair a stored gear object: drops unknown item types and dangling references
static func migrate_gear(g: Variant) -> Dictionary:
	if not (g is Dictionary):
		return default_gear()
	var gd: Dictionary = g
	var out: Dictionary = {"inv": [], "shield": null, "armor": null, "attach": {},
		"next": gd["next"] if _is_num(gd.get("next")) else 1, "found": gd["found"] if _is_num(gd.get("found")) else 0}
	for s: Dictionary in T()["starters"]:
		if typeof(gd.get(s["flag"])) == TYPE_BOOL and gd[s["flag"]]:
			out[s["flag"]] = true
	var ids: Dictionary = {}
	var inv_in: Variant = gd.get("inv")
	var types: Dictionary = T()["types"]
	var rar_by: Dictionary = T()["rarityById"]
	var perks: Dictionary = T()["perks"]
	for itv: Variant in (inv_in if inv_in is Array else []):
		if not (itv is Dictionary):
			continue
		var it: Dictionary = itv
		var key: String = "undefined" if it.get("id") == null else (num_str(float(it["id"])) if _is_num(it["id"]) else str(it["id"]))
		if not types.has(it.get("type")) or not rar_by.has(it.get("rarity")) or not (it.get("stats") is Dictionary) or ids.has(key):
			continue
		if it.has("perk"):
			var pk: Variant = it["perk"]
			if not (pk is Dictionary and perks.has((pk as Dictionary).get("id")) and _is_num((pk as Dictionary).get("v"))):
				it.erase("perk")
		ids[key] = true
		(out["inv"] as Array).append(it)
		var digits: String = RegEx.create_from_string("\\D").sub(key, "", true)
		if digits != "":
			var n: int = digits.to_int()
			if n >= int(out["next"]):
				out["next"] = n + 1
	for sl: String in T()["worn"]:
		var wid: Variant = gd.get(sl)
		if wid != null and str(wid) != "" and ids.has(str(wid)) and slot_of(find(out, wid)) == sl:
			out[sl] = wid
	var att: Variant = gd.get("attach")
	if att is Dictionary:
		for w: String in (att as Dictionary).keys():
			var a: Variant = (att as Dictionary)[w]
			if not (a is Dictionary):
				continue
			for sl: String in T()["slots"]:
				var aid: Variant = (a as Dictionary).get(sl)
				var it2: Variant = find(out, aid) if (aid != null and str(aid) != "") else null
				if it2 != null and slot_of(it2) == sl:
					var oa: Dictionary = out["attach"]
					if not oa.has(w):
						oa[w] = {}
					(oa[w] as Dictionary)[sl] = (it2 as Dictionary)["id"]
	return out


## the item with this id, or null
static func find(g: Dictionary, id: Variant) -> Variant:
	for it: Dictionary in g["inv"]:
		if it.get("id") == id:
			return it
	return null


## add a rolled item; returns it with an id, or null when the bag is full
static func add_item(g: Dictionary, item: Dictionary, cap: float = -1.0) -> Variant:
	var limit: float = float(T()["invCap"]) if cap < 0.0 else cap
	if float((g["inv"] as Array).size()) >= limit:
		return null
	item["id"] = "g" + num_str(float(g["next"]))
	g["next"] = float(g["next"]) + 1.0
	(g["inv"] as Array).append(item)
	g["found"] = _n(g, "found") + 1.0
	return item


## {weapon, slot} or null
static func attached_to(g: Dictionary, id: Variant) -> Variant:
	var att: Dictionary = g["attach"]
	for w: String in att.keys():
		for sl: String in (att[w] as Dictionary).keys():
			if (att[w] as Dictionary)[sl] == id:
				return {"weapon": w, "slot": sl}
	return null


static func weapon_items(g: Dictionary, wid: String) -> Dictionary:
	var a: Dictionary = (g["attach"] as Dictionary).get(wid, {})
	var out: Dictionary = {}
	for sl: String in T()["slots"]:
		if a.get(sl) != null and str(a[sl]) != "":
			var it: Variant = find(g, a[sl])
			if it != null:
				out[sl] = it
	return out


## worn slots (shield, armor): wear item id there (null takes it off)
static func equip_worn(g: Dictionary, slot: String, id: Variant) -> bool:
	if not (T()["worn"] as Array).has(slot):
		return false
	var has_id: bool = id != null and str(id) != ""
	var it: Variant = find(g, id) if has_id else null
	if has_id and (it == null or slot_of(it) != slot):
		return false
	g[slot] = id if has_id else null
	return true


static func worn(g: Variant, slot: String) -> Variant:
	if g is Dictionary and (g as Dictionary).get(slot) != null and str((g as Dictionary)[slot]) != "":
		return find(g, (g as Dictionary)[slot])
	return null


## the worn slot item id is in, or "" (JS null)
static func worn_slot(g: Dictionary, id: Variant) -> String:
	for sl: String in T()["worn"]:
		if g.get(sl) == id:
			return sl
	return ""


static func equip_shield(g: Dictionary, id: Variant) -> bool:
	return equip_worn(g, "shield", id)


## attach item id to weapon wid (def for compatibility); moves it off any other weapon, replaces what was there
static func attach(g: Dictionary, wid: String, def: Dictionary, id: Variant) -> bool:
	var it: Variant = find(g, id)
	if it == null or not compatible(it, wid, def):
		return false
	var at: Variant = attached_to(g, id)
	if at != null:
		((g["attach"] as Dictionary)[(at as Dictionary)["weapon"]] as Dictionary).erase((at as Dictionary)["slot"])
	var att: Dictionary = g["attach"]
	if not att.has(wid):
		att[wid] = {}
	(att[wid] as Dictionary)[slot_of(it)] = id
	return true


static func detach(g: Dictionary, wid: String, slot: String) -> bool:
	var att: Dictionary = g["attach"]
	if att.has(wid) and (att[wid] as Dictionary).get(slot) != null and str((att[wid] as Dictionary)[slot]) != "":
		(att[wid] as Dictionary).erase(slot)
		return true
	return false


static func discard(g: Dictionary, id: Variant) -> bool:
	var inv: Array = g["inv"]
	var i: int = -1
	for k in inv.size():
		if (inv[k] as Dictionary).get("id") == id:
			i = k
	if i < 0:
		return false
	inv.remove_at(i)
	for sl: String in T()["worn"]:
		if g.get(sl) == id:
			g[sl] = null
	var at: Variant = attached_to(g, id)
	if at != null:
		((g["attach"] as Dictionary)[(at as Dictionary)["weapon"]] as Dictionary).erase((at as Dictionary)["slot"])
	return true


## weapons that are no longer carried lose their attachments (the items stay in the bag)
static func prune(g: Dictionary, owned: Array) -> void:
	for w: String in (g["attach"] as Dictionary).keys():
		if not owned.has(w):
			(g["attach"] as Dictionary).erase(w)


static func rarity_rank(id: String) -> int:
	var rars: Array = T()["rarities"]
	for i in rars.size():
		if (rars[i] as Dictionary)["id"] == id:
			return i
	return 0
