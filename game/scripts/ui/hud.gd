class_name InkHud
extends CanvasLayer
## Inkbolt's in-play HUD ("F · Spectre", ui/hudf.css) rebuilt with Godot draw calls on a 1920 x 1080 canvas
## (the project stretches canvas_items, so it scales to any window):
##   bottom left   orange level hex, shield / health bars with the trailing damage chip, XP line, ability diamonds (V melee, G grenades, B BOLT)
##   bottom right  weapon diamonds (slots 1-3, slot 3 locked until LV 10), weapon name, big magazine count, reserve, magazine strip
##   top           ALARM pips (cap, relay-down state) and the zone / timer line; top left gems; top right objective, loot card, kill feed
##   centre        crosshair, hit markers, reload bar, R / E prompts, pickup ticker, damage direction arcs, banners and toasts
## Inkshot additions (alarm, BOLT, objective panel, toasts) use the same slanted bars, ink outlines and white-on-glass type.
##
## API for the level:  bind(player, alarm, bolt, loot)  set_objective(lines)  set_zone(text)  set_timer(secs)
##   toast(text, secs)  banner(title, sub, secs, style)  ticker(text, kind)  kill_feed(cls, name, gems)  xp_gain(n)  hit_marker(kind)
## The HUD reads player / weapons / alarm / bolt / loot every frame by itself.

const W := 1920.0
const H := 1080.0

var player: CharacterBody3D
var alarm: Node
var bolt: Node
var loot: LootManager
var cv: Control

# level-driven text
var obj_lines: Array = []
var zone_text := ""
var timer_secs := -1.0
var toast_text := ""
var toast_t := 0.0
var banner_title := ""
var banner_sub := ""
var banner_style := ""
var banner_t := 0.0
var tickers: Array = []
var feed: Array = []
# animation state
var hp_disp := 100.0
var hp_chip := 100.0
var chip_hold := 0.0
var hurt_t := 0.0
var shield_hit_t := 0.0
var arcs: Array = []
var hit_t := 0.0
var hit_kind := ""
var xp_disp := 0.0
var xp_gain_t := 0.0
var xp_gain_n := 0
var gem_pulse := 0.0
var clock := 0.0
var _last_hp := -1.0
var _flash_tex: GradientTexture2D
var _low_tex: GradientTexture2D


class HudCanvas extends Control:
	var hud: InkHud

	func _draw() -> void:
		if hud:
			hud._paint(self)


func _ready() -> void:
	layer = 10
	cv = HudCanvas.new()
	(cv as HudCanvas).hud = self
	cv.set_anchors_preset(Control.PRESET_FULL_RECT)
	cv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(cv)
	_flash_tex = _vignette([[0.46, Color(0.67, 0.055, 0.094, 0.0)], [0.76, Color(0.67, 0.055, 0.094, 0.38)], [1.0, Color(0.235, 0.024, 0.055, 0.7)]])
	_low_tex = _vignette([[0.55, Color(0.47, 0.04, 0.08, 0.0)], [1.0, Color(0.47, 0.04, 0.08, 0.3)]])


func _vignette(stops: Array) -> GradientTexture2D:
	var g := Gradient.new()
	var offs := PackedFloat32Array()
	var cols := PackedColorArray()
	for s: Array in stops:
		offs.append(float(s[0]))
		cols.append(s[1])
	g.offsets = offs
	g.colors = cols
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 128
	t.height = 128
	return t


# ------------------------------------------------------------------ API

func bind(p: CharacterBody3D, a: Node, b: Node, l: LootManager) -> void:
	player = p
	alarm = a
	bolt = b
	loot = l
	hp_disp = p.hp
	hp_chip = p.hp
	_last_hp = p.hp
	p.damaged.connect(_on_damaged)
	p.weapons.hit_landed.connect(_on_hit)
	if loot:
		xp_disp = float(loot.profile.progress()["into"])


func set_objective(lines: Array) -> void:
	obj_lines = lines


func set_zone(text: String) -> void:
	zone_text = text


func set_timer(secs: float) -> void:
	timer_secs = secs


## Multi-line text: the first line is the title, the rest the sub line.
func toast(text: String, secs: float = 3.5) -> void:
	var parts: PackedStringArray = text.split("\n")
	banner_title = parts[0]
	banner_sub = " · ".join(parts.slice(1)) if parts.size() > 1 else ""
	banner_style = ""
	banner_t = secs
	toast_text = text
	toast_t = secs


func banner(title: String, sub: String = "", secs: float = 3.0, style: String = "yl") -> void:
	banner_title = title
	banner_sub = sub
	banner_style = style
	banner_t = secs


## Pickup ticker line right of the crosshair. kind: "item" (green), "ammo" (cyan), "gear" (orange).
func ticker(text: String, kind: String = "item") -> void:
	tickers.append({"text": text, "kind": kind, "t": 3.2})
	if tickers.size() > 5:
		tickers.pop_front()


func kill_feed(cls_name: String, enemy_name: String, gems: int = 0) -> void:
	feed.append({"cls": cls_name, "name": enemy_name, "gems": gems, "t": 5.0})
	if feed.size() > 4:
		feed.pop_front()


func xp_gain(n: int) -> void:
	xp_gain_n += n
	xp_gain_t = 1.4


func hit_marker(kind: String = "hit") -> void:
	if kind == "kill" or hit_kind != "kill" or hit_t <= 0.0:
		hit_kind = kind
		hit_t = 0.32 if kind == "kill" else 0.14


