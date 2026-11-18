class_name InkCss
extends RefCounted
## CSS box / text painter for the Inkbolt UI port. Inkbolt's screens are HTML + CSS (src/ui/*.css); this class paints
## one CSS box, text run, inline SVG or picture into a Godot CanvasItem from CSS VALUES in the form the browser
## computes them ("rgb(5, 8, 14)", "linear-gradient(172deg, rgb(..) 0%, ..)", "rgb(..) 0px 3px 0px 2px inset",
## "polygon(26px 0px, calc(100% - 8px) 0px, ..)", "matrix(1, 0, -0.36397, 1, 0, 0)" ...), so every colour, gradient,
## cut corner, shadow and skew of the stylesheets carries over as the same number. Layout (which box sits where) is
## done by the callers: InkDom (ink_dom.gd) and the screens.
## Not painted (listed in the UI notes): blur radii are approximated by soft edge ramps, backdrop-filter is ignored.

const FONT_DIR := "res://assets/fonts/"
const IMG_DIR := "res://assets/ui/"
## device pixels per CSS pixel: SVGs and tiles are rasterised at this scale (set by the screens from the window size)
static var dpr := 1.0

static var _col := {}
static var _fonts := {}
static var _shape := {}
static var _grad_tex := {}
static var _layers := {}
static var _svg := {}
static var _sil := {}
static var _img := {}
static var _filt := {}
static var _shadow_cache := {}
static var _poly_cache := {}


# ------------------------------------------------------------------------------------------------ values

static func px(v: Variant) -> float:
	if v is float or v is int:
		return float(v)
	var s := String(v).strip_edges()
	if s.ends_with("px"):
		return s.substr(0, s.length() - 2).to_float()
	return s.to_float()


## "rgb(r, g, b)" | "rgba(r, g, b, a)" | "color(srgb r g b / a)" | "#RRGGBB[AA]" | "transparent"
static func color(v: Variant) -> Color:
	if v is Color:
		return v
	var s := String(v)
	if _col.has(s):
		return _col[s]
	var c := Color(0, 0, 0, 0)
	var t := s.strip_edges()
	if t.begins_with("rgb"):
		var p := t.substr(t.find("(") + 1).trim_suffix(")").replace("/", ",").split(",", false)
		if p.size() >= 3:
			c = Color(p[0].to_float() / 255.0, p[1].to_float() / 255.0, p[2].to_float() / 255.0, p[3].to_float() if p.size() > 3 else 1.0)
	elif t.begins_with("color("):
		var q := t.substr(6).trim_suffix(")").replace("/", " ").split(" ", false)
		if q.size() >= 4:
			c = Color(q[1].to_float(), q[2].to_float(), q[3].to_float(), q[4].to_float() if q.size() > 4 else 1.0)
	elif t.begins_with("#"):
		c = Color.html(t)
	elif t == "transparent" or t == "none" or t == "":
		c = Color(0, 0, 0, 0)
	else:
		c = Color.from_string(t, Color(0, 0, 0, 0))
	_col[s] = c
	return c


static func hex(c: Color) -> String:
	return "#%02X%02X%02X" % [roundi(c.r * 255.0), roundi(c.g * 255.0), roundi(c.b * 255.0)]


## split at top-level separators (not inside parentheses)
static func split_top(s: String, sep := ",") -> PackedStringArray:
	var out := PackedStringArray()
	var depth := 0
	var start := 0
	for i in s.length():
		var ch := s[i]
		if ch == "(":
			depth += 1
		elif ch == ")":
			depth -= 1
		elif ch == sep and depth == 0:
			out.append(s.substr(start, i - start).strip_edges())
			start = i + 1
	var last := s.substr(start).strip_edges()
	if last != "":
		out.append(last)
	return out


## a CSS length against a reference: "12px" | "50%" | "calc(100% - 8px)" | "0"
static func length(v: String, ref: float) -> float:
	var s := v.strip_edges()
	if s.begins_with("calc("):
		var inner := s.substr(5, s.length() - 6)
		var total := 0.0
		var sign := 1.0
		for tok: String in inner.split(" ", false):
			if tok == "+":
				sign = 1.0
			elif tok == "-":
				sign = -1.0
			else:
				total += sign * length(tok, ref)
		return total
	if s.ends_with("%"):
		return s.substr(0, s.length() - 1).to_float() / 100.0 * ref
	return px(s)


## "rgb(..) 0px 3px 0px 2px inset, ..." -> [{c, x, y, blur, spread, inset}] (first = top-most)
static func shadows(v: Variant) -> Array:
	if v == null:
		return []
	var s := String(v)
	if s == "" or s == "none":
		return []
	if _shadow_cache.has(s):
		return _shadow_cache[s]
	var out: Array = []
	for part: String in split_top(s):
		var inset := part.contains("inset")
		var p := part.replace("inset", "").strip_edges()
		var c := Color.BLACK
		var rest := p
		var a := p.find("(")
		if a >= 0 and (p.begins_with("rgb") or p.begins_with("color")):
			var b := p.find(")")
			c = color(p.substr(0, b + 1))
			rest = p.substr(b + 1)
		var n := rest.split(" ", false)
		out.append({"c": c, "x": px(n[0]) if n.size() > 0 else 0.0, "y": px(n[1]) if n.size() > 1 else 0.0,
			"blur": px(n[2]) if n.size() > 2 else 0.0, "spread": px(n[3]) if n.size() > 3 else 0.0, "inset": inset})
	_shadow_cache[s] = out
	return out


## "matrix(a, b, c, d, e, f)" -> Transform2D; "matrix3d(16)" -> Projection (column major, as CSS lists it); else null
static func matrix(v: Variant) -> Variant:
	if v == null:
		return null
	var s := String(v)
	if s.begins_with("matrix3d("):
		var p := s.substr(9).trim_suffix(")").split(",")
		if p.size() == 16:
			return Projection(Vector4(p[0].to_float(), p[1].to_float(), p[2].to_float(), p[3].to_float()), Vector4(p[4].to_float(), p[5].to_float(), p[6].to_float(), p[7].to_float()),
				Vector4(p[8].to_float(), p[9].to_float(), p[10].to_float(), p[11].to_float()), Vector4(p[12].to_float(), p[13].to_float(), p[14].to_float(), p[15].to_float()))
	elif s.begins_with("matrix("):
		var q := s.substr(7).trim_suffix(")").split(",")
		if q.size() == 6:
			return Transform2D(Vector2(q[0].to_float(), q[1].to_float()), Vector2(q[2].to_float(), q[3].to_float()), Vector2(q[4].to_float(), q[5].to_float()))
	return null


## "12px 34px" -> Vector2
static func pair(v: Variant, w := 0.0, h := 0.0) -> Vector2:
	var p := String(v).split(" ", false)
	if p.size() < 2:
		return Vector2(length(p[0], w), length(p[0], h)) if p.size() == 1 else Vector2.ZERO
	return Vector2(length(p[0], w), length(p[1], h))


# ------------------------------------------------------------------------------------------------ shapes

## clip-path "polygon([evenodd,] x y, ...)" -> Array of sub-paths (PackedVector2Array) in box coordinates
static func clip_paths(v: String, w: float, h: float) -> Array:
	var key := "%s|%.2f|%.2f" % [v, w, h]
	if _poly_cache.has(key):
		return _poly_cache[key]
	var out: Array = []
	if v.begins_with("polygon("):
		var cur := PackedVector2Array()
		for part: String in split_top(v.substr(8, v.length() - 9)):
			if part == "evenodd" or part == "nonzero":
				continue
			var xy := split_top(part, " ")
			if xy.size() < 2:
				continue
			var p := Vector2(length(xy[0], w), length(xy[1], h))
			if cur.size() > 2 and p.distance_to(cur[0]) < 0.01:
				out.append(cur)
				cur = PackedVector2Array()
				continue
			cur.append(p)
		if cur.size() > 2:
			out.append(cur)
	elif v.begins_with("inset("):
		var q := split_top(v.substr(6, v.length() - 7), " ")
		var t := length(q[0], h)
		var r := length(q[1] if q.size() > 1 else q[0], w)
		var b := length(q[2] if q.size() > 2 else q[0], h)
		var l := length(q[3] if q.size() > 3 else (q[1] if q.size() > 1 else q[0]), w)
		out.append(PackedVector2Array([Vector2(l, t), Vector2(w - r, t), Vector2(w - r, h - b), Vector2(l, h - b)]))
	_poly_cache[key] = out
	return out


## rounded rectangle outline (radius clamped), 6 segments a corner; always 4 * (seg + 1) points
static func round_rect(r: Rect2, rad: float, seg := 6) -> PackedVector2Array:
	var out := PackedVector2Array()
	rad = clampf(rad, 0.0, minf(r.size.x, r.size.y) * 0.5)
	if rad <= 0.01:
		return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
	var cs := [Vector2(r.end.x - rad, r.position.y + rad), Vector2(r.end.x - rad, r.end.y - rad), Vector2(r.position.x + rad, r.end.y - rad), Vector2(r.position.x + rad, r.position.y + rad)]
	for k in 4:
		var a0 := -PI * 0.5 + k * PI * 0.5
		for i in seg + 1:
			var a := a0 + PI * 0.5 * float(i) / float(seg)
			out.append(cs[k] + Vector2(cos(a), sin(a)) * rad)
	return out


