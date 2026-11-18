class_name InkScreen
extends Control
## One full-window UI layer of the Inkbolt UI port. It owns an InkDom and maps CSS pixels to the window: Inkbolt's
## pages are laid out in CSS px of the browser window, so the layer undoes the project's canvas stretch and paints at
## device pixels (InkCss.dpr device px per CSS px). Screens (HUD, field kit, menus, loader) extend it.
##   css_size            the window in CSS px
##   show_layout(name)   paint a captured layout (assets/ui/layout/<name>.json)
##   state(name)         apply one of the layout's captured variants (a control focused / hovered); "" = base
##   set_text(el, text)  replace an element's text keeping its captured anchoring (left / centre / right)
##   css_pos(event_pos)  viewport position -> CSS px

signal resized_css

var dom: InkDom
var css_size := Vector2(1280, 720)
var layout_name := ""
var variants := {}
var _state := ""
var _base := {}        # element index -> {key: base value} of what the current variant changed


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	dom = InkDom.new()
	dom.name = "Dom"
	add_child(dom)


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	get_viewport().size_changed.connect(_fit)
	_fit()


func _fit() -> void:
	var vp := get_viewport()
	if vp == null:
		return
	var st := 1.0
	if vp is Window:
		st = vp.get_stretch_transform().get_scale().x
	var px := vp.get_visible_rect().size * st
	window_px = px
	# one CSS px of the capture = window height / the capture's height (Inkbolt's layouts were captured at
	# 1280 x 720, the field kit also at 1920 x 1080: hi_res picks those on tall windows)
	var d := maxf(0.25, px.y / ref_h)
	InkCss.dpr = d
	css_size = px / d
	dom.dpr = d
	dom.scale = Vector2.ONE * d / st
	dom.position = Vector2.ZERO
	resized_css.emit()


func css_pos(p: Vector2) -> Vector2:
	return (p - dom.global_position) / dom.scale


var ref_h := 720.0
var window_px := Vector2(1280, 720)
## use the 1920 x 1080 captures (assets/ui/layout/1080/) when the window is at least 900 px tall and they exist
var hi_res := false


func show_layout(n: String) -> void:
	layout_name = n
	if hi_res and window_px.y >= 900.0 and FileAccess.file_exists("res://assets/ui/layout/1080/%s.json" % n):
		n = "1080/" + n
	var d := InkDom.load_layout(n)
	var h := float(d.get("h", 720))
	if not is_equal_approx(h, ref_h):
		ref_h = h
		_fit()
	variants = d.get("variants", {})
	_state = ""
	_base.clear()
	dom.set_doc(d["els"])


## apply a captured variant of the current layout (styles / transforms of the elements that differ)
func state(n: String) -> void:
	if n == _state:
		return
	for k: int in _base.keys():
		var e: Dictionary = dom.els[k]
		var b: Dictionary = _base[k]
		for key: String in b.keys():
			if b[key] == null:
				e.erase(key)
			else:
				e[key] = b[key]
		e.erase("_m")
		dom._prepare(e)
	_base.clear()
	_state = n
	if n != "" and variants.has(n):
		var v: Dictionary = variants[n]
		for ks: String in v.keys():
			var k2 := ks.to_int()
			var e2: Dictionary = dom.els[k2]
			var saved := {}
			var patch: Dictionary = v[ks]
			for key2: String in patch.keys():
				saved[key2] = e2.get(key2)
				if patch[key2] == null:
					e2.erase(key2)
				else:
					e2[key2] = patch[key2]
			_base[k2] = saved
			e2.erase("_m")
			dom._prepare(e2)
	dom.refresh()