func gems_changed() -> void:
	gem_pulse = 0.2


# ------------------------------------------------------------------ events

func _on_damaged(amount: float, from: Node) -> void:
	if amount > 0.0:
		hurt_t = 0.5
		chip_hold = 0.4
	else:
		shield_hit_t = 0.35
	if from is Node3D and player:
		var d: Vector3 = (from as Node3D).global_position - player.global_position
		var fwd: Vector3 = -player.cam.global_transform.basis.z
		var right: Vector3 = player.cam.global_transform.basis.x
		fwd.y = 0.0
		right.y = 0.0
		d.y = 0.0
		if d.length() > 0.5 and fwd.length() > 0.01:
			var ang: float = atan2(d.dot(right.normalized()), d.dot(fwd.normalized()))
			arcs.append({"ang": ang, "t": 0.8})
			if arcs.size() > 4:
				arcs.pop_front()


func _on_hit(hit: Dictionary) -> void:
	hit_marker("core" if str(hit.get("part", "body")) == "core" else "hit")


func _process(dt: float) -> void:
	clock += dt
	hurt_t = maxf(0.0, hurt_t - dt)
	shield_hit_t = maxf(0.0, shield_hit_t - dt)
	hit_t = maxf(0.0, hit_t - dt)
	gem_pulse = maxf(0.0, gem_pulse - dt)
	xp_gain_t = maxf(0.0, xp_gain_t - dt)
	if xp_gain_t <= 0.0:
		xp_gain_n = 0
	banner_t = maxf(0.0, banner_t - dt)
	toast_t = maxf(0.0, toast_t - dt)
	for t: Dictionary in tickers:
		t["t"] = float(t["t"]) - dt
	tickers = tickers.filter(func(t: Dictionary) -> bool: return float(t["t"]) > -0.3)
	for f: Dictionary in feed:
		f["t"] = float(f["t"]) - dt
	feed = feed.filter(func(f: Dictionary) -> bool: return float(f["t"]) > -0.3)
	for a: Dictionary in arcs:
		a["t"] = float(a["t"]) - dt
	arcs = arcs.filter(func(a: Dictionary) -> bool: return float(a["t"]) > 0.0)
	if player:
		# health follows at once, the red chip trails behind after a short hold
		hp_disp = player.hp
		if hp_chip < hp_disp:
			hp_chip = hp_disp
		chip_hold = maxf(0.0, chip_hold - dt)
		if chip_hold <= 0.0 and hp_chip > hp_disp:
			hp_chip = maxf(hp_disp, hp_chip - 90.0 * dt)
		if loot:
			var pg: Dictionary = loot.profile.progress()
			var target: float = float(pg["into"])
			xp_disp = lerpf(xp_disp, target, minf(1.0, dt * 6.0)) if absf(target - xp_disp) < float(pg["span"]) * 0.9 else target
	cv.queue_redraw()


# ------------------------------------------------------------------ painting

func _paint(c: Control) -> void:
	if player == null:
		return
	_p_edges(c)
	_p_arcs(c)
	_p_top(c)
	_p_topleft(c)
	_p_topright(c)
	_p_crosshair(c)
	_p_callouts(c)
	_p_ticker(c)
	_p_bottom_left(c)
	_p_bottom_right(c)
	_p_banner(c)


func _p_edges(c: Control) -> void:
	var full := Rect2(0, 0, W, H)
	var low: bool = player.hp / maxf(1.0, player.max_hp) < 0.3 and player.hp > 0.0
	if low:
		var pulse: float = 0.55 + 0.3 * sin(clock * 2.6)
		c.draw_texture_rect(_low_tex, full, false, Color(1, 1, 1, pulse + 0.2))
	if hurt_t > 0.0:
		c.draw_texture_rect(_flash_tex, full, false, Color(1, 1, 1, clampf(hurt_t / 0.5, 0.0, 1.0)))
	if shield_hit_t > 0.0:
		c.draw_texture_rect(_flash_tex, full, false, Color(0.4, 0.75, 1.0, shield_hit_t / 0.35 * 0.8))


func _p_arcs(c: Control) -> void:
	var ctr := Vector2(W * 0.5, H * 0.5)
	for a: Dictionary in arcs:
		var al: float = clampf(float(a["t"]) / 0.4, 0.0, 1.0)
		var base: float = -PI * 0.5 + float(a["ang"])
		c.draw_arc(ctr, 190.0, base - 0.42, base + 0.42, 20, Color(InkUI.INK, al), 13.0, true)
		c.draw_arc(ctr, 190.0, base - 0.4, base + 0.4, 20, Color(InkUI.RH, al), 7.0, true)
		var tip: Vector2 = ctr + Vector2(cos(base), sin(base)) * 204.0
		var dir := Vector2(cos(base), sin(base))
		var nrm := Vector2(-dir.y, dir.x)
		c.draw_colored_polygon(PackedVector2Array([tip + nrm * 10.0 - dir * 10.0, tip + dir * 10.0, tip - nrm * 10.0 - dir * 10.0]), Color(InkUI.RH, al))