static func _area(p: PackedVector2Array) -> float:
	var a := 0.0
	for i in p.size():
		var q := p[(i + 1) % p.size()]
		a += p[i].x * q.y - q.x * p[i].y
	return absf(a) * 0.5


static func fill(ci: CanvasItem, pts: PackedVector2Array, c: Color) -> void:
	if c.a <= 0.002 or pts.size() < 3 or _area(pts) < 0.05:
		return
	if Geometry2D.triangulate_polygon(pts).size() >= 3:
		ci.draw_colored_polygon(pts, c)


## the band between two outlines with the same vertex count (rings, borders)
static func ring(ci: CanvasItem, outer: PackedVector2Array, inner: PackedVector2Array, c_out: Color, c_in: Color) -> void:
	var n := outer.size()
	if n < 3 or inner.size() != n or (c_out.a <= 0.002 and c_in.a <= 0.002):
		return
	for i in n:
		var j := (i + 1) % n
		var q := PackedVector2Array([outer[i], outer[j], inner[j], inner[i]])
		if _area(q) < 0.01 or Geometry2D.triangulate_polygon(q).size() < 3:
			continue
		ci.draw_polygon(q, PackedColorArray([c_out, c_out, c_in, c_in]))


## outline moved along its vertex normals by d (positive = outward for a clockwise outline in y-down coordinates)
static func offset_poly(pts: PackedVector2Array, d: float) -> PackedVector2Array:
	var n := pts.size()
	var out := PackedVector2Array()
	out.resize(n)
	var sgn := 1.0
	var a := 0.0
	for i in n:
		var q := pts[(i + 1) % n]
		a += pts[i].x * q.y - q.x * pts[i].y
	if a < 0.0:
		sgn = -1.0
	for i in n:
		var p0 := pts[(i + n - 1) % n]
		var p1 := pts[i]
		var p2 := pts[(i + 1) % n]
		var e1 := (p1 - p0).normalized()
		var e2 := (p2 - p1).normalized()
		var n1 := Vector2(e1.y, -e1.x) * sgn
		var n2 := Vector2(e2.y, -e2.x) * sgn
		var m := n1 + n2
		var l := m.length()
		if l < 0.001:
			out[i] = p1 + n1 * d
		else:
			m /= l
			out[i] = p1 + m * (d / maxf(0.35, m.dot(n1)))
	return out


# ------------------------------------------------------------------------------------------------ hand-inked wobble
# fieldkit.css #fkInk: feTurbulence fractalNoise baseFrequency 0.045, 2 octaves, seed 7 -> feDisplacementMap scale 3.4
# (R moves x, G moves y). The SVG reference noise (filter effects specification) is implemented below; outlines are
# cut into short pieces and every point moved by the same displacement the filter gives the pixels there.

static var _lat: PackedInt32Array
static var _gradv: Array = []


static func _turb_init(seed_in: int) -> void:
	var s := seed_in
	if s <= 0:
		s = -(s % 2147483646) + 1
	if s > 2147483646:
		s = 2147483646
	_lat = PackedInt32Array()
	_lat.resize(514)
	_gradv = []
	for k in 4:
		var g := PackedVector2Array()
		g.resize(514)
		_gradv.append(g)
	for k in 4:
		for i in 256:
			_lat[i] = i
			var v := Vector2.ZERO
			for j in 2:
				s = 16807 * (s % 127773) - 2836 * (s / 127773)
				if s <= 0:
					s += 2147483647
				v[j] = float((s % 512) - 256) / 256.0
			var l := v.length()
			_gradv[k][i] = v / l if l > 0.0 else Vector2.ZERO
	var i2 := 255
	while i2 > 0:
		var k2 := _lat[i2]
		s = 16807 * (s % 127773) - 2836 * (s / 127773)
		if s <= 0:
			s += 2147483647
		var j2 := s % 256
		_lat[i2] = _lat[j2]
		_lat[j2] = k2
		i2 -= 1
	for i in 258:
		_lat[256 + i] = _lat[i]
		for k in 4:
			_gradv[k][256 + i] = _gradv[k][i]


static func _noise2(ch: int, vx: float, vy: float) -> float:
	var t := vx + 4096.0
	var bx0 := int(t) & 255
	var bx1 := (bx0 + 1) & 255
	var rx0 := t - floorf(t)
	var rx1 := rx0 - 1.0
	t = vy + 4096.0
	var by0 := int(t) & 255
	var by1 := (by0 + 1) & 255
	var ry0 := t - floorf(t)
	var ry1 := ry0 - 1.0
	var i := _lat[bx0]
	var j := _lat[bx1]
	var g: PackedVector2Array = _gradv[ch]
	var sx := rx0 * rx0 * (3.0 - 2.0 * rx0)
	var sy := ry0 * ry0 * (3.0 - 2.0 * ry0)
	var q: Vector2 = g[_lat[i + by0]]
	var u := rx0 * q.x + ry0 * q.y
	q = g[_lat[j + by0]]
	var v := rx1 * q.x + ry0 * q.y
	var a := u + sx * (v - u)
	q = g[_lat[i + by1]]
	u = rx0 * q.x + ry1 * q.y
	q = g[_lat[j + by1]]
	v = rx1 * q.x + ry1 * q.y
	var b := u + sx * (v - u)
	return a + sy * (b - a)


## the #fkInk displacement of the pixel at p (CSS px, relative to the filtered element's box)
static func ink_shift(p: Vector2) -> Vector2:
	if _lat.is_empty():
		_turb_init(7)
	var out := Vector2.ZERO
	for ch in 2:
		var sum := 0.0
		var vx := p.x * 0.045
		var vy := p.y * 0.045
		var ratio := 1.0
		for o in 2:
			sum += _noise2(ch, vx, vy) / ratio
			vx *= 2.0
			vy *= 2.0
			ratio *= 2.0
		out[ch] = (clampf((sum + 1.0) * 0.5, 0.0, 1.0) - 0.5) * 3.4
	return -out


static func wobble(pts: PackedVector2Array, origin: Vector2, step := 7.0) -> PackedVector2Array:
	var out := PackedVector2Array()
	var n := pts.size()
	for i in n:
		var a := pts[i]
		var b := pts[(i + 1) % n]
		var k := maxi(1, int(ceil(a.distance_to(b) / step)))
		for j in k:
			var p := a.lerp(b, float(j) / float(k))
			out.append(p + ink_shift(p - origin))
	return out


# ------------------------------------------------------------------------------------------------ gradients

static func _stops(parts: PackedStringArray, from: int, ref: float) -> Array:
	var raw: Array = []
	for i in range(from, parts.size()):
		var p := parts[i]
		var c := Color.BLACK
		var rest := ""
		if p.begins_with("rgb") or p.begins_with("color("):
			var b := p.find(")")
			c = color(p.substr(0, b + 1))
			rest = p.substr(b + 1).strip_edges()
		else:
			var sp := p.find(" ")
			c = color(p if sp < 0 else p.substr(0, sp))
			rest = "" if sp < 0 else p.substr(sp + 1).strip_edges()
		var pos := split_top(rest, " ")
		if pos.is_empty():
			raw.append([c, NAN])
		else:
			for q: String in pos:
				raw.append([c, length(q, ref) if ref > 0.0 or not q.ends_with("%") else q.to_float() / 100.0])
	if raw.is_empty():
		return raw
	if is_nan(raw[0][1]):
		raw[0][1] = 0.0
	if is_nan(raw[raw.size() - 1][1]):
		raw[raw.size() - 1][1] = ref if ref > 0.0 else 1.0
	var i := 1
	while i < raw.size():
		if is_nan(raw[i][1]):
			var j := i
			while is_nan(raw[j][1]):
				j += 1
			for k in range(i, j):
				raw[k][1] = lerpf(raw[i - 1][1], raw[j][1], float(k - i + 1) / float(j - i + 1))
			i = j
		raw[i][1] = maxf(raw[i][1], raw[i - 1][1])
		i += 1
	return raw


## 1D texture of colour stops over [0, span] (positions in the stops' own unit); premultiplied-style interpolation
static func _ramp_tex(stops: Array, span: float, n := 1024) -> ImageTexture:
	var key := str(stops) + "|" + str(span) + "|" + str(n)
	if _grad_tex.has(key):
		return _grad_tex[key]
	var img := Image.create(n, 1, false, Image.FORMAT_RGBA8)
	for x in n:
		img.set_pixel(x, 0, ramp_at(stops, (float(x) + 0.5) / float(n) * span))
	var t := ImageTexture.create_from_image(img)
	_grad_tex[key] = t
	return t


