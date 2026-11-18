class_name DmgNum
extends RefCounted
## Port of Inkbolt src/game/dmgnum.js: comic damage counters that pop above a robot and rise + fade (pooled).
##   DmgNum.damage_number(x, y, z, amount, kind)   kind: 'hit' | 'core' | 'crit' | 'shock' | 'acid'
## (InkFX.damage_number is the same call, as Inkbolt hangs it on IB.FX.) Each number is one 2D group moved with a
## transform, projected from its world point every frame and clamped inside the screen edges. Hits on the same spot
## within a few frames merge into one number (shotgun pellets, SMG streams).
## The look is ui.css .dmgn: Archivo (width 125 %, weight 700 as computed in the running game), the size of
## clamp(20px, .8vw + 12px, 28px) and its variants, an 8-way ink outline with a drop below, colour by kind.

const CAP := 28
const LIFE := {"hit": 0.85, "core": 1.0, "crit": 1.1, "shock": 0.75, "acid": 0.75}
const COLOR := {"hit": 0xFFFDF7, "core": 0xFFB21E, "crit": 0xFFD447, "shock": 0x6CC8FF, "acid": 0x8BEA4F}
# font-size: clamp(min px, k * vw + b px, max px)
const SIZE := {"hit": [20.0, 0.8, 12.0, 28.0], "core": [26.0, 1.1, 15.0, 36.0], "crit": [30.0, 1.3, 17.0, 42.0], "shock": [17.0, 0.6, 11.0, 23.0], "acid": [17.0, 0.6, 11.0, 23.0]}
const INK := Color(0x15 / 255.0, 0x12 / 255.0, 0x1C / 255.0)
const RED_D := Color(0xA8 / 255.0, 0x2A / 255.0, 0x23 / 255.0)
# text-shadow lists (dx, dy), first = topmost; the last one is the drop below
const SHADOW := [Vector2(-2, -2), Vector2(0, -2.5), Vector2(2, -2), Vector2(2.5, 0), Vector2(2, 2), Vector2(0, 2.5), Vector2(-2, 2), Vector2(-2.5, 0), Vector2(0, 4.5)]
const SHADOW_CRIT := [Vector2(-2.5, -2.5), Vector2(0, -3), Vector2(2.5, -2.5), Vector2(3, 0), Vector2(2.5, 2.5), Vector2(0, 3), Vector2(-2.5, 2.5), Vector2(-3, 0), Vector2(0, 5.5)]

class Num:
	var on := false
	var t := 0.0; var life := 1.0
	var x := 0.0; var y := 0.0; var z := 0.0
	var amt := 0.0; var kind := "hit"; var jx := 0.0; var drift := 0.0
	var w := 0.0; var h := 0.0; var id := 0
	var text := ""
	var fs := 22.0
	var grp: CanvasGroup
	var draw: Node2D

static var pool: Array[Num] = []
static var root: CanvasLayer
static var font: Font
static var seq := 0
static var _vw := 12.8      # 1 vw in CSS pixels (window width / 100)
static var _u := 1.0        # canvas units per CSS pixel: the 2D canvas may be stretched (project stretch settings) and
                            # a CSS pixel is InkLook.px_scale device pixels (HiDPI)


static func init(scene_root: Node) -> void:
	if is_instance_valid(root) and root.get_parent() == scene_root:
		return
	shutdown()
	root = CanvasLayer.new()
	root.name = "DmgNums"
	root.layer = -4          # over the world and the screen ink, under the HUD
	scene_root.add_child(root)
	var fv := FontVariation.new()
	fv.base_font = load("res://assets/fonts/archivo.woff2")
	var ts := TextServerManager.get_primary_interface()
	fv.variation_opentype = {ts.name_to_tag("wght"): 700, ts.name_to_tag("wdth"): 125}
	font = fv
	pool.clear()
	for i in CAP:
		var d := Num.new()
		d.grp = CanvasGroup.new()
		d.grp.visible = false
		d.grp.fit_margin = 16.0
		d.grp.clear_margin = 16.0
		root.add_child(d.grp)
		d.draw = Node2D.new()
		d.grp.add_child(d.draw)
		d.draw.draw.connect(_draw_num.bind(d))
		pool.append(d)


static func shutdown() -> void:
	if is_instance_valid(root):
		root.queue_free()
	root = null
	pool.clear()


static func _label(n: float, kind: String) -> String:
	return ("CRIT " if kind == "crit" else "") + str(maxi(1, roundi(n)))


static func _font_px(kind: String) -> float:
	var s: Array = SIZE[kind]
	return clampf(float(s[1]) * _vw + float(s[2]), float(s[0]), float(s[3]))


static func _set_text(d: Num, text: String) -> void:
	d.text = text
	d.w = 0.0
	d.draw.queue_redraw()


## FX.damageNumber(x, y, z, amount, kind)
static func damage_number(x: float, y: float, z: float, amount: float, kind := "hit") -> Num:
	if not is_instance_valid(root) or not (amount > 0.0):
		return null
	if not LIFE.has(kind):
		kind = "hit"
	var best: Num = null
	var oldest: Num = null
	# merge into a young number of the same kind at the same spot
	for d in pool:
		if d.on and d.kind == kind and d.t < 0.12 and absf(d.x - x) + absf(d.z - z) < 0.5 and absf(d.y - y) < 0.6:
			best = d
			break
	if best != null:
		best.amt += amount; best.t = minf(best.t, 0.05)
		var keep_w := best.w
		_set_text(best, _label(best.amt, kind) + ("!" if kind == "crit" else ""))
		best.w = keep_w    # dmgnum.js measures a number's width once
		return best
	for d in pool:
		if not d.on:
			best = d
			break
		if oldest == null or d.t / d.life > oldest.t / oldest.life:
			oldest = d
	var n: Num = best if best != null else oldest
	seq += 1
	n.on = true; n.t = 0.0; n.life = LIFE[kind]; n.kind = kind; n.amt = amount; n.id = seq
	n.x = x; n.y = y; n.z = z; n.jx = (FxRand.r() - 0.5) * 0.5; n.drift = (FxRand.r() - 0.5) * 0.35
	_set_text(n, _label(amount, kind) + ("!" if kind == "crit" else ""))
	return n