## Replace the text of an element. The captured line tells how it is anchored in its box: a line that ends at the
## content box's right edge stays right-aligned, a centred one stays centred, anything else keeps its left end.
## A box that hugs its text (inline <b>, <span>) is resized about the same anchor. Returns the change of width.
func set_text(e: Dictionary, t: String, anchor := "") -> float:
	if e.is_empty():
		return 0.0
	var s: Dictionary = e["s"]
	var txt: Array = e.get("txt", [])
	var asc := InkCss.ascent(s)
	var l: Array = e["l"]
	if txt.is_empty():
		# never had text: start of the content box, first baseline from the line box
		var lh := InkCss.px(s.get("lineHeight", "0")) if String(s.get("lineHeight", "normal")) != "normal" else asc + InkCss.descent(s)
		var y0: float = float(l[1]) + InkCss.px(s.get("paddingTop", 0)) + InkCss.px(s.get("borderTopWidth", 0)) + (lh - asc - InkCss.descent(s)) * 0.5 + asc
		txt = [[float(l[0]) + InkCss.px(s.get("paddingLeft", 0)) + InkCss.px(s.get("borderLeftWidth", 0)), y0, ""]]
	var line: Array = txt[0]
	var old_w := InkCss.text_width(String(line[2]), s) if String(line[2]) != "" else 0.0
	var new_w := InkCss.text_width(t, s) if t != "" else 0.0
	var x0: float = line[0]
	if anchor == "":
		anchor = e.get("anchor", "")
	if anchor == "":
		anchor = _anchor_of(e, x0, old_w)
		e["anchor"] = anchor
	var hug: bool = absf(float(l[2]) - old_w - _pad_x(s)) < 1.5 and String(line[2]) != ""
	# a wrapped block (several captured lines, or a text wider than the box that may wrap): lay the lines out again
	var content_w := float(l[2]) - _pad_x(s)
	var nowrap: bool = String(s.get("whiteSpace", "normal")) in ["nowrap", "pre"]
	if not hug and not nowrap and (txt.size() > 1 or new_w > content_w + 0.5):
		var pitch := InkCss.px(s.get("lineHeight", "0")) if String(s.get("lineHeight", "normal")) != "normal" else (asc + InkCss.descent(s)) * 1.15
		if txt.size() > 1:
			pitch = float(txt[1][1]) - float(txt[0][1])
		var left := float(l[0]) + InkCss.px(s.get("paddingLeft", 0)) + InkCss.px(s.get("borderLeftWidth", 0))
		var outl: Array = []
		var y := float(line[1])
		for ln: String in InkCss.wrap(t, s, content_w + 0.5):
			var lw := InkCss.text_width(ln, s)
			var x := left
			if anchor == "centre":
				x = left + (content_w - lw) * 0.5
			elif anchor == "right":
				x = left + content_w - lw
			outl.append([x, y, ln])
			y += pitch
		e["txt"] = outl
		return 0.0
	var dx := 0.0
	match anchor:
		"right":
			dx = old_w - new_w
		"centre":
			dx = (old_w - new_w) * 0.5
	e["txt"] = [[x0 + dx, line[1], t]]
	if hug:
		e["l"] = [float(l[0]) + dx, l[1], float(l[2]) + new_w - old_w, l[3]]
	return new_w - old_w


static func _pad_x(s: Dictionary) -> float:
	return InkCss.px(s.get("paddingLeft", 0)) + InkCss.px(s.get("paddingRight", 0)) + InkCss.px(s.get("borderLeftWidth", 0)) + InkCss.px(s.get("borderRightWidth", 0))


func _anchor_of(e: Dictionary, x0: float, w: float) -> String:
	var ta: String = e["s"].get("textAlign", "start")
	if ta == "center":
		return "centre"
	if ta == "right" or ta == "end":
		return "right"
	return "left"


## move an element and everything under it by d (CSS px)
func shift(e: Dictionary, d: Vector2) -> void:
	if e.is_empty() or d == Vector2.ZERO:
		return
	var stack: Array = [int(e["i"])]
	while not stack.is_empty():
		var i: int = stack.pop_back()
		var x: Dictionary = dom.els[i]
		x["l"] = [float(x["l"][0]) + d.x, float(x["l"][1]) + d.y, x["l"][2], x["l"][3]]
		if x.has("txt"):
			for ln: Array in x["txt"]:
				ln[0] = float(ln[0]) + d.x
				ln[1] = float(ln[1]) + d.y
		for g: Array in dom.kids.get(i, []):
			for c: int in g:
				stack.append(c)


func hide_el(e: Dictionary, hidden: bool) -> void:
	if e.is_empty():
		return
	if hidden:
		e["hide"] = true
	else:
		e.erase("hide")