func _p_top(c: Control) -> void:
	var f: Font = InkUI.font("bc6", 2)
	var cx: float = W * 0.5
	# zone + timer line
	var left: String = zone_text.to_upper()
	var right: String = ""
	if timer_secs >= 0.0:
		right = "%d:%02d" % [int(timer_secs) / 60, int(timer_secs) % 60]
	if left != "":
		InkUI.text(c, f, 19, Vector2(cx - 18, 52), left, InkUI.DIM, 1, 2)
	if right != "":
		InkUI.text(c, InkUI.font("raj"), 24, Vector2(cx + 18, 52), right, InkUI.W, 0, 3)
	# ALARM: label + pips (28 x 4, skewed -30deg). Lit = level reached, orange = filling, hatched = capped off by the relay.
	if alarm == null:
		return
	var maxl: int = int(alarm.MAX_LEVEL)
	var cap: int = int(alarm.cap())
	var lvl: int = int(alarm.level)
	var meter: float = float(alarm.meter)
	var pw: float = 28.0
	var gap: float = 6.0
	var total: float = maxl * pw + (maxl - 1) * gap
	var x0: float = cx - total * 0.5
	var y0: float = 74.0
	var hot: bool = lvl > 0
	InkUI.text(c, f, 17, Vector2(x0 - 14, y0 + 7), "ALARM", InkUI.RD if hot else InkUI.DIM, 1, 2)
	InkUI.text(c, InkUI.font("raj"), 20, Vector2(x0 + total + 14, y0 + 8), "%d/%d" % [lvl, cap], InkUI.W, 0, 3)
	for i in maxl:
		var r := Rect2(x0 + i * (pw + gap), y0, pw, 4.0)
		var pts: PackedVector2Array = InkUI.slant_pts(r, 30.0)
		var shadow := PackedVector2Array()
		for p: Vector2 in pts:
			shadow.append(p + Vector2(1.5, 1.5))
		c.draw_colored_polygon(shadow, InkUI.INK)
		if i >= cap:   # the relay is down: these levels can no longer be reached
			c.draw_colored_polygon(pts, Color(0.96, 0.97, 0.98, 0.12))
			c.draw_line(pts[0] + Vector2(2, 2), pts[2] - Vector2(2, 2), Color(1, 1, 1, 0.35), 1.2)
		elif i < lvl:
			c.draw_colored_polygon(pts, InkUI.RD)
		else:
			c.draw_colored_polygon(pts, Color(0.96, 0.97, 0.98, 0.28))
			if i == lvl and meter > 0.0:
				InkUI.slant_fill(c, r, meter, InkUI.OR, 30.0)
	if cap < maxl:
		InkUI.text(c, f, 15, Vector2(cx, y0 + 30), "RELAY DOWN · ALARM CAPPED", InkUI.OR, 2, 2)


func _p_topleft(c: Control) -> void:
	if loot == null:
		return
	var p: Vector2 = Vector2(60.0, 66.0)
	var s: float = 1.0 + gem_pulse * 1.2
	InkUI.gem_icon(c, p + Vector2(10, -9), 20.0 * s)
	InkUI.text(c, InkUI.font("raj"), int(28 * s), p + Vector2(30, 1), str(loot.profile.gems()), InkUI.W, 0, 3)


func _p_topright(c: Control) -> void:
	var f: Font = InkUI.font("bc6", 1)
	var rx: float = W - 48.0
	var y: float = 40.0
	if obj_lines.size() > 0:
		var maxw: float = 300.0
		for l in obj_lines:
			maxw = maxf(maxw, InkUI.text_w(f, 21, str(l).to_upper()) + 70.0)
		maxw = minf(maxw, 720.0)
		var h: float = 38.0 + obj_lines.size() * 28.0
		var r := Rect2(rx - maxw, y, maxw, h)
		var pts := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
		c.draw_polygon(pts, PackedColorArray([Color(0.035, 0.047, 0.086, 0.0), Color(0.035, 0.047, 0.086, 0.76), Color(0.035, 0.047, 0.086, 0.76), Color(0.035, 0.047, 0.086, 0.0)]))
		c.draw_rect(Rect2(r.end.x - 3, r.position.y, 3, h), InkUI.OR)
		c.draw_rect(Rect2(r.end.x - 9, r.position.y, 6, h), Color(InkUI.OR, 0.16))
		var dc := Vector2(r.end.x - 22, y + 20)
		c.draw_colored_polygon(InkUI.diamond_pts(dc, 6.5), InkUI.INK)
		c.draw_colored_polygon(InkUI.diamond_pts(dc, 4.5), InkUI.OR)
		InkUI.text(c, f, 15, Vector2(dc.x - 14, y + 25), "OBJECTIVE", InkUI.DIM, 1, 2)
		var ly: float = y + 52.0
		for i in obj_lines.size():
			var s: String = str(obj_lines[i]).to_upper()
			var col: Color = InkUI.W if i == 0 else InkUI.DIM
			var sz: int = InkUI.fit_size(f, 21, s, maxw - 56.0)
			InkUI.text(c, f, sz, Vector2(r.end.x - 22, ly), s, col, 1, 2)
			ly += 28.0
		y += h + 14.0
	# loot card for the pickup in reach
	if loot != null and loot.peek != null and is_instance_valid(loot.peek):
		var m: Dictionary = loot.peek_card()
		if not m.is_empty():
			var cw: float = 380.0
			var ch: float = InkCard.draw(c, Vector2(rx - cw, y), cw, m, true)
			y += ch + 16.0
	# kill feed
	var rf: Font = InkUI.font("bc6", 1)
	for e: Dictionary in feed:
		var a: float = clampf(float(e["t"]) / 0.3 + 1.0, 0.0, 1.0)
		var nm: String = str(e["name"]).to_upper()
		var cls: String = str(e["cls"]).to_upper()
		var gm: String = "+%d" % int(e["gems"]) if int(e["gems"]) > 0 else ""
		var w2: float = InkUI.text_w(rf, 21, nm) + InkUI.text_w(rf, 18, cls) + (InkUI.text_w(InkUI.font("raj"), 21, gm) + 12.0 if gm != "" else 0.0) + 76.0
		var r2 := Rect2(rx - w2, y, w2, 28.0)
		c.draw_polygon(PackedVector2Array([r2.position, Vector2(r2.end.x, r2.position.y), r2.end, Vector2(r2.position.x, r2.end.y)]),
			PackedColorArray([Color(0.02, 0.03, 0.055, 0.0), Color(0.02, 0.03, 0.055, 0.76 * a), Color(0.02, 0.03, 0.055, 0.76 * a), Color(0.02, 0.03, 0.055, 0.0)]))
		var tx: float = rx - 10.0
		if gm != "":
			tx -= InkUI.text(c, InkUI.font("raj"), 21, Vector2(tx, y + 21), gm, Color(InkUI.OR, a), 1, 2) + 12.0
		tx -= InkUI.text(c, InkUI.font("bci7", 1), 21, Vector2(tx, y + 21), nm, Color(InkUI.W, a), 1, 2) + 12.0
		InkUI.text(c, rf, 18, Vector2(tx, y + 21), cls, Color(InkUI.DIM, a), 1, 2)
		y += 35.0