static func ramp_at(stops: Array, t: float) -> Color:
	if stops.is_empty():
		return Color(0, 0, 0, 0)
	if t <= stops[0][1]:
		return stops[0][0]
	for i in range(1, stops.size()):
		if t <= stops[i][1]:
			var a: Color = stops[i - 1][0]
			var b: Color = stops[i][0]
			var d: float = stops[i][1] - stops[i - 1][1]
			if d <= 0.00001:
				return b
			var k: float = (t - stops[i - 1][1]) / d
			# CSS interpolates premultiplied colours
			var al := lerpf(a.a, b.a, k)
			if al <= 0.0001:
				return Color(0, 0, 0, 0)
			return Color(lerpf(a.r * a.a, b.r * b.a, k) / al, lerpf(a.g * a.a, b.g * b.a, k) / al, lerpf(a.b * a.a, b.b * b.a, k) / al, al)
	return stops[stops.size() - 1][0]


static func _angle(tok: String) -> float:
	if tok.ends_with("deg"):
		return deg_to_rad(tok.to_float())
	if tok.ends_with("rad"):
		return tok.to_float()
	if tok.ends_with("turn"):
		return tok.to_float() * TAU
	match tok:
		"to top": return 0.0
		"to right": return PI * 0.5
		"to bottom": return PI
		"to left": return PI * 1.5
	return PI


## parse one background-image layer; w, h = the box (or tile) it paints
static func _layer(src: String) -> Dictionary:
	if _layers.has(src):
		return _layers[src]
	var L := {"type": "none"}
	var a := src.find("(")
	var fn := src.substr(0, a) if a > 0 else ""
	var body := src.substr(a + 1, src.length() - a - 2) if a > 0 else ""
	if fn == "linear-gradient" or fn == "repeating-linear-gradient":
		var parts := split_top(body)
		var first := parts[0]
		var has_dir := first.ends_with("deg") or first.begins_with("to ") or first.ends_with("rad") or first.ends_with("turn")
		L = {"type": "linear", "repeat": fn.begins_with("repeating"), "angle": _angle(first) if has_dir else PI, "parts": parts, "from": 1 if has_dir else 0}
	elif fn == "radial-gradient":
		var parts2 := split_top(body)
		var first2 := parts2[0]
		var has_shape := not (first2.begins_with("rgb") or first2.begins_with("color(") or first2.begins_with("#") or first2.begins_with("transparent"))
		L = {"type": "radial", "shape": first2 if has_shape else "", "parts": parts2, "from": 1 if has_shape else 0}
	elif fn == "url":
		var u := body.strip_edges().trim_prefix("\"").trim_suffix("\"").trim_prefix("'").trim_suffix("'")
		L = {"type": "url", "url": u}
	_layers[src] = L
	return L


## paint one gradient / image layer over the outline `pts` of a box `r` (pts in the same coordinates as r)
static func _paint_layer(ci: CanvasItem, pts: PackedVector2Array, r: Rect2, src: String, size_s: String, pos_s: String, rep_s: String, alpha: float) -> void:
	if pts.size() < 3 or Geometry2D.triangulate_polygon(pts).size() < 3:
		return
	var L := _layer(src)
	var mod := Color(1, 1, 1, alpha)
	var tile := Vector2.ZERO
	if size_s != "" and size_s != "auto" and size_s != "auto auto" and size_s != "contain" and size_s != "cover":
		tile = pair(size_s, r.size.x, r.size.y)
	match L["type"]:
		"linear":
			var ang: float = L["angle"]
			var dir := Vector2(sin(ang), -cos(ang))
			if tile != Vector2.ZERO and not L["repeat"]:
				# a tiled gradient image (grid lines): rasterise one tile, then repeat it
				var tkey := "tile|%s|%s|%.2f" % [src, size_s, dpr]
				if not _img.has(tkey):
					var tw := maxi(1, roundi(tile.x * dpr))
					var th := maxi(1, roundi(tile.y * dpr))
					var len0 := absf(tile.x * dir.x) + absf(tile.y * dir.y)
					var st0 := _stops(L["parts"], L["from"], len0)
					var img := Image.create(tw, th, false, Image.FORMAT_RGBA8)
					for y in th:
						for x in tw:
							var p := Vector2((x + 0.5) / dpr, (y + 0.5) / dpr) - tile * 0.5
							img.set_pixel(x, y, ramp_at(st0, p.dot(dir) + len0 * 0.5))
					var ct := CanvasTexture.new()
					ct.diffuse_texture = ImageTexture.create_from_image(img)
					ct.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
					ct.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
					_img[tkey] = ct
				var off := pair(pos_s, r.size.x - tile.x, r.size.y - tile.y) if pos_s != "" else Vector2.ZERO
				var pieces: Array = [pts]
				if rep_s.contains("no-repeat"):
					# one tile only, at its background-position (the chamfer corner bands of the holo frames)
					var tr := Rect2(r.position + off, tile)
					pieces = Geometry2D.intersect_polygons(pts, PackedVector2Array([tr.position, Vector2(tr.end.x, tr.position.y), tr.end, Vector2(tr.position.x, tr.end.y)]))
				for pc: PackedVector2Array in pieces:
					var uv := PackedVector2Array()
					for p2 in pc:
						uv.append((p2 - r.position - off) / tile)
					ci.draw_polygon(pc, PackedColorArray([mod]), uv, _img[tkey])
				return
			var glen := absf(r.size.x * dir.x) + absf(r.size.y * dir.y)
			var st := _stops(L["parts"], L["from"], glen)
			if st.is_empty():
				return
			var c0 := r.get_center() - dir * glen * 0.5
			var uvs := PackedVector2Array()
			if L["repeat"]:
				var first_p: float = st[0][1]
				var span: float = st[st.size() - 1][1] - first_p
				if span <= 0.01:
					return
				var st2: Array = []
				for e: Array in st:
					st2.append([e[0], e[1] - first_p])
				var rkey := "rep|" + src + "|%.3f" % span
				if not _img.has(rkey):
					var ct2 := CanvasTexture.new()
					ct2.diffuse_texture = _ramp_tex(st2, span, clampi(int(ceil(span * 8.0 * dpr)), 8, 2048))
					ct2.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
					ct2.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
					_img[rkey] = ct2
				for p3 in pts:
					uvs.append(Vector2(((p3 - c0).dot(dir) - first_p) / span, 0.5))
				ci.draw_polygon(pts, PackedColorArray([mod]), uvs, _img[rkey])
			else:
				var n := 1024
				var tex := _ramp_tex(st, glen, n)
				for p4 in pts:
					var t := clampf((p4 - c0).dot(dir) / glen, 0.0, 1.0)
					uvs.append(Vector2((0.5 + t * (n - 1)) / n, 0.5))
				ci.draw_polygon(pts, PackedColorArray([mod]), uvs, tex)
		"radial":
			var shape: String = L["shape"]
			var centre := r.position + r.size * 0.5
			var rad := Vector2.ZERO
			var at := shape.find("at ")
			var size_part := shape.substr(0, at).strip_edges() if at >= 0 else shape
			if at >= 0:
				var cp := split_top(shape.substr(at + 3), " ")
				if cp.size() >= 2:
					centre = r.position + Vector2(length(cp[0], r.size.x), length(cp[1], r.size.y))
			var sp := split_top(size_part.replace("ellipse", "").replace("circle", "").strip_edges(), " ")
			var circle := size_part.contains("circle")
			var rel := centre - r.position
			var dx := maxf(rel.x, r.size.x - rel.x)
			var dy := maxf(rel.y, r.size.y - rel.y)
			if sp.size() >= 2 and (sp[0].ends_with("%") or sp[0].ends_with("px")):
				rad = Vector2(length(sp[0], r.size.x), length(sp[1], r.size.y))
			elif sp.size() == 1 and sp[0].ends_with("px"):
				rad = Vector2(px(sp[0]), px(sp[0]))
			elif size_part.contains("closest-side"):
				rad = Vector2(minf(rel.x, r.size.x - rel.x), minf(rel.y, r.size.y - rel.y))
				if circle:
					rad = Vector2(minf(rad.x, rad.y), minf(rad.x, rad.y))
			elif size_part.contains("farthest-side"):
				rad = Vector2(dx, dy)
				if circle:
					rad = Vector2(maxf(dx, dy), maxf(dx, dy))
			else:   # farthest-corner
				if circle:
					var d := Vector2(dx, dy).length()
					rad = Vector2(d, d)
				else:
					rad = Vector2(dx, dy) * sqrt(2.0)
			if rad.x <= 0.01 or rad.y <= 0.01:
				return
			var st3 := _stops(L["parts"], L["from"], 0.0)
			# px stops of a circle are relative to its radius
			for e2: Array in st3:
				if e2[1] > 1.5:
					e2[1] = e2[1] / rad.x
			var gkey := "rad|" + str(st3)
			if not _img.has(gkey):
				var N := 192
				var img2 := Image.create(N, N, false, Image.FORMAT_RGBA8)
				for y in N:
					for x in N:
						var q := (Vector2(x + 0.5, y + 0.5) / float(N) - Vector2(0.5, 0.5)) * 2.0 * 1.25
						img2.set_pixel(x, y, ramp_at(st3, q.length()))
				_img[gkey] = ImageTexture.create_from_image(img2)
			var uv2 := PackedVector2Array()
			for p5 in pts:
				var q2 := (p5 - centre) / rad / 1.25
				uv2.append(Vector2(clampf(q2.x * 0.5 + 0.5, 0.003, 0.997), clampf(q2.y * 0.5 + 0.5, 0.003, 0.997)))
			ci.draw_polygon(_dense(pts), PackedColorArray([mod]), _dense(uv2), _img[gkey])
		"url":
			var u: String = L["url"]
			if u.begins_with("@"):
				var tex2 := image(u.substr(1))
				if tex2 == null:
					return
				var tsz := tile if tile != Vector2.ZERO else Vector2(tex2.get_size())
				var uv3 := PackedVector2Array()
				for p6 in pts:
					uv3.append((p6 - r.position) / tsz)
				ci.draw_polygon(pts, PackedColorArray([mod]), uv3, tex2)
			elif u.begins_with("data:image/svg+xml"):
				var svg := u.substr(u.find(",") + 1).uri_decode()
				var isz := _svg_size(svg)
				var dsz := isz
				if size_s == "contain":
					var k := minf(r.size.x / isz.x, r.size.y / isz.y)
					dsz = isz * k
				elif tile != Vector2.ZERO:
					dsz = tile
				var tex3 := svg_tex(svg, dsz.x, dsz.y)
				if tex3 == null:
					return
				var pos := _bg_pos(pos_s, r.size, dsz)
				if rep_s.contains("no-repeat"):
					ci.draw_texture_rect(tex3, Rect2(r.position + pos, dsz), false, mod)
				else:
					var ck := "svgrep|" + str(tex3.get_instance_id())
					if not _img.has(ck):
						var ct3 := CanvasTexture.new()
						ct3.diffuse_texture = tex3
						ct3.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
						_img[ck] = ct3
					var uv4 := PackedVector2Array()
					for p7 in pts:
						uv4.append((p7 - r.position - pos) / dsz)
					ci.draw_polygon(pts, PackedColorArray([mod]), uv4, _img[ck])


