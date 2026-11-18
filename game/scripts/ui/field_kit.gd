class_name FieldKit
extends CanvasLayer
## Inkbolt's field kit (ui/tabmenu.js + gear.js, styled by ui/fieldkit.css): TAB opens it, the game pauses and the mouse is free.
## Tabs: INVENTORY (item card, the 2 / 3 weapon slots with their attachment chips, shield + vest, backpack),
## SKILLS (the seven tiers of the skill tree, detail card, points, respec) and CHARACTER (level, XP, stats, record).
## Drawn immediate-mode on a 1920 x 1080 canvas with the holo frame from InkUI; clickable regions are collected while drawing.
## Rules come from the ported core through InkProfile: InkLoadout (slots), InkSkills (points / buy / respec), InkLoot (gear).

signal closed

const W := 1920.0
const H := 1080.0
const TABS := ["INVENTORY", "SKILLS", "CHARACTER"]

var loot: LootManager
var profile: InkProfile
var player: CharacterBody3D
var hud: InkHud
var is_open := false
var tab := 0
var sel: Dictionary = {"kind": "slot"}
var slot_i := 0
var skill_sel := "overload"
var bag_scroll := 0.0
var bag_h := 0.0
var hover := ""
var regions: Array = []
var bag_regions: Array = []
var confirm_respec := false
var cv: Control
var bagv: Control
var scrim_tex: GradientTexture2D
var msg := ""
var msg_t := 0.0
const BAG_RECT := Rect2(1340.0, 192.0, 449.0, 790.0)


class Proxy extends Control:
	var fn: Callable

	func _draw() -> void:
		if fn.is_valid():
			fn.call(self)


func _ready() -> void:
	layer = 60
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	var p := Proxy.new()
	p.fn = Callable(self, "_paint")
	p.set_anchors_preset(Control.PRESET_FULL_RECT)
	p.mouse_filter = Control.MOUSE_FILTER_STOP
	p.gui_input.connect(_gui)
	p.mouse_exited.connect(func() -> void:
		hover = ""
		cv.queue_redraw())
	add_child(p)
	cv = p
	var b := Proxy.new()
	b.fn = Callable(self, "_paint_bag")
	b.position = BAG_RECT.position
	b.size = BAG_RECT.size
	b.clip_contents = true
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(b)
	bagv = b
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 1.0])
	g.colors = PackedColorArray([Color(0.055, 0.157, 0.36, 0.5), Color(0.012, 0.031, 0.094, 0.0)])
	scrim_tex = GradientTexture2D.new()
	scrim_tex.gradient = g
	scrim_tex.fill = GradientTexture2D.FILL_RADIAL
	scrim_tex.fill_from = Vector2(0.5, 0.46)
	scrim_tex.fill_to = Vector2(1.0, 0.46)
	scrim_tex.width = 128
	scrim_tex.height = 128


func bind(l: LootManager, p: CharacterBody3D, h: InkHud) -> void:
	loot = l
	profile = l.profile
	player = p
	hud = h


func open(at_tab: int = 0) -> void:
	if is_open or profile == null:
		return
	is_open = true
	tab = at_tab
	visible = true
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if hud:
		hud.visible = false
	slot_i = 0
	sel = {"kind": "slot"}
	bag_scroll = 0.0
	confirm_respec = false
	_redraw()


func close() -> void:
	if not is_open:
		return
	is_open = false
	visible = false
	profile.save()
	get_tree().paused = false
	if player and not player.sim_input:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if hud:
		hud.visible = true
	closed.emit()


func _redraw() -> void:
	cv.queue_redraw()
	bagv.queue_redraw()


func _input(e: InputEvent) -> void:
	if profile == null:
		return
	if e.is_action_pressed("field_kit"):
		if is_open:
			close()
			get_viewport().set_input_as_handled()
		elif not get_tree().paused and player != null and player.hp > 0.0:
			open(0)
			get_viewport().set_input_as_handled()
		return
	if not is_open:
		return
	if e.is_action_pressed("pause"):
		close()
		get_viewport().set_input_as_handled()
	elif e is InputEventKey and e.pressed and not e.echo:
		var kc: int = (e as InputEventKey).keycode
		if kc == KEY_Q or kc == KEY_LEFT:
			tab = (tab + 2) % 3
		elif kc == KEY_E or kc == KEY_RIGHT:
			tab = (tab + 1) % 3
		elif kc == KEY_1 or kc == KEY_2 or kc == KEY_3:
			if tab == 0:
				_click("slot:%d" % (kc - KEY_1))
			else:
				tab = kc - KEY_1
		else:
			return
		_redraw()
		get_viewport().set_input_as_handled()