func _p_crosshair(c: Control) -> void:
	var ctr := Vector2(W * 0.5, H * 0.5)
	var w: Node = player.weapons
	var ads: float = float(w.ads)
	if player.piloting:
		ads = 0.0
	var gap: float = lerpf(10.0, 5.0, ads)
	var a: float = 1.0 - ads * 0.35
	var ink: Color = Color(InkUI.INK, a)
	var wh: Color = Color(InkUI.W, a)
	for t: Array in [[Vector2(-1, 0), 12.0, 2.0], [Vector2(1, 0), 12.0, 2.0], [Vector2(0, -1), 12.0, 2.0], [Vector2(0, 1), 12.0, 2.0]]:
		var d: Vector2 = t[0]
		var len: float = float(t[1])
		var a0: Vector2 = ctr + d * gap
		var a1: Vector2 = ctr + d * (gap + len)
		c.draw_line(a0 - d * 2.0, a1 + d * 2.0, ink, 6.0)
		c.draw_line(a0, a1, wh, 2.0)
	c.draw_rect(Rect2(ctr - Vector2(4, 4), Vector2(8, 8)), ink)
	c.draw_rect(Rect2(ctr - Vector2(2, 2), Vector2(4, 4)), wh)
	if hit_t > 0.0:
		var kill: bool = hit_kind == "kill"
		var col: Color = InkUI.OR if hit_kind == "core" else InkUI.RH
		var k: float = 1.0 + (1.0 - hit_t / 0.32) * 0.2 if kill else 1.0
		var r0: float = 12.0 * k
		var r1: float = (30.0 if kill else 22.0) * k
		for dv: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			var dn: Vector2 = dv.normalized()
			c.draw_line(ctr + dn * r0, ctr + dn * r1, InkUI.INK, 10.0 if kill else 8.0)
			c.draw_line(ctr + dn * r0, ctr + dn * r1, col, 5.5 if kill else 4.0)


func _key_box(c: Control, pos: Vector2, s: String, col: Color = InkUI.W, txt: Color = InkUI.INK) -> float:
	var f: Font = InkUI.font("bc7", 1)
	var w: float = maxf(24.0, InkUI.text_w(f, 15, s) + 12.0)
	c.draw_rect(Rect2(pos, Vector2(w, 22)), col)
	InkUI.text(c, f, 15, Vector2(pos.x + w * 0.5, pos.y + 17), s, txt, 2, 0)
	return w


func _p_callouts(c: Control) -> void:
	var cx: float = W * 0.5
	var y: float = H * 0.5 + 92.0
	var w: Node = player.weapons
	var d: Dictionary = w.def()
	var melee: bool = str(d.get("cls", "")) == "melee" or not w.override_def.is_empty()
	var f: Font = InkUI.font("bc6", 3)
	if not melee:
		var size: int = maxi(1, w.mag_size(d))
		var mag: int = w.mag()
		var res: int = w.reserve()
		var rl: float = float(w.reloading)
		if rl > 0.0:
			var total: float = maxf(0.1, float(d.get("reload", 1.5)) * float(w.reload_mul))
			var frac: float = clampf(1.0 - rl / total, 0.0, 1.0)
			var br := Rect2(cx - 110, y, 220, 12)
			var pts: PackedVector2Array = InkUI.slant_pts(br, 20.0)
			c.draw_colored_polygon(InkUI.slant_pts(br.grow(2.5), 20.0), InkUI.INK)
			c.draw_colored_polygon(pts, Color(0.02, 0.03, 0.055, 0.7))
			InkUI.slant_fill(c, br, frac, Color.WHITE, 20.0)
			InkUI.poly_outline(c, pts, InkUI.LN, 1.5)
			InkUI.text(c, InkUI.font("bci7", 1), 24, Vector2(cx, y + 42), "RELOADING", Color.WHITE, 2, 3)
			y += 62.0
		elif mag == 0 and res == 0:
			_prompt(c, Vector2(cx, y), "", "NO AMMO · SWAP WEAPON", InkUI.RD)
			y += 46.0
		elif mag == 0:
			_prompt(c, Vector2(cx, y), "R", "RELOAD", InkUI.RD)
			y += 46.0
		elif float(mag) / float(size) <= 0.25 and res != 0:
			_prompt(c, Vector2(cx, y), "R", "LOW AMMO", InkUI.OR)
			y += 46.0
	# pickup in reach: [E] TAKE + name in rarity colour
	if loot != null and loot.peek != null and is_instance_valid(loot.peek):
		var pk: LootPickup = loot.peek
		var col: Color = pk.col
		var title: String = pk.title().to_upper()
		var can: bool = loot.can_take
		var tw: float = InkUI.text_w(InkUI.font("bc6", 3), 24, ("PICK UP  " if can else "") + title)
		var total_w: float = (34.0 if can else 0.0) + tw + 4.0
		var x: float = cx - total_w * 0.5
		if can:
			_key_box(c, Vector2(x, y), "E")
			x += 36.0
		var tcol: Color = col if can else Color(col, 0.7)
		InkUI.text(c, f, 24, Vector2(x, y + 20), ("PICK UP  " if can else "") + title, tcol, 0, 3)
		c.draw_rect(Rect2(cx - total_w * 0.5, y + 28, total_w, 3), tcol)
		if not can:
			InkUI.text(c, InkUI.font("bc6", 2), 17, Vector2(cx, y + 54), "GET CLOSER", InkUI.DIM, 2, 2)