## wait until every item picture on screen is drawn and every layer has been rendered (benches, first frame)
func settle() -> void:
	for k in 4:
		await get_tree().process_frame
	var t0 := Time.get_ticks_msec()
	while InkThumbs.busy() and Time.get_ticks_msec() - t0 < 300000:
		await get_tree().process_frame
	dom.refresh()
	for k in 4:
		await get_tree().process_frame


# ------------------------------------------------------------------------------------------------ templates
## Every captured layout is also a library of parts: a screen copies the subtree of any element of any layout
## (graft) into its own document, e.g. a kill-feed row, a toast, a loot card. Parts are deep copies, re-indexed.

static var _lib := {}


static var hi_lib := false   ## templates from the 1080 captures (set by the screen that shows them)


static func lib(n: String) -> Dictionary:
	if hi_lib and FileAccess.file_exists("res://assets/ui/layout/1080/%s.json" % n):
		n = "1080/" + n
	if not _lib.has(n):
		_lib[n] = InkDom.load_layout(n)
	return _lib[n]


## selector: "#id" | ".cls" | "tag" | "tag.cls" | ".a.b" (all classes) ; nth match (0 = first) ; -1 when none
static func find_in(list: Array, sel: String, nth := 0, from := -1) -> int:
	var tag := ""
	var id := ""
	var classes: PackedStringArray = []
	var s := sel
	var h := s.find("#")
	if h >= 0:
		id = s.substr(h + 1)
		s = s.substr(0, h)
		var dot := id.find(".")
		if dot >= 0:
			classes = id.substr(dot + 1).split(".", false)
			id = id.substr(0, dot)
	var parts := s.split(".")
	tag = parts[0]
	for k in range(1, parts.size()):
		if parts[k] != "":
			classes.append(parts[k])
	var n := 0
	var inside := {}
	if from >= 0:
		inside[from] = true
	for e: Dictionary in list:
		var i: int = int(e["i"])
		if from >= 0:
			if i == from:
				continue
			if not inside.has(int(e.get("p", -1))):
				continue
			inside[i] = true
		if tag != "" and String(e.get("tag", "")) != tag:
			continue
		if id != "" and String(e.get("id", "")) != id:
			continue
		if not classes.is_empty():
			var have := String(e.get("cls", "")).split(" ", false)
			var ok := true
			for c: String in classes:
				if not have.has(c):
					ok = false
					break
			if not ok:
				continue
		if n == nth:
			return i
		n += 1
	return -1


## the indices of an element and everything under it (document order)
static func subtree_of(list: Array, root: int) -> PackedInt32Array:
	var out := PackedInt32Array([root])
	var inside := {root: true}
	for k in range(root + 1, list.size()):
		var e: Dictionary = list[k]
		if inside.has(int(e.get("p", -1))):
			inside[int(e["i"])] = true
			out.append(int(e["i"]))
	return out


## find inside this screen's document (optionally below element `under`)
func q(sel: String, under: Dictionary = {}, nth := 0) -> Dictionary:
	var i := find_in(dom.els, sel, nth, int(under["i"]) if not under.is_empty() else -1)
	return {} if i < 0 else dom.els[i]


## all matches below `under` (or in the whole document)
func qa(sel: String, under: Dictionary = {}) -> Array:
	var out: Array = []
	var n := 0
	while true:
		var e := q(sel, under, n)
		if e.is_empty():
			break
		out.append(e)
		n += 1
	return out


## children of an element in document order
func children(e: Dictionary) -> Array:
	var out: Array = []
	if e.is_empty():
		return out
	var me: int = int(e["i"])
	for x: Dictionary in dom.els:
		if int(x.get("p", -1)) == me:
			out.append(x)
	return out


## copy the subtree of `sel` in layout `src` under `parent` ({} = top level), moved so its box starts at `at`
## (Vector2.INF: where it was captured). Returns the new root. Call commit() after a batch of grafts.
func graft(src: String, sel: String, parent: Dictionary = {}, at := Vector2.INF, nth := 0) -> Dictionary:
	var L: Array = lib(src).get("els", [])
	var r := find_in(L, sel, nth)
	if r < 0:
		push_warning("InkScreen.graft: no %s in %s" % [sel, src])
		return {}
	return graft_list(L, r, parent, at)


