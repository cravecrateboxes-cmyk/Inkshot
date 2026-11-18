class_name FxScreenInk
extends Control
## Port of boom.js B.Screen: screen ink over the game. Hurt splats thrown in from the edges with a slap-in overshoot
## and drips running down out of them, the low-health ink-and-crimson vignette with ink pooled at the corners that
## thumps with a heartbeat, the impact lines and paper flash of a close blast (kick), the heavy slap on death.
## The splat sprites are Inkbolt's own (pre-rendered metaball ink, dumped from the running game).
## Made by Boom.init; driven by Boom.update -> update(dt, player). player: {alive, health, maxHp}.

const INK := Color(17 / 255.0, 13 / 255.0, 23 / 255.0)
const PAPER := Color(1.0, 253 / 255.0, 247 / 255.0)

class Splat:
	var on := false
	var x := 0.0; var y := 0.0; var s := 1.0; var rot := 0.0; var t := 0.0; var life := 1.6; var spr := 0
	var drips: Array = []     # [x, y0, w, len, sp, wob]

var w := 0.0
var h := 0.0
var spr: Array[Texture2D] = []
var splats: Array[Splat] = []
var low := 0.0
var flash_a := 0.0
var lines_a := 0.0
var last_hp := -1.0
var was_alive := true
var low_t := 0.0
var beat := 0.0
var _grad: ColorRect
var _grad_mat: ShaderMaterial
var _vig: CanvasGroup
var _vig_draw: Node2D
var _top: Control
var _vig_list: Array = []        # [cx, cy, size, rot, sprite]
var _lines: Array[PackedVector2Array] = []
var _line_cols := PackedColorArray()
var _showing := false
var _hb := 0.0
var _lines_draw := 0.0
var _flash_draw := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in 8:
		spr.append(FxAssets.tex("scr_splat%d" % i))
	for i in 14:
		splats.append(Splat.new())
	_grad = ColorRect.new()
	_grad.set_anchors_preset(Control.PRESET_FULL_RECT)
	_grad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_grad_mat = ShaderMaterial.new()
	_grad_mat.shader = FxAssets.shader("fx_vignette")
	_grad.material = _grad_mat
	_grad.visible = false
	add_child(_grad)
	_vig = CanvasGroup.new()
	_vig.visible = false
	add_child(_vig)
	_vig_draw = Node2D.new()
	_vig_draw.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_vig.add_child(_vig_draw)
	_vig_draw.draw.connect(_draw_vig)
	_top = Control.new()
	_top.set_anchors_preset(Control.PRESET_FULL_RECT)
	_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_top)
	_top.draw.connect(_draw_top)
	visible = false
	resize()
	get_viewport().size_changed.connect(resize)


## Scr.resize: the layout that depends on the screen size (corner ink, impact lines), from the stream rngFrom(31)
func resize() -> void:
	var vs := get_viewport().get_visible_rect().size
	w = maxf(1.0, vs.x)
	h = maxf(1.0, vs.y)
	var m := minf(w, h)
	var r := FxRand.Stream.new(31)
	# low-health ink pooled at the corners and creeping along the edges
	var corners := [Vector2(0, 0), Vector2(w, 0), Vector2(0, h), Vector2(w, h)]
	_vig_list.clear()
	for k in 16:
		var cn: Vector2 = corners[k % 4]
		var s := m * (0.62 + r.next() * 0.12 if k < 4 else 0.26 + r.next() * 0.16)
		var along := r.next()
		var cx := cn.x if k < 4 else (along * w if k % 2 else cn.x)
		var cy := cn.y if k < 4 else (cn.y if k % 2 else along * h)
		_vig_list.append([cx, cy, s, r.next() * TAU, k % spr.size()])
	# impact lines: tapered ink wedges from the edges toward the centre
	_lines.clear()
	var R1 := Vector2(w, h).length() * 0.6
	var c := Vector2(w / 2.0, h / 2.0)
	for k in 44:
		var a := float(k) / 44.0 * TAU + r.next() * 0.09
		var R0 := m * (0.34 + r.next() * 0.16)
		var ww := 0.008 + r.next() * 0.016
		var p0 := c + Vector2(cos(a - ww), sin(a - ww)) * R1
		var ctrl := c + Vector2(cos(a), sin(a)) * (R0 + (R1 - R0) * 0.3)
		var tip := c + Vector2(cos(a), sin(a)) * R0
		var p1 := c + Vector2(cos(a + ww), sin(a + ww)) * R1
		var pts := PackedVector2Array()
		for i in 9:
			var t := i / 8.0
			pts.append(p0.lerp(ctrl, t).lerp(ctrl.lerp(tip, t), t))
		for i in range(1, 9):
			var t2 := i / 8.0
			pts.append(tip.lerp(ctrl, t2).lerp(ctrl.lerp(p1, t2), t2))
		_lines.append(pts)
	_vig_draw.queue_redraw()