func _prompt(c: Control, at: Vector2, key: String, s: String, col: Color) -> void:
	var f: Font = InkUI.font("bc6", 3)
	var tw: float = InkUI.text_w(f, 24, s)
	var total: float = (36.0 if key != "" else 0.0) + tw
	var x: float = at.x - total * 0.5
	if key != "":
		_key_box(c, Vector2(x, at.y), key, col)
		x += 36.0
	InkUI.text(c, f, 24, Vector2(x, at.y + 20), s, col, 0, 3)
	c.draw_rect(Rect2(at.x - total * 0.5, at.y + 28, total, 3), col)


func _p_ticker(c: Control) -> void:
	var rx: float = W * 0.5 + 430.0
	var y: float = H * 0.5 - 40.0
	var f: Font = InkUI.font("bc6", 1)
	for t: Dictionary in tickers:
		var a: float = clampf(float(t["t"]) / 0.3, 0.0, 1.0)
		var s: String = str(t["text"]).to_upper()
		var w: float = InkUI.text_w(f, 20, s) + 70.0
		var r := Rect2(rx - w, y, w, 28.0)
		c.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]),
			PackedColorArray([Color(0.02, 0.03, 0.055, 0.0), Color(0.02, 0.03, 0.055, 0.72 * a), Color(0.02, 0.03, 0.055, 0.72 * a), Color(0.02, 0.03, 0.055, 0.0)]))
		var kc: Color = InkUI.GN
		match str(t["kind"]):
			"ammo":
				kc = InkUI.CY
			"gear":
				kc = InkUI.OR
		var ib := Rect2(r.position.x + 40, y + 7, 14, 14)
		var ip: PackedVector2Array = InkUI.slant_pts(ib, 14.0)
		var sh := PackedVector2Array()
		for p: Vector2 in ip:
			sh.append(p + Vector2(2, 2))
		c.draw_colored_polygon(sh, InkUI.INK)
		c.draw_colored_polygon(ip, Color(kc, a))
		InkUI.text(c, f, 20, Vector2(r.position.x + 62, y + 21), s, Color(InkUI.W, a), 0, 2)
		y += 33.0


# -- bottom left -----------------------------------------------------

func _bar_box(c: Control, r: Rect2, deg: float = 20.0) -> PackedVector2Array:
	c.draw_colored_polygon(InkUI.slant_pts(r.grow(2.5), deg), InkUI.INK)
	var pts: PackedVector2Array = InkUI.slant_pts(r, deg)
	c.draw_colored_polygon(pts, Color(0.02, 0.03, 0.055, 0.7))
	return pts


func _bar_ticks(c: Control, r: Rect2, step: float, deg: float = 20.0) -> void:
	var k: float = tan(deg_to_rad(deg)) * r.size.y * 0.5
	var x: float = r.position.x + step - 3.0
	while x < r.end.x - 4.0:
		c.draw_polygon(PackedVector2Array([Vector2(x + k, r.position.y), Vector2(x + 3 + k, r.position.y), Vector2(x + 3 - k, r.end.y), Vector2(x - k, r.end.y)]), PackedColorArray([InkUI.INK, InkUI.INK, InkUI.INK, InkUI.INK]))
		x += step


