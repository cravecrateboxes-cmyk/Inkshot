class_name InkUI
extends RefCounted
## Shared look of the Inkbolt UI, rebuilt for Godot draw calls: palette (hudf.css "F · Spectre" for the HUD, fieldkit.css
## for the field kit and item cards), fonts, text with ink outline, cut-corner "holo glass" frames, gun silhouettes
## and the small glyphs. Everything is drawn into a CanvasItem inside its _draw().

# ---- HUD palette (hudf.css)
const INK := Color(0.0196, 0.0314, 0.0549)
const W := Color(0.957, 0.969, 0.984)
const DIM := Color(0.737, 0.792, 0.859)
const OR := Color(1.0, 0.604, 0.18)
const CY := Color(0.31, 0.839, 1.0)
const RD := Color(1.0, 0.353, 0.322)
const RH := Color(1.0, 0.42, 0.388)
const GN := Color(0.49, 0.918, 0.416)
const GL := Color(0.027, 0.043, 0.075, 0.78)
const LN := Color(0.745, 0.894, 1.0, 0.42)
const SHIELD := Color(0.18, 0.525, 1.0)
# ---- field kit palette (fieldkit.css)
const FK_INK := Color(0.082, 0.071, 0.11)
const FK_TXT := Color(1.0, 0.992, 0.969)
const FK_TXT2 := Color(0.663, 0.867, 0.949)
const FK_CYAN := Color(0.435, 0.918, 1.0)
const FK_CYAN_D := Color(0.129, 0.588, 0.784)
const FK_YEL := Color(1.0, 0.824, 0.247)
const FK_RED := Color(1.0, 0.29, 0.239)
const FK_GREEN := Color(0.494, 0.91, 0.376)
const FK_ORANGE := Color(1.0, 0.604, 0.18)

## cel-shaded ring colours: [light edge, base, dark edge]
const RINGS := {
	"cyan": [Color("E4FEFF"), Color("55D4F0"), Color("2A9ACB")],
	"yel": [Color("FFFADC"), Color("FFCB2E"), Color("D99A0C")],
	"grey": [Color("D2D9E4"), Color("77829A"), Color("535D73")],
	"orange": [Color("FFE7C2"), Color("F48B27"), Color("C2621A")],
	"green": [Color("EBFFDE"), Color("6DD84B"), Color("3E9E2B")],
	"red": [Color("FFD0C8"), Color("FF6D63"), Color("C2302A")],
	"white": [Color("FFFFFF"), Color("6FE2F8"), Color("3AA8D8")],
}
## gun quality tier colours (game/wdrops.js TIERS): gray, green, blue, purple, orange
const TIERS := {
	"gray": {"name": "Standard", "color": Color("C9C6BE"), "dmg": 1.0},
	"green": {"name": "Tuned", "color": Color("6BE05A"), "dmg": 1.07},
	"blue": {"name": "Rare", "color": Color("4A9BFF"), "dmg": 1.14},
	"purple": {"name": "Epic", "color": Color("B77BFF"), "dmg": 1.22},
	"orange": {"name": "Legendary", "color": Color("FF9A2E"), "dmg": 1.32},
}
const FONT_FILES := {
	"bc6": "res://assets/fonts/barlow-condensed-600.woff2",
	"bc7": "res://assets/fonts/barlow-condensed-700.woff2",
	"bci6": "res://assets/fonts/barlow-condensed-italic-600.woff2",
	"bci7": "res://assets/fonts/barlow-condensed-italic-700.woff2",
	"raj": "res://assets/fonts/rajdhani-700.woff2",
	"ranch": "res://assets/fonts/ranchers.woff2",
	"arch": "res://assets/fonts/archivo.woff2",
}
static var _fonts: Dictionary = {}


## Font by short name with optional glyph spacing in px (CSS letter-spacing).
static func font(kind: String, spacing: int = 0) -> Font:
	var key: String = "%s/%d" % [kind, spacing]
	if _fonts.has(key):
		return _fonts[key]
	var fv := FontVariation.new()
	fv.base_font = load(FONT_FILES[kind])
	fv.spacing_glyph = spacing
	_fonts[key] = fv
	return fv