func _add_splat(size: float, life: float, edge: float) -> Splat:
	var sp: Splat = null
	for s in splats:
		if not s.on:
			sp = s
			break
	if sp == null:
		sp = splats[0]
		for k in range(1, splats.size()):
			if splats[k].t > sp.t:
				sp = splats[k]
	var side := int(FxRand.r() * 4.0)
	var f := 0.08 + FxRand.r() * 0.84
	sp.on = true; sp.t = 0.0; sp.life = life; sp.spr = int(FxRand.r() * spr.size()); sp.rot = FxRand.r() * TAU; sp.s = size
	sp.x = w * f if side < 2 else (0.0 if side == 2 else w)
	sp.y = 0.0 if side == 0 else (h if side == 1 else h * f)
	sp.x += (w / 2.0 - sp.x) * FxRand.rnd(edge, edge + 0.12)
	sp.y += (h / 2.0 - sp.y) * FxRand.rnd(edge, edge + 0.12)
	# drips: start on the lower part of the splat, run down, slowing; widths taper to a bead
	var nd := 1 + int(FxRand.r() * 3.0)
	sp.drips.clear()
	for k in nd:
		var dx := (FxRand.r() - 0.5) * size * 0.34
		var y0 := size * (0.06 + FxRand.r() * 0.1)
		var dw := size * (0.03 + FxRand.r() * 0.025)
		var ln := size * (0.18 + FxRand.r() * 0.35) * minf(1.4, life / 1.8)
		var dsp := 0.5 + FxRand.r() * 0.7
		var wob := FxRand.r() * TAU
		sp.drips.append([dx, y0, dw, ln, dsp, wob])
	return sp


## Scr.hurt(amount, death)
func hurt(amount: float, death := false) -> void:
	var m := minf(w, h)
	if death:
		for j in 6:
			var sz := m * (0.34 + FxRand.r() * 0.2)
			var lf := 3.2 + FxRand.r()
			_add_splat(sz, lf, 0.04)
		return
	var n := mini(4, 1 + int(floor(amount / 14.0)))
	for i in n:
		var sz2 := m * (0.2 + FxRand.r() * 0.14) * minf(1.7, 0.75 + amount / 35.0)
		var lf2 := 1.4 + FxRand.r() * 0.8
		_add_splat(sz2, lf2, 0.02)


## Scr.kick(k): impact lines and a paper flash (a blast close by)
func kick(k: float) -> void:
	lines_a = maxf(lines_a, 0.6 * k)
	if not FxEnv.reduce_flash:
		flash_a = maxf(flash_a, 0.5 * k)


## Scr.clear
func clear() -> void:
	for s in splats:
		s.on = false
	flash_a = 0.0; lines_a = 0.0; low = 0.0; last_hp = -1.0


# a heartbeat: lub-dub, then rest (0..1)
static func heart(t: float) -> float:
	var p := fposmod(t, 1.0)
	var a := exp(-pow((p - 0.06) / 0.045, 2.0))
	var b := exp(-pow((p - 0.26) / 0.06, 2.0)) * 0.6
	return maxf(a, b)


## Scr.update(dt, p)
func update(dt: float, p: Dictionary) -> void:
	var show := FxEnv.mode == "play" and not p.is_empty()
	var frac := 1.0
	if show:
		var alive: bool = p.get("alive", true)
		var health: float = p.get("health", 100.0)
		var max_hp: float = p.get("maxHp", 0.0)
		if last_hp >= 0.0 and alive and health < last_hp - 0.5:
			hurt(last_hp - health)
		if was_alive and not alive:
			hurt(60.0, true)
		last_hp = health if alive else -1.0
		was_alive = alive
		frac = health / max_hp if max_hp != 0.0 else 1.0
		var want := 0.55 + (0.3 - frac) * 1.5 if (alive and frac < 0.3) else 0.0
		low_t += dt; low += (want - low) * minf(1.0, dt * 3.0)
		beat += dt * (1.05 + maxf(0.0, 0.3 - frac) * 2.2)   # ~63 bpm, faster as it falls
	else:
		low = 0.0; last_hp = -1.0; was_alive = true
	var any := low > 0.01 or flash_a > 0.01 or lines_a > 0.01
	if not any:
		for s in splats:
			if s.on:
				any = true
				break
	if not show:
		any = false
	if not any:
		if visible:
			visible = false
		return
	visible = true
	if low > 0.01:
		_hb = 0.3 if FxEnv.reduce_flash else heart(beat)
		var lo := minf(1.0, low)
		# vignette: deep ink at the rim through a crimson band, pulsing inward with each beat
		_grad.position = Vector2.ZERO
		_grad.size = Vector2(w, h)
		_grad_mat.set_shader_parameter("u_size", Vector2(w, h))
		_grad_mat.set_shader_parameter("u_center", Vector2(w / 2.0, h / 2.0))
		_grad_mat.set_shader_parameter("u_r0", minf(w, h) * (0.36 - 0.05 * _hb * lo))
		_grad_mat.set_shader_parameter("u_r1", Vector2(w, h).length() * 0.56)
		_grad_mat.set_shader_parameter("u_a1", (0.12 + 0.12 * _hb) * lo)
		_grad_mat.set_shader_parameter("u_a2", (0.6 + 0.14 * _hb) * lo)
		_grad_mat.set_shader_parameter("u_a3", 0.94 * lo)
		_grad.visible = true
		# ink pooled at the corners, swelling a touch with the beat
		var sc := 1.0 + 0.025 * _hb
		_vig.self_modulate = Color(1, 1, 1, minf(1.0, lo * (0.8 + 0.2 * _hb)))
		_vig.scale = Vector2(sc, sc)
		_vig.position = Vector2(w / 2.0 * (1.0 - sc), h / 2.0 * (1.0 - sc))
		_vig.visible = true
	else:
		_grad.visible = false
		_vig.visible = false
	for s in splats:
		if not s.on:
			continue
		s.t += dt
		if s.t / s.life >= 1.0:
			s.on = false
	_lines_draw = lines_a
	_flash_draw = flash_a
	if lines_a > 0.01:
		lines_a = maxf(0.0, lines_a - dt * 4.5)
	if flash_a > 0.01:
		flash_a = maxf(0.0, flash_a - dt * 6.0)
	_top.queue_redraw()