func _gui(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var id: String = _hit((e as InputEventMouseMotion).position)
		if id != hover:
			hover = id
			_redraw()
	elif e is InputEventMouseButton and (e as InputEventMouseButton).pressed:
		var mb: InputEventMouseButton = e
		if mb.button_index == MOUSE_BUTTON_LEFT:
			var id2: String = _hit(mb.position)
			if id2 != "":
				_click(id2)
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN or mb.button_index == MOUSE_BUTTON_WHEEL_UP:
			if tab == 0 and BAG_RECT.has_point(mb.position):
				var maxs: float = maxf(0.0, bag_h - BAG_RECT.size.y)
				bag_scroll = clampf(bag_scroll + (60.0 if mb.button_index == MOUSE_BUTTON_WHEEL_DOWN else -60.0), 0.0, maxs)
				_redraw()


func _hit(p: Vector2) -> String:
	if BAG_RECT.has_point(p):
		for r: Dictionary in bag_regions:
			if (r["r"] as Rect2).has_point(p):
				return str(r["id"])
	for i in range(regions.size() - 1, -1, -1):
		var r2: Dictionary = regions[i]
		if (r2["r"] as Rect2).has_point(p):
			return str(r2["id"])
	return ""


func _say(s: String) -> void:
	msg = s
	msg_t = 2.4


# ------------------------------------------------------------------ actions

func _click(id: String) -> void:
	var parts: PackedStringArray = id.split(":")
	match parts[0]:
		"tab":
			tab = int(parts[1])
		"close":
			close()
			return
		"slot":
			slot_i = int(parts[1])
			sel = {"kind": "slot"}
		"gun":
			sel = {"kind": "gun", "id": parts[1]}
		"item":
			sel = {"kind": "item", "id": parts[1]}
		"chip":
			slot_i = int(parts[1])
			var wid: String = _slot_gun(slot_i)
			var it: Variant = profile.attached(wid).get(parts[2]) if wid != "" else null
			sel = {"kind": "item", "id": (it as Dictionary)["id"]} if it != null else {"kind": "slot"}
		"worn":
			var wi: Variant = profile.worn(parts[1])
			sel = {"kind": "item", "id": (wi as Dictionary)["id"]} if wi != null else {"kind": "slot"}
		"act":
			_act(parts[1])
		"skill":
			skill_sel = parts[1]
			confirm_respec = false
		"buy":
			if profile.buy_skill(skill_sel):
				loot.refresh_gear()
				_say("Skill learned")
		"respec":
			if not confirm_respec:
				confirm_respec = true
			else:
				var r: Dictionary = profile.respec()
				confirm_respec = false
				loot.refresh_gear()
				_say("Skills reset" if r["ok"] else ("Not enough gems (%d)" % int(r.get("cost", 0)) if str(r.get("reason", "")) == "gems" else "Nothing to reset"))
	_redraw()


func _slot_gun(i: int) -> String:
	var lo: Array = profile.loadout()
	return str(lo[i]) if i < lo.size() else ""


func _act(what: String) -> void:
	var id: String = str(sel.get("id", ""))
	match what:
		"equip":
			profile.equip_gun(slot_i, id)
			loot.refresh_gear()
			sel = {"kind": "slot"}
		"fit":
			var wid: String = _slot_gun(slot_i)
			if wid != "" and profile.fit(wid, id):
				loot.refresh_gear()
				_say("Fitted to " + str(InkData.weapons()[wid]["name"]))
		"wear":
			var it: Variant = InkLoot.find(profile.gear(), id)
			if it != null:
				profile.wear(InkLoot.slot_of(it), id)
				loot.refresh_gear()
		"remove":
			var it2: Variant = InkLoot.find(profile.gear(), id)
			if it2 != null:
				var at: Variant = InkLoot.attached_to(profile.gear(), id)
				if at != null:
					profile.unfit(str((at as Dictionary)["weapon"]), str((at as Dictionary)["slot"]))
				elif InkLoot.is_worn(it2):
					profile.wear(InkLoot.slot_of(it2), null)
				loot.refresh_gear()
		"scrap":
			profile.scrap(id)
			loot.refresh_gear()
			sel = {"kind": "slot"}


# ------------------------------------------------------------------ painting helpers

func _rg(r: Rect2, id: String) -> void:
	regions.append({"r": r, "id": id})


func _t(c: CanvasItem, s: String, size: int, pos: Vector2, col: Color = InkUI.FK_TXT, align: int = 0, ol: int = 4) -> float:
	return InkUI.text(c, InkUI.font("ranch"), size, pos, s, col, align, ol, InkUI.FK_INK)


func _panel(c: CanvasItem, r: Rect2, title: String, right: String = "", ring: String = "cyan", icon: String = "") -> void:
	InkUI.frame(c, r, ring, 26.0, 8.0, 3.0, 8.0, 2.0)
	var x: float = r.position.x + 27.0
	if icon != "":
		InkUI.glyph(c, icon, Vector2(x + 15, r.position.y + 49), 28.0, InkUI.FK_YEL)
		x += 42.0
	_t(c, title, 40, Vector2(x, r.position.y + 62))
	if right != "":
		_t(c, right, 22, Vector2(r.end.x - 27.0, r.position.y + 60), InkUI.FK_CYAN, 1, 3)


func _button(c: CanvasItem, r: Rect2, label: String, id: String, primary: bool, enabled: bool = true, danger: bool = false) -> void:
	var ring: String = "yel" if primary else ("red" if danger else "cyan")
	if not enabled:
		ring = "grey"
	elif hover == id:
		ring = "white"
	InkUI.frame(c, r, ring, 10.0, 4.0, 2.5, 4.0, 2.0, Color(0, 0, 0, 0), 1 if not enabled else 0)
	_t(c, label, 26, Vector2(r.get_center().x, r.get_center().y + 9), InkUI.FK_TXT if enabled else Color(0.6, 0.65, 0.75), 2, 3)
	if enabled:
		_rg(r, id)


func _hex_badge(c: CanvasItem, ctr: Vector2, w: float, h: float, col: Color, top: String, num: String) -> void:
	var sh := PackedVector2Array()
	for p: Vector2 in InkUI.hex_pts(ctr, w, h):
		sh.append(p + Vector2(0, 3))
	c.draw_colored_polygon(sh, InkUI.FK_INK)
	c.draw_colored_polygon(InkUI.hex_pts(ctr, w + 4, h + 4), InkUI.FK_INK)
	c.draw_colored_polygon(InkUI.hex_pts(ctr, w, h), col)
	if top != "":
		_t(c, top, int(h * 0.2), Vector2(ctr.x, ctr.y - h * 0.1), InkUI.FK_INK, 2, 0)
	_t(c, num, int(h * 0.44), Vector2(ctr.x, ctr.y + h * 0.3), InkUI.FK_INK, 2, 0)


func _kbd(c: CanvasItem, pos: Vector2, s: String) -> void:
	var w: float = maxf(30.0, InkUI.text_w(InkUI.font("ranch"), 15, s) + 16.0)
	var r := Rect2(pos, Vector2(w, 28))
	c.draw_rect(Rect2(r.position + Vector2(0, 3), r.size), InkUI.FK_INK)
	c.draw_rect(r, Color(0.063, 0.125, 0.243))
	c.draw_rect(r.grow(-1), InkUI.FK_CYAN_D, false, 2.0)
	_t(c, s, 15, Vector2(r.get_center().x, r.get_center().y + 5.5), InkUI.FK_CYAN, 2, 0)


# ------------------------------------------------------------------ paint

func _paint(c: Control) -> void:
	regions.clear()
	if profile == null:
		return
	# scrim
	c.draw_rect(Rect2(0, 0, W, H), Color(0.012, 0.031, 0.094, 0.9))
	c.draw_texture_rect(scrim_tex, Rect2(0, 0, W, H), false)
	var yy: float = 0.0
	while yy < H:
		c.draw_line(Vector2(0, yy), Vector2(W, yy), Color(0.67, 0.92, 1.0, 0.035), 1.0)
		yy += 4.0
	_p_head(c)
	match tab:
		0:
			_p_inventory(c)
		1:
			_p_skills(c)
		2:
			_p_character(c)
	# footer hints
	var hints: Array = ["Q / E  switch tab", "CLICK  select", "TAB  close"]
	if tab == 0:
		hints = ["CLICK a slot, then a gun, to equip", "Q / E  switch tab", "TAB  close"]
	elif tab == 1:
		hints = ["CLICK a skill, then BUY", "Q / E  switch tab", "TAB  close"]
	var hx: float = W * 0.5 - 330.0
	for hnt: String in hints:
		hx += _t(c, hnt, 18, Vector2(hx, 1052), Color(0.84, 0.93, 0.97), 0, 3) + 40.0
	if msg_t > 0.0 and msg != "":
		_t(c, msg.to_upper(), 30, Vector2(W * 0.5, 1022), InkUI.FK_YEL, 2, 5)


func _process(dt: float) -> void:
	if is_open and msg_t > 0.0:
		msg_t -= dt
		_redraw()


func _p_head(c: Control) -> void:
	var lvl: int = profile.level()
	var pg: Dictionary = profile.progress()
	_hex_badge(c, Vector2(92, 52), 56.0, 62.0, InkUI.FK_YEL, "LV", str(lvl))
	_t(c, InkSkills.rank_title(float(lvl)).to_upper(), 34, Vector2(134, 50))
	var sub: String = "MAX LEVEL" if float(pg["span"]) <= 0.0 else "LV %d · %d / %d XP" % [lvl, int(float(pg["into"])), int(float(pg["span"]))]
	_t(c, sub, 16, Vector2(136, 76), InkUI.FK_TXT2, 0, 2)
	# tabs
	var cx: float = W * 0.5
	var plate_w: float = 270.0
	var x: float = cx - (30.0 + 8.0 + 3.0 * 66.0 + 2.0 * 8.0 + 14.0 + plate_w + 14.0 + 8.0 + 30.0) * 0.5
	_kbd(c, Vector2(x, 33), "Q")
	x += 38.0
	for i in 3:
		var r := Rect2(x, 20 - (2 if tab == i else 0), 66, 62)
		var ring: String = "yel" if tab == i else ("white" if hover == "tab:%d" % i else "cyan")
		InkUI.frame(c, r, ring, 10.0, 4.0, 3.0, 4.0, 2.0)
		var col: Color = InkUI.FK_YEL if tab == i else Color(0.56, 0.776, 0.871)
		_tab_icon(c, i, r.get_center(), col)
		if i == 1 and profile.points() > 0:
			var br := Rect2(r.end.x - 14, r.position.y - 8, 28, 26)
			c.draw_rect(br.grow(2.5), InkUI.FK_INK)
			c.draw_rect(br, InkUI.FK_YEL)
			_t(c, str(profile.points()), 18, Vector2(br.get_center().x, br.get_center().y + 7), InkUI.FK_INK, 2, 0)
		_rg(r, "tab:%d" % i)
		x += 74.0
	x += 6.0
	var pr := Rect2(x, 16, plate_w, 70)
	InkUI.frame(c, pr, "cyan", 14.0, 5.0, 3.0, 5.0, 2.0)
	_t(c, TABS[tab], 46, Vector2(pr.get_center().x, pr.get_center().y + 16), InkUI.FK_TXT, 2, 4)
	x += plate_w + 14.0
	_kbd(c, Vector2(x, 33), "E")
	# gems + close
	var gx: float = W - 60.0 - 120.0
	var gr := Rect2(gx - 150, 24, 150, 48)
	c.draw_rect(Rect2(gr.position + Vector2(0, 4), gr.size), Color(0.016, 0.039, 0.11, 0.55))
	c.draw_rect(gr, Color(0.04, 0.086, 0.2, 0.85))
	c.draw_rect(gr.grow(-1.5), InkUI.FK_CYAN_D, false, 2.5)
	InkUI.gem_icon(c, Vector2(gr.position.x + 28, gr.get_center().y), 26.0)
	_t(c, str(profile.gems()), 28, Vector2(gr.end.x - 16, gr.get_center().y + 10), InkUI.FK_TXT, 1, 3)
	var cr := Rect2(W - 60.0 - 100.0, 22, 100, 52)
	InkUI.frame(c, cr, "white" if hover == "close" else "cyan", 9.0, 4.0, 3.0, 4.0, 2.0)
	_kbd(c, Vector2(cr.position.x + 12, cr.position.y + 12), "TAB")
	c.draw_line(Vector2(cr.end.x - 34, cr.position.y + 18), Vector2(cr.end.x - 16, cr.position.y + 36), InkUI.FK_INK, 7.0)
	c.draw_line(Vector2(cr.end.x - 16, cr.position.y + 18), Vector2(cr.end.x - 34, cr.position.y + 36), InkUI.FK_INK, 7.0)
	c.draw_line(Vector2(cr.end.x - 34, cr.position.y + 18), Vector2(cr.end.x - 16, cr.position.y + 36), InkUI.FK_TXT, 3.5)
	c.draw_line(Vector2(cr.end.x - 16, cr.position.y + 18), Vector2(cr.end.x - 34, cr.position.y + 36), InkUI.FK_TXT, 3.5)
	_rg(cr, "close")


func _tab_icon(c: CanvasItem, i: int, ctr: Vector2, col: Color) -> void:
	var o := Vector2(0, 2)
	match i:
		0:   # backpack: handle, body, flap line and a front pocket
			for pass_i in 2:
				var cc: Color = InkUI.FK_INK if pass_i == 0 else col
				var g: float = 3.0 if pass_i == 0 else 0.0
				c.draw_arc(ctr + o + Vector2(0, -12), 6.0, PI, TAU, 10, cc, 3.5 + g)
				c.draw_rect(Rect2(ctr + o + Vector2(-14 - g, -10 - g), Vector2(28 + g * 2, 26 + g * 2)), cc)
			c.draw_line(ctr + o + Vector2(-14, -1), ctr + o + Vector2(14, -1), InkUI.FK_INK, 2.5)
			c.draw_rect(Rect2(ctr + o + Vector2(-8, 4), Vector2(16, 9)), InkUI.FK_INK)
			c.draw_rect(Rect2(ctr + o + Vector2(-6, 6), Vector2(12, 5)), col)
		1:   # skill star
			InkUI.glyph(c, "star", ctr + o + Vector2(1, 2), 40.0, InkUI.FK_INK)
			InkUI.glyph(c, "star", ctr + o, 34.0, col)
		_:   # person
			c.draw_circle(ctr + o + Vector2(0, -9), 9.0, InkUI.FK_INK)
			c.draw_circle(ctr + o + Vector2(0, -9), 6.5, col)
			c.draw_arc(ctr + o + Vector2(0, 15), 15.0, PI, TAU, 14, InkUI.FK_INK, 11.0)
			c.draw_arc(ctr + o + Vector2(0, 15), 15.0, PI, TAU, 14, col, 6.0)


# ------------------------------------------------------------------ inventory

func _sel_model() -> Dictionary:
	var loadout: Array = profile.loadout()
	var cur_slot_gun: String = _slot_gun(slot_i)
	var kind: String = str(sel.get("kind", "slot"))
	if kind == "gun":
		return InkCard.gun_card(str(sel["id"]), profile, cur_slot_gun, "")
	if kind == "item":
		var it: Variant = InkLoot.find(profile.gear(), sel["id"])
		if it == null:
			return {}
		var vs: Variant = null
		var tag: String = ""
		var sl: String = InkLoot.slot_of(it)
		var ws: String = InkLoot.worn_slot(profile.gear(), sel["id"])
		var at: Variant = InkLoot.attached_to(profile.gear(), sel["id"])
		if ws != "":
			tag = "WORN"
		elif at != null:
			tag = "ON " + str(InkData.weapons()[(at as Dictionary)["weapon"]]["name"])
		if InkLoot.is_worn(it):
			vs = profile.worn(sl) if ws == "" else null
		elif cur_slot_gun != "" and at == null:
			vs = profile.attached(cur_slot_gun).get(sl)
		return InkCard.item_card(it, vs, tag, profile)
	# a slot
	if slot_i >= profile.loadout_max():
		return {"name": "Slot %d" % (slot_i + 1), "col": Color("8C98AE"), "sub": "Locked", "req": "Unlocks at LV 10", "stats": [], "notes": ["Reach player level 10 to carry a third weapon."], "perk": null, "pic": {"kind": "gear", "type": "lock"}, "tag": "", "vs": ""}
	if slot_i < loadout.size():
		return InkCard.gun_card(str(loadout[slot_i]), profile, "", "SLOT %d" % (slot_i + 1))
	return {"name": "Empty slot", "col": InkUI.CY, "sub": "Slot %d" % (slot_i + 1), "req": "", "stats": [], "notes": ["Pick a gun from the backpack, then EQUIP."], "perk": null, "pic": {"kind": "gear", "type": "plus"}, "tag": "", "vs": ""}


func _p_inventory(c: Control) -> void:
	var x1: float = 104.0
	var x2: float = 686.0
	var x3: float = 1313.0
	var y0: float = 108.0
	# left: card + actions
	var m: Dictionary = _sel_model()
	var card_bottom: float = y0
	if not m.is_empty():
		card_bottom = y0 + 6.0 + InkCard.draw(c, Vector2(x1, y0 + 6.0), 546.0, m)
	var acts: Array = _actions()
	var ay: float = card_bottom + 22.0
	for a: Array in acts:
		_button(c, Rect2(x1 + 6.0, ay, 300.0, 58.0), str(a[0]), "act:" + str(a[1]), bool(a[2]), bool(a[3]), str(a[1]) == "scrap" or str(a[1]) == "remove")
		ay += 70.0
	# middle: equipped
	var pr := Rect2(x2, y0, 590.0, 910.0)
	var slots_txt: String = "%d / %d slots" % [profile.loadout().size(), profile.loadout_max()]
	_panel(c, pr, "EQUIPPED", slots_txt, "cyan", "star")
	var cx: float = pr.position.x + 27.0
	var by: float = pr.position.y + 84.0
	var loadout: Array = profile.loadout()
	for i in 3:
		var locked: bool = i >= profile.loadout_max()
		var gid: String = str(loadout[i]) if i < loadout.size() else ""
		var cur: bool = gid != "" and gid == str(player.weapons.cur)
		_hex_badge(c, Vector2(cx + 22, by + 54), 44.0, 48.0, InkUI.FK_YEL if cur else InkUI.FK_CYAN, "", str(i + 1))
		var wr := Rect2(cx + 54, by, 482, 108)
		var is_sel: bool = slot_i == i and str(sel.get("kind", "")) != "item"
		var ring: String = "yel" if is_sel else ("white" if hover == "slot:%d" % i else "cyan")
		InkUI.frame(c, wr, "grey" if locked else ring, 14.0, 5.0, 3.0, 5.0, 2.0, Color(0, 0, 0, 0), 1 if locked else 0)
		if locked:
			InkUI.glyph(c, "lock", Vector2(wr.get_center().x - 60, wr.get_center().y), 34.0, Color(0.6, 0.65, 0.75))
			_t(c, "LV 10", 24, Vector2(wr.get_center().x - 30, wr.get_center().y + 9), Color(0.7, 0.75, 0.85), 0, 3)
		elif gid != "":
			var tcol: Color = InkUI.tier_color(profile.tier_of(gid))
			var cls: String = str(InkData.weapons()[gid]["cls"])
			InkUI.gun_icon(c, cls, Rect2(wr.position.x + 60, wr.position.y + 12, wr.size.x - 120, 72), tcol, true)
			_t(c, str(InkData.weapons()[gid]["name"]).to_upper(), 16, Vector2(wr.position.x + 18, wr.end.y - 14), InkUI.FK_TXT, 0, 3)
			_t(c, "LV %d" % int(profile.gun_level(gid)), 16, Vector2(wr.end.x - 18, wr.end.y - 14), InkUI.FK_TXT2, 1, 3)
		else:
			_t(c, "+", 44, Vector2(wr.get_center().x - 50, wr.get_center().y + 16), InkUI.FK_CYAN, 2, 4)
			_t(c, "EMPTY", 20, Vector2(wr.get_center().x + 10, wr.get_center().y + 8), InkUI.FK_TXT2, 0, 3)
		if not locked:
			_rg(wr, "slot:%d" % i)
		# attachment chips
		if gid != "" and not locked:
			var def: Dictionary = InkData.weapons()[gid]
			var slots: Array = InkLoot.slots_for(gid, def)
			var mods: Dictionary = profile.attached(gid)
			var n: int = maxi(1, slots.size())
			var cwid: float = (482.0 - (n - 1) * 8.0) / float(n)
			for k in slots.size():
				var sl: String = str(slots[k])
				var chr := Rect2(wr.position.x + k * (cwid + 8.0), wr.end.y + 8.0, cwid, 62.0)
				var it: Variant = mods.get(sl)
				var csel: bool = it != null and str(sel.get("id", "")) == str((it as Dictionary)["id"]) and slot_i == i
				var cring: String = "yel" if csel else ("white" if hover == "chip:%d:%s" % [i, sl] else ("cyan" if it != null else "cyan"))
				InkUI.frame(c, chr, cring, 9.0, 3.0, 2.5, 3.0, 2.0, InkUI.with_a(InkUI.rarity_color(str((it as Dictionary)["rarity"])), 0.45) if it != null else Color(0, 0, 0, 0))
				var label: String = str(InkLoot.T()["slotNames"][sl]).to_upper()
				if it != null:
					var rc: Color = InkUI.rarity_color(str((it as Dictionary)["rarity"]))
					InkUI.gear_glyph(c, str((it as Dictionary)["type"]), chr.get_center() + Vector2(0, -7), 28.0, InkUI.FK_INK)
					InkUI.gear_glyph(c, str((it as Dictionary)["type"]), chr.get_center() + Vector2(0, -8), 24.0, rc)
					_t(c, label, 13, Vector2(chr.get_center().x, chr.end.y - 8), rc, 2, 3)
				else:
					_t(c, "+", 30, Vector2(chr.get_center().x, chr.get_center().y + 2), InkUI.FK_CYAN, 2, 3)
					_t(c, label, 13, Vector2(chr.get_center().x, chr.end.y - 8), InkUI.FK_TXT2, 2, 3)
				_rg(chr, "chip:%d:%s" % [i, sl])
		by += 192.0
	# gear
	_cat(c, "GEAR", Rect2(cx, by - 14.0, 536.0, 28.0))
	var gy: float = by + 22.0
	for sl2: String in ["shield", "armor"]:
		var wi: Variant = profile.worn(sl2)
		_hex_badge(c, Vector2(cx + 22, gy + 43), 44.0, 48.0, InkUI.FK_CYAN, "", "")
		InkUI.gear_glyph(c, "shield" if sl2 == "shield" else "armor", Vector2(cx + 22, gy + 43), 22.0, InkUI.FK_INK)
		var gr := Rect2(cx + 54, gy, 482, 86)
		var gsel: bool = wi != null and str(sel.get("id", "")) == str((wi as Dictionary)["id"])
		var tint: Color = InkUI.with_a(InkUI.rarity_color(str((wi as Dictionary)["rarity"])), 0.4) if wi != null else Color(0, 0, 0, 0)
		InkUI.frame(c, gr, "yel" if gsel else ("white" if hover == "worn:" + sl2 else "cyan"), 14.0, 5.0, 3.0, 5.0, 2.0, tint)
		if wi != null:
			var rc2: Color = InkUI.rarity_color(str((wi as Dictionary)["rarity"]))
			InkUI.gear_glyph(c, sl2, Vector2(gr.position.x + 52, gr.get_center().y + 2), 52.0, InkUI.FK_INK)
			InkUI.gear_glyph(c, sl2, Vector2(gr.position.x + 52, gr.get_center().y), 46.0, rc2)
			_t(c, str((wi as Dictionary)["name"]).to_upper(), 22, Vector2(gr.position.x + 104, gr.get_center().y + 8), rc2, 0, 3)
			var big: String = ("%d" % int(float((wi as Dictionary)["stats"]["capacity"]))) if sl2 == "shield" else ("-%d%%" % int(round(float(InkLoot.armor_of(wi)["dr"]) * 100.0)))
			_t(c, big, 38, Vector2(gr.end.x - 24, gr.get_center().y + 14), InkUI.FK_CYAN, 1, 4)
		else:
			_t(c, "NO SHIELD" if sl2 == "shield" else "NO VEST", 20, Vector2(gr.position.x + 30, gr.get_center().y + 8), InkUI.FK_TXT2, 0, 3)
		_rg(gr, "worn:" + sl2)
		gy += 100.0
	# right: backpack
	var br := Rect2(x3, y0, 503.0, 910.0)
	_panel(c, br, "BACKPACK", "%d / %d" % [(profile.gear()["inv"] as Array).size(), profile.bag_cap()], "cyan", "cap")
	bagv.queue_redraw()


func _cat(c: CanvasItem, label: String, r: Rect2) -> void:
	var f: Font = InkUI.font("ranch")
	var w: float = InkUI.text_w(f, 20, label)
	var cy: float = r.get_center().y
	var l0: Vector2 = Vector2(r.position.x, cy)
	c.draw_polygon(PackedVector2Array([l0 + Vector2(0, -1.5), Vector2(r.get_center().x - w * 0.5 - 12, cy - 1.5), Vector2(r.get_center().x - w * 0.5 - 12, cy + 1.5), l0 + Vector2(0, 1.5)]),
		PackedColorArray([Color(0.435, 0.918, 1.0, 0.0), Color(0.435, 0.918, 1.0, 0.6), Color(0.435, 0.918, 1.0, 0.6), Color(0.435, 0.918, 1.0, 0.0)]))
	c.draw_polygon(PackedVector2Array([Vector2(r.get_center().x + w * 0.5 + 12, cy - 1.5), Vector2(r.end.x, cy - 1.5), Vector2(r.end.x, cy + 1.5), Vector2(r.get_center().x + w * 0.5 + 12, cy + 1.5)]),
		PackedColorArray([Color(0.435, 0.918, 1.0, 0.6), Color(0.435, 0.918, 1.0, 0.0), Color(0.435, 0.918, 1.0, 0.0), Color(0.435, 0.918, 1.0, 0.6)]))
	_t(c, label, 20, Vector2(r.get_center().x, cy + 7), InkUI.FK_CYAN, 2, 3)


## [label, id, primary, enabled] for the current selection.
func _actions() -> Array:
	var out: Array = []
	var kind: String = str(sel.get("kind", "slot"))
	var gid: String = _slot_gun(slot_i)
	if kind == "gun":
		var in_load: bool = profile.loadout().has(str(sel["id"]))
		out.append(["EQUIP TO SLOT %d" % (slot_i + 1), "equip", true, slot_i < profile.loadout_max() and not in_load])
	elif kind == "item":
		var it: Variant = InkLoot.find(profile.gear(), sel["id"])
		if it != null:
			var worn: bool = InkLoot.worn_slot(profile.gear(), sel["id"]) != ""
			var at: Variant = InkLoot.attached_to(profile.gear(), sel["id"])
			if InkLoot.is_worn(it):
				if worn:
					out.append(["TAKE OFF", "remove", false, true])
				else:
					out.append(["WEAR", "wear", true, true])
			elif at != null:
				out.append(["REMOVE", "remove", false, true])
			else:
				var ok: bool = gid != "" and InkLoot.compatible(it, gid, InkData.weapons()[gid])
				out.append(["FIT TO SLOT %d" % (slot_i + 1), "fit", true, ok])
			out.append(["SCRAP", "scrap", false, true])
	return out


func _paint_bag(b: Control) -> void:
	bag_regions.clear()
	if profile == null or not is_open or tab != 0:
		return
	var g: Dictionary = profile.gear()
	var inv: Array = g["inv"]
	var sections: Array = []
	var guns: Array = []
	for id: Variant in profile.arsenal():
		if not profile.loadout().has(id):
			guns.append({"kind": "gun", "id": str(id)})
	sections.append(["WEAPONS", guns])
	var cats: Array = [["ATTACHMENTS", ["grip", "scope", "acid", "shock", "blast", "void", "mag"]], ["SHIELDS", ["shield"]], ["ARMOUR", ["armor"]]]
	for cat: Array in cats:
		var list: Array = []
		for it: Dictionary in inv:
			if (cat[1] as Array).has(it["type"]):
				list.append({"kind": "item", "id": it["id"], "item": it})
		list.sort_custom(func(a: Dictionary, b2: Dictionary) -> bool: return InkLoot.rarity_rank(str(a["item"]["rarity"])) > InkLoot.rarity_rank(str(b2["item"]["rarity"])))
		sections.append([cat[0], list])
	var y: float = -bag_scroll
	var tw: float = 104.0
	var any: bool = false
	var ox: Vector2 = BAG_RECT.position
	for s: Array in sections:
		var list2: Array = s[1]
		if list2.is_empty():
			continue
		any = true
		_cat(b, str(s[0]), Rect2(0, y, BAG_RECT.size.x, 28.0))
		y += 40.0
		for i in list2.size():
			var e: Dictionary = list2[i]
			var col: int = i % 4
			var r := Rect2(col * (tw + 10.0), y + (i / 4) * (tw + 10.0), tw, tw)
			var id2: String = "%s:%s" % [e["kind"], e["id"]]
			var selected: bool = str(sel.get("kind", "")) == str(e["kind"]) and str(sel.get("id", "")) == str(e["id"])
			var rc: Color
			var tint: Color
			if str(e["kind"]) == "gun":
				rc = InkUI.tier_color(profile.tier_of(str(e["id"])))
				tint = InkUI.with_a(rc, 0.3)
			else:
				rc = InkUI.rarity_color(str((e["item"] as Dictionary)["rarity"]))
				tint = InkUI.with_a(rc, 0.42)
			InkUI.frame(b, r, "yel" if selected else ("white" if hover == id2 else "cyan"), 12.0, 4.0, 2.5, 4.0, 2.0, tint)
			var cc: Vector2 = r.get_center() + Vector2(0, -4)
			if str(e["kind"]) == "gun":
				var cls: String = str(InkData.weapons()[str(e["id"])]["cls"])
				InkUI.gun_icon(b, cls, Rect2(r.position.x + 12, r.position.y + 22, r.size.x - 24, 40), rc, true)
				var gname: String = str(InkData.weapons()[str(e["id"])]["name"]).to_upper()
				_t(b, gname, InkUI.fit_size(InkUI.font("ranch"), 12, gname, tw - 14.0), Vector2(cc.x, r.end.y - 12), rc, 2, 3)
			else:
				var it2: Dictionary = e["item"]
				InkUI.gear_glyph(b, str(it2["type"]), cc + Vector2(1, 2), 46.0, InkUI.FK_INK)
				InkUI.gear_glyph(b, str(it2["type"]), cc, 40.0, rc)
				var marker: String = ""
				if InkLoot.worn_slot(g, it2["id"]) != "":
					marker = "WORN"
				elif InkLoot.attached_to(g, it2["id"]) != null:
					marker = "FITTED"
				if marker != "":
					var mw: float = InkUI.text_w(InkUI.font("ranch"), 12, marker) + 10.0
					b.draw_rect(Rect2(r.position.x + 8, r.position.y + 8, mw, 18).grow(2), InkUI.FK_INK)
					b.draw_rect(Rect2(r.position.x + 8, r.position.y + 8, mw, 18), InkUI.FK_CYAN)
					_t(b, marker, 12, Vector2(r.position.x + 13, r.position.y + 22), InkUI.FK_INK, 0, 0)
				_t(b, str(InkLoot.slot_of(it2) if InkLoot.slot_of(it2) != "" else "").to_upper(), 12, Vector2(cc.x, r.end.y - 12), rc, 2, 3)
			bag_regions.append({"r": Rect2(r.position + ox, r.size), "id": id2})
		y += ceilf(list2.size() / 4.0) * (tw + 10.0) + 6.0
	if not any:
		InkUI.para(b, InkUI.font("arch"), 15, Vector2(8, 30), "Nothing in the backpack yet. Robots drop gear and guns when they go down: walk up to a glowing drop and press E.", BAG_RECT.size.x - 16.0, InkUI.FK_TXT2, 2)
	bag_h = y + bag_scroll


# ------------------------------------------------------------------ skills

const SKILL_ICONS := {"mag": "mag", "drop": "acid", "pierce": "recoil", "bolt": "shock", "gauge": "rate", "acid": "acid", "ricochet": "chev", "heart": "hp",
	"boom": "star", "dart": "recoil", "surge": "shock", "run": "chev", "water": "acid", "cloak": "shield", "armor": "armor", "reload": "reload", "helper": "dmg",
	"torpedo": "recoil", "burst": "star", "endgame": "star"}


func _skill_state(id: String) -> String:
	var s: Dictionary = InkSkills.def(id)
	var r: int = InkSkills.rank(profile.skills(), id)
	if r >= int(s["max"]):
		return "max"
	if r > 0:
		return "part"
	var cb: Dictionary = InkSkills.can_buy(profile.skills(), profile.gained(), id)
	if not InkSkills.tier_unlocked(profile.skills(), int(s["tier"])) or str(cb.get("reason", "")) == "exclusive":
		return "locked"
	return "open"


func _p_skills(c: Control) -> void:
	var x1: float = 104.0
	var x2: float = 620.0
	var x3: float = 1356.0
	var y0: float = 108.0
	var sk: Dictionary = profile.skills()
	var gained: int = profile.gained()
	var skill_list: Array = InkData.skills()
	# ---- tree (centre)
	var tr := Rect2(x2, y0, 700.0, 910.0)
	InkUI.frame(c, tr, "cyan", 30.0, 10.0, 3.0, 8.0, 2.0)
	var cx: float = tr.get_center().x + 20.0
	var top: float = tr.position.y + 40.0
	var pitch: float = (tr.size.y - 130.0) / 7.0
	var positions: Dictionary = {}
	for tier in range(7, 0, -1):
		var row: int = 7 - tier
		var cy: float = top + (row + 0.5) * pitch
		var members: Array = skill_list.filter(func(s: Dictionary) -> bool: return int(s["tier"]) == tier)
		for s: Dictionary in members:
			var col: int = int(s["col"])
			var n: int = members.size()
			var xs: float = cx + (float(col) - (n - 1) * 0.5) * 180.0
			positions[s["id"]] = Vector2(xs, cy)
	# branches
	for s: Dictionary in skill_list:
		var tier2: int = int(s["tier"])
		if tier2 <= 1:
			continue
		var p0: Vector2 = positions[s["id"]]
		var best: Vector2 = Vector2.ZERO
		var bd: float = 1e9
		var below: Array = skill_list.filter(func(o: Dictionary) -> bool: return int(o["tier"]) == tier2 - 1)
		for o: Dictionary in below:
			var d: float = absf((positions[o["id"]] as Vector2).x - p0.x)
			if d < bd:
				bd = d
				best = positions[o["id"]]
		var lit: bool = InkSkills.tier_unlocked(sk, tier2)
		var own: bool = InkSkills.rank(sk, str(s["id"])) > 0
		c.draw_line(p0, best, InkUI.FK_INK, 11.0)
		c.draw_line(p0, best, InkUI.FK_YEL if own else (InkUI.FK_CYAN if lit else Color(0.267, 0.333, 0.486)), 5.0)
	# tier labels and gates (left of the tree)
	for tier3 in range(1, 8):
		var row3: int = 7 - tier3
		var ty: float = top + (row3 + 0.5) * pitch
		var info: Dictionary = InkSkills.tier_info(tier3)
		var open_t: bool = InkSkills.tier_unlocked(sk, tier3)
		_t(c, str(info["name"]).to_upper(), 20, Vector2(tr.position.x + 38, ty - 4), InkUI.FK_CYAN if open_t else Color(0.55, 0.62, 0.75), 0, 3)
		if not open_t:
			var need: int = int(info["gate"]) - InkSkills.spent_above(sk, tier3)
			InkUI.glyph(c, "lock", Vector2(tr.position.x + 46, ty + 20), 20.0, Color(0.7, 0.75, 0.88))
			_t(c, "%d PT%s" % [need, "" if need == 1 else "S"], 17, Vector2(tr.position.x + 64, ty + 26), Color(0.7, 0.75, 0.88), 0, 3)
		elif tier3 == 7:
			_t(c, "CAPSTONE", 15, Vector2(tr.position.x + 38, ty + 22), InkUI.FK_ORANGE, 0, 3)
	# nodes
	for s: Dictionary in skill_list:
		var id: String = str(s["id"])
		var st: String = _skill_state(id)
		var pos: Vector2 = positions[id]
		var cap: bool = bool(s.get("kind") == "capstone")
		var sz: float = 90.0 if cap else 78.0
		var r := Rect2(pos - Vector2(sz, sz) * 0.5, Vector2(sz, sz))
		var selected: bool = skill_sel == id
		var ring: String = {"locked": "grey", "open": "cyan", "part": "orange", "max": "green"}[st]
		if selected:
			ring = "yel"
		elif hover == "skill:" + id:
			ring = "white"
		var buyable: bool = bool(InkSkills.can_buy(sk, gained, id)["ok"])
		InkUI.frame(c, r.grow(2.0 if selected else 0.0), ring, 14.0, 5.0, 3.0, 5.0, 2.0, Color(0, 0, 0, 0), 1 if st == "locked" else 0)
		var gcol: Color = Color(0.6, 0.66, 0.78) if st == "locked" else (InkUI.FK_TXT if st != "max" else Color(0.85, 1.0, 0.8))
		var ic: String = str(SKILL_ICONS.get(str(s["icon"]), "dmg"))
		InkUI.glyph(c, ic, pos + Vector2(1.5, 2.5), sz * 0.5, InkUI.FK_INK)
		InkUI.glyph(c, ic, pos, sz * 0.46, gcol)
		var rk: int = InkSkills.rank(sk, id)
		var br := Rect2(r.end.x - 34, r.end.y - 14, 44, 24)
		c.draw_rect(br.grow(2.5), InkUI.FK_INK)
		c.draw_rect(br, InkUI.FK_YEL if rk >= int(s["max"]) else Color(0.063, 0.125, 0.243))
		_t(c, "%d/%d" % [rk, int(s["max"])], 17, Vector2(br.get_center().x, br.get_center().y + 6), InkUI.FK_INK if rk >= int(s["max"]) else InkUI.FK_TXT, 2, 0)
		if buyable:
			var pl: float = 0.65 + 0.35 * sin(Time.get_ticks_msec() * 0.006)
			c.draw_circle(r.position + Vector2(sz - 6, 6), 14.0, InkUI.FK_INK)
			c.draw_circle(r.position + Vector2(sz - 6, 6), 11.0, Color(InkUI.FK_YEL, pl))
			_t(c, "+", 20, Vector2(r.position.x + sz - 6, r.position.y + 13), InkUI.FK_INK, 2, 0)
		_rg(r, "skill:" + id)
	var spent: int = InkSkills.spent(sk)
	_t(c, "SKILL TREE", 24, Vector2(tr.position.x + 40, tr.end.y - 34), InkUI.FK_TXT, 0, 4)
	_t(c, "%d / %d" % [spent, InkSkills.total_points()], 24, Vector2(tr.end.x - 40, tr.end.y - 34), InkUI.FK_CYAN, 1, 4)
	# ---- detail card (left)
	var s2: Dictionary = InkSkills.def(skill_sel)
	var dr := Rect2(x1, y0 + 4.0, 480.0, 560.0)
	InkUI.frame(c, dr, "yel", 22.0, 7.0, 3.0, 7.0, 2.0)
	var st2: String = _skill_state(skill_sel)
	var ir := Rect2(dr.position.x + 28, dr.position.y + 28, 82, 82)
	InkUI.frame(c, ir, {"locked": "grey", "open": "cyan", "part": "orange", "max": "green"}[st2], 14.0, 5.0, 3.0, 5.0, 2.0, Color(0, 0, 0, 0), 1 if st2 == "locked" else 0)
	InkUI.glyph(c, str(SKILL_ICONS.get(str(s2["icon"]), "dmg")), ir.get_center(), 44.0, InkUI.FK_TXT)
	var rk2: int = InkSkills.rank(sk, skill_sel)
	_t(c, str(s2["name"]).to_upper(), 36, Vector2(ir.end.x + 18, ir.position.y + 40))
	var kind: String = "Capstone" if s2["kind"] == "capstone" else ("Ability" if s2["kind"] == "special" else "Skill")
	_t(c, "%s · tier %d" % [kind, int(s2["tier"])], 17, Vector2(ir.end.x + 18, ir.position.y + 68), InkUI.FK_TXT2, 0, 3)
	_t(c, "%d/%d" % [rk2, int(s2["max"])], 26, Vector2(dr.end.x - 30, ir.position.y + 36), InkUI.FK_YEL, 1, 4)
	var ty2: float = ir.end.y + 24.0
	ty2 += InkUI.para(c, InkUI.font("ranch"), 20, Vector2(dr.position.x + 30, ty2 + 14), str(s2["text"]), dr.size.x - 60.0, InkUI.FK_TXT, 3) + 22.0
	var rt: Dictionary = InkSkills.rank_text(skill_sel, rk2)
	_t(c, "NOW", 17, Vector2(dr.position.x + 30, ty2 + 14), InkUI.FK_TXT2, 0, 3)
	_t(c, str(rt["now"]), 19, Vector2(dr.position.x + 96, ty2 + 14), InkUI.FK_TXT, 0, 3)
	ty2 += 30.0
	if rt["next"] != null:
		_t(c, "NEXT", 17, Vector2(dr.position.x + 30, ty2 + 14), InkUI.FK_YEL, 0, 3)
		_t(c, str(rt["next"]), 19, Vector2(dr.position.x + 96, ty2 + 14), InkUI.FK_YEL, 0, 3)
		ty2 += 30.0
	else:
		_t(c, "MAXED", 19, Vector2(dr.position.x + 30, ty2 + 14), InkUI.FK_GREEN, 0, 3)
		ty2 += 30.0
	if s2["kind"] == "rank" and (s2["ranks"] as Array).size() > 1:
		var ranks: Array = s2["ranks"]
		var bw: float = (dr.size.x - 60.0 - 8.0 * (ranks.size() - 1)) / ranks.size()
		for i in ranks.size():
			var rr := Rect2(dr.position.x + 30 + i * (bw + 8.0), ty2 + 4, bw, 36)
			var on: bool = i < rk2
			c.draw_rect(rr, InkUI.FK_ORANGE if on else Color(0.024, 0.055, 0.15, 0.5))
			c.draw_rect(rr, InkUI.FK_INK if on else (InkUI.FK_YEL if i == rk2 else Color(0.435, 0.918, 1.0, 0.25)), false, 2.5)
			_t(c, "+%s%s" % [InkData.js_str(float(ranks[i])), str(s2["unit"])], 20, Vector2(rr.get_center().x, rr.get_center().y + 7), InkUI.FK_INK if on else (InkUI.FK_YEL if i == rk2 else InkUI.FK_TXT2), 2, 0 if on else 3)
		ty2 += 52.0
	var cb: Dictionary = InkSkills.can_buy(sk, gained, skill_sel)
	var why: String = ""
	match str(cb.get("reason", "")):
		"tier":
			why = "Spend %d more point%s in the rows below" % [int(cb["need"]), "" if int(cb["need"]) == 1 else "s"]
		"exclusive":
			why = "Excluded by " + str(InkSkills.def(str(cb["owner"]))["name"])
		"points":
			why = "No skill points left"
	if why != "":
		var wr := Rect2(dr.position.x + 30, ty2 + 4, dr.size.x - 60.0, 38)
		c.draw_rect(wr, Color(0.47, 0.08, 0.094, 0.4))
		c.draw_rect(wr, Color(1, 0.29, 0.24, 0.5), false, 2.0)
		InkUI.glyph(c, "lock", Vector2(wr.position.x + 20, wr.get_center().y), 20.0, InkUI.FK_RED)
		_t(c, why, 17, Vector2(wr.position.x + 40, wr.get_center().y + 6), Color(1.0, 0.71, 0.66), 0, 3)
	var buy_ok: bool = bool(cb["ok"])
	_button(c, Rect2(dr.position.x + 30, dr.end.y - 84, dr.size.x - 60.0, 56), "LEARN  ·  1 POINT" if rk2 == 0 else "UPGRADE  ·  1 POINT", "buy", true, buy_ok)
	# ---- plate: level, points, respec
	var pl_r := Rect2(x1, dr.end.y + 18.0, 480.0, 316.0)
	InkUI.frame(c, pl_r, "cyan", 18.0, 6.0, 3.0, 6.0, 2.0)
	_hex_badge(c, Vector2(pl_r.position.x + 62, pl_r.position.y + 64), 56.0, 62.0, InkUI.FK_YEL, "LV", str(profile.level()))
	_t(c, InkSkills.rank_title(float(profile.level())).to_upper(), 30, Vector2(pl_r.position.x + 108, pl_r.position.y + 76))
	var pr := Rect2(pl_r.position.x + 28, pl_r.position.y + 122, pl_r.size.x - 56.0, 62)
	c.draw_rect(pr, Color(0.024, 0.055, 0.15, 0.55))
	c.draw_rect(pr.grow(-1.5), InkUI.FK_CYAN_D, false, 2.5)
	_t(c, "SKILL POINTS", 28, Vector2(pr.position.x + 16, pr.get_center().y + 10), InkUI.FK_TXT, 0, 4)
	var has: bool = profile.points() > 0
	var nb := Rect2(pr.end.x - 70, pr.position.y + 6, 62, 50)
	c.draw_rect(nb, InkUI.FK_YEL if has else Color(0.047, 0.102, 0.227))
	_t(c, str(profile.points()), 38, Vector2(nb.get_center().x, nb.get_center().y + 14), InkUI.FK_INK if has else InkUI.FK_TXT2, 2, 0)
	var cost: float = InkSkills.respec_cost(gained)
	var can_rs: bool = InkSkills.spent(sk) > 0
	_button(c, Rect2(pl_r.position.x + 28, pl_r.position.y + 204, pl_r.size.x - 56.0, 58), "CONFIRM RESET" if confirm_respec else "RESPEC", "respec", false, can_rs, true)
	InkUI.gem_icon(c, Vector2(pl_r.end.x - 80, pl_r.position.y + 293), 20.0)
	_t(c, "Respec costs %d gems" % int(cost), 18, Vector2(pl_r.end.x - 98, pl_r.position.y + 299), InkUI.FK_TXT2, 1, 3)
	# ---- active skills (right)
	var ar := Rect2(x3, y0, 460.0, 910.0)
	_panel(c, ar, "ACTIVE", "", "cyan")
	var ay: float = ar.position.y + 84.0
	var count: int = 0
	for s3: Dictionary in skill_list:
		var rk3: int = InkSkills.rank(sk, str(s3["id"]))
		if rk3 <= 0:
			continue
		count += 1
		var ir2 := Rect2(ar.position.x + 27, ay, 54, 54)
		InkUI.frame(c, ir2, "orange", 9.0, 3.0, 2.5, 3.0, 2.0)
		InkUI.glyph(c, str(SKILL_ICONS.get(str(s3["icon"]), "dmg")), ir2.get_center(), 28.0, InkUI.FK_TXT)
		_t(c, str(s3["name"]).to_upper(), 24, Vector2(ir2.end.x + 16, ay + 24), InkUI.FK_TXT, 0, 3)
		var txt: String = str(InkSkills.rank_text(str(s3["id"]), rk3)["now"])
		_t(c, txt, 16, Vector2(ir2.end.x + 16, ay + 48), InkUI.FK_TXT2, 0, 3)
		_rg(ir2, "skill:" + str(s3["id"]))
		ay += 68.0
		if ay > ar.end.y - 60.0:
			break
	if count == 0:
		InkUI.para(c, InkUI.font("arch"), 15, Vector2(ar.position.x + 27, ay + 18), "No skills yet. Pick one in the tree and spend a point. You earn a point every level.", ar.size.x - 54.0, InkUI.FK_TXT2, 2)


# ------------------------------------------------------------------ character

func _fmt_time(secs: float) -> String:
	return "%d:%02d:%02d" % [int(secs) / 3600, (int(secs) / 60) % 60, int(secs) % 60]


func _bar(c: CanvasItem, r: Rect2, frac: float, col: Color) -> void:
	c.draw_rect(r.grow(3), InkUI.FK_INK)
	c.draw_rect(r, Color(0.024, 0.055, 0.15, 0.8))
	c.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(frac, 0.0, 1.0), r.size.y)), col)
	c.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(frac, 0.0, 1.0), 4)), col.lightened(0.4))