func graft_list(L: Array, r: int, parent: Dictionary = {}, at := Vector2.INF) -> Dictionary:
	var idx := subtree_of(L, r)
	var base := dom.els.size()
	var remap := {}
	for k in idx.size():
		remap[idx[k]] = base + k
	var root: Dictionary = {}
	for k in idx.size():
		var e: Dictionary = (L[idx[k]] as Dictionary).duplicate(true)
		e["i"] = base + k
		var p: int = int(e.get("p", -1))
		e["p"] = remap[p] if remap.has(p) else (int(parent["i"]) if not parent.is_empty() else -1)
		e.erase("_m")
		dom._prepare(e)
		dom.els.append(e)
		if k == 0:
			root = e
	if at != Vector2.INF:
		shift_tree(root, at - Vector2(float(root["l"][0]), float(root["l"][1])))
	_dirty = true
	return root


var _dirty := false


## rebuild the element tree after grafts (indices, layers) and repaint
func commit() -> void:
	if _dirty:
		_dirty = false
		dom.set_doc(dom.els)
	else:
		dom.refresh()


## shift that also works before commit (walks by parent links, not the kids table)
func shift_tree(e: Dictionary, d: Vector2) -> void:
	if e.is_empty() or d == Vector2.ZERO:
		return
	var inside := {int(e["i"]): true}
	for k in range(int(e["i"]), dom.els.size()):
		var x: Dictionary = dom.els[k]
		if k != int(e["i"]) and not inside.has(int(x.get("p", -1))):
			continue
		inside[k] = true
		x["l"] = [float(x["l"][0]) + d.x, float(x["l"][1]) + d.y, x["l"][2], x["l"][3]]
		if x.has("txt"):
			for ln: Array in x["txt"]:
				ln[0] = float(ln[0]) + d.x
				ln[1] = float(ln[1]) + d.y


func box_of(e: Dictionary) -> Rect2:
	return Rect2(float(e["l"][0]), float(e["l"][1]), float(e["l"][2]), float(e["l"][3]))


## set an element's width (fill bars): grows from the left edge unless from_right
func set_width(e: Dictionary, w: float, from_right := false) -> void:
	if e.is_empty():
		return
	var l: Array = e["l"]
	if from_right:
		e["l"] = [float(l[0]) + float(l[2]) - w, l[1], w, l[3]]
	else:
		e["l"] = [l[0], l[1], w, l[3]]


## the captured width of an element (kept the first time it is changed)
func base_w(e: Dictionary) -> float:
	if not e.has("_w0"):
		e["_w0"] = float(e["l"][2])
	return float(e["_w0"])


func set_style(e: Dictionary, key: String, v: Variant) -> void:
	if e.is_empty():
		return
	if v == null:
		e["s"].erase(key)
	else:
		e["s"][key] = v


## take the computed styles of a subtree from the same subtree in another captured layout (a CSS state class:
## '.low', '.empty', '.reloading' ...). Elements are matched in document order; text and boxes stay.
func adopt_styles(e: Dictionary, src: String, sel: String, nth := 0) -> void:
	if e.is_empty():
		return
	var L: Array = lib(src).get("els", [])
	var r := find_in(L, sel, nth)
	if r < 0:
		return
	var a := subtree_of(L, r)
	var b := subtree_of(dom.els, int(e["i"]))
	for k in mini(a.size(), b.size()):
		var x: Dictionary = dom.els[b[k]]
		var y: Dictionary = L[a[k]]
		x["s"] = (y["s"] as Dictionary).duplicate()
		for key: String in ["bf", "af", "tf", "to", "vis"]:
			if y.has(key):
				x[key] = y[key] if not (y[key] is Dictionary) else (y[key] as Dictionary).duplicate()
			else:
				x.erase(key)
		x.erase("_m")
		dom._prepare(x)


