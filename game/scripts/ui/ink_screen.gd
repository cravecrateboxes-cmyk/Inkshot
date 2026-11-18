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
	var d := InkCss.dpr
	css_size = px / d
	dom.dpr = d
	dom.scale = Vector2.ONE * d / st
	dom.position = Vector2.ZERO
	resized_css.emit()


func css_pos(p: Vector2) -> Vector2:
	return (p - dom.global_position) / dom.scale


func show_layout(n: String) -> void:
	layout_name = n
	var d := InkDom.load_layout(n)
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