static func _dense(p: Variant) -> Variant:
	return p


static func _bg_pos(pos_s: String, box: Vector2, img: Vector2) -> Vector2:
	if pos_s == "":
		return Vector2.ZERO
	var t := split_top(pos_s, " ")
	# "right 4px bottom 4px"
	if t.size() == 4:
		var x := px(t[1])
		var y := px(t[3])
		return Vector2(box.x - img.x - x if t[0] == "right" else x, box.y - img.y - y if t[2] == "bottom" else y)
	if t.size() == 2:
		var out := Vector2.ZERO
		for i in 2:
			var s := t[i]
			var ref := (box.x - img.x) if i == 0 else (box.y - img.y)
			if s.begins_with("calc("):
				# calc(100% - 4px): the percentage is of (box - image)
				out[i] = length(s, ref)
			elif s.ends_with("%"):
				out[i] = s.to_float() / 100.0 * ref
			elif s == "center":
				out[i] = ref * 0.5
			elif s == "right" or s == "bottom":
				out[i] = ref
			elif s == "left" or s == "top":
				out[i] = 0.0
			else:
				out[i] = px(s)
		return out
	return Vector2.ZERO


## an image shipped with the UI (captured from Inkbolt's own canvas painting: the grunge texture), repeating
static func image(name: String) -> Texture2D:
	if _img.has("img|" + name):
		return _img["img|" + name]
	var t: Texture2D = null
	var path := IMG_DIR + "img_" + name + ".png"
	if not ResourceLoader.exists(path):
		path = IMG_DIR + "img_grunge.png"
	if ResourceLoader.exists(path):
		var ct := CanvasTexture.new()
		ct.diffuse_texture = load(path)
		ct.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		t = ct
	_img["img|" + name] = t
	return t


# ------------------------------------------------------------------------------------------------ box

## the outline(s) of a box: clip-path sub-paths, or its (rounded) border box. Array of PackedVector2Array.
static func outline(r: Rect2, s: Dictionary) -> Array:
	var cp: String = s.get("clipPath", "")
	if cp != "":
		var out: Array = []
		for sub: PackedVector2Array in clip_paths(cp, r.size.x, r.size.y):
			var q := PackedVector2Array()
			for p in sub:
				q.append(p + r.position)
			out.append(q)
		return out
	return [round_rect(r, _radius(s, r))]


static func _radius(s: Dictionary, r: Rect2) -> float:
	var v: String = s.get("borderRadius", "")
	if v == "":
		return 0.0
	var first := v.split(" ", false)[0]
	return length(first, r.size.x)