func _p_bottom_left(c: Control) -> void:
	var prof: InkProfile = loot.profile if loot else null
	var bottom: float = H - 46.0
	var lvl: int = prof.level() if prof else 1
	# level hex
	var hc := Vector2(60.0 + 50.0, bottom - 55.0)
	c.draw_colored_polygon(InkUI.hex_pts(hc, 104.0, 114.0), InkUI.INK)
	c.draw_colored_polygon(InkUI.hex_pts(hc, 100.0, 110.0), InkUI.OR)
	c.draw_colored_polygon(InkUI.hex_pts(hc, 92.0, 102.0), InkUI.INK)
	InkUI.text(c, InkUI.font("bc6", 2), 14, Vector2(hc.x, hc.y - 14), "LV", InkUI.W, 2, 0)
	InkUI.text(c, InkUI.font("raj"), 50, Vector2(hc.x, hc.y + 26), str(lvl), InkUI.W, 2, 0)
	# column: header, shield, health, xp
	var x0: float = 60.0 + 100.0 + 14.0
	var cw: float = 310.0
	var y_xp: float = bottom - 16.0
	var hp_r := Rect2(x0, y_xp - 5.0 - 32.0, cw, 32.0)
	var sh_r := Rect2(x0, hp_r.position.y - 5.0 - 24.0, cw, 24.0)
	var has_shield: bool = loot != null and loot.shield != null
	var top_y: float = (sh_r.position.y if has_shield else hp_r.position.y) - 5.0 - 22.0
	# header: rank title + skill points
	var f: Font = InkUI.font("bc6", 2)
	if prof:
		InkUI.text(c, f, 17, Vector2(x0 + 4, top_y + 17), InkSkills.rank_title(float(lvl)).to_upper(), InkUI.DIM, 0, 2)
		var pts: int = prof.points()
		if pts > 0:
			var s: String = "%d SKILL PT%s · TAB" % [pts, "" if pts == 1 else "S"]
			var w: float = InkUI.text_w(InkUI.font("bc6", 1), 14, s) + 14.0
			var pr := Rect2(x0 + cw - w, top_y + 1, w, 20)
			c.draw_rect(pr, InkUI.GL)
			c.draw_rect(pr, InkUI.W, false, 1.5)
			InkUI.text(c, InkUI.font("bc6", 1), 14, Vector2(pr.position.x + 7, top_y + 16), s, InkUI.W, 0, 2)
	# shield
	if has_shield:
		var st: Dictionary = loot.shield
		var pts_s: PackedVector2Array = _bar_box(c, sh_r)
		var fr: float = float(st["cur"]) / maxf(1.0, float(st["max"]))
		var scol: Color = InkUI.SHIELD
		if shield_hit_t > 0.0:
			scol = Color(0.6, 0.88, 1.0)
		InkUI.slant_fill(c, sh_r, fr, scol)
		if bool(st["charging"]):
			var sh_a: float = 0.25 + 0.2 * sin(clock * 10.0)
			InkUI.slant_fill(c, sh_r, fr, Color(1, 1, 1, sh_a))
		_bar_ticks(c, sh_r, 31.0)
		InkUI.poly_outline(c, pts_s, InkUI.LN if float(st["cur"]) > 0.0 else Color(InkUI.RD, 0.8), 1.5)
		InkUI.text(c, InkUI.font("raj"), 22, Vector2(sh_r.position.x + 12, sh_r.position.y + 20), str(int(ceil(float(st["cur"])))), InkUI.DIM if float(st["cur"]) <= 0.0 else InkUI.W, 0, 3)
	# health
	var pts_h: PackedVector2Array = _bar_box(c, hp_r)
	var mx: float = maxf(1.0, player.max_hp)
	var low: bool = player.hp / mx < 0.3
	var blink: float = 1.0 if not low else (0.35 if int(clock * 9.0) % 2 == 0 else 1.0)
	InkUI.slant_fill(c, hp_r, hp_chip / mx, Color(1.0, 0.827, 0.812) if hp_chip > hp_disp else Color(0, 0, 0, 0))
	InkUI.slant_fill(c, hp_r, hp_disp / mx, Color(1.0, 0.231, 0.188, blink) if low else InkUI.RD)
	_bar_ticks(c, hp_r, 31.0)
	InkUI.poly_outline(c, pts_h, InkUI.LN, 1.5)
	InkUI.text(c, InkUI.font("raj"), 30, Vector2(hp_r.position.x + 12, hp_r.position.y + 26), str(int(ceil(maxf(0.0, hp_disp)))), Color.WHITE, 0, 3)
	# xp line
	if prof:
		var pg: Dictionary = prof.progress()
		var span: float = float(pg["span"])
		var bw: float = cw - 128.0
		var br := Rect2(x0, y_xp + 5.0, bw, 4.0)
		c.draw_rect(br.grow(1.5), InkUI.INK)
		c.draw_rect(br, Color(0.957, 0.969, 0.984, 0.22))
		var frac: float = 1.0 if span <= 0.0 else clampf(xp_disp / span, 0.0, 1.0)
		c.draw_rect(Rect2(br.position, Vector2(br.size.x * frac, 4)), InkUI.OR)
		var txt: String = "MAX" if span <= 0.0 else "%d/%d XP" % [int(float(pg["into"])), int(span)]
		var gcol: Color = InkUI.OR if span <= 0.0 else InkUI.DIM
		if xp_gain_t > 0.0:
			txt = "+%d XP" % xp_gain_n
			gcol = InkUI.OR
			c.draw_rect(Rect2(br.position, Vector2(br.size.x * frac, 4)), Color(1, 1, 1, clampf(xp_gain_t / 0.9, 0.0, 1.0)))
		InkUI.text(c, InkUI.font("bc6", 1), 15 if xp_gain_t > 0.0 else 14, Vector2(x0 + cw, y_xp + 12), txt, gcol, 1, 2)
	# ability diamonds
	var w: Node = player.weapons
	var ax: float = x0 + cw + 52.0
	var ay: float = bottom - 22.0 - 24.0 - 41.0
	var melee_def: Dictionary = (w.defs as Dictionary).get(w.melee_id, {})
	_diamond(c, Vector2(ax, ay), "V", false, 0.0, InkUI.W)
	InkUI.gun_icon(c, "melee", Rect2(ax - 18, ay - 9, 36, 18), InkUI.W)
	var gc: Vector2 = Vector2(ax + 110.0, ay)
	_diamond(c, gc, "G", w.grenades <= 0, 0.0, InkUI.W)
	InkUI.text(c, InkUI.font("raj"), 24, Vector2(gc.x, gc.y + 8), "×%d" % int(w.grenades), InkUI.W, 2, 3)
	var bc: Vector2 = Vector2(ax + 220.0, ay)
	var b_on: bool = bolt != null and float(bolt.active) > 0.0
	var b_ready: bool = bolt != null and float(bolt.meter) >= 1.0
	var bfrac: float = (float(bolt.active) / float(bolt.DURATION) if b_on else float(bolt.meter)) if bolt != null else 0.0
	_diamond(c, bc, "B", false, bfrac, InkUI.CY if b_on else (InkUI.OR if b_ready else Color(0.96, 0.97, 0.98, 0.5)), b_ready or b_on)
	var btxt: String = "%d" % int(ceil(float(bolt.active))) if b_on else ("RDY" if b_ready else "%d%%" % int(float(bolt.meter) * 100.0)) if bolt != null else ""
	InkUI.text(c, InkUI.font("raj"), 22, Vector2(bc.x, bc.y + 8), btxt, InkUI.W, 2, 3)
	InkUI.text(c, InkUI.font("bc6", 3), 14, Vector2(bc.x, ay - 50), "BOLT", InkUI.OR if b_ready else InkUI.DIM, 2, 2)
	if melee_def.is_empty():
		pass