# width of the text in CSS pixels (measured at the size it is drawn at)
static func _text_width(d: Num) -> float:
	var fsi := maxi(1, roundi(d.fs * _u))
	var k := d.fs * _u / fsi
	return (font.get_string_size(d.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsi).x * k) / _u + d.text.length() * 0.02 * d.fs


static func _draw_num(d: Num) -> void:
	if d.text == "":
		return
	var ci := d.draw
	var u := _u
	var fsi := maxi(1, roundi(d.fs * u))
	var k := d.fs * u / fsi
	# the element box is w x h (CSS px) with its transform origin at 50 % 60 %; the group sits on that origin
	var left := (-d.w * 0.5 + 5.0) * u
	var asc := font.get_ascent(fsi) * k
	var desc := font.get_descent(fsi) * k
	var base := (-d.h * 0.6 + 2.0) * u + (d.fs * u - (asc + desc)) * 0.5 + asc
	var sh: Array = SHADOW_CRIT if d.kind == "crit" else SHADOW
	var col := Color.hex((int(COLOR[d.kind]) << 8) | 0xFF)
	var spacing := 0.02 * d.fs * u
	for i in range(sh.size() - 1, -1, -1):
		var o: Vector2 = sh[i] * u
		_draw_text(ci, Vector2(left + o.x, base + o.y), d.text, fsi, k, spacing, RED_D if (d.kind == "crit" and i == sh.size() - 1) else INK)
	_draw_text(ci, Vector2(left, base), d.text, fsi, k, spacing, col)


# one line with CSS letter-spacing, glyph by glyph
static func _draw_text(ci: CanvasItem, pos: Vector2, text: String, fsi: int, k: float, spacing: float, col: Color) -> void:
	ci.draw_set_transform(pos, 0.0, Vector2(k, k))
	var x := 0.0
	for i in text.length():
		var ch := text[i]
		ci.draw_string(font, Vector2(x, 0), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, fsi, col)
		x += font.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, fsi).x + spacing / k
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## FX.updateNumbers(dt, cam): pop 0.55 -> 1.25 -> 1.0 in 0.16 s, rise 0.6 m, fade over the last 45 %
static func update_numbers(dt: float, cam: Camera3D) -> void:
	if not is_instance_valid(root) or cam == null:
		return
	var vp := cam.get_viewport()
	if vp == null:
		return
	var vs := vp.get_visible_rect().size
	var W := vs.x
	var H := vs.y
	var pix: Variant = vp.get("size")       # device pixels of the viewport (Window or SubViewport)
	var pw: float = float(pix.x) if (pix is Vector2i or pix is Vector2) and float(pix.x) > 0.0 else W
	var u := W / pw * InkLook.px_scale
	if absf(u - _u) > 0.001:
		_u = u
		for d in pool:
			d.w = 0.0    # measure again at the new scale
	_vw = pw / InkLook.px_scale / 100.0
	var m := 8.0 * _u
	var top := 8.0 * _u
	for d in pool:
		if not d.on:
			continue
		d.t += dt
		var k := d.t / d.life
		if k >= 1.0:
			d.on = false
			d.grp.visible = false
			continue
		var rise := (1.0 - pow(1.0 - k, 2.2)) * (0.45 if (d.kind == "shock" or d.kind == "acid") else 0.62)
		var wp := Vector3(d.x + d.jx + d.drift * k, d.y + rise, d.z)
		var depth := -(cam.global_transform.affine_inverse() * wp).z
		if depth < cam.near or depth > cam.far:
			d.grp.visible = false
			continue
		if d.w == 0.0:
			d.fs = _font_px(d.kind)
			d.w = roundf(_text_width(d) + 10.0)
			d.h = roundf(d.fs + 4.0)
			d.draw.queue_redraw()
		var sp := cam.unproject_position(wp)
		var dw := d.w * _u
		var dh := d.h * _u
		var sx := maxf(m + dw / 2.0, minf(W - m - dw / 2.0, sp.x))
		var sy := maxf(top + dh / 2.0, minf(H - m - dh / 2.0, sp.y))
		var s := 0.55 + d.t / 0.08 * 0.7 if d.t < 0.08 else (1.25 - (d.t - 0.08) / 0.08 * 0.25 if d.t < 0.16 else 1.0)
		var a := 1.0 if k < 0.55 else 1.0 - (k - 0.55) / 0.45
		# the element's top-left is (sx - w/2, sy - h/2); it scales about 50 % 60 % of its box
		d.grp.position = Vector2(sx, sy - dh * 0.5 + dh * 0.6)
		d.grp.scale = Vector2(s, s)
		d.grp.self_modulate = Color(1, 1, 1, snappedf(a, 0.01))
		d.grp.visible = true


static func clear_numbers() -> void:
	for d in pool:
		d.on = false
		if is_instance_valid(d.grp):
			d.grp.visible = false


static func numbers_active() -> int:
	var n := 0
	for d in pool:
		if d.on:
			n += 1
	return n


static func numbers_list() -> Array:
	var out: Array = []
	for d in pool:
		if d.on:
			out.append({"kind": d.kind, "amount": roundi(d.amt), "text": d.text})
	return out
