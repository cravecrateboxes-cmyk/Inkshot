class_name InkDom
extends Control
## A painted element tree for the Inkbolt UI port: the same boxes the browser lays out for Inkbolt's HTML, each with
## its computed CSS (see InkCss), painted in document order. Two sources feed it:
##   - layouts captured from the running Inkbolt page (assets/ui/layout/*.json: every element's layout box with all
##     transforms off, its transform matrix and origin, computed style, text line boxes, inline SVG): HUD and menus;
##   - element lists built in code by the screens that lay out dynamic content (field kit).
## An element is a Dictionary:
##   i, p (parent index), tag, id, cls, l [x, y, w, h] (layout box, CSS px, page coordinates), s {computed style},
##   txt [[x, baseline y, string], ...], svg (markup), thumb ("gun:rivet@blue": an InkThumbs picture, on <img>),
##   tf / to (CSS transform matrix + origin), persp / po (perspective of a parent), bf / af (pseudo-element styles),
##   vis 0 (visibility: hidden), hide (bool, set by the screens), clip (bool: children are cut to the box), hit (String:
##   what a click on it means).
## Layers: an element with a 3D transform is painted flat into its own SubViewport and shown through the projective
## map CSS gives it (shaders/ui/homography.gdshader); a clipping element (scroll pane) becomes a child Control with
## clip_contents. Layers repaint only when asked (refresh / refresh_el), so a still HUD costs nothing per frame.

const MARGIN := 48.0   # CSS px kept round a 3D layer for its shadows and glows

var els: Array = []
var kids := {}
var by_id := {}
var layer_roots := {}        # element index -> {kind, node, content, vp, inv (Basis), quad}
var _layer_of: PackedInt32Array
var dpr := 1.0
## called for <canvas> elements and elements with a "custom" key: func(ci: CanvasItem, el: Dictionary, rect: Rect2, alpha: float)
var custom_paint := Callable()


class Painter extends Control:
	var dom: InkDom
	var root_i := -1
	var origin := Vector2.ZERO
	func _draw() -> void:
		if dom != null:
			dom._paint_layer(self, root_i, origin)


static func load_layout(name: String) -> Dictionary:
	var path := "res://assets/ui/layout/%s.json" % name
	if not FileAccess.file_exists(path):
		push_error("InkDom: no layout " + path)
		return {"w": 1280, "h": 720, "els": []}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d if d is Dictionary else {"w": 1280, "h": 720, "els": []}


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Set the element list. Indices `i` / `p` must be consistent (i == position in the array).
func set_doc(list: Array) -> void:
	els = list
	kids.clear()
	by_id.clear()
	for e: Dictionary in els:
		var i: int = int(e["i"])
		var p: int = int(e.get("p", -1))
		if not kids.has(p):
			kids[p] = []
		kids[p].append(i)
		if e.get("id") != null and String(e["id"]) != "":
			by_id[String(e["id"])] = e
		_prepare(e)
	for p2: int in kids.keys():
		var arr: Array = kids[p2]
		var neg: Array = []
		var rest: Array = []
		var pos: Array = []
		for i2: int in arr:
			var z: String = els[i2]["s"].get("zIndex", "auto")
			if z != "auto" and z.to_int() < 0:
				neg.append(i2)
			elif z != "auto" and z.to_int() > 0 and els[i2]["s"].get("position", "static") != "static":
				pos.append(i2)
			else:
				rest.append(i2)
		kids[p2] = [neg, rest, pos]
	_build_layers()
	refresh()


func el(id: String) -> Dictionary:
	return by_id.get(id, {})


func _prepare(e: Dictionary) -> void:
	if not e.has("s"):
		e["s"] = {}
	# captured text: line boxes -> baselines
	if not e.has("txt") and e.has("tr") and e.has("lines"):
		var out: Array = []
		var asc := InkCss.ascent(e["s"])
		var tr: Array = e["tr"]
		var lines: Array = e["lines"]
		for k in mini(tr.size(), lines.size()):
			var rects: Array = tr[k]
			var ls: Array = lines[k]
			for j in mini(rects.size(), ls.size()):
				var raw: String = ls[j]
				var t := raw.strip_edges()
				if t == "":
					continue
				var x: float = rects[j][0]
				if raw.begins_with(" ") and j == 0:
					# a kept leading space is part of the line box
					var wt := InkCss.text_width(t, e["s"])
					var ws := InkCss.text_width(" " + t, e["s"])
					if absf(ws - float(rects[j][2])) < absf(wt - float(rects[j][2])):
						x += ws - wt
				out.append([x, float(rects[j][1]) + asc, t])
		e["txt"] = out
	if e.has("tf") and not e.has("_m"):
		e["_m"] = InkCss.matrix(e["tf"])
		e["_o"] = InkCss.pair(e.get("to", "0px 0px"))