## An ability diamond (58 px box turned 45deg) with its key cap below. fill: 0..1 from the bottom in fill_col.
func _diamond(c: Control, ctr: Vector2, key: String, dim: bool, fill: float, fill_col: Color, edge_lit: bool = false) -> void:
	var half: float = 41.0
	var a: float = 0.45 if dim else 1.0
	c.draw_colored_polygon(InkUI.diamond_pts(ctr, half + 2.5), InkUI.INK)
	c.draw_colored_polygon(InkUI.diamond_pts(ctr, half), InkUI.GL)
	if fill > 0.0:
		var ylim: float = ctr.y + half - 2.0 * half * clampf(fill, 0.0, 1.0)
		var pts := PackedVector2Array()
		if ylim <= ctr.y:
			var hw: float = half - (ctr.y - ylim)
			pts = PackedVector2Array([Vector2(ctr.x - hw, ylim), Vector2(ctr.x + hw, ylim), ctr + Vector2(half, 0), ctr + Vector2(0, half), ctr + Vector2(-half, 0)])
		else:
			var hw2: float = half - (ylim - ctr.y)
			pts = PackedVector2Array([Vector2(ctr.x - hw2, ylim), Vector2(ctr.x + hw2, ylim), ctr + Vector2(0, half)])
		c.draw_colored_polygon(pts, Color(fill_col, 0.55))
	InkUI.poly_outline(c, InkUI.diamond_pts(ctr, half), Color(InkUI.W, a) if not edge_lit else fill_col, 1.8)
	_key_box(c, Vector2(ctr.x - 12.0, ctr.y + half + 12.0), key, Color(InkUI.W, a))


# -- bottom right ----------------------------------------------------