func _p_character(c: Control) -> void:
	var y0: float = 108.0
	var lvl: int = profile.level()
	var pg: Dictionary = profile.progress()
	var sk: Dictionary = profile.skills()
	var st: Dictionary = profile.slot["stats"]
	# identity
	var ir := Rect2(104.0, y0, 520.0, 910.0)
	InkUI.frame(c, ir, "yel", 26.0, 8.0, 3.0, 8.0, 2.0)
	_hex_badge(c, Vector2(ir.get_center().x, ir.position.y + 120), 120.0, 132.0, InkUI.FK_YEL, "LV", str(lvl))
	_t(c, InkSkills.rank_title(float(lvl)).to_upper(), 44, Vector2(ir.get_center().x, ir.position.y + 262), InkUI.FK_TXT, 2, 5)
	_t(c, "PLAYER LEVEL %d OF %d" % [lvl, InkData.player_level_cap()], 18, Vector2(ir.get_center().x, ir.position.y + 292), InkUI.FK_TXT2, 2, 3)
	var span: float = float(pg["span"])
	var bx: float = ir.position.x + 40.0
	var bw: float = ir.size.x - 80.0 - 120.0
	_t(c, "XP", 22, Vector2(bx, ir.position.y + 352), InkUI.FK_TXT, 0, 3)
	_bar(c, Rect2(bx + 70, ir.position.y + 336, bw - 70.0, 14), 1.0 if span <= 0.0 else float(pg["into"]) / span, InkUI.FK_ORANGE)
	_t(c, "MAX" if span <= 0.0 else "%d / %d" % [int(float(pg["into"])), int(span)], 20, Vector2(ir.end.x - 40, ir.position.y + 352), InkUI.FK_TXT, 1, 3)
	_t(c, "POINTS", 22, Vector2(bx, ir.position.y + 392), InkUI.FK_TXT, 0, 3)
	var earned: int = InkSkills.earned(profile.gained())
	_bar(c, Rect2(bx + 70, ir.position.y + 376, bw - 70.0, 14), float(earned) / float(maxi(1, InkSkills.total_points())), InkUI.FK_CYAN)
	_t(c, "%d / %d" % [earned, InkSkills.total_points()], 20, Vector2(ir.end.x - 40, ir.position.y + 392), InkUI.FK_TXT, 1, 3)
	if span > 0.0:
		_t(c, "%d XP to LV %d" % [int(ceil(span - float(pg["into"]))), lvl + 1], 24, Vector2(ir.get_center().x, ir.position.y + 450), InkUI.FK_YEL, 2, 4)
	else:
		_t(c, "MAX LEVEL REACHED", 24, Vector2(ir.get_center().x, ir.position.y + 450), InkUI.FK_YEL, 2, 4)
	var px: float = ir.position.x + 36.0
	var py: float = ir.position.y + 500.0
	_cat(c, "SKILLS", Rect2(px, py, ir.size.x - 72.0, 28.0))
	py += 52.0
	var any: bool = false
	for s: Dictionary in InkData.skills():
		if InkSkills.rank(sk, str(s["id"])) > 0:
			any = true
			var w: float = InkUI.text_w(InkUI.font("ranch"), 18, str(s["name"]).to_upper()) + 24.0
			if px + w > ir.end.x - 36.0:
				px = ir.position.x + 36.0
				py += 40.0
			var cr := Rect2(px, py - 22, w, 30)
			c.draw_rect(cr.grow(2), InkUI.FK_INK)
			c.draw_rect(cr, Color(0.063, 0.125, 0.243))
			c.draw_rect(cr, InkUI.FK_ORANGE, false, 2.0)
			_t(c, str(s["name"]).to_upper(), 18, Vector2(cr.get_center().x, cr.get_center().y + 6), InkUI.FK_TXT, 2, 3)
			px += w + 10.0
	if not any:
		_t(c, "NONE LEARNED YET", 18, Vector2(ir.get_center().x, py), InkUI.FK_TXT2, 2, 3)
	# stats
	var mr := Rect2(660.0, y0, 600.0, 910.0)
	_panel(c, mr, "COMBAT STATS", "", "cyan", "dmg")
	var rows: Array = [
		["Robots crushed", str(int(st.get("kills", 0)))],
		["Deaths", str(int(st.get("deaths", 0)))],
		["Time in the field", _fmt_time(float(st.get("time", 0)))],
		["Gems", str(profile.gems())],
		["Total XP", str(profile.xp())],
		["Skill points spent", "%d / %d" % [InkSkills.spent(sk), InkSkills.total_points()]],
		["Guns owned", str(profile.arsenal().size())],
		["Weapon slots", "%d / 3" % profile.loadout_max()],
		["Loot found", str(int(float(profile.gear().get("found", 0))))],
		["Backpack", "%d / %d" % [(profile.gear()["inv"] as Array).size(), profile.bag_cap()]],
	]
	var ry: float = mr.position.y + 100.0
	var fx: Dictionary = profile.skill_fx()
	rows.append(["Damage bonus", "+%d%%" % int(round((float(fx["dmgMul"]) - 1.0) * 100.0))])
	rows.append(["Max health", "%d" % int(player.max_hp)])
	for r: Array in rows:
		_t(c, str(r[0]).to_upper(), 24, Vector2(mr.position.x + 40, ry + 24), InkUI.FK_TXT, 0, 3)
		_t(c, str(r[1]), 30, Vector2(mr.end.x - 40, ry + 26), InkUI.FK_CYAN, 1, 4)
		c.draw_line(Vector2(mr.position.x + 40, ry + 42), Vector2(mr.end.x - 40, ry + 42), Color(0.435, 0.918, 1.0, 0.14), 2.0)
		ry += 58.0
	# record
	var rr := Rect2(1296.0, y0, 520.0, 910.0)
	_panel(c, rr, "RECORD", "", "cyan")
	var yy: float = rr.position.y + 96.0
	_cat(c, "LOADOUT", Rect2(rr.position.x + 30, yy, rr.size.x - 60.0, 28.0))
	yy += 44.0
	for i in profile.loadout().size():
		var gid: String = str(profile.loadout()[i])
		var tc: Color = InkUI.tier_color(profile.tier_of(gid))
		InkUI.gun_icon(c, str(InkData.weapons()[gid]["cls"]), Rect2(rr.position.x + 32, yy - 14, 62, 30), tc, true)
		_t(c, str(InkData.weapons()[gid]["name"]).to_upper(), 22, Vector2(rr.position.x + 112, yy + 8), InkUI.FK_TXT, 0, 3)
		_t(c, "%s · LV %d" % [InkUI.tier_name(profile.tier_of(gid)), int(profile.gun_level(gid))], 18, Vector2(rr.end.x - 32, yy + 8), tc, 1, 3)
		yy += 48.0
	yy += 14.0
	_cat(c, "GEAR", Rect2(rr.position.x + 30, yy, rr.size.x - 60.0, 28.0))
	yy += 44.0
	for sl: String in ["shield", "armor"]:
		var wi: Variant = profile.worn(sl)
		var label: String = "SHIELD" if sl == "shield" else "VEST"
		_t(c, label, 20, Vector2(rr.position.x + 32, yy + 8), InkUI.FK_TXT2, 0, 3)
		if wi != null:
			_t(c, str((wi as Dictionary)["name"]).to_upper(), 22, Vector2(rr.end.x - 32, yy + 8), InkUI.rarity_color(str((wi as Dictionary)["rarity"])), 1, 3)
		else:
			_t(c, "NONE", 22, Vector2(rr.end.x - 32, yy + 8), InkUI.FK_TXT2, 1, 3)
		yy += 44.0
	yy += 14.0
	_cat(c, "SAVE", Rect2(rr.position.x + 30, yy, rr.size.x - 60.0, 28.0))
	yy += 44.0
	_t(c, "Progress is saved on pickups, level-ups and when you close the kit.", 16, Vector2(rr.position.x + 32, yy + 8), InkUI.FK_TXT2, 0, 3)