# ------------------------------------------------------------------------------------------------ layers

func _is_persp(e: Dictionary) -> bool:
	return e.get("_m") is Projection


func _is_clip(e: Dictionary) -> bool:
	if e.get("clip", false):
		return true
	if not e.has("scroll"):
		return false
	var oy: String = e["s"].get("overflowY", "visible")
	return oy == "auto" or oy == "scroll" or oy == "hidden"


func _build_layers() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	layer_roots.clear()
	_layer_of = PackedInt32Array()
	_layer_of.resize(els.size())
	for e: Dictionary in els:
		var i: int = int(e["i"])
		var p: int = int(e.get("p", -1))
		var parent_layer: int = -1 if p < 0 else _layer_of[p]
		if _is_persp(e) or _is_clip(e):
			_layer_of[i] = i
			_make_layer(e, parent_layer)
		else:
			_layer_of[i] = parent_layer


func _layer_content(li: int) -> Control:
	return self if li < 0 else layer_roots[li]["content"]


func _layer_origin(li: int) -> Vector2:
	return Vector2.ZERO if li < 0 else layer_roots[li]["origin"]


func _make_layer(e: Dictionary, parent_layer: int) -> void:
	var i: int = int(e["i"])
	var l := Rect2(e["l"][0], e["l"][1], e["l"][2], e["l"][3])
	var parent := _layer_content(parent_layer)
	var porg := _layer_origin(parent_layer)
	if _is_persp(e):
		var H := homography(e)
		var quad := PackedVector2Array()
		for c: Vector2 in [Vector2(-MARGIN, -MARGIN), Vector2(l.size.x + MARGIN, -MARGIN), l.size + Vector2(MARGIN, MARGIN), Vector2(-MARGIN, l.size.y + MARGIN)]:
			var q := H * Vector3(c.x, c.y, 1.0)
			quad.append(Vector2(q.x, q.y) / q.z)
		var bb := Rect2(quad[0], Vector2.ZERO)
		for q2 in quad:
			bb = bb.expand(q2)
		bb = bb.grow(2.0)
		var holder := ColorRect.new()
		holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.position = bb.position - porg
		holder.size = bb.size
		var mat := ShaderMaterial.new()
		mat.shader = load("res://shaders/ui/homography.gdshader")
		holder.material = mat
		var xn := Node2D.new()
		parent.add_child(xn)
		xn.add_child(holder)
		var vp := SubViewport.new()
		vp.transparent_bg = true
		vp.disable_3d = true
		vp.msaa_2d = Viewport.MSAA_4X
		vp.size = Vector2i(maxi(2, int(ceil((l.size.x + 2.0 * MARGIN) * dpr))), maxi(2, int(ceil((l.size.y + 2.0 * MARGIN) * dpr))))
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		holder.add_child(vp)
		var content := Painter.new()
		content.dom = self
		content.root_i = i
		content.scale = Vector2(dpr, dpr)
		content.mouse_filter = Control.MOUSE_FILTER_IGNORE
		vp.add_child(content)
		var org := l.position - Vector2(MARGIN, MARGIN)
		content.origin = org
		mat.set_shader_parameter("u_tex", vp.get_texture())
		mat.set_shader_parameter("u_inv", H.inverse())
		mat.set_shader_parameter("u_origin", bb.position)
		mat.set_shader_parameter("u_box", Vector3(MARGIN, l.size.x, l.size.y))
		layer_roots[i] = {"kind": "persp", "node": holder, "content": content, "vp": vp, "origin": org, "inv": H.inverse(), "mat": mat, "xn": xn}
	else:
		var pane := Painter.new()
		pane.dom = self
		pane.root_i = i
		pane.clip_contents = true
		pane.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pane.position = l.position - porg
		pane.size = l.size
		pane.origin = l.position
		var xn2 := Node2D.new()
		parent.add_child(xn2)
		xn2.add_child(pane)
		layer_roots[i] = {"kind": "clip", "node": pane, "content": pane, "origin": l.position, "xn": xn2}