func _p_bottom_right(c: Control) -> void:
	var w: Node = player.weapons
	var d: Dictionary = w.def()
	var piloting: bool = not w.override_def.is_empty()
	var cls: String = str(d.get("cls", ""))
	var melee: bool = cls == "melee"
	var right: float = W - 60.0
	var bottom: float = H - 46.0
	var size: int = maxi(1, w.mag_size(d))
	var mag: int = w.mag()
	var res: int = w.reserve()
	var frac: float = clampf(float(mag) / float(size), 0.0, 1.0)
	var state: String = "ok"
	if w.reloading > 0.0:
		state = "reload"
	elif mag == 0 and not melee and not piloting:
		state = "empty"
	elif frac <= 0.25 and not melee and not piloting:
		state = "low"
	# magazine strip (300 x 12, skewed -30deg), segments per round
	var sr := Rect2(right - 300.0, bottom - 12.0, 300.0, 12.0)
	var nseg: int = ceili(size / 5.0) if size > 40 else size
	if melee or piloting:
		nseg = 1
	var seg_w: float = sr.size.x / float(nseg)
	var fill: float = 1.0 if (melee or piloting) else frac
	if state == "reload":
		var tot: float = maxf(0.1, float(d.get("reload", 1.5)) * float(w.reload_mul))
		fill = clampf(1.0 - float(w.reloading) / tot, 0.0, 1.0)
	var scol: Color = Color.WHITE
	if state == "low":
		scol = InkUI.OR
	elif state == "reload":
		scol = InkUI.CY
	elif state == "empty":
		scol = InkUI.RD
	var sk: float = tan(deg_to_rad(30.0)) * sr.size.y * 0.5
	for i in nseg:
		var sx: float = sr.position.x + i * seg_w
		var sw: float = maxf(1.0, seg_w - 2.0)
		var on: float = clampf(fill * nseg - i, 0.0, 1.0)
		var quad := PackedVector2Array([Vector2(sx + sk, sr.position.y), Vector2(sx + sw + sk, sr.position.y), Vector2(sx + sw - sk, sr.end.y), Vector2(sx - sk, sr.end.y)])
		if state == "empty":
			c.draw_colored_polygon(quad, InkUI.RD)
			continue
		c.draw_colored_polygon(quad, Color(0.84, 0.93, 1.0, 0.2))
		if on > 0.0:
			var fw: float = sw * on
			c.draw_colored_polygon(PackedVector2Array([Vector2(sx + sk, sr.position.y), Vector2(sx + fw + sk, sr.position.y), Vector2(sx + fw - sk, sr.end.y), Vector2(sx - sk, sr.end.y)]), scol)
	# ammo numbers
	var by: float = sr.position.y - 12.0
	var fnum: Font = InkUI.font("raj")
	var rt: String = "∞" if (piloting or res < 0 or (d.get("reserve") == null and not melee)) else str(res)
	var mt: String = "–" if melee else ("∞" if piloting else str(mag))
	var xcur: float = right
	if not melee:
		xcur -= InkUI.text(c, fnum, 44, Vector2(xcur, by), rt, InkUI.RD, 1, 3) + 10.0
		xcur -= InkUI.text(c, fnum, 44, Vector2(xcur, by), "/", InkUI.DIM, 1, 3) + 10.0
	var mcol: Color = Color.WHITE
	if state == "low":
		mcol = InkUI.OR
	elif state == "empty":
		mcol = InkUI.RD
	elif state == "reload":
		mcol = Color(1, 1, 1, 0.45)
	var mw: float = InkUI.text(c, fnum, 136, Vector2(xcur, by), mt, mcol, 1, 3)
	var left: float = minf(xcur - mw, sr.position.x)
	# weapon name (tier coloured) above the number
	var nm: String = str(d.get("name", "")).to_upper()
	var tcol: Color = InkUI.W
	if not piloting and (loot != null) and w.cur != "":
		var tr: String = loot.profile.tier_of(w.cur)
		tcol = InkUI.tier_color(tr) if tr != "gray" else InkUI.W
	InkUI.text(c, InkUI.font("bci7", 2), 24, Vector2(right, by - 112.0), nm, tcol, 1, 3)
	c.draw_rect(Rect2(right - InkUI.text_w(InkUI.font("bci7", 2), 24, nm) - 2.0, by - 104.0, InkUI.text_w(InkUI.font("bci7", 2), 24, nm) + 2.0, 3.0), Color(InkUI.OR, 0.9))
	# weapon diamonds (whl 176 x 176, slots 1-3)
	var wx: float = left - 30.0 - 176.0
	var wy: float = bottom - 10.0 - 176.0
	var offs: Array = [Vector2(88, 33), Vector2(33, 88), Vector2(143, 88)]
	for i in 3:
		var ctr: Vector2 = Vector2(wx, wy) + (offs[i] as Vector2)
		var locked: bool = i >= int(w.slot_max)
		var id: String = str(w.loadout[i]) if i < w.loadout.size() else ""
		var on: bool = id != "" and id == str(w.cur) and not piloting
		var half: float = 46.7
		c.draw_colored_polygon(InkUI.diamond_pts(ctr, half + 3.0), InkUI.INK)
		c.draw_colored_polygon(InkUI.diamond_pts(ctr, half), Color(1.0, 0.604, 0.18, 0.32) if on else InkUI.GL)
		InkUI.poly_outline(c, InkUI.diamond_pts(ctr, half), InkUI.OR if on else Color(InkUI.LN, 0.42 if locked else 1.0), 1.8)
		InkUI.text(c, InkUI.font("raj"), 15, Vector2(ctr.x, ctr.y - 24.0), str(i + 1), InkUI.W if not locked else InkUI.DIM, 2, 2)
		if locked:
			InkUI.glyph(c, "lock", ctr + Vector2(0, 4), 22.0, Color(InkUI.DIM, 0.7))
			InkUI.text(c, InkUI.font("bc6", 1), 12, Vector2(ctr.x, ctr.y + 28.0), "LV 10", Color(InkUI.DIM, 0.8), 2, 0)
		elif id != "":
			var icls: String = str((w.defs as Dictionary)[id]["cls"])
			InkUI.gun_icon(c, icls, Rect2(ctr.x - 26.0, ctr.y - 9.0, 52.0, 26.0), InkUI.W if on else InkUI.DIM)


# -- banner ----------------------------------------------------------

func _p_banner(c: Control) -> void:
	if banner_t <= 0.0 or banner_title == "":
		return
	var a: float = clampf(banner_t / 0.35, 0.0, 1.0)
	var cx: float = W * 0.5
	var y: float = H * 0.27
	var f: Font = InkUI.font("bci7", 6)
	var sz: int = InkUI.fit_size(f, 46, banner_title.to_upper(), 1500.0)
	var tw: float = InkUI.text_w(f, sz, banner_title.to_upper())
	var col: Color = InkUI.OR if banner_style == "yl" else InkUI.W
	var line: Color = Color(0.957, 0.969, 0.984, 0.85 * a)
	var x0: float = cx - tw * 0.5 - 44.0
	c.draw_rect(Rect2(x0, y - 2, tw + 88.0, 2), line)
	InkUI.text(c, f, sz, Vector2(cx, y + sz * 0.86 + 4.0), banner_title.to_upper(), Color(col, a), 2, 5, Color(InkUI.INK, a))
	c.draw_rect(Rect2(x0, y + sz + 12.0, tw + 88.0, 2), line)
	if banner_sub != "":
		InkUI.text(c, InkUI.font("bc6", 3), 20, Vector2(cx, y + sz + 42.0), banner_sub.to_upper(), Color(InkUI.DIM, a), 2, 2, Color(InkUI.INK, a))