## Paint a CSS box: outer shadows, background colour, background layers, inset shadows, border, outline.
## opt: wobble (Vector2 origin of the #fkInk filter box) ; glow / drop ([{c, x, y, blur}] from filter: drop-shadow)
static func box(ci: CanvasItem, r: Rect2, s: Dictionary, alpha := 1.0, opt := {}) -> void:
	if r.size.x <= 0.0 or r.size.y <= 0.0:
		return
	alpha *= float(s.get("opacity", "1").to_float()) if opt.get("own_opacity", true) else 1.0
	if alpha <= 0.003:
		return
	if s.has("maskImage") and String(s.get("backgroundImage", "")).contains("gradient") and not String(s.get("backgroundImage", "")).contains("url("):
		masked_box(ci, r, s, alpha)
		return
	var paths := outline(r, s)
	if paths.is_empty():
		return
	if opt.has("wobble"):
		for i in paths.size():
			paths[i] = wobble(paths[i], opt["wobble"])
	if opt.has("clip"):
		var cut: Array = Geometry2D.intersect_polygons(paths[0], opt["clip"])
		if cut.is_empty():
			return
		paths[0] = cut[0]
	var clipped: bool = s.has("clipPath")
	var main: PackedVector2Array = paths[0]
	var hole: PackedVector2Array = paths[1] if paths.size() > 1 else PackedVector2Array()
	var rad := _radius(s, r)
	# filter: drop-shadow() of the silhouette (given by the caller) and outer box-shadows
	for d: Dictionary in opt.get("drop", []):
		_soft(ci, main, d, alpha)
	if not clipped:
		var sh := shadows(s.get("boxShadow"))
		for i in range(sh.size() - 1, -1, -1):
			var d2: Dictionary = sh[i]
			if d2["inset"]:
				continue
			var rr := r.grow(d2["spread"])
			rr.position += Vector2(d2["x"], d2["y"])
			var op := round_rect(rr, rad + d2["spread"] if rad > 0.0 else 0.0)
			var moved: bool = d2["x"] != 0.0 or d2["y"] != 0.0
			# CSS never paints an outer shadow under its own box
			if d2["blur"] > 0.0:
				_glow(ci, r, rad, d2, alpha, main)
			elif not moved and d2["spread"] > 0.0 and op.size() == main.size():
				ring(ci, op, main, _a(d2["c"], alpha), _a(d2["c"], alpha))
			else:
				for band: Rect2 in _bands(r, rr):
					for piece: PackedVector2Array in Geometry2D.intersect_polygons(op, PackedVector2Array([band.position, Vector2(band.end.x, band.position.y), band.end, Vector2(band.position.x, band.end.y)])):
						fill(ci, piece, _a(d2["c"], alpha))
	# background
	var bc := color(s.get("backgroundColor", "transparent"))
	if hole.size() == main.size() and hole.size() > 2:
		ring(ci, main, hole, _a(bc, alpha), _a(bc, alpha))
	else:
		fill(ci, main, _a(bc, alpha))
	var bi: String = s.get("backgroundImage", "")
	if bi != "" and bi != "none":
		var layers := split_top(bi)
		var sizes := split_top(s.get("backgroundSize", "auto"))
		var poss := split_top(s.get("backgroundPosition", "0% 0%"))
		var reps := split_top(s.get("backgroundRepeat", "repeat"))
		if sizes.is_empty():
			sizes = PackedStringArray(["auto"])
		if poss.is_empty():
			poss = PackedStringArray(["0% 0%"])
		if reps.is_empty():
			reps = PackedStringArray(["repeat"])
		for i in range(layers.size() - 1, -1, -1):
			_paint_layer(ci, main, r, layers[i], sizes[i % sizes.size()], poss[i % poss.size()], reps[i % reps.size()], alpha)
	# border-image: <gradient> 1 (the 1-px slices of a gradient the size of the border box, stretched over the border
	# bands): painted as the gradient over the border box, cut to the four border bands inside the outline
	var bimg: String = s.get("borderImage", "")
	if bimg != "":
		var bwi := [px(s.get("borderTopWidth", 0)), px(s.get("borderRightWidth", 0)), px(s.get("borderBottomWidth", 0)), px(s.get("borderLeftWidth", 0))]
		var bands := [Rect2(r.position, Vector2(r.size.x, bwi[0])), Rect2(r.position.x, r.end.y - bwi[2], r.size.x, bwi[2]),
			Rect2(r.position.x, r.position.y + bwi[0], bwi[3], r.size.y - bwi[0] - bwi[2]), Rect2(r.end.x - bwi[1], r.position.y + bwi[0], bwi[1], r.size.y - bwi[0] - bwi[2])]
		for band: Rect2 in bands:
			if band.size.x <= 0.0 or band.size.y <= 0.0:
				continue
			var bp := PackedVector2Array([band.position, Vector2(band.end.x, band.position.y), band.end, Vector2(band.position.x, band.end.y)])
			for piece: PackedVector2Array in Geometry2D.intersect_polygons(main, bp):
				_paint_layer(ci, piece, r, bimg, "auto", "0% 0%", "no-repeat", alpha)
	# inset shadows
	var sh2 := shadows(s.get("boxShadow"))
	for i in range(sh2.size() - 1, -1, -1):
		var d3: Dictionary = sh2[i]
		if not d3["inset"]:
			continue
		var c: Color = _a(d3["c"], alpha)
		if d3["blur"] <= 0.0:
			if d3["x"] != 0.0 or d3["y"] != 0.0:
				# an offset inset shadow with no blur: a band on one side (inset 3px 0 0 colour)
				if d3["x"] > 0.0:
					fill(ci, _clip_rect(main, Rect2(r.position, Vector2(d3["x"], r.size.y))), c)
				elif d3["x"] < 0.0:
					fill(ci, _clip_rect(main, Rect2(r.end.x + d3["x"], r.position.y, -d3["x"], r.size.y)), c)
				if d3["y"] > 0.0:
					fill(ci, _clip_rect(main, Rect2(r.position, Vector2(r.size.x, d3["y"]))), c)
				elif d3["y"] < 0.0:
					fill(ci, _clip_rect(main, Rect2(r.position.x, r.end.y + d3["y"], r.size.x, -d3["y"])), c)
			if d3["spread"] > 0.0:
				if clipped:
					ring(ci, main, offset_poly(main, -d3["spread"]), c, c)
				else:
					ring(ci, main, round_rect(r.grow(-d3["spread"]), maxf(0.0, rad - d3["spread"])) if rad > 0.0 else offset_poly(main, -d3["spread"]), c, c)
		else:
			var sp: float = d3["spread"]
			var m1 := offset_poly(main, -sp) if sp > 0.0 else main
			if sp > 0.0:
				ring(ci, main, m1, c, c)
			# a Gaussian edge: half strength at the edge, gone about one blur radius in
			ring(ci, m1, offset_poly(main, -(sp + d3["blur"] * 0.5)), _a(c, 0.62), _a(c, 0.2))
			ring(ci, offset_poly(main, -(sp + d3["blur"] * 0.5)), offset_poly(main, -(sp + d3["blur"] * 1.15)), _a(c, 0.2), _a(c, 0.0))
	# border
	var bw := [px(s.get("borderTopWidth", 0)), px(s.get("borderRightWidth", 0)), px(s.get("borderBottomWidth", 0)), px(s.get("borderLeftWidth", 0))]
	if bw[0] > 0.0 or bw[1] > 0.0 or bw[2] > 0.0 or bw[3] > 0.0:
		var cols := [color(s.get("borderTopColor", "")), color(s.get("borderRightColor", s.get("borderTopColor", ""))), color(s.get("borderBottomColor", "")), color(s.get("borderLeftColor", ""))]
		var dashed: bool = s.get("borderTopStyle", "solid") == "dashed"
		if bw[0] == bw[1] and bw[1] == bw[2] and bw[2] == bw[3] and cols[0] == cols[2] and cols[0] == cols[3] and not clipped and not dashed:
			ring(ci, main, round_rect(r.grow(-bw[0]), maxf(0.0, rad - bw[0])) if rad > 0.0 else offset_poly(main, -bw[0]), _a(cols[0], alpha), _a(cols[0], alpha))
		else:
			if bw[0] > 0.0:
				if dashed:
					var x := r.position.x
					while x < r.end.x:
						ci.draw_rect(Rect2(x, r.position.y, minf(bw[0] * 2.0, r.end.x - x), bw[0]), _a(cols[0], alpha))
						x += bw[0] * 4.0
				else:
					ci.draw_rect(Rect2(r.position, Vector2(r.size.x, bw[0])), _a(cols[0], alpha))
			if bw[2] > 0.0:
				ci.draw_rect(Rect2(r.position.x, r.end.y - bw[2], r.size.x, bw[2]), _a(cols[2], alpha))
			if bw[3] > 0.0:
				ci.draw_rect(Rect2(r.position, Vector2(bw[3], r.size.y)), _a(cols[3], alpha))
			if bw[1] > 0.0:
				ci.draw_rect(Rect2(r.end.x - bw[1], r.position.y, bw[1], r.size.y), _a(cols[1], alpha))
	var ow := px(s.get("outlineWidth", 0))
	if ow > 0.0 and s.get("outlineStyle", "none") != "none":
		var oo := px(s.get("outlineOffset", 0))
		var oc := _a(color(s.get("outlineColor", "")), alpha)
		ring(ci, round_rect(r.grow(oo + ow), 0.0), round_rect(r.grow(oo), 0.0), oc, oc)


## the four bands round a box that a shadow rectangle can show in (top, bottom, left, right of the box)
static func _bands(r: Rect2, sh: Rect2) -> Array:
	var u := r.merge(sh).grow(2.0)
	var out: Array = []
	if u.position.y < r.position.y:
		out.append(Rect2(u.position.x, u.position.y, u.size.x, r.position.y - u.position.y))
	if u.end.y > r.end.y:
		out.append(Rect2(u.position.x, r.end.y, u.size.x, u.end.y - r.end.y))
	if u.position.x < r.position.x:
		out.append(Rect2(u.position.x, r.position.y, r.position.x - u.position.x, r.size.y))
	if u.end.x > r.end.x:
		out.append(Rect2(r.end.x, r.position.y, u.end.x - r.end.x, r.size.y))
	return out


## Gaussian coverage of a blurred edge at signed distance d from the shape's edge (d < 0 inside); CSS blur b = 2 sigma
static func _edge(d: float, blur: float) -> float:
	var x := d / maxf(0.001, blur * 0.5 * 1.41421356)
	# erf approximation (Abramowitz-Stegun 7.1.26)
	var t := 1.0 / (1.0 + 0.3275911 * absf(x))
	var y := 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * exp(-x * x)
	var erf := y if x >= 0.0 else -y
	return 0.5 * (1.0 - erf)


## a blurred outer box-shadow: the Gaussian-edged shadow rectangle, painted only round the box (never under it)
static func _glow(ci: CanvasItem, r: Rect2, rad: float, d: Dictionary, alpha: float, _box_outline: PackedVector2Array) -> void:
	var c: Color = _a(d["c"], alpha)
	var blur: float = d["blur"]
	var sp: float = d["spread"]
	var rr := r.grow(sp)
	rr.position += Vector2(d["x"], d["y"])
	var outer := rr.grow(blur * 1.2)
	for band: Rect2 in _bands(r, outer):
		var vis := band.intersection(outer)
		if vis.size.x <= 0.0 or vis.size.y <= 0.0:
			continue
		_soft_rect(ci, rr, rad + sp if rad > 0.0 else 0.0, blur, c, vis)


## the Gaussian-edged rectangle `rr`, painted only inside `vis` (a mesh sampled across and along)
static func _soft_rect(ci: CanvasItem, rr: Rect2, _rad: float, blur: float, c: Color, vis: Rect2) -> void:
	var xs := _cuts(vis.position.x, vis.end.x, rr.position.x, rr.end.x, blur)
	var ys := _cuts(vis.position.y, vis.end.y, rr.position.y, rr.end.y, blur)
	var nx := xs.size()
	var ny := ys.size()
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	for y: float in ys:
		var ay := _edge(rr.position.y - y, blur) * _edge(y - rr.end.y, blur)
		for x: float in xs:
			pts.append(Vector2(x, y))
			cols.append(_a(c, _edge(rr.position.x - x, blur) * _edge(x - rr.end.x, blur) * ay))
	for j in ny - 1:
		for i in nx - 1:
			var a := j * nx + i
			idx.append_array(PackedInt32Array([a, a + 1, a + nx + 1, a, a + nx + 1, a + nx]))
	if idx.size() >= 3:
		RenderingServer.canvas_item_add_triangle_array(ci.get_canvas_item(), idx, pts, cols)


## sample positions over [a, b]: dense across the blurred edges at e0 and e1, sparse elsewhere
static func _cuts(a: float, b: float, e0: float, e1: float, blur: float) -> PackedFloat32Array:
	var out := PackedFloat32Array([a, b])
	for e: float in [e0, e1]:
		for k in range(-5, 6):
			var v := e + blur * 1.2 * float(k) / 5.0
			if v > a and v < b:
				out.append(v)
	out.sort()
	return out


static func _a(c: Color, a: float) -> Color:
	return Color(c.r, c.g, c.b, c.a * a)


static func _clip_rect(poly: PackedVector2Array, r: Rect2) -> PackedVector2Array:
	var res := Geometry2D.intersect_polygons(poly, PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]))
	return res[0] if res.size() > 0 else PackedVector2Array()


