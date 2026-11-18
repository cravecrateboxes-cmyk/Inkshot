class_name InkCard
extends RefCounted
## Inkbolt's item card (ui/gear.js + fieldkit.css .ic-*): yellow holo frame, rarity-coloured title bar with the name,
## stat rows with glyphs and better / worse marks against what is equipped, notes, a shield perk row and the item picture.
## Models are plain Dictionaries built by gun_card() / item_card() / gem_card(); draw() paints one and returns its height.
##   {name, col, sub, req, stats: [{icon, label, txt, cmp}], notes: [String], perk: {name, text} | null,
##    pic: {kind: "gun" | "gear" | "gems", cls | type}, tag: String, vs: String}

## per item type: [stat key in item.stats, glyph, better direction (1 high, -1 low, 0 none)] in stat_lines order
const ITEM_KEYS := {
	"shield": [["capacity", "cap", 1], ["rate", "rate", 1], ["delay", "delay", -1]],
	"grip": [["recoil", "recoil", 1], ["spread", "acc", 1]],
	"scope": [["zoom", "zoom", 1], ["aimSpread", "acc", 1]],
	"acid": [["acid", "acid", 1], ["", "recoil", 0]],
	"shock": [["chance", "rate", 1], ["arc", "shock", 1]],
	"blast": [["chance", "rate", 1], ["power", "recoil", 1]],
	"void": [["chance", "rate", 1], ["radius", "zoom", 1]],
	"mag": [["mag", "mag", 1], ["reload", "reload", 1]],
	"armor": [["dr", "armor", 1], ["hp", "hp", 1]],
}
const CLS_NAMES := {"pistol": "Pistol", "smg": "SMG", "rifle": "Rifle", "sniper": "Sniper", "shotgun": "Shotgun", "rocket": "Launcher", "melee": "Melee", "grenade": "Grenade"}


static func _f(d: Dictionary, k: String, dv: float = 0.0) -> float:
	var v: Variant = d.get(k)
	return float(v) if (typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT) else dv


# ------------------------------------------------------------------ models

static func gun_stats(id: String, prof: InkProfile, with_mods := true) -> Array:
	var base: Dictionary = InkData.weapons()[id]
	var d: Dictionary = InkLoot.apply_mods(base, prof.attached(id) if with_mods else {})
	var fx: Dictionary = prof.skill_fx()
	var tmul: float = float((InkUI.TIERS[prof.tier_of(id)] as Dictionary)["dmg"])
	var lmul: float = InkGunLevel.mul(prof.gun_level(id))
	var dmg: float = InkGunLevel.shot_damage(d) * float(fx["dmgMul"]) * tmul * lmul
	var pellets: float = _f(d, "pellets", 1.0)
	var out: Array = []
	var dtxt: String = "%d" % int(round(dmg))
	if pellets > 1.0:
		dtxt = "%d x%d" % [int(round(_f(d, "damage") * float(fx["dmgMul"]) * tmul * lmul)), int(pellets)]
	out.append({"key": "dmg", "icon": "dmg", "label": "Damage", "v": dmg, "txt": dtxt, "better": 1})
	var spread: float = _f(d, "spreadHip")
	if spread > 0.0:
		var acc: float = clampf(100.0 - spread * 12.0, 5.0, 99.5)
		out.append({"key": "acc", "icon": "acc", "label": "Accuracy", "v": acc, "txt": "%.1f" % acc, "better": 1})
	var cyc: float = _f(d, "cycle")
	if cyc > 0.0:
		var burst: float = _f(d, "burst", 1.0)
		var rate: float = (burst / cyc if burst > 1.0 else 1.0 / cyc) * float(fx["rateMul"])
		out.append({"key": "rate", "icon": "rate", "label": "Fire rate", "v": rate, "txt": "%.1f/s" % rate, "better": 1})
	var rl: float = _f(d, "reload")
	if rl > 0.0:
		var rt: float = rl * float(fx["reloadMul"])
		out.append({"key": "reload", "icon": "reload", "label": "Reload", "v": rt, "txt": "%.1f s" % rt, "better": -1})
	if d.get("mag") != null and _f(d, "mag") > 0.0:
		var mg: float = round(_f(d, "mag") * float(fx["magMul"]))
		out.append({"key": "mag", "icon": "mag", "label": "Magazine", "v": mg, "txt": "%d" % int(mg), "better": 1})
	var rc: float = _f(d, "recoil")
	if rc > 0.0:
		out.append({"key": "recoil", "icon": "recoil", "label": "Recoil", "v": rc, "txt": "%.2f" % rc, "better": -1})
	return out