static func rarity_color(id: String) -> Color:
	var r: Variant = (InkLoot.T()["rarityById"] as Dictionary).get(id)
	return Color(str((r as Dictionary)["color"])) if r != null else W


static func rarity_name(id: String) -> String:
	var r: Variant = (InkLoot.T()["rarityById"] as Dictionary).get(id)
	return str((r as Dictionary)["name"]) if r != null else id


static func tier_color(id: String) -> Color:
	return (TIERS.get(id, TIERS["gray"]) as Dictionary)["color"]


static func tier_name(id: String) -> String:
	return str((TIERS.get(id, TIERS["gray"]) as Dictionary)["name"])


static func with_a(c: Color, a: float) -> Color:
	return Color(c.r, c.g, c.b, a)


static func mix(a: Color, b: Color, t: float) -> Color:
	return a.lerp(b, t)


# ------------------------------------------------------------------ text

## Draws a string with ink outline. align: 0 left, 1 right, 2 centre (x is the anchor). y is the baseline. Returns the width.
static func text(ci: CanvasItem, f: Font, size: int, pos: Vector2, s: String, col: Color, align: int = 0, ol: int = 2, olc: Color = INK) -> float:
	var w: float = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var x: float = pos.x - (w if align == 1 else (w * 0.5 if align == 2 else 0.0))
	if ol > 0:
		ci.draw_string_outline(f, Vector2(x, pos.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, ol, olc)
	ci.draw_string(f, Vector2(x, pos.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
	return w


static func text_w(f: Font, size: int, s: String) -> float:
	return f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


## Shrinks the size until the string fits max_w.
static func fit_size(f: Font, size: int, s: String, max_w: float) -> int:
	var sz: int = size
	while sz > 10 and text_w(f, sz, s) > max_w:
		sz -= 1
	return sz


## Wrapped text block (no outline option beyond ol); returns the height used.
static func para(ci: CanvasItem, f: Font, size: int, pos: Vector2, s: String, width: float, col: Color, ol: int = 0, line_h: float = 1.2) -> float:
	var sz: Vector2 = f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, width, size)
	if ol > 0:
		ci.draw_multiline_string_outline(f, pos, s, HORIZONTAL_ALIGNMENT_LEFT, width, size, -1, ol, INK)
	ci.draw_multiline_string(f, pos, s, HORIZONTAL_ALIGNMENT_LEFT, width, size, -1, col)
	return sz.y


static func para_h(f: Font, size: int, s: String, width: float) -> float:
	return f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, width, size).y


# ------------------------------------------------------------------ shapes

static func cut_pts(r: Rect2, a: float, b: float) -> PackedVector2Array:
	var x0: float = r.position.x
	var y0: float = r.position.y
	var x1: float = r.end.x
	var y1: float = r.end.y
	a = minf(a, minf(r.size.x, r.size.y) * 0.45)
	b = minf(b, a)
	return PackedVector2Array([Vector2(x0 + a, y0), Vector2(x1 - b, y0), Vector2(x1, y0 + b), Vector2(x1, y1 - a),
		Vector2(x1 - a, y1), Vector2(x0 + b, y1), Vector2(x0, y1 - b), Vector2(x0, y0 + a)])


static func hex_pts(c: Vector2, w: float, h: float) -> PackedVector2Array:
	var x0: float = c.x - w * 0.5
	var y0: float = c.y - h * 0.5
	return PackedVector2Array([Vector2(c.x, y0), Vector2(x0 + w, y0 + h * 0.25), Vector2(x0 + w, y0 + h * 0.75), Vector2(c.x, y0 + h),
		Vector2(x0, y0 + h * 0.75), Vector2(x0, y0 + h * 0.25)])


static func diamond_pts(c: Vector2, half: float) -> PackedVector2Array:
	return PackedVector2Array([c + Vector2(0, -half), c + Vector2(half, 0), c + Vector2(0, half), c + Vector2(-half, 0)])


## skewX(-20deg) box: the top edge leans right, the bottom edge left (CSS skewX with a negative angle).
static func slant_pts(r: Rect2, deg: float = 20.0) -> PackedVector2Array:
	var k: float = tan(deg_to_rad(deg)) * r.size.y * 0.5
	return PackedVector2Array([Vector2(r.position.x + k, r.position.y), Vector2(r.end.x + k, r.position.y), Vector2(r.end.x - k, r.end.y), Vector2(r.position.x - k, r.end.y)])


## A slanted bar partially filled (frac 0..1), with outline box like `.vb`.
static func slant_fill(ci: CanvasItem, r: Rect2, frac: float, col: Color, deg: float = 20.0) -> void:
	frac = clampf(frac, 0.0, 1.0)
	if frac <= 0.0:
		return
	var k: float = tan(deg_to_rad(deg)) * r.size.y * 0.5
	var x1: float = r.position.x + r.size.x * frac
	var pts := PackedVector2Array([Vector2(r.position.x + k, r.position.y), Vector2(x1 + k, r.position.y), Vector2(x1 - k, r.end.y), Vector2(r.position.x - k, r.end.y)])
	ci.draw_colored_polygon(pts, col)


static func poly_outline(ci: CanvasItem, pts: PackedVector2Array, col: Color, w: float) -> void:
	var closed: PackedVector2Array = pts.duplicate()
	closed.append(pts[0])
	ci.draw_polyline(closed, col, w, true)


## Row span of a cut-corner polygon at height y (for clipping the grid lines).
static func _span(y: float, r: Rect2, a: float, b: float) -> Vector2:
	var h: float = r.size.y
	var x0: float = 0.0
	var x1: float = r.size.x
	var yy: float = y - r.position.y
	if yy < a:
		x0 = maxf(x0, a - yy)
	if yy > h - b:
		x0 = maxf(x0, yy - (h - b))
	if yy < b:
		x1 = minf(x1, r.size.x - (b - yy))
	if yy > h - a:
		x1 = minf(x1, r.size.x - (yy - (h - a)))
	return Vector2(r.position.x + x0, r.position.x + x1)


## The field-kit holo frame (fieldkit.css .fr): ink edge, cel-shaded ring, ink line, blue glass with grid.
## ring: key of RINGS; ca / cb: big / small corner cuts; o: ink width; rw: ring width. tint: optional glass tint (rarity).
static func frame(ci: CanvasItem, r: Rect2, ring: String = "cyan", ca: float = 26.0, cb: float = 8.0, o: float = 3.0, rw: float = 8.0, il: float = 2.0, tint: Color = Color(0, 0, 0, 0), glass: int = 0) -> void:
	var k: float = 0.4142
	var cols: Array = RINGS[ring]
	var shadow: Rect2 = Rect2(r.position + Vector2(0, 5), r.size)
	ci.draw_colored_polygon(cut_pts(shadow, ca, cb), Color(0.016, 0.039, 0.11, 0.5))
	ci.draw_colored_polygon(cut_pts(r, ca, cb), FK_INK)
	var r1: Rect2 = r.grow(-o)
	var a1: float = maxf(1.0, ca - o * k)
	var b1: float = maxf(1.0, cb - o * k)
	ci.draw_colored_polygon(cut_pts(r1, a1, b1), cols[1])
	# light top edge and dark bottom edge bands of the ring
	var t: float = maxf(1.5, rw * 0.3)
	ci.draw_rect(Rect2(r1.position.x + a1, r1.position.y, r1.size.x - a1 - b1, t), cols[0])
	ci.draw_rect(Rect2(r1.position.x + b1, r1.end.y - t, r1.size.x - a1 - b1, t), cols[2])
	var r2: Rect2 = r.grow(-(o + rw))
	var a2: float = maxf(1.0, ca - (o + rw) * k)
	var b2: float = maxf(1.0, cb - (o + rw) * k)
	ci.draw_colored_polygon(cut_pts(r2, a2, b2), FK_INK)
	var r3: Rect2 = r.grow(-(o + rw + il))
	var a3: float = maxf(1.0, ca - (o + rw + il) * k)
	var b3: float = maxf(1.0, cb - (o + rw + il) * k)
	var pts: PackedVector2Array = cut_pts(r3, a3, b3)
	var top: Color = Color(0.22, 0.37, 0.64, 0.95)
	var bot: Color = Color(0.09, 0.14, 0.31, 0.97)
	if glass == 1:   # locked / grey
		top = Color(0.14, 0.17, 0.27, 0.97)
		bot = Color(0.08, 0.1, 0.17, 0.98)
	var colors := PackedColorArray()
	for p: Vector2 in pts:
		var c: Color = top.lerp(bot, clampf((p.y - r3.position.y) / maxf(1.0, r3.size.y), 0.0, 1.0))
		if tint.a > 0.0:
			c = c.lerp(Color(tint.r, tint.g, tint.b, 1.0), tint.a * clampf((p.y - r3.position.y) / maxf(1.0, r3.size.y) * 0.9 + 0.1, 0.0, 1.0))
		colors.append(c)
	ci.draw_polygon(pts, colors)
	# grid lines (clipped to the glass shape) and the glare band
	var gl: Color = Color(0.59, 0.88, 1.0, 0.07)
	var y: float = r3.position.y + 8.0
	while y < r3.end.y - 2.0:
		var sp: Vector2 = _span(y, r3, a3, b3)
		ci.draw_line(Vector2(sp.x, y), Vector2(sp.y, y), gl, 1.0)
		y += 16.0
	var x: float = r3.position.x + 8.0
	while x < r3.end.x - 2.0:
		var ya: float = r3.position.y
		var yb: float = r3.end.y
		if x < r3.position.x + a3:
			ya += (r3.position.x + a3) - x
		if x > r3.end.x - b3:
			ya += x - (r3.end.x - b3)
		if x < r3.position.x + b3:
			yb -= (r3.position.x + b3) - x
		if x > r3.end.x - a3:
			yb -= x - (r3.end.x - a3)
		ci.draw_line(Vector2(x, ya), Vector2(x, yb), gl, 1.0)
		x += 16.0
	# inner shade along the glass edge
	poly_outline(ci, pts, Color(0.02, 0.05, 0.16, 0.45), 6.0)
	poly_outline(ci, pts, Color(0.02, 0.05, 0.16, 0.6), 2.0)


## HUD glass slab: translucent dark plate with a hairline border and an ink outer line (`.g`).
static func glass(ci: CanvasItem, r: Rect2, border: Color = LN) -> void:
	ci.draw_rect(r.grow(2.0), INK, false, 2.0)
	ci.draw_rect(r, GL)
	ci.draw_rect(r, border, false, 1.5)


# ------------------------------------------------------------------ gun silhouettes and glyphs

## Silhouettes as rectangles [x, y, w, h] in a 52 x 26 box; polygons for blades and shells.
const GUN_RECTS := {
	"pistol": [[12, 5, 30, 8], [12, 13, 9, 11], [20, 13, 10, 3], [42, 7, 6, 4]],
	"smg": [[6, 6, 34, 8], [18, 14, 6, 11], [29, 14, 7, 8], [0, 7, 6, 5], [40, 8, 11, 3], [14, 4, 12, 2]],
	"rifle": [[0, 8, 12, 7], [12, 7, 24, 8], [36, 9, 15, 3], [23, 15, 6, 10], [16, 15, 5, 8], [17, 3, 14, 3]],
	"sniper": [[0, 8, 11, 8], [11, 8, 18, 6], [29, 10, 23, 2], [14, 2, 20, 4], [17, 14, 4, 6], [40, 12, 2, 8]],
	"shotgun": [[0, 9, 13, 7], [13, 8, 15, 6], [28, 8, 24, 3], [28, 12, 22, 3], [16, 14, 5, 8]],
	"rocket": [[4, 6, 38, 9], [38, 4, 10, 13], [14, 15, 5, 8], [0, 8, 6, 5]],
}


## Draws a class silhouette (pistol, smg, rifle, sniper, shotgun, rocket, melee, grenade) fitted in rect.
static func gun_icon(ci: CanvasItem, cls: String, r: Rect2, col: Color, ink: bool = false) -> void:
	var s: float = minf(r.size.x / 52.0, r.size.y / 26.0)
	var o: Vector2 = r.position + (r.size - Vector2(52.0, 26.0) * s) * 0.5
	if cls == "melee":
		var pts := PackedVector2Array([Vector2(2, 22), Vector2(34, 2), Vector2(50, 2), Vector2(14, 25), Vector2(10, 24)])
		var q := PackedVector2Array()
		for p: Vector2 in pts:
			q.append(o + p * s)
		ci.draw_colored_polygon(q, col)
		ci.draw_rect(Rect2(o + Vector2(2, 19) * s, Vector2(10, 5) * s), col)
		return
	if cls == "grenade":
		ci.draw_circle(o + Vector2(26, 15) * s, 9.0 * s, col)
		ci.draw_rect(Rect2(o + Vector2(22, 2) * s, Vector2(8, 6) * s), col)
		return
	var rects: Array = GUN_RECTS.get(cls, GUN_RECTS["rifle"])
	if ink:
		for rc: Array in rects:
			ci.draw_rect(Rect2(o + Vector2(float(rc[0]), float(rc[1])) * s, Vector2(float(rc[2]), float(rc[3])) * s).grow(2.0), INK)
	for rc: Array in rects:
		ci.draw_rect(Rect2(o + Vector2(float(rc[0]), float(rc[1])) * s, Vector2(float(rc[2]), float(rc[3])) * s), col)


## Gem glyph (hud .gem-ic): a faceted crystal.
static func gem_icon(ci: CanvasItem, c: Vector2, sz: float, col: Color = CY) -> void:
	var h: float = sz * 0.5
	var pts := PackedVector2Array([c + Vector2(0, -h), c + Vector2(h * 0.7, -h * 0.2), c + Vector2(h * 0.45, h), c + Vector2(-h * 0.45, h), c + Vector2(-h * 0.7, -h * 0.2)])
	ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -h - 1.5), c + Vector2(h * 0.7 + 1.5, -h * 0.2), c + Vector2(h * 0.45 + 1, h + 1.5), c + Vector2(-h * 0.45 - 1, h + 1.5), c + Vector2(-h * 0.7 - 1.5, -h * 0.2)]), INK)
	ci.draw_colored_polygon(pts, col)
	ci.draw_line(c + Vector2(-h * 0.7, -h * 0.2), c + Vector2(h * 0.7, -h * 0.2), INK, 1.2)
	ci.draw_line(c + Vector2(0, -h), c + Vector2(-h * 0.2, -h * 0.2), INK, 1.0)
	ci.draw_line(c + Vector2(0, -h), c + Vector2(h * 0.2, -h * 0.2), INK, 1.0)