## Lay out the in-flow children of a row (flex row / inline run) again after their texts changed: each child that
## hugs its text takes its new width, the gaps between children are kept, the row stays anchored at its
## "left" | "right" | "centre"; the row box itself hugs the run when it hugged it before.
func reflow_row(row: Dictionary, anchor := "left") -> void:
	if row.is_empty():
		return
	var kids: Array = []
	for c: Dictionary in children(row):
		var pos: String = c["s"].get("position", "static")
		if pos == "absolute" or pos == "fixed" or c.get("hide", false):
			continue
		kids.append(c)
	if kids.is_empty():
		return
	kids.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["l"][0]) < float(b["l"][0]))
	if not row.has("_gaps"):
		var g: Array = []
		for k in range(1, kids.size()):
			g.append(float(kids[k]["l"][0]) - float(kids[k - 1]["l"][0]) - float(kids[k - 1]["l"][2]))
		row["_gaps"] = g
		row["_pad"] = [float(kids[0]["l"][0]) - float(row["l"][0]), float(row["l"][0]) + float(row["l"][2]) - float(kids[-1]["l"][0]) - float(kids[-1]["l"][2])]
	var gaps: Array = row["_gaps"]
	var widths: Array = []
	var total := 0.0
	for k in kids.size():
		var c2: Dictionary = kids[k]
		var w := _hug_w(c2)
		widths.append(w)
		total += w + (float(gaps[k - 1]) if k > 0 and k - 1 < gaps.size() else 0.0)
	var pad: Array = row["_pad"]
	var rl := box_of(row)
	var x0 := rl.position.x + float(pad[0])
	if anchor == "right":
		x0 = rl.end.x - float(pad[1]) - total
	elif anchor == "centre":
		x0 = rl.position.x + (rl.size.x - total) * 0.5
	var x := x0
	for k in kids.size():
		var c3: Dictionary = kids[k]
		if k > 0:
			x += float(gaps[k - 1]) if k - 1 < gaps.size() else 0.0
		shift_tree(c3, Vector2(x - float(c3["l"][0]), 0.0))
		c3["l"] = [c3["l"][0], c3["l"][1], widths[k], c3["l"][3]]
		x += float(widths[k])
	if row.get("hug", false):
		var nw := total + float(pad[0]) + float(pad[1])
		var nx := x0 - float(pad[0])
		row["l"] = [nx, row["l"][1], nw, row["l"][3]]


## width of an element that hugs its content: its text run, or its own in-flow children laid end to end
func _hug_w(e: Dictionary) -> float:
	var s: Dictionary = e["s"]
	var txt: Array = e.get("txt", [])
	var kids := children(e)
	if not txt.is_empty() and kids.is_empty():
		return InkCss.text_width(String(txt[0][2]), s) + _pad_x(s)
	if kids.is_empty() or not e.get("hugkids", false):
		return float(e["l"][2])
	reflow_row(e, "left")
	var x0 := INF
	var x1 := -INF
	for c: Dictionary in kids:
		x0 = minf(x0, float(c["l"][0]))
		x1 = maxf(x1, float(c["l"][0]) + float(c["l"][2]))
	return x1 - x0 + _pad_x(s)


## Vertical flow (a block container whose children stack): vflow_init() remembers the captured gaps between the
## in-flow children and the bottom padding (call it before changing anything); vflow() stacks the visible children
## again with their current heights and resizes the container and its full-size absolute children (frames).
func vflow_init(box: Dictionary) -> void:
	if box.is_empty() or box.has("_vf"):
		return
	var flow: Array = []
	for c: Dictionary in children(box):
		var pos: String = c["s"].get("position", "static")
		if pos != "absolute" and pos != "fixed":
			flow.append(c)
	flow.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["l"][1]) < float(b["l"][1]))
	var gaps := {}
	for k in range(1, flow.size()):
		gaps[int(flow[k]["i"])] = float(flow[k]["l"][1]) - float(flow[k - 1]["l"][1]) - float(flow[k - 1]["l"][3])
	var bottom := float(box["l"][1]) + float(box["l"][3])
	box["_vf"] = {"gaps": gaps, "pad": bottom - (float(flow[-1]["l"][1]) + float(flow[-1]["l"][3])) if not flow.is_empty() else 0.0,
		"top": float(flow[0]["l"][1]) if not flow.is_empty() else float(box["l"][1]), "h0": float(box["l"][3])}