func _draw_vig() -> void:
	for e: Array in _vig_list:
		var s: float = e[2]
		_vig_draw.draw_set_transform(Vector2(e[0], e[1]), e[3], Vector2.ONE)
		_vig_draw.draw_texture_rect(spr[e[4]], Rect2(-s / 2.0, -s / 2.0, s, s), false, Color(1, 1, 1, 0.95))


static func _bez(p0: Vector2, c1: Vector2, c2: Vector2, p3: Vector2, t: float) -> Vector2:
	var u := 1.0 - t
	return p0 * (u * u * u) + c1 * (3.0 * u * u * t) + c2 * (3.0 * u * t * t) + p3 * (t * t * t)


func _draw_drip(origin: Vector2, dr: Array, k: float, col: Color) -> void:
	# length eases out (runs quickly, then slows to a creep)
	var e := 1.0 - pow(1.0 - minf(1.0, k * float(dr[4]) * 1.6), 2.2)
	var L: float = float(dr[3]) * e
	if L < 1.0:
		return
	var x0: float = dr[0]
	var y0: float = dr[1]
	var dw: float = dr[2]
	var x1 := x0 + sin(float(dr[5]) + k * 2.0) * dw * 0.6
	var y1 := y0 + L
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	var n := 12
	for i in n + 1:
		var t := float(i) / n
		pts.append(origin + _bez(Vector2(x0 - dw, y0 - dw), Vector2(x0 - dw * 0.75, y0 + L * 0.4), Vector2(x1 - dw * 0.45, y1 - L * 0.35), Vector2(x1 - dw * 0.42, y1), t))
		pts.append(origin + _bez(Vector2(x0 + dw, y0 - dw), Vector2(x0 + dw * 0.75, y0 + L * 0.4), Vector2(x1 + dw * 0.45, y1 - L * 0.35), Vector2(x1 + dw * 0.42, y1), t))
		cols.append(col)
		cols.append(col)
		if i < n:
			var b := i * 2
			idx.append_array(PackedInt32Array([b, b + 1, b + 2, b + 1, b + 3, b + 2]))
	RenderingServer.canvas_item_add_triangle_array(_top.get_canvas_item(), idx, pts, cols)
	_top.draw_circle(origin + Vector2(x1, y1 + dw * 0.2), dw * 0.78, col, true, -1.0, true)   # the bead at the tip


func _draw_top() -> void:
	for s in splats:
		if not s.on:
			continue
		var k := s.t / s.life
		# slap in (overshoot), hold, then fade
		var a := k / 0.05 if k < 0.05 else (1.0 if k < 0.6 else 1.0 - pow((k - 0.6) / 0.4, 1.5))
		var q := minf(1.0, s.t / 0.14)
		var sc2 := 0.55 + 0.45 * (1.0 + 2.2 * pow(q - 1.0, 3.0) + 1.2 * pow(q - 1.0, 2.0)) if q < 1.0 else 1.0
		var al := 0.94 * a
		_top.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		for dr: Array in s.drips:
			_draw_drip(Vector2(s.x, s.y), dr, s.t / 2.2, Color(INK.r, INK.g, INK.b, al))
		_top.draw_set_transform(Vector2(s.x, s.y), s.rot, Vector2.ONE)
		var sz := s.s * sc2
		_top.draw_texture_rect(spr[s.spr], Rect2(-sz / 2.0, -sz / 2.0, sz, sz), false, Color(1, 1, 1, al))
	_top.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _lines_draw > 0.01:
		var lc := Color(INK.r, INK.g, INK.b, _lines_draw)
		for pts in _lines:
			_top.draw_colored_polygon(pts, lc)
	if _flash_draw > 0.01:
		_top.draw_rect(Rect2(0, 0, w, h), Color(PAPER.r, PAPER.g, PAPER.b, _flash_draw))