static func _tri(ci: CanvasItem, a: Vector2, b: Vector2, c: Vector2, col: Color) -> void:
	ci.draw_colored_polygon(PackedVector2Array([a, b, c]), col)


## Small stat / gear glyph (gear.js SI + loothud icons) centred at c, size sz.
static func glyph(ci: CanvasItem, key: String, c: Vector2, sz: float, col: Color) -> void:
	var h: float = sz * 0.5
	var w: float = maxf(1.5, sz * 0.12)
	match key:
		"dmg":
			ci.draw_arc(c, h * 0.62, 0, TAU, 20, col, w)
			for d: Vector2 in [Vector2(0, -1), Vector2(0, 1), Vector2(-1, 0), Vector2(1, 0)]:
				ci.draw_line(c + d * h * 0.85, c + d * h * 1.05, col, w)
		"acc":
			ci.draw_line(c + Vector2(0, -h), c + Vector2(0, h), col, w * 0.8)
			ci.draw_line(c + Vector2(-h, 0), c + Vector2(h, 0), col, w * 0.8)
			ci.draw_circle(c, h * 0.35, col)
		"rate":
			ci.draw_line(c + Vector2(-h, -h * 0.6), c + Vector2(h * 0.4, -h * 0.6), col, w)
			ci.draw_line(c + Vector2(-h, 0), c + Vector2(h, 0), col, w)
			ci.draw_line(c + Vector2(-h, h * 0.6), c + Vector2(h * 0.4, h * 0.6), col, w)
		"reload":
			ci.draw_arc(c, h * 0.72, 0.5, TAU - 0.5, 18, col, w * 1.1)
			_tri(ci, c + Vector2(h, -h * 0.9), c + Vector2(h, -h * 0.1), c + Vector2(h * 0.25, -h * 0.2), col)
		"mag":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-h * 0.4, -h), c + Vector2(h * 0.4, -h), c + Vector2(h * 0.3, h), c + Vector2(-h * 0.3, h)]), col)
		"recoil":
			ci.draw_line(c + Vector2(-h * 0.8, h * 0.8), c + Vector2(h * 0.7, -h * 0.7), col, w * 1.2)
			ci.draw_polyline(PackedVector2Array([c + Vector2(-h * 0.1, -h * 0.8), c + Vector2(h * 0.8, -h * 0.8), c + Vector2(h * 0.8, h * 0.1)]), col, w)
		"cap":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -h), c + Vector2(h * 0.85, -h * 0.65), c + Vector2(h * 0.85, h * 0.1), c + Vector2(0, h), c + Vector2(-h * 0.85, h * 0.1), c + Vector2(-h * 0.85, -h * 0.65)]), col)
		"delay":
			ci.draw_arc(c, h * 0.8, 0, TAU, 20, col, w)
			ci.draw_polyline(PackedVector2Array([c + Vector2(0, -h * 0.5), c, c + Vector2(h * 0.4, h * 0.3)]), col, w * 0.8)
		"zoom":
			ci.draw_arc(c + Vector2(-h * 0.15, -h * 0.15), h * 0.6, 0, TAU, 18, col, w)
			ci.draw_line(c + Vector2(h * 0.3, h * 0.3), c + Vector2(h * 0.95, h * 0.95), col, w * 1.3)
		"acid":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -h), c + Vector2(h * 0.7, h * 0.3), c + Vector2(h * 0.45, h * 0.85), c + Vector2(-h * 0.45, h * 0.85), c + Vector2(-h * 0.7, h * 0.3)]), col)
		"shock":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(h * 0.3, -h), c + Vector2(-h * 0.6, h * 0.1), c + Vector2(-h * 0.05, h * 0.1), c + Vector2(-h * 0.3, h), c + Vector2(h * 0.6, -h * 0.1), c + Vector2(h * 0.05, -h * 0.1)]), col)
		"armor":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-h * 0.8, -h), c + Vector2(-h * 0.2, -h), c + Vector2(0, -h * 0.6), c + Vector2(h * 0.2, -h), c + Vector2(h * 0.8, -h), c + Vector2(h, -h * 0.1), c + Vector2(h * 0.6, h * 0.2), c + Vector2(h * 0.6, h), c + Vector2(-h * 0.6, h), c + Vector2(-h * 0.6, h * 0.2), c + Vector2(-h, -h * 0.1)]), col)
		"hp":
			ci.draw_circle(c + Vector2(-h * 0.4, -h * 0.25), h * 0.5, col)
			ci.draw_circle(c + Vector2(h * 0.4, -h * 0.25), h * 0.5, col)
			_tri(ci, c + Vector2(-h * 0.9, 0), c + Vector2(h * 0.9, 0), c + Vector2(0, h), col)
		"shield":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -h), c + Vector2(h * 0.9, -h * 0.55), c + Vector2(h * 0.9, h * 0.1), c + Vector2(0, h), c + Vector2(-h * 0.9, h * 0.1), c + Vector2(-h * 0.9, -h * 0.55)]), col)
		"lock":
			ci.draw_arc(c + Vector2(0, -h * 0.25), h * 0.45, PI, TAU, 10, col, w)
			ci.draw_rect(Rect2(c + Vector2(-h * 0.7, -h * 0.2), Vector2(h * 1.4, h * 1.1)), col)
		"check":
			ci.draw_polyline(PackedVector2Array([c + Vector2(-h * 0.8, 0), c + Vector2(-h * 0.2, h * 0.6), c + Vector2(h * 0.8, -h * 0.6)]), col, w * 1.4)
		"star":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -h), c + Vector2(h * 0.25, -h * 0.25), c + Vector2(h, 0), c + Vector2(h * 0.25, h * 0.25), c + Vector2(0, h), c + Vector2(-h * 0.25, h * 0.25), c + Vector2(-h, 0), c + Vector2(-h * 0.25, -h * 0.25)]), col)
		"chev":
			ci.draw_polyline(PackedVector2Array([c + Vector2(-h * 0.7, -h * 0.6), c + Vector2(0, 0), c + Vector2(-h * 0.7, h * 0.6)]), col, w * 1.2)
			ci.draw_polyline(PackedVector2Array([c + Vector2(0, -h * 0.6), c + Vector2(h * 0.7, 0), c + Vector2(0, h * 0.6)]), col, w * 1.2)
		"grip":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-h * 0.5, -h), c + Vector2(h * 0.4, -h), c + Vector2(h * 0.6, h), c + Vector2(-h * 0.2, h)]), col)
		"muzzle":
			ci.draw_rect(Rect2(c + Vector2(-h, -h * 0.35), Vector2(h * 2.0, h * 0.7)), col)
			ci.draw_rect(Rect2(c + Vector2(h * 0.3, -h * 0.7), Vector2(h * 0.5, h * 1.4)), col)
		_:
			ci.draw_circle(c, h * 0.6, col)