static func gun_card(id: String, prof: InkProfile, vs_id: String = "", tag: String = "") -> Dictionary:
	var d: Dictionary = InkData.weapons()[id]
	var tier: String = prof.tier_of(id)
	var stats: Array = gun_stats(id, prof)
	var vs_by: Dictionary = {}
	if vs_id != "" and vs_id != id:
		for s: Dictionary in gun_stats(vs_id, prof):
			vs_by[s["key"]] = s
	for s: Dictionary in stats:
		s["cmp"] = _cmp(float(s["v"]), vs_by[s["key"]]["v"] if vs_by.has(s["key"]) else null, int(s["better"]))
	var notes: Array = []
	var mods: Dictionary = prof.attached(id)
	for sl: String in mods.keys():
		notes.append("%s: %s" % [str(InkLoot.T()["slotNames"][sl]), str((mods[sl] as Dictionary)["name"])])
	return {"name": str(d["name"]), "col": InkUI.tier_color(tier), "sub": "%s  %s" % [InkUI.tier_name(tier), CLS_NAMES.get(str(d["cls"]), str(d["cls"]))],
		"req": "Gun level %d" % int(prof.gun_level(id)), "stats": stats, "notes": notes, "perk": null,
		"pic": {"kind": "gun", "cls": str(d["cls"])}, "tag": tag, "vs": ("vs " + str((InkData.weapons()[vs_id] as Dictionary)["name"])) if vs_by.size() > 0 else ""}


static func _cmp(a: float, b: Variant, better: int) -> int:
	if b == null or better == 0 or absf(a - float(b)) < 1e-6:
		return 0
	var up: bool = a < float(b) if better < 0 else a > float(b)
	return 1 if up else -1


## Card for a rolled gear item; `vs` the item it would replace (or null).
static func item_card(item: Dictionary, vs: Variant = null, tag: String = "", prof: InkProfile = null) -> Dictionary:
	var type: String = str(item["type"])
	var td: Dictionary = (InkLoot.T()["types"] as Dictionary)[type]
	var keys: Array = ITEM_KEYS.get(type, [])
	var lines: Array = InkLoot.stat_lines(item)
	var stats: Array = []
	for i in lines.size():
		var kk: Array = keys[i] if i < keys.size() else ["", "dmg", 0]
		var key: String = str(kk[0])
		var cmp: int = 0
		if vs is Dictionary and key != "" and (vs as Dictionary).get("type") == type:
			cmp = _cmp(_f(item["stats"], key), _f((vs as Dictionary)["stats"], key), int(kk[2]))
		stats.append({"icon": str(kk[1]), "label": str((lines[i] as Dictionary)["k"]), "txt": str((lines[i] as Dictionary)["v"]), "cmp": cmp})
	var notes: Array = []
	if td.get("classes") != null:
		var names: Array = []
		for c: String in td["classes"]:
			names.append(CLS_NAMES.get(c, c))
		var t: String = "Fits " + ", ".join(names)
		if InkData.truthy(td.get("noScoped")):
			t += " without optics"
		notes.append(t)
	var perk: Variant = null
	var pl: Variant = InkLoot.perk_line(item)
	if pl != null:
		perk = {"name": str((pl as Dictionary)["name"]), "text": str((pl as Dictionary)["text"])}
	var sub: String = "%s %s" % [InkUI.rarity_name(str(item["rarity"])), str(td["name"])]
	return {"name": str(item["name"]), "col": InkUI.rarity_color(str(item["rarity"])), "sub": sub, "req": "LV %d" % int(float(item.get("level", 1))),
		"stats": stats, "notes": notes, "perk": perk, "pic": {"kind": "gear", "type": type}, "tag": tag,
		"vs": ("vs " + str((vs as Dictionary)["name"])) if (vs is Dictionary and (vs as Dictionary).get("type") == type) else ""}


static func gem_card(n: int) -> Dictionary:
	return {"name": "%d Gems" % n, "col": InkUI.CY, "sub": "Currency", "req": "", "stats": [], "notes": ["Spend gems on skill respecs."], "perk": null,
		"pic": {"kind": "gems"}, "tag": "", "vs": ""}


# ------------------------------------------------------------------ drawing