## a silhouette's shadow: hard (blur 0) = the shape moved; soft = the shape plus an edge ramp about one blur wide
static func _soft(ci: CanvasItem, pts: PackedVector2Array, d: Dictionary, alpha: float) -> void:
	var c: Color = _a(d["c"], alpha)
	var mv := Vector2(d.get("x", 0.0), d.get("y", 0.0))
	var p := PackedVector2Array()
	for q in pts:
		p.append(q + mv)
	var blur: float = d.get("blur", 0.0)
	if blur <= 0.0:
		fill(ci, p, c)
		return
	# CSS blur radius b = a Gaussian of sigma b / 2: half strength at the edge, about 2 % at 1.03 b
	var inner := offset_poly(p, -blur * 0.5)
	fill(ci, inner, _a(c, 0.95))
	ring(ci, inner, p, _a(c, 0.95), _a(c, 0.5))
	var mid := offset_poly(p, blur * 0.45)
	ring(ci, p, mid, _a(c, 0.5), _a(c, 0.16))
	ring(ci, mid, offset_poly(p, blur * 1.05), _a(c, 0.16), _a(c, 0.0))


## "drop-shadow(rgba(..) 0px 6px 0px) drop-shadow(..)" -> [{c, x, y, blur}] in paint order (first listed = nearest)
static func drop_shadows(filter: Variant) -> Array:
	var out: Array = []
	if filter == null:
		return out
	var s := String(filter)
	var i := s.find("drop-shadow(")
	while i >= 0:
		var depth := 0
		var j := i + 11
		while j < s.length():
			if s[j] == "(":
				depth += 1
			elif s[j] == ")":
				depth -= 1
				if depth == 0:
					break
			j += 1
		var sh := shadows(s.substr(i + 12, j - i - 12))
		if sh.size() > 0:
			out.push_front(sh[0])
		i = s.find("drop-shadow(", j)
	return out


# ------------------------------------------------------------------------------------------------ text

## the font of a computed style (font-family first name, weight, style, stretch, tabular numbers)
static func font(s: Dictionary) -> Font:
	var fam: String = String(s.get("fontFamily", "Archivo")).split(",")[0].strip_edges().trim_prefix("\"").trim_suffix("\"").trim_prefix("'").trim_suffix("'")
	var w := int(String(s.get("fontWeight", "400")).to_float())
	var it: bool = s.get("fontStyle", "normal") == "italic"
	var stretch := String(s.get("fontStretch", "100%")).to_float()
	var tnum: bool = String(s.get("fontVariantNumeric", "")).contains("tabular")
	var key := "%s|%d|%s|%s|%s" % [fam, w, it, stretch, tnum]
	if _fonts.has(key):
		return _fonts[key]
	var file := ""
	var vary := {}
	var embolden := 0.0
	match fam:
		"Ranchers":
			file = "ranchers"
		"Rajdhani":
			file = "rajdhani-700" if w >= 700 else "rajdhani-600"
		"Share Tech Mono":
			file = "sharetechmono"
		"Barlow Condensed":
			if it:
				file = "barlow-condensed-italic-700" if w >= 700 else "barlow-condensed-italic-600"
			else:
				file = "barlow-condensed-700" if w >= 700 else ("barlow-condensed-600" if w >= 600 else "barlow-condensed-500")
		_:
			file = "archivo"
			vary = {"wght": float(clampi(w, 100, 900)), "wdth": clampf(stretch, 62.0, 125.0)}
	var base := _base_font(file)
	var f: Font = base
	if not vary.is_empty() or tnum or (it and fam != "Barlow Condensed"):
		var fv := FontVariation.new()
		fv.base_font = base
		if not vary.is_empty():
			var ts := TextServerManager.get_primary_interface()
			var coords := {}
			for k: String in vary.keys():
				coords[ts.name_to_tag(k)] = vary[k]
			fv.variation_opentype = coords
		if tnum:
			fv.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("tnum"): 1}
		if it and fam != "Barlow Condensed":
			fv.variation_transform = Transform2D(Vector2(1, 0), Vector2(0.21, 1), Vector2.ZERO)   # synthesised oblique
		f = fv
	_fonts[key] = f
	return f


static func _base_font(file: String) -> FontFile:
	var key := "base|" + file
	if _fonts.has(key):
		return _fonts[key]
	var src: FontFile = load(FONT_DIR + file + ".woff2")
	var f: FontFile = src.duplicate()
	f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_ONE_QUARTER
	f.hinting = TextServer.HINTING_NONE
	f.force_autohinter = false
	f.antialiasing = TextServer.FONT_ANTIALIASING_GRAY
	f.multichannel_signed_distance_field = false
	f.generate_mipmaps = false
	_fonts[key] = f
	return f


static func font_px(s: Dictionary) -> float:
	return px(s.get("fontSize", "16px"))


static func letter_spacing(s: Dictionary) -> float:
	var v: String = s.get("letterSpacing", "normal")
	return 0.0 if v == "normal" else px(v)


static func transform_text(t: String, s: Dictionary) -> String:
	match s.get("textTransform", "none"):
		"uppercase": return t.to_upper()
		"lowercase": return t.to_lower()
	return t


## shaped glyphs of one line: {g: [[font_rid, index, x, y_off, advance]], w: width without letter spacing, n: glyphs}
static func shape(f: Font, size: float, text: String) -> Dictionary:
	var key := "%d|%.2f|%s" % [f.get_instance_id(), size, text]
	if _shape.has(key):
		return _shape[key]
	if _shape.size() > 6000:
		_shape.clear()
	var ts := TextServerManager.get_primary_interface()
	var isz := maxi(1, roundi(size * dpr))
	var k := size / float(isz)   # glyphs are rasterised at the device size and laid out in CSS px
	var sh := ts.create_shaped_text()
	ts.shaped_text_add_string(sh, text, f.get_rids(), isz, f.get_opentype_features())
	ts.shaped_text_shape(sh)
	var out: Array = []
	var x := 0.0
	for g: Dictionary in ts.shaped_text_get_glyphs(sh):
		var adv: float = float(g.get("advance", 0.0)) * float(g.get("repeat", 1))
		out.append([g.get("font_rid", RID()), int(g.get("index", 0)), x + float(g.get("offset", Vector2.ZERO).x), float(g.get("offset", Vector2.ZERO).y), adv, int(g.get("font_size", isz))])
		x += adv
	ts.free_rid(sh)
	var res := {"g": out, "w": x * k, "n": out.size(), "k": k, "isz": isz}
	_shape[key] = res
	return res


static func text_width(text: String, s: Dictionary) -> float:
	var sh := shape(font(s), font_px(s), transform_text(text, s))
	return float(sh["w"]) + letter_spacing(s) * int(sh["n"])


static func ascent(s: Dictionary) -> float:
	var isz := maxi(1, roundi(font_px(s) * dpr))
	return font(s).get_ascent(isz) * font_px(s) / float(isz)


static func descent(s: Dictionary) -> float:
	var isz := maxi(1, roundi(font_px(s) * dpr))
	return font(s).get_descent(isz) * font_px(s) / float(isz)


static func _run(ci: CanvasItem, sh: Dictionary, pos: Vector2, ls: float, c: Color, outline := 0.0) -> void:
	if c.a <= 0.003:
		return
	var ts := TextServerManager.get_primary_interface()
	var rid := ci.get_canvas_item()
	var k: float = sh["k"]
	var i := 0
	for g: Array in sh["g"]:
		var p := Vector2(pos.x + (g[2] * k + ls * i), pos.y + g[3] * k)
		if outline > 0.0:
			ts.font_draw_glyph_outline(g[0], rid, g[5], maxi(1, roundi(outline * dpr)), p / k, g[1], c)
		else:
			ts.font_draw_glyph(g[0], rid, g[5], p / k, g[1], c)
		i += 1


## Draw one line of text with its baseline at pos (left end). s: computed style (colour, font, letter-spacing,
## text-transform, text-shadow, -webkit-text-stroke). Returns the advance width.
static func text(ci: CanvasItem, pos: Vector2, t: String, s: Dictionary, alpha := 1.0, xf := Transform2D.IDENTITY) -> float:
	var str := transform_text(t, s)
	var sh := shape(font(s), font_px(s), str)
	var ls := letter_spacing(s)
	var k: float = sh["k"]
	# glyphs are drawn at the device font size: scale the canvas so they land in CSS px
	if absf(k - 1.0) > 0.0001:
		ci.draw_set_transform_matrix(xf * Transform2D(0.0, Vector2(k, k), 0.0, Vector2.ZERO))
	var tsh := shadows(s.get("textShadow"))
	for i in range(tsh.size() - 1, -1, -1):
		var d: Dictionary = tsh[i]
		var c: Color = _a(d["c"], alpha)
		var o := Vector2(d["x"], d["y"])
		if d["blur"] > 0.0:
			var b: float = d["blur"] * 0.45
			for q: Vector2 in [Vector2(-b, 0), Vector2(b, 0), Vector2(0, -b), Vector2(0, b), Vector2(-b, -b) * 0.7, Vector2(b, -b) * 0.7, Vector2(-b, b) * 0.7, Vector2(b, b) * 0.7]:
				_run(ci, sh, pos + o + q, ls, _a(c, 0.2))
		else:
			_run(ci, sh, pos + o, ls, c)
	var sw := px(s.get("webkitTextStrokeWidth", 0))
	var col := _a(color(s.get("color", "#fff")), alpha)
	if sw > 0.0:
		var sc := _a(color(s.get("webkitTextStrokeColor", "#000")), alpha)
		var first_stroke: bool = String(s.get("paintOrder", "normal")).begins_with("stroke")
		if first_stroke:
			_run(ci, sh, pos, ls, sc, sw * 0.5)
			_run(ci, sh, pos, ls, col)
		else:
			_run(ci, sh, pos, ls, col)
			_run(ci, sh, pos, ls, sc, sw * 0.5)
	else:
		_run(ci, sh, pos, ls, col)
	if absf(k - 1.0) > 0.0001:
		ci.draw_set_transform_matrix(xf)
	return float(sh["w"]) + ls * int(sh["n"])