func vflow(box: Dictionary) -> void:
	if box.is_empty() or not box.has("_vf"):
		return
	var vf: Dictionary = box["_vf"]
	var flow: Array = []
	var absk: Array = []
	for c: Dictionary in children(box):
		var pos: String = c["s"].get("position", "static")
		if pos == "absolute" or pos == "fixed":
			absk.append(c)
		elif not c.get("hide", false):
			flow.append(c)
	flow.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["l"][1]) < float(b["l"][1]))
	var y := float(vf["top"])
	for k in flow.size():
		var c2: Dictionary = flow[k]
		if k > 0:
			y += float(vf["gaps"].get(int(c2["i"]), 0.0))
		shift_tree(c2, Vector2(0, y - float(c2["l"][1])))
		y += float(c2["l"][3])
	var h := y + float(vf["pad"]) - float(box["l"][1])
	var h0 := float(box["l"][3])
	box["l"] = [box["l"][0], box["l"][1], box["l"][2], h]
	for a: Dictionary in absk:
		if absf(float(a["l"][3]) - h0) < 1.0:
			a["l"] = [a["l"][0], a["l"][1], a["l"][2], h]
			for g: Dictionary in children(a):
				if absf(float(g["l"][3]) - (h0 - 6.0)) < 1.0 or absf(float(g["l"][3]) - h0) < 8.0:
					g["l"] = [g["l"][0], g["l"][1], g["l"][2], float(g["l"][3]) + h - h0]


## a list (ul) of rows cloned from its first captured row: n rows, stacked with the captured row gap; setter(row, k)
## fills row k (and may change its height). Returns the rows.
func vlist(ul: Dictionary, n: int, setter: Callable) -> Array:
	var rows := children(ul)
	if rows.is_empty():
		return []
	var tpl: Dictionary = rows[0]
	var gap := 4.0
	if rows.size() > 1:
		gap = float(rows[1]["l"][1]) - float(rows[0]["l"][1]) - float(rows[0]["l"][3])
	for r: Dictionary in rows:
		hide_el(r, true)
	var y := float(tpl["l"][1])
	var out: Array = []
	for k in n:
		var row: Dictionary = rows[k] if k < rows.size() else graft_list(dom.els, int(tpl["i"]), ul, Vector2(float(tpl["l"][0]), y))
		hide_el(row, false)
		shift_tree(row, Vector2(float(tpl["l"][0]) - float(row["l"][0]), y - float(row["l"][1])))
		setter.call(row, k)
		y += float(row["l"][3]) + gap
		out.append(row)
	var h := maxf(0.0, y - gap - float(ul["l"][1]))
	ul["l"] = [ul["l"][0], ul["l"][1], ul["l"][2], h]
	hide_el(ul, n == 0)
	return out


## lines of a wrapped text element after set_text: resize its box to them (line pitch from the captured box)
func fit_lines(e: Dictionary) -> void:
	if not e.has("_lh"):
		var n0: int = maxi(1, (e.get("_txt0n", (e.get("txt", []) as Array).size())))
		e["_lh"] = float(e["l"][3]) / n0
	var n: int = maxi(1, (e.get("txt", []) as Array).size())
	e["l"] = [e["l"][0], e["l"][1], e["l"][2], float(e["_lh"]) * n]


## replace one colour (a CSS variable's value such as --rar, as rgb() or #hex) by another in a subtree's styles
func recolour(root: Dictionary, from_hex: String, to_hex: String) -> void:
	if root.is_empty():
		return
	var fc := Color(from_hex)
	var tc := Color(to_hex)
	var cur_c: Color = root.get("_rar", fc)
	if cur_c.is_equal_approx(tc):
		return
	var a := "%d, %d, %d" % [roundi(cur_c.r8), roundi(cur_c.g8), roundi(cur_c.b8)]
	var b := "%d, %d, %d" % [roundi(tc.r8), roundi(tc.g8), roundi(tc.b8)]
	var ha := "#" + cur_c.to_html(false).to_upper()
	var hb := "#" + tc.to_html(false).to_upper()
	for i: int in subtree_of(dom.els, int(root["i"])):
		var e: Dictionary = dom.els[i]
		for st: Dictionary in [e["s"], e.get("bf", {}), e.get("af", {})]:
			for k: String in st.keys():
				var v: Variant = st[k]
				if v is String and (String(v).contains(a) or String(v).contains(ha)):
					st[k] = String(v).replace(a, b).replace(ha, hb)
		if e.has("svg"):
			e["svg"] = String(e["svg"]).replace(a, b).replace(ha, hb)
	root["_rar"] = tc