## Gear glyph by loot type id (shield, armor, grip, scope, acid, shock, blast, void, mag).
static func gear_glyph(ci: CanvasItem, type: String, c: Vector2, sz: float, col: Color) -> void:
	match type:
		"shield":
			glyph(ci, "shield", c, sz, col)
			glyph(ci, "star", c, sz * 0.45, INK)
		"armor":
			glyph(ci, "armor", c, sz, col)
		"grip":
			glyph(ci, "grip", c, sz, col)
		"scope":
			ci.draw_arc(c, sz * 0.34, 0, TAU, 18, col, maxf(2.0, sz * 0.1))
			ci.draw_line(c + Vector2(-sz * 0.5, 0), c + Vector2(sz * 0.5, 0), col, maxf(1.5, sz * 0.06))
			ci.draw_line(c + Vector2(0, -sz * 0.5), c + Vector2(0, sz * 0.5), col, maxf(1.5, sz * 0.06))
		"acid":
			glyph(ci, "acid", c, sz, col)
		"shock":
			glyph(ci, "shock", c, sz, col)
		"blast":
			glyph(ci, "star", c, sz, col)
		"void":
			ci.draw_arc(c, sz * 0.36, 0, TAU, 18, col, maxf(2.0, sz * 0.1))
			ci.draw_circle(c, sz * 0.14, col)
		"mag":
			glyph(ci, "mag", c, sz, col)
		"lock":
			glyph(ci, "lock", c, sz, col)
		"plus":
			ci.draw_line(c + Vector2(-sz * 0.4, 0), c + Vector2(sz * 0.4, 0), col, maxf(3.0, sz * 0.14))
			ci.draw_line(c + Vector2(0, -sz * 0.4), c + Vector2(0, sz * 0.4), col, maxf(3.0, sz * 0.14))
		_:
			glyph(ci, "dmg", c, sz, col)