## the projective map of a 3D-transformed element: its own box coordinates -> page coordinates (x, y, w).
## CSS: transform about transform-origin, then the parent's perspective about its perspective-origin.
func homography(e: Dictionary) -> Basis:
	var l := Rect2(e["l"][0], e["l"][1], e["l"][2], e["l"][3])
	var M: Projection = e["_m"]
	var o: Vector2 = e.get("_o", Vector2.ZERO)
	var d := 0.0
	var c := Vector2.ZERO
	var p: int = int(e.get("p", -1))
	if p >= 0 and els[p].has("persp"):
		d = InkCss.px(els[p]["persp"])
		var pl: Array = els[p]["l"]
		c = Vector2(pl[0], pl[1]) + InkCss.pair(els[p].get("po", "50% 50%"), pl[2], pl[3])
	elif e.has("persp_d"):
		d = float(e["persp_d"])
		c = e["persp_c"]
	var cols: Array = []
	for basis_v: Vector3 in [Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)]:
		# local (x, y, 0, w) -> about the origin
		var v := Vector4(basis_v.x - o.x * basis_v.z, basis_v.y - o.y * basis_v.z, 0.0, basis_v.z)
		var q: Vector4 = M * v
		var X := q.x + (o.x + l.position.x) * q.w
		var Y := q.y + (o.y + l.position.y) * q.w
		var W := q.w
		if d > 0.0:
			var W2 := W - q.z / d
			X = (X - c.x * W) + c.x * W2
			Y = (Y - c.y * W) + c.y * W2
			W = W2
		cols.append(Vector3(X, Y, W))
	return Basis(cols[0], cols[1], cols[2])


## repaint everything (after changing elements)
func refresh() -> void:
	queue_redraw()
	for k: int in layer_roots.keys():
		_touch(k)