## cut a line to max_w with an ellipsis (text-overflow: ellipsis)
static func ellipsis(t: String, s: Dictionary, max_w: float) -> String:
	if text_width(t, s) <= max_w + 0.5:
		return t
	var lo := 0
	var hi := t.length()
	while lo < hi:
		var mid := (lo + hi + 1) / 2
		if text_width(t.substr(0, mid) + "…", s) <= max_w:
			lo = mid
		else:
			hi = mid - 1
	return t.substr(0, lo) + "…"


## greedy line wrap (white-space: normal) to max_w
static func wrap(t: String, s: Dictionary, max_w: float) -> PackedStringArray:
	var out := PackedStringArray()
	var cur := ""
	for word: String in t.split(" ", false):
		var tryl := word if cur == "" else cur + " " + word
		if cur != "" and text_width(tryl, s) > max_w:
			out.append(cur)
			cur = word
		else:
			cur = tryl
	if cur != "":
		out.append(cur)
	return out


# ------------------------------------------------------------------------------------------------ svg / pictures

static func _svg_size(svg: String) -> Vector2:
	var w := _attr(svg, "width").to_float()
	var h := _attr(svg, "height").to_float()
	if w > 0.0 and h > 0.0:
		return Vector2(w, h)
	var vb := _attr(svg, "viewBox").replace(",", " ").split(" ", false)
	if vb.size() == 4:
		return Vector2(vb[2].to_float(), vb[3].to_float())
	return Vector2(24, 24)


static func _attr(svg: String, name: String) -> String:
	var end := svg.find(">")
	var head := svg.substr(0, end)
	for q: String in ["\"", "'"]:
		var i := head.find(" " + name + "=" + q)
		if i >= 0:
			var a := i + name.length() + 3
			return head.substr(a, head.find(q, a) - a)
	return ""


static func _rgb_to_hex(svg: String) -> String:
	# ThorVG reads #RRGGBB; computed colours arrive as rgb() / rgba(). An rgba() alpha multiplies the tag's own
	# fill-opacity / stroke-opacity (the capture writes both: fill="rgba(.., 0.07)" fill-opacity="1").
	var re := RegEx.new()
	re.compile("(fill|stroke|color|stop-color)=\"(rgba?\\([^\"]*\\))\"")
	var re_tag := RegEx.new()
	re_tag.compile("<[^>]+>")
	var out := ""
	var last := 0
	for tm: RegExMatch in re_tag.search_all(svg):
		out += svg.substr(last, tm.get_start() - last)
		var tag := tm.get_string()
		var ms := re.search_all(tag)
		for i in range(ms.size() - 1, -1, -1):
			var m := ms[i]
			var prop := m.get_string(1)
			var c := color(m.get_string(2))
			var rep := "%s=\"%s\"" % [prop, hex(c)]
			tag = tag.substr(0, m.get_start()) + rep + tag.substr(m.get_end())
			if c.a < 0.999 and (prop == "fill" or prop == "stroke" or prop == "stop-color"):
				var oprop := ("stop-opacity" if prop == "stop-color" else prop + "-opacity")
				var ro := RegEx.new()
				ro.compile(" " + oprop + "=\"([^\"]*)\"")
				var om := ro.search(tag)
				var f := 1.0
				if om != null:
					f = om.get_string(1).to_float()
					tag = tag.substr(0, om.get_start()) + tag.substr(om.get_end())
				tag = tag.replace(rep, rep + " %s=\"%s\"" % [oprop, c.a * f])
		out += tag
		last = tm.get_end()
	out += svg.substr(last)
	return out


## rasterise inline SVG markup (root <svg viewBox=..>) into a w x h CSS px picture. col replaces currentColor.
## filt: a CSS filter list applied to the picture (grayscale / brightness / contrast).
static func svg_tex(svg: String, w: float, h: float, col: Variant = null, filt := "") -> Texture2D:
	if w <= 0.0 or h <= 0.0:
		return null
	var cs := hex(color(col)) if col != null else ""
	var key := "%d|%.2f|%.2f|%s|%s|%.2f" % [svg.hash(), w, h, cs, filt, dpr]
	if _svg.has(key):
		return _svg[key]
	var body := svg
	if cs != "":
		body = body.replace("currentColor", cs).replace("currentcolor", cs)
	body = body.replace("var(--ink)", "#15121C")
	body = _rgb_to_hex(body)
	var end := body.find(">")
	var head := body.substr(0, end)
	var vb := _attr(body, "viewBox")
	var par := _attr(body, "preserveAspectRatio")
	var W := maxi(1, roundi(w * dpr))
	var H := maxi(1, roundi(h * dpr))
	var new_head := "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\"" % [W, H]
	if vb != "":
		new_head += " viewBox=\"%s\"" % vb
	if par != "":
		new_head += " preserveAspectRatio=\"%s\"" % par
	if head.contains("overflow=\"visible\""):
		new_head += " overflow=\"visible\""
	body = new_head + body.substr(end)
	var img := Image.new()
	var err := img.load_svg_from_string(body, 1.0)
	var tex: Texture2D = null
	if err == OK and not img.is_empty():
		if filt != "":
			filter_image(img, filt)
		tex = ImageTexture.create_from_image(img)
	_svg[key] = tex
	return tex


## CSS filter functions that recolour (grayscale, brightness, contrast, saturate, opacity) applied to an image
static func filter_image(img: Image, filt: String) -> void:
	img.convert(Image.FORMAT_RGBA8)
	var ops: Array = []
	for part: String in split_top(filt, " "):
		var a := part.find("(")
		if a < 0:
			continue
		var fn := part.substr(0, a)
		var arg := part.substr(a + 1).trim_suffix(")")
		if fn in ["grayscale", "brightness", "contrast", "saturate"]:
			ops.append([fn, arg.to_float() / (100.0 if arg.ends_with("%") else 1.0)])
	if ops.is_empty():
		return
	var d := img.get_data()
	for i in range(0, d.size(), 4):
		if d[i + 3] == 0:
			continue
		var r := d[i] / 255.0
		var g := d[i + 1] / 255.0
		var b := d[i + 2] / 255.0
		for op: Array in ops:
			var v: float = op[1]
			match op[0]:
				"grayscale":
					var l := 0.2126 * r + 0.7152 * g + 0.0722 * b
					r = lerpf(r, l, v)
					g = lerpf(g, l, v)
					b = lerpf(b, l, v)
				"brightness":
					r *= v
					g *= v
					b *= v
				"contrast":
					r = (r - 0.5) * v + 0.5
					g = (g - 0.5) * v + 0.5
					b = (b - 0.5) * v + 0.5
				"saturate":
					var l2 := 0.2126 * r + 0.7152 * g + 0.0722 * b
					r = lerpf(l2, r, v)
					g = lerpf(l2, g, v)
					b = lerpf(l2, b, v)
			r = clampf(r, 0.0, 1.0)
			g = clampf(g, 0.0, 1.0)
			b = clampf(b, 0.0, 1.0)
		d[i] = roundi(r * 255.0)
		d[i + 1] = roundi(g * 255.0)
		d[i + 2] = roundi(b * 255.0)
	img.set_data(img.get_width(), img.get_height(), false, Image.FORMAT_RGBA8, d)


static func filtered(tex: Texture2D, filt: String) -> Texture2D:
	if tex == null or filt == "":
		return tex
	var key := "%d|%s" % [tex.get_instance_id(), filt]
	if _filt.has(key):
		return _filt[key]
	var img := tex.get_image()
	filter_image(img, filt)
	var t := ImageTexture.create_from_image(img)
	_filt[key] = t
	return t


## white copy of a picture's alpha (for filter: drop-shadow on pictures and icons)
static func silhouette(tex: Texture2D) -> Texture2D:
	if tex == null:
		return null
	var key := tex.get_instance_id()
	if _sil.has(key):
		return _sil[key]
	var img := tex.get_image()
	img.convert(Image.FORMAT_RGBA8)
	var d := img.get_data()
	for i in range(0, d.size(), 4):
		d[i] = 255
		d[i + 1] = 255
		d[i + 2] = 255
	img.set_data(img.get_width(), img.get_height(), false, Image.FORMAT_RGBA8, d)
	var t := ImageTexture.create_from_image(img)
	_sil[key] = t
	return t