## Paints the card with its top-left at pos and width w; returns the height. compact: the smaller HUD "peek" size.
static func draw(ci: CanvasItem, pos: Vector2, w: float, m: Dictionary, compact: bool = false) -> float:
	var h: float = _layout(ci, pos, w, m, compact, false)
	var k: float = 0.72 if compact else 1.0
	InkUI.frame(ci, Rect2(pos, Vector2(w, h)), "yel", 20.0 * k, 7.0 * k, 3.0, 7.0 * k, 2.0)
	_layout(ci, pos, w, m, compact, true)
	return h


static func measure(w: float, m: Dictionary, compact: bool = false) -> float:
	return _layout(null, Vector2.ZERO, w, m, compact, false)


static func _layout(ci: CanvasItem, pos: Vector2, w: float, m: Dictionary, compact: bool, dr: bool) -> float:
	var k: float = 0.72 if compact else 1.0
	var pad: float = 24.0 * k
	var x: float = pos.x + pad
	var iw: float = w - pad * 2.0
	var y: float = pos.y + pad - 4.0 * k
	var ff: Font = InkUI.font("ranch")
	var col: Color = m["col"]
	var req: String = str(m.get("req", ""))
	if req != "":
		var sz: int = int(17 * k)
		if dr:
			InkUI.text(ci, ff, sz, Vector2(x, y + sz), req.to_upper(), InkUI.FK_TXT2, 0, 2, InkUI.FK_INK)
			InkUI.glyph(ci, "check", Vector2(x + iw - 12 * k, y + sz * 0.6), 20 * k, InkUI.FK_GREEN)
		y += sz + 8 * k
	# title bar: rarity gradient, ink box
	var bh: float = 50.0 * k
	if dr:
		var br: Rect2 = Rect2(x, y, iw, bh)
		ci.draw_rect(br.grow(3), InkUI.FK_INK)
		ci.draw_rect(Rect2(br.position, Vector2(br.size.x, 4)), InkUI.with_a(col.lerp(Color.WHITE, 0.5), 1.0))
		var pts := PackedVector2Array([br.position, Vector2(br.end.x, br.position.y), br.end, Vector2(br.position.x, br.end.y)])
		var cs := PackedColorArray([col.lerp(Color.WHITE, 0.3), col.lerp(Color.WHITE, 0.3), col.darkened(0.22), col.darkened(0.22)])
		ci.draw_polygon(pts, cs)
		var nm: String = str(m["name"]).to_upper()
		var nsz: int = InkUI.fit_size(ff, int(34 * k), nm, iw - 24 * k)
		ci.draw_string(ff, Vector2(x + 14 * k, y + bh * 0.5 + nsz * 0.36 + 1), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, nsz, Color(1, 1, 1, 0.35))
		ci.draw_string(ff, Vector2(x + 14 * k, y + bh * 0.5 + nsz * 0.36), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, nsz, InkUI.FK_INK)
	y += bh + 10 * k
	var sub: String = str(m.get("sub", ""))
	if sub != "" or str(m.get("vs", "")) != "":
		var ssz: int = int(16 * k)
		if dr:
			InkUI.text(ci, ff, ssz, Vector2(x, y + ssz), sub.to_upper(), InkUI.FK_TXT2, 0, 2, InkUI.FK_INK)
			if str(m.get("vs", "")) != "":
				InkUI.text(ci, ff, ssz, Vector2(x + iw, y + ssz), str(m["vs"]).to_upper(), InkUI.FK_TXT2, 1, 2, InkUI.FK_INK)
		y += ssz + 8 * k
	# stat rows
	var rh: float = 33.0 * k
	for s: Dictionary in (m["stats"] as Array):
		if dr:
			var cy: float = y + rh * 0.5
			InkUI.glyph(ci, str(s["icon"]), Vector2(x + 11 * k, cy), 20 * k, InkUI.FK_CYAN)
			InkUI.text(ci, ff, int(22 * k), Vector2(x + 34 * k, cy + 8 * k), str(s["label"]), InkUI.FK_TXT, 0, 2, InkUI.FK_INK)
			var cmp: int = int(s.get("cmp", 0))
			var vx: float = x + iw - (24 * k if cmp != 0 else 4 * k)
			InkUI.text(ci, ff, int(24 * k), Vector2(vx, cy + 8.5 * k), str(s["txt"]), InkUI.FK_TXT, 1, 2, InkUI.FK_INK)
			if cmp != 0:
				var tc: Color = InkUI.FK_GREEN if cmp > 0 else InkUI.FK_RED
				var cx: float = x + iw - 8 * k
				var tri: PackedVector2Array = PackedVector2Array([Vector2(cx - 7 * k, cy + 5 * k), Vector2(cx + 7 * k, cy + 5 * k), Vector2(cx, cy - 6 * k)]) if cmp > 0 else PackedVector2Array([Vector2(cx - 7 * k, cy - 5 * k), Vector2(cx + 7 * k, cy - 5 * k), Vector2(cx, cy + 6 * k)])
				ci.draw_colored_polygon(tri, tc)
				InkUI.poly_outline(ci, tri, InkUI.FK_INK, 1.5)
			ci.draw_line(Vector2(x, y + rh), Vector2(x + iw, y + rh), Color(0.435, 0.918, 1.0, 0.14), 2.0)
		y += rh
	# notes
	var bf: Font = InkUI.font("ranch")
	for n: String in (m["notes"] as Array):
		var nh: float = InkUI.para_h(bf, int(18 * k), n, iw - 20 * k)
		if dr:
			var dc: Vector2 = Vector2(x + 6 * k, y + 13 * k)
			ci.draw_colored_polygon(InkUI.diamond_pts(dc, 6 * k), InkUI.FK_INK)
			ci.draw_colored_polygon(InkUI.diamond_pts(dc, 4 * k), InkUI.FK_TXT)
			InkUI.para(ci, bf, int(18 * k), Vector2(x + 20 * k, y + 18 * k), n, iw - 20 * k, InkUI.FK_TXT, 2)
		y += nh + 4 * k
	if (m["notes"] as Array).size() > 0:
		y += 4 * k
	# perk row
	if m.get("perk") != null:
		var pk: Dictionary = m["perk"]
		var ptxt: String = str(pk["text"])
		var ph: float = maxf(36.0 * k, InkUI.para_h(bf, int(17 * k), ptxt, iw - 24 * k) + 30 * k)
		if dr:
			var pr: Rect2 = Rect2(x, y, iw, ph)
			ci.draw_rect(pr, InkUI.with_a(col, 0.16))
			ci.draw_rect(pr, InkUI.with_a(col, 0.8), false, 2.0)
			InkUI.glyph(ci, "star", Vector2(x + 16 * k, y + 17 * k), 18 * k, col)
			InkUI.text(ci, bf, int(18 * k), Vector2(x + 34 * k, y + 22 * k), str(pk["name"]).to_upper(), col, 0, 2, InkUI.FK_INK)
			InkUI.para(ci, bf, int(17 * k), Vector2(x + 12 * k, y + 44 * k), ptxt, iw - 24 * k, InkUI.FK_TXT, 2)
		y += ph + 8 * k
	# footer: tag and the picture
	var fh: float = 96.0 * k
	if dr:
		var pic: Dictionary = m["pic"]
		var pr2: Rect2 = Rect2(x + iw * 0.38, y + 4 * k, iw * 0.62, fh - 8 * k)
		match str(pic["kind"]):
			"gun":
				InkUI.gun_icon(ci, str(pic["cls"]), pr2, col, true)
			"gear":
				var cc: Vector2 = pr2.get_center() + Vector2(pr2.size.x * 0.25, 0)
				InkUI.gear_glyph(ci, str(pic["type"]), cc + Vector2(2, 2), fh * 0.82, InkUI.FK_INK)
				InkUI.gear_glyph(ci, str(pic["type"]), cc, fh * 0.72, col)
			"gems":
				InkUI.gem_icon(ci, pr2.get_center() + Vector2(pr2.size.x * 0.25, 0), fh * 0.7)
		var tag: String = str(m.get("tag", ""))
		if tag != "":
			var tsz: int = int(18 * k)
			var tw: float = InkUI.text_w(ff, tsz, tag.to_upper()) + 24 * k
			ci.draw_set_transform(Vector2(x + 2 * k, y + fh - 24 * k), deg_to_rad(-4.0), Vector2.ONE)
			ci.draw_rect(Rect2(Vector2.ZERO, Vector2(tw, 28 * k)).grow(3), InkUI.FK_INK)
			ci.draw_rect(Rect2(Vector2.ZERO, Vector2(tw, 28 * k)), InkUI.FK_CYAN)
			ci.draw_string(ff, Vector2(12 * k, 22 * k), tag.to_upper(), HORIZONTAL_ALIGNMENT_LEFT, -1, tsz, InkUI.FK_INK)
			ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	y += fh
	return y - pos.y + pad - 8.0 * k