## repaint the layer that holds this element (and the layers above it when it is a 3D one)
func refresh_el(e: Dictionary) -> void:
	if e.is_empty():
		return
	var li := _layer_of[int(e["i"])]
	if li < 0:
		queue_redraw()
	else:
		_touch(li)
		var p: int = int(els[li].get("p", -1))
		while p >= 0:
			var pl := _layer_of[p]
			if pl < 0:
				break
			if layer_roots[pl]["kind"] == "persp":
				(layer_roots[pl]["vp"] as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE
			p = int(els[pl].get("p", -1))


func _touch(li: int) -> void:
	var L: Dictionary = layer_roots[li]
	(L["content"] as Control).queue_redraw()
	# a clip pane inside a 3D layer: that layer's picture must be rendered again
	var k := li
	while k >= 0:
		var R: Dictionary = layer_roots[k]
		if R["kind"] == "persp":
			(R["vp"] as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE
		var p: int = int(els[k].get("p", -1))
		k = -1 if p < 0 else _layer_of[p]


# ------------------------------------------------------------------------------------------------ painting

func _draw() -> void:
	_paint_layer(self, -1, Vector2.ZERO)


func _paint_layer(ci: CanvasItem, root_i: int, org: Vector2) -> void:
	if els.is_empty():
		return
	InkCss.dpr = dpr   # screens with different capture sizes share the painter's rasterisation scale
	if root_i < 0:
		for group: Array in kids.get(-1, [[], [], []]):
			for i: int in group:
				_paint(ci, i, Transform2D.IDENTITY, 1.0, org, -1, {})
	else:
		# the alpha of the ancestors outside this layer
		var a := 1.0
		var p: int = int(els[root_i].get("p", -1))
		while p >= 0:
			if els[p].get("vis", 1) == 0 or els[p].get("hide", false):
				return
			a *= String(els[p]["s"].get("opacity", "1")).to_float()
			p = int(els[p].get("p", -1))
		_paint(ci, root_i, Transform2D.IDENTITY, a, org, root_i, {})
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)


func _paint(ci: CanvasItem, i: int, xf: Transform2D, alpha: float, org: Vector2, layer: int, ctx: Dictionary) -> void:
	var e: Dictionary = els[i]
	if e.get("hide", false):
		if _layer_of[i] == i and i != layer:
			(layer_roots[i]["node"] as CanvasItem).visible = false
		return
	if _layer_of[i] != layer and i != layer:
		# another layer's root: its own node paints it
		if _layer_of[i] == i:
			var L: Dictionary = layer_roots[i]
			(L["node"] as CanvasItem).visible = e.get("vis", 1) != 0
			# the 2D transforms of the ancestors (and a clip pane's own) carry the whole layer
			var t := xf
			var m0: Variant = e.get("_m")
			if L["kind"] == "clip" and m0 is Transform2D:
				var o0: Vector2 = Vector2(float(e["l"][0]) - org.x, float(e["l"][1]) - org.y) + (e.get("_o", Vector2.ZERO) as Vector2)
				t = xf * Transform2D(0.0, o0) * (m0 as Transform2D) * Transform2D(0.0, -o0)
			(L["xn"] as Node2D).transform = t
			if L["kind"] == "persp":
				(L["mat"] as ShaderMaterial).set_shader_parameter("u_alpha", 1.0)
		return
	var s: Dictionary = e["s"]
	var hidden: bool = e.get("vis", 1) == 0
	var a := alpha * String(s.get("opacity", "1")).to_float()
	if a <= 0.003:
		return
	var l := Rect2(float(e["l"][0]) - org.x, float(e["l"][1]) - org.y, e["l"][2], e["l"][3])
	var m: Variant = e.get("_m")
	if m is Transform2D and i != layer:
		var o: Vector2 = l.position + (e.get("_o", Vector2.ZERO) as Vector2)
		xf = xf * Transform2D(0.0, o) * (m as Transform2D) * Transform2D(0.0, -o)
	ci.draw_set_transform_matrix(xf)
	var tag: String = e.get("tag", "div")
	var filt: String = s.get("filter", "")
	var c2 := ctx
	if filt != "" and tag != "svg" and tag != "img":
		c2 = ctx.duplicate()
		if filt.contains("#fkInk"):
			c2["wobble"] = l.position
		var ds := InkCss.drop_shadows(filt)
		if not ds.is_empty():
			c2["drop"] = ds
		var rec := _recolour(filt)
		if rec != "":
			c2["recolour"] = (String(ctx.get("recolour", "")) + " " + rec).strip_edges()
	if not hidden:
		if tag == "svg":
			if _has_paint(s):   # an <svg> with its own CSS box (background, clip-path): the box first
				InkCss.box(ci, l, s, a, {"own_opacity": false})
			var f2 := (filt + " " + String(ctx.get("recolour", ""))).strip_edges()
			if e.has("svg"):
				InkCss.picture(ci, InkCss.svg_tex(e["svg"], l.size.x, l.size.y, s.get("color", "#fff"), _recolour(f2)), l, _drops_only(f2), a)
		elif tag == "img":
			var key := _thumb_of(e)
			if key != "":
				var k := key.find(":")
				var tex := InkThumbs.pic(key.substr(0, k), key.substr(k + 1))
				if tex != null:
					var op := String(s.get("objectPosition", "50% 50%")).split(" ", false)
					var fit := InkCss.contain(l, tex.get_size(), op[0].to_float() / 100.0, (op[1].to_float() if op.size() > 1 else 50.0) / 100.0)
					InkCss.picture(ci, tex, fit, (filt + " " + String(ctx.get("recolour", ""))).strip_edges(), a)
		elif tag == "canvas" or e.has("custom"):
			if custom_paint.is_valid():
				custom_paint.call(ci, e, l, a)
		else:
			var opt := {"own_opacity": false}
			if c2.has("wobble"):
				opt["wobble"] = c2["wobble"]
			if c2.has("drop") and _has_paint(s):
				opt["drop"] = c2["drop"]
				c2 = c2.duplicate()
				c2.erase("drop")
			if _has_paint(s):
				InkCss.box(ci, l, s, a, opt)
	if tag == "svg" or tag == "canvas":
		return
	var groups: Array = kids.get(i, [[], [], []])
	var bf: Variant = e.get("bf")
	var af: Variant = e.get("af")
	var bf_neg: bool = bf != null and _z(bf) < 0
	var af_neg: bool = af != null and _z(af) < 0
	if not hidden:
		if bf_neg:
			c2 = _pseudo(ci, e, bf, true, l, xf, a, c2)
		if af_neg:
			c2 = _pseudo(ci, e, af, false, l, xf, a, c2)
	for k2: int in groups[0]:
		_paint(ci, k2, xf, a, org, layer, c2)
	if not hidden:
		if bf != null and not bf_neg:
			c2 = _pseudo(ci, e, bf, true, l, xf, a, c2)
		ci.draw_set_transform_matrix(xf)
		_text(ci, e, s, a, org, xf)
	for k3: int in groups[1]:
		_paint(ci, k3, xf, a, org, layer, c2)
	if not hidden and af != null and not af_neg:
		c2 = _pseudo(ci, e, af, false, l, xf, a, c2)
	for k4: int in groups[2]:
		_paint(ci, k4, xf, a, org, layer, c2)


static func _z(ps: Dictionary) -> int:
	var z: String = ps.get("zIndex", "auto")
	return 0 if z == "auto" else z.to_int()


static func _has_paint(s: Dictionary) -> bool:
	return s.has("backgroundColor") or s.has("backgroundImage") or s.has("boxShadow") or s.has("borderTopWidth") or s.has("borderBottomWidth") or s.has("borderLeftWidth") or s.has("borderRightWidth") or s.has("outlineWidth")


static func _recolour(filt: String) -> String:
	var out := ""
	for part: String in InkCss.split_top(filt, " "):
		if part.begins_with("grayscale") or part.begins_with("brightness") or part.begins_with("contrast") or part.begins_with("saturate"):
			out += (" " if out != "" else "") + part
	return out


static func _drops_only(filt: String) -> String:
	var out := ""
	var i := filt.find("drop-shadow(")
	while i >= 0:
		var depth := 0
		var j := i + 11
		while j < filt.length():
			if filt[j] == "(":
				depth += 1
			elif filt[j] == ")":
				depth -= 1
				if depth == 0:
					break
			j += 1
		out += (" " if out != "" else "") + filt.substr(i, j - i + 1)
		i = filt.find("drop-shadow(", j)
	return out


func _thumb_of(e: Dictionary) -> String:
	if e.has("thumb"):
		return e["thumb"]
	var p: int = int(e.get("p", -1))
	if p >= 0 and els[p].has("thumb"):
		return els[p]["thumb"]
	return ""


## a ::before / ::after box. Absolute ones sit at their computed offsets in the element's padding box; in-flow ones
## in a flex row sit at the start / end of the content box.
func _pseudo(ci: CanvasItem, e: Dictionary, ps: Dictionary, before: bool, l: Rect2, xf: Transform2D, a: float, ctx: Dictionary) -> Dictionary:
	var s: Dictionary = e["s"]
	var w := InkCss.px(ps.get("width", "0"))
	var h := InkCss.px(ps.get("height", "0"))
	if String(ps.get("width", "auto")) == "auto" or String(ps.get("height", "auto")) == "auto":
		if String(ps.get("width", "auto")) == "auto":
			w = 0.0
		if String(ps.get("height", "auto")) == "auto":
			h = 0.0
	var bl := InkCss.px(s.get("borderLeftWidth", 0))
	var bt := InkCss.px(s.get("borderTopWidth", 0))
	var r := Rect2()
	if ps.get("position", "static") == "absolute" or ps.get("position", "static") == "fixed":
		var left: String = ps.get("left", "auto")
		var top: String = ps.get("top", "auto")
		var x := l.position.x + bl + (InkCss.px(left) if left != "auto" else 0.0)
		var y := l.position.y + bt + (InkCss.px(top) if top != "auto" else 0.0)
		if left == "auto" and String(ps.get("right", "auto")) != "auto":
			x = l.end.x - InkCss.px(s.get("borderRightWidth", 0)) - InkCss.px(ps["right"]) - w
		if top == "auto" and String(ps.get("bottom", "auto")) != "auto":
			y = l.end.y - InkCss.px(s.get("borderBottomWidth", 0)) - InkCss.px(ps["bottom"]) - h
		r = Rect2(x, y, w, h)
	else:
		var cx0 := l.position.x + bl + InkCss.px(s.get("paddingLeft", 0))
		var cx1 := l.end.x - InkCss.px(s.get("borderRightWidth", 0)) - InkCss.px(s.get("paddingRight", 0))
		var cy0 := l.position.y + bt + InkCss.px(s.get("paddingTop", 0))
		var cy1 := l.end.y - InkCss.px(s.get("borderBottomWidth", 0)) - InkCss.px(s.get("paddingBottom", 0))
		var x2 := cx0 if before else cx1 - w
		var y2 := (cy0 + cy1 - h) * 0.5 if String(s.get("display", "")).contains("flex") else cy0
		r = Rect2(x2, y2, w, h)
	if r.size.x <= 0.0 or r.size.y <= 0.0:
		return ctx
	var x3 := xf
	var m: Variant = InkCss.matrix(ps.get("tf"))
	if m is Transform2D:
		var o := r.position + InkCss.pair(ps.get("to", "0px 0px"))
		x3 = xf * Transform2D(0.0, o) * (m as Transform2D) * Transform2D(0.0, -o)
	ci.draw_set_transform_matrix(x3)
	var opt := {}
	var out := ctx
	# CSS clip-path / overflow: hidden of the element also cut its pseudo elements
	if s.has("clipPath") or String(s.get("overflowX", "visible")) == "hidden":
		var cl: Array = InkCss.outline(l, s)
		if not cl.is_empty():
			opt["clip"] = cl[0]
	if ctx.has("wobble"):
		opt["wobble"] = ctx["wobble"]
	if ctx.has("drop"):
		opt["drop"] = ctx["drop"]
		out = ctx.duplicate()
		out.erase("drop")
	InkCss.box(ci, r, ps, a, opt)
	ci.draw_set_transform_matrix(xf)
	return out


func _text(ci: CanvasItem, e: Dictionary, s: Dictionary, a: float, org: Vector2, xf: Transform2D) -> void:
	var txt: Variant = e.get("txt")
	if txt == null:
		return
	var ell: bool = s.get("textOverflow", "clip") == "ellipsis"
	for line: Array in txt:
		var t: String = line[2]
		if ell:
			var max_w := float(e["l"][0]) + float(e["l"][2]) - InkCss.px(s.get("paddingRight", 0)) - float(line[0])
			t = InkCss.ellipsis(t, s, max_w)
		InkCss.text(ci, Vector2(float(line[0]) - org.x, float(line[1]) - org.y), t, s, a, xf)


# ------------------------------------------------------------------------------------------------ picking

## page position -> the position in the coordinates of the layer that holds element i (through 3D layers)
func to_layer(i: int, page: Vector2) -> Vector2:
	var chain: Array = []
	var k := _layer_of[i]
	while k >= 0:
		chain.push_front(k)
		var p: int = int(els[k].get("p", -1))
		k = -1 if p < 0 else _layer_of[p]
	var pt := page
	for li: int in chain:
		var L: Dictionary = layer_roots[li]
		if L["kind"] == "persp":
			var q: Vector3 = (L["inv"] as Basis) * Vector3(pt.x, pt.y, 1.0)
			pt = Vector2(q.x, q.y) / q.z + Vector2(els[li]["l"][0], els[li]["l"][1])
	return pt


## the top-most element with a "hit" value under a page position ({} when none); clip panes cut what they hide
func pick(page: Vector2) -> Dictionary:
	for idx in range(els.size() - 1, -1, -1):
		var e: Dictionary = els[idx]
		if not e.has("hit") or e.get("hide", false) or e.get("vis", 1) == 0:
			continue
		var pt := to_layer(idx, page)
		if not Rect2(e["l"][0], e["l"][1], e["l"][2], e["l"][3]).has_point(pt):
			continue
		var ok := true
		var k := _layer_of[idx]
		while k >= 0:
			if layer_roots[k]["kind"] == "clip":
				var ptk := to_layer(k, page)
				if not Rect2(els[k]["l"][0], els[k]["l"][1], els[k]["l"][2], els[k]["l"][3]).has_point(ptk):
					ok = false
					break
			var p: int = int(els[k].get("p", -1))
			k = -1 if p < 0 else _layer_of[p]
		var p2: int = int(e.get("p", -1))
		while ok and p2 >= 0:
			if els[p2].get("hide", false) or els[p2].get("vis", 1) == 0:
				ok = false
			p2 = int(els[p2].get("p", -1))
		if ok:
			return e
	return {}


## the on-screen centre of an element (page coordinates; through 3D layers approximately by its layout centre)
func centre_of(e: Dictionary) -> Vector2:
	return Vector2(float(e["l"][0]) + float(e["l"][2]) * 0.5, float(e["l"][1]) + float(e["l"][3]) * 0.5)