## a picture in a box with its CSS filter: drop-shadow() chain painted first, recolouring filters applied to the pixels
static func picture(ci: CanvasItem, tex: Texture2D, r: Rect2, filter_s := "", alpha := 1.0) -> void:
	if tex == null or r.size.x <= 0.0 or r.size.y <= 0.0:
		return
	var recolour := ""
	for part: String in split_top(filter_s, " "):
		if not part.begins_with("drop-shadow") and part.contains("("):
			recolour += (" " if recolour != "" else "") + part
	var t := filtered(tex, recolour) if recolour != "" else tex
	var ds := drop_shadows(filter_s)
	if not ds.is_empty():
		var sil := silhouette(t)
		for d: Dictionary in ds:
			var c: Color = _a(d["c"], alpha)
			var rr := Rect2(r.position + Vector2(d["x"], d["y"]), r.size)
			if d["blur"] > 0.0:
				var b: float = d["blur"] * 0.5
				for q: Vector2 in [Vector2(-b, 0), Vector2(b, 0), Vector2(0, -b), Vector2(0, b), Vector2(-b, -b) * 0.7, Vector2(b, -b) * 0.7, Vector2(-b, b) * 0.7, Vector2(b, b) * 0.7]:
					ci.draw_texture_rect(sil, Rect2(rr.position + q, rr.size), false, _a(c, 0.16))
			else:
				ci.draw_texture_rect(sil, rr, false, c)
	ci.draw_texture_rect(t, r, false, Color(1, 1, 1, alpha))


## object-fit: contain placement of a w x h picture in a box; object-position as fractions (0.5, 0.5 = centre)
static func contain(box: Rect2, sz: Vector2, posx := 0.5, posy := 0.5) -> Rect2:
	if sz.x <= 0.0 or sz.y <= 0.0:
		return box
	var k := minf(box.size.x / sz.x, box.size.y / sz.y)
	var d := sz * k
	return Rect2(box.position + Vector2((box.size.x - d.x) * posx, (box.size.y - d.y) * posy), d)


# ------------------------------------------------------------------------------------------------ mask-image

## colour of one gradient layer at box point p (r = the box); linear, repeating-linear and radial gradients
static func layer_at(L: Dictionary, r: Rect2, p: Vector2, tile := Vector2.ZERO) -> Color:
	match String(L.get("type", "")):
		"linear":
			var ang: float = L["angle"]
			var dir := Vector2(sin(ang), -cos(ang))
			var box := r.size if tile == Vector2.ZERO else tile
			var q := p - r.position
			if tile != Vector2.ZERO:
				q = Vector2(fposmod(q.x, tile.x), fposmod(q.y, tile.y))
			var glen := absf(box.x * dir.x) + absf(box.y * dir.y)
			var st := _stops(L["parts"], L["from"], glen)
			var t := (q - box * 0.5).dot(dir) + glen * 0.5
			if L["repeat"] and st.size() > 1:
				var f0: float = st[0][1]
				var span: float = st[st.size() - 1][1] - f0
				if span > 0.001:
					t = f0 + fposmod(t - f0, span)
			return ramp_at(st, t)
		"radial":
			var g := _radial_geom(L, r)
			var q2: Vector2 = (p - (g[0] as Vector2)) / (g[1] as Vector2)
			if tile != Vector2.ZERO:
				# a tiled radial (dots): circle in each tile, px stops
				var c := Vector2(fposmod(p.x - r.position.x, tile.x), fposmod(p.y - r.position.y, tile.y)) - tile * 0.5
				var st2 := _stops(L["parts"], L["from"], 1.0)
				return ramp_at(st2, c.length())
			return ramp_at(g[2], q2.length())
	return Color(0, 0, 0, 0)


## [centre, radius (Vector2), stops relative to the radius] of a radial-gradient layer in box r
static func _radial_geom(L: Dictionary, r: Rect2) -> Array:
	var shape: String = L["shape"]
	var centre := r.position + r.size * 0.5
	var at := shape.find("at ")
	var size_part := shape.substr(0, at).strip_edges() if at >= 0 else shape
	if at >= 0:
		var cp := split_top(shape.substr(at + 3), " ")
		if cp.size() >= 2:
			centre = r.position + Vector2(length(cp[0], r.size.x), length(cp[1], r.size.y))
	var sp := split_top(size_part.replace("ellipse", "").replace("circle", "").strip_edges(), " ")
	var rel := centre - r.position
	var dx := maxf(rel.x, r.size.x - rel.x)
	var dy := maxf(rel.y, r.size.y - rel.y)
	var rad := Vector2(dx, dy) * sqrt(2.0)
	if sp.size() >= 2 and (sp[0].ends_with("%") or sp[0].ends_with("px")):
		rad = Vector2(length(sp[0], r.size.x), length(sp[1], r.size.y))
	elif sp.size() == 1 and sp[0].ends_with("px"):
		rad = Vector2(px(sp[0]), px(sp[0]))
	elif size_part.contains("closest-side"):
		rad = Vector2(minf(rel.x, r.size.x - rel.x), minf(rel.y, r.size.y - rel.y))
	elif size_part.contains("farthest-side"):
		rad = Vector2(dx, dy)
	elif size_part.contains("circle"):
		var d := Vector2(dx, dy).length()
		rad = Vector2(d, d)
	var st := _stops(L["parts"], L["from"], 0.0)
	for e: Array in st:
		if e[1] > 1.5:
			e[1] = e[1] / maxf(rad.x, 0.001)
	return [centre, Vector2(maxf(rad.x, 0.001), maxf(rad.y, 0.001)), st]


## a box whose CSS has mask-image (gradients only): each background layer drawn as one triangle grid over the box
## whose vertex alpha carries the mask (smooth radial / linear masks); smooth gradients are evaluated per vertex,
## tiled ones (the dot screens) are a repeated tile texture
const _MG := Vector2i(48, 28)


static func masked_box(ci: CanvasItem, r: Rect2, s: Dictionary, alpha: float) -> void:
	var gkey := "mgrid|%.1f|%.1f|%s" % [r.size.x, r.size.y, s.get("maskImage", "")]
	if not _img.has(gkey):
		var pts := PackedVector2Array()
		var m := PackedFloat32Array()
		var rr := Rect2(Vector2.ZERO, r.size)
		for y in _MG.y + 1:
			for x in _MG.x + 1:
				var p := Vector2(r.size.x * x / _MG.x, r.size.y * y / _MG.y)
				pts.append(p)
				var mv := 1.0
				for mk: String in split_top(s.get("maskImage", "")):
					mv *= layer_at(_layer(mk), rr, p).a
				m.append(mv)
		var idx := PackedInt32Array()
		for y in _MG.y:
			for x in _MG.x:
				var i0 := y * (_MG.x + 1) + x
				idx.append_array([i0, i0 + 1, i0 + _MG.x + 2, i0, i0 + _MG.x + 2, i0 + _MG.x + 1])
		_img[gkey] = [pts, m, idx]
	var g: Array = _img[gkey]
	var pts0: PackedVector2Array = g[0]
	var mask: PackedFloat32Array = g[1]
	var idx0: PackedInt32Array = g[2]
	var pts2 := PackedVector2Array()
	for p in pts0:
		pts2.append(p + r.position)
	var layers := split_top(s.get("backgroundImage", ""))
	var sizes := split_top(s.get("backgroundSize", "auto"))
	var rr2 := Rect2(Vector2.ZERO, r.size)
	var rid := ci.get_canvas_item()
	for i in range(layers.size() - 1, -1, -1):
		var L := _layer(layers[i])
		var sz: String = sizes[i % sizes.size()] if not sizes.is_empty() else "auto"
		var tile := Vector2.ZERO if (sz == "auto" or sz == "auto auto") else pair(sz, r.size.x, r.size.y)
		var cols := PackedColorArray()
		var uvs := PackedVector2Array()
		var tex: Texture2D = null
		if tile != Vector2.ZERO:
			var tk := "mtile|%s|%s|%.2f" % [layers[i], sz, dpr]
			if not _img.has(tk):
				var tw := maxi(1, roundi(tile.x * dpr))
				var th := maxi(1, roundi(tile.y * dpr))
				var img := Image.create(tw, th, false, Image.FORMAT_RGBA8)
				for y in th:
					for x in tw:
						img.set_pixel(x, y, layer_at(L, Rect2(Vector2.ZERO, tile), Vector2((x + 0.5) / dpr, (y + 0.5) / dpr), tile))
				var ct := CanvasTexture.new()
				ct.diffuse_texture = ImageTexture.create_from_image(img)
				ct.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
				_img[tk] = ct
			tex = _img[tk]
			for k in pts0.size():
				cols.append(Color(1, 1, 1, mask[k] * alpha))
				uvs.append(pts0[k] / tile)
		else:
			for k in pts0.size():
				var c := layer_at(L, rr2, pts0[k])
				c.a *= mask[k] * alpha
				cols.append(c)
		RenderingServer.canvas_item_add_triangle_array(rid, idx0, pts2, cols, uvs, PackedInt32Array(), PackedFloat32Array(), tex.get_rid() if tex != null else RID())
