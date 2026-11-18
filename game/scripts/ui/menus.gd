class_name InkMenus
extends CanvasLayer
## Port of Inkbolt src/ui/menus.js (IB.Menus): title, settings, pause, results, fail, level intro; the loader
## (loader.js) is InkLoader. Every screen is Inkbolt's own DOM captured in the running page (assets/ui/layout/*.json)
## and painted by InkDom; the keyboard focus states are captured variants of the same screen (layout "<screen>@f<i>").
## Texts are rewritten from the data passed in, exactly where menus.js writes them.
##
##   title(d)      d {slot: {id, level, xp, gems, highest, saved_ago} | null, level_name}
##   settings(s, from)   s: the settings Dictionary (fov, graphics, reduceFlash, sfx, sens, invertY, ...); from: "title" | "pause"
##   pause(d)      d {level, name, zone, zones, gems}
##   results(d)    d {time, kills, corePct, deaths, gemsRobots, gemsClear, gemsNoDeath, gemsTotal, xp, levelUp, playerLevel, pointsUp}
##   fail()
##   intro(d, ms)  d {level, name, zones, line}: the level banner over play (fades out after ms)
##   hide()   is_open()
## Signals: act(name) for every button (menus.js data-act names: resume, kit, restart, settings, quit, back, continue,
## new, replay, retry, next, reset ...) and setting_changed(key, value). Esc = the screen's back action.
## Sounds (audio.md menus.js:77 / 191 / 246): 'ui' on every press, 'uiBack' for back.

signal act(name: String)
signal setting_changed(key: String, value: Variant)

var sc: InkScreen
var cur := ""
var focus := 0
var buttons: Array = []      ## [{el, act}] in keyboard order
var data := {}
var _apply := Callable()
var intro_sc: InkScreen
var intro_t := 0.0
var intro_ms := 0.0
var _settings := {}
var _from := "pause"
var _cat := "video"
const CATS := ["video", "audio", "controls", "gameplay"]


func _ready() -> void:
	layer = 70
	process_mode = Node.PROCESS_MODE_ALWAYS
	sc = InkScreen.new()
	sc.name = "Menus"
	sc.mouse_filter = Control.MOUSE_FILTER_STOP
	sc.gui_input.connect(_gui)
	add_child(sc)
	sc.visible = false
	intro_sc = InkScreen.new()
	intro_sc.name = "Intro"
	add_child(intro_sc)
	intro_sc.visible = false


func is_open() -> bool:
	return sc.visible


func hide_menu() -> void:
	sc.visible = false
	cur = ""


## show captured screen `n` (+ its focus variant) and run the screen's text writer
func _screen(n: String, apply: Callable, f := 0) -> void:
	cur = n
	_apply = apply
	sc.visible = true
	sc.show_layout(n)
	_only_overlay()
	_border_images()
	# keyboard order = menus.js: '.btn, .set-cat[aria-selected="true"], .switch, .range, .seg button' in document order
	buttons.clear()
	var prim := -1
	for e: Dictionary in sc.dom.els:
		var cls: PackedStringArray = String(e.get("cls", "")).split(" ", false)
		var dat: Dictionary = e.get("data", {}) if e.get("data") is Dictionary else {}
		var attr: Dictionary = e.get("attr", {}) if e.get("attr") is Dictionary else {}
		var parent_cls := String(sc.dom.els[int(e["p"])].get("cls", "")) if int(e.get("p", -1)) >= 0 else ""
		var a := ""
		if cls.has("btn"):
			a = String(dat.get("act", ""))
		elif cls.has("set-cat") and String(attr.get("aria-selected", "")) == "true":
			a = "cat"
		elif cls.has("switch") or cls.has("range"):
			a = "set:" + String(e.get("id", "")).trim_prefix("s_")
		elif String(e.get("tag", "")) == "button" and parent_cls.split(" ").has("seg"):
			a = "seg:%s:%s" % [String(dat.get("key", "")), String(dat.get("val", ""))]
		else:
			if cls.has("set-cat"):
				e["hit"] = "cat:" + String(dat.get("cat", ""))
			continue
		if cls.has("range"):
			e["custom"] = true
		e["hit"] = a
		if cls.has("primary") and prim < 0:
			prim = buttons.size()
		buttons.append({"el": e, "act": a})
	sc.dom.custom_paint = _custom
	# opening state = the base capture (menus.js show() focuses the primary button without a key press)
	focus = prim if (f == 0 and prim >= 0) else f
	sc.state("")
	_border_images()
	if _apply.is_valid():
		_apply.call()
	sc.dom.refresh()


## the captures hold the whole page; a menu shows only its overlay (+ the dim of the overlay itself)
func _only_overlay() -> void:
	for e: Dictionary in sc.dom.els:
		if int(e.get("p", -1)) == -1:
			var id: String = e.get("id", "")
			if id != "overlay" and id != "loading" and id != "fkDefs":
				e["hide"] = true
	sc.dom.set_doc(sc.dom.els)


## fieldkit.css .overlay .holo::after { border: 8px solid transparent; border-image: var(--ring-cyan) 1 } (.hsel: yellow,
## .warn: red). The capture script does not record border-image, so the rule is applied here to the same elements.
const RING_CYAN := "linear-gradient(172deg, rgb(228, 254, 255) 0%, rgb(228, 254, 255) 7%, rgb(142, 241, 255) 7%, rgb(142, 241, 255) 46%, rgb(85, 212, 240) 46%, rgb(85, 212, 240) 86%, rgb(42, 154, 203) 86%)"
const RING_YEL := "linear-gradient(172deg, rgb(255, 250, 220) 0%, rgb(255, 250, 220) 7%, rgb(255, 228, 120) 7%, rgb(255, 228, 120) 46%, rgb(255, 203, 46) 46%, rgb(255, 203, 46) 86%, rgb(217, 154, 12) 86%)"
const RING_RED := "linear-gradient(172deg, rgb(255, 224, 218) 0%, rgb(255, 224, 218) 7%, rgb(255, 142, 134) 7%, rgb(255, 142, 134) 46%, rgb(240, 68, 58) 46%, rgb(240, 68, 58) 86%, rgb(168, 42, 35) 86%)"


func _border_images() -> void:
	var ov := sc.q("#overlay")
	if ov.is_empty():
		return
	for i: int in InkScreen.subtree_of(sc.dom.els, int(ov["i"])):
		var e: Dictionary = sc.dom.els[i]
		var cls: PackedStringArray = String(e.get("cls", "")).split(" ", false)
		if cls.has("holo") and e.get("af") is Dictionary:
			var af: Dictionary = e["af"]
			if String(af.get("borderTopWidth", "0px")) == "8px":
				af["borderImage"] = RING_RED if cls.has("warn") else (RING_YEL if cls.has("hsel") else RING_CYAN)


func _focus(i: int, force := false) -> void:
	if buttons.is_empty():
		_border_images()
		if _apply.is_valid():
			_apply.call()
		sc.dom.refresh()
		return
	i = posmod(i, buttons.size())
	if i == focus and not force:
		return
	focus = i
	var st := "f%d" % i
	sc.state(st if sc.variants.has(st) else "")
	_border_images()
	if _apply.is_valid():
		_apply.call()
	sc.dom.refresh()


func _gui(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var hit := sc.dom.pick(sc.css_pos((e as InputEventMouseMotion).position))
		if not hit.is_empty():
			for i in buttons.size():
				if buttons[i]["el"] == hit:
					_focus(i)
	elif e is InputEventMouseButton and (e as InputEventMouseButton).pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		var hit2 := sc.dom.pick(sc.css_pos((e as InputEventMouseButton).position))
		if not hit2.is_empty():
			_press(String(hit2["hit"]), hit2)


func _unhandled_input(e: InputEvent) -> void:
	if not sc.visible or not (e is InputEventKey) or not (e as InputEventKey).pressed:
		return
	var k := (e as InputEventKey).keycode
	match k:
		KEY_DOWN:
			_focus(focus + 1)
		KEY_UP:
			_focus(focus - 1)
		KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			if not buttons.is_empty():
				_press(String(buttons[focus]["act"]), buttons[focus]["el"])
		KEY_ESCAPE:
			var back := _esc_act()
			if back != "":
				_press(back, {})
		KEY_Q, KEY_E:
			if cur.begins_with("settings"):
				_step_cat(1 if k == KEY_E else -1)
		KEY_LEFT, KEY_RIGHT:
			if cur.begins_with("settings") and not buttons.is_empty():
				_adjust(String(buttons[focus]["act"]), 1 if k == KEY_RIGHT else -1)
		_:
			return
	get_viewport().set_input_as_handled()


func _esc_act() -> String:
	# menus.js: the element carrying data-esc (pause: resume; settings: back; results / fail: none)
	for e: Dictionary in sc.dom.els:
		var dat: Variant = e.get("data")
		if dat is Dictionary and (dat as Dictionary).has("esc") and (dat as Dictionary).has("act"):
			return String(dat["act"])
	if cur == "pause":
		return "resume"
	if cur.begins_with("settings"):
		return "back"
	return ""


func _press(a: String, _el: Dictionary) -> void:
	_sfx("uiBack" if a == "back" else "ui")
	if cur.begins_with("settings"):
		if a == "back" or a == "done":
			act.emit("back")
			return
		if a.begins_with("cat:"):
			_cat = a.substr(4)
			_render_settings()
			return
		if a == "cat":
			_step_cat(1)
			return
		if a.begins_with("seg:"):
			var p := a.split(":")
			_settings[p[1]] = p[2]
			setting_changed.emit(p[1], p[2])
			_settings_texts()
			sc.dom.refresh()
			return
		if _adjust(a, 1):
			return
	act.emit(a)


static func _sfx(n: String, opts: Dictionary = {}) -> void:
	Sfx.play(n, opts)


# ------------------------------------------------------------------------------------------------ screens

## menus.js TIPS, without the trash-bot wording (owner rule: no junk theming)
const TIPS := [
	["Hey, ranger!", "Shoot the glowing core on a robot's back for bonus damage."],
	["Pro tip", "Hit Tab mid-fight to open the field kit: swap guns, fit attachments and spend skill points. Time stops while it is open."],
	["Listen up", "Shield cells soak damage before your health and recharge after a short break. Duck behind a crate!"],
	["Did you know?", "About one robot in twenty drops loot. Follow the coloured beam: blue is rare, purple is epic."],
	["Word of advice", "Clear level 10 to unlock a third carry slot. Three guns, zero excuses."],
]


func title(d: Dictionary) -> void:
	data = d
	_screen("title-continue" if d.get("slot") != null else "title-first-run", _title_texts)


func _title_texts() -> void:
	# the logo word: "INKB" + bolt + "LT" in Inkbolt; this game is Inkshot: "INKSH" + bolt + "T"
	var w := sc.q(".logo-word")
	if not w.is_empty() and w.get("txt", []).size() >= 2:
		_logo(w)
	# no junk / trash theming in Inkshot (owner rule): Inkbolt's tagline is replaced
	_t(sc.q(".tagline"), "Hold the valley. Break the machines.")
	var s: Variant = data.get("slot")
	if s is Dictionary:
		var lvn := "Level %d · %s" % [int(s.get("level", 1)), String(data.get("level_name", ""))]
		_t(sc.q(".hint", sc.q(".btn.mm-item")), lvn)
		_t(sc.q("b", sc.q(".sc-head")), "Save slot %d" % int(s.get("id", 1)))
		_t(sc.q("span", sc.q(".sc-head")), String(s.get("saved_ago", "just now")), "right")
		var lv := sc.q(".lvb")
		_t(lv, str(int(s.get("player_level", 1))), "")
		_t(sc.q("span", sc.q(".sc-gems")), str(int(s.get("gems", 0))))
		var rows := sc.qa(".sc-row")
		if rows.size() >= 4:
			_bar(sc.q(".sc-bar i", rows[1]), sc.q(".sc-bar", rows[1]), float(s.get("xp_frac", 0.0)))
			_t(sc.q("b", rows[1]), "%d%%" % roundi(float(s.get("xp_frac", 0.0)) * 100.0) if s.get("xp_span", 1) else "Max", "right")
			_t(sc.q("b", rows[2]), lvn)
			var camp := int(s.get("campaign", 19))
			_bar(sc.q(".sc-bar i", rows[3]), sc.q(".sc-bar", rows[3]), float(s.get("highest", 0)) / maxf(1.0, camp))
			_t(sc.q("b", rows[3]), "%d/%d" % [int(s.get("highest", 0)), camp], "right")
	var tip := sc.q(".tipbox")
	if not tip.is_empty():
		var t2: Array = TIPS[int(data.get("tip", 1)) % TIPS.size()]
		_t(sc.q("b", tip), t2[0])
		_t(sc.q("p", tip), t2[1])
	if s == null:
		# first run: "Play" with the first map's name as its hint
		_t(sc.q(".hint", sc.q(".btn.mm-item")), String(data.get("level_name", "")))


func _logo(w: Dictionary) -> void:
	var txt: Array = w["txt"]
	var s: Dictionary = w["s"]
	var bolt := sc.q("svg", w)
	var a := "INKSH"
	var b := "T"
	var wa := InkCss.text_width(a, s)
	var wa0 := InkCss.text_width(String(txt[0][2]), s)
	txt[0][2] = a
	if not bolt.is_empty():
		sc.shift_tree(bolt, Vector2(wa - wa0, 0))
	var wb0 := InkCss.text_width(String(txt[1][2]), s)
	txt[1][0] = float(txt[1][0]) + wa - wa0
	txt[1][2] = b
	var grow := wa - wa0 + InkCss.text_width(b, s) - wb0
	w["l"] = [w["l"][0], w["l"][1], float(w["l"][2]) + grow, w["l"][3]]
	var plate: Dictionary = sc.dom.els[int(w["p"])]
	plate["l"] = [plate["l"][0], plate["l"][1], float(plate["l"][2]) + grow, plate["l"][3]]


func pause(d: Dictionary) -> void:
	data = d
	_screen("pause", _pause_texts)


func _pause_texts() -> void:
	var lv := "Level %d" % int(data.get("level", 1))
	_t(sc.q("span", sc.q(".crumb")), lv)
	_t(sc.q(".pn-kicker", sc.q(".pz-head")), lv)
	_t(sc.q("b", sc.q(".pz-head")), String(data.get("name", "")))
	var st := sc.qa("span", sc.q(".pz-stats"))
	if st.size() >= 2:
		_t(sc.q("b", st[0]), "%d/%d" % [int(data.get("zone", 1)), int(data.get("zones", 1))])
		_t(sc.q("b", st[1]), str(int(data.get("gems", 0))))


func results(d: Dictionary) -> void:
	data = d
	_screen("results" if d.get("levelUp", false) else "results-nolvup", _results_texts)


func _results_texts() -> void:
	var rows := sc.qa(".rs-row")
	var vals := [InkHud.mmss(float(data.get("time", 0))), str(int(data.get("kills", 0))), "%d%%" % int(data.get("corePct", 0)), str(int(data.get("deaths", 0))),
		str(int(data.get("gemsRobots", 0))), str(int(data.get("gemsClear", 0))), str(int(data.get("gemsNoDeath", 0)))]
	for i in mini(rows.size(), vals.size()):
		_t(sc.q("b", rows[i]), vals[i], "right")
	var tot := sc.qa(".rs-total")
	if tot.size() >= 1:
		_t(sc.q("b", tot[0]), str(int(data.get("gemsTotal", 0))), "right")
	if tot.size() >= 2:
		_t(sc.q("b", tot[1]), "+" + InkHud._fmt_int(int(data.get("xp", 0))), "right")
	var up := sc.q(".rs-lvup")
	if not up.is_empty():
		_t(sc.q(".lvb", up), str(int(data.get("playerLevel", 1))), "centre")
		var pts := int(data.get("pointsUp", 0))
		_t(sc.q(".rs-lvtxt", up), "LV %d · +%d skill pt%s" % [int(data.get("playerLevel", 1)), pts, "" if pts == 1 else "s"])


func fail() -> void:
	data = {}
	_screen("fail", _fail_texts)


func _fail_texts() -> void:
	# no junk / trash theming in Inkshot (owner rule)
	_t(sc.q("p", sc.q(".panel")), "The machines hold this level for now. Try it again from the start.")


## level banner over play: {level, name, zones, line}; fades after ms
func intro(d: Dictionary, ms := 2600.0) -> void:
	intro_sc.visible = true
	intro_sc.show_layout("level-intro")
	for e: Dictionary in intro_sc.dom.els:
		if int(e.get("p", -1)) == -1 and not String(e.get("cls", "")).contains("intro"):
			e["hide"] = true
	intro_sc.dom.set_doc(intro_sc.dom.els)
	var card := intro_sc.q(".intro-card")
	intro_sc.set_text(intro_sc.q(".lvl", card), "Level %d · %d zone%s" % [int(d.get("level", 1)), int(d.get("zones", 1)), "" if int(d.get("zones", 1)) == 1 else "s"], "centre")
	intro_sc.set_text(intro_sc.q("h2", card), String(d.get("name", "")), "centre")
	intro_sc.set_text(intro_sc.q("p", card), String(d.get("line", "")), "centre")
	intro_sc.dom.refresh()
	intro_t = 0.0
	intro_ms = ms


func _process(dt: float) -> void:
	if intro_sc.visible and intro_ms > 0.0:
		intro_t += dt * 1000.0
		var a := clampf(1.0 - (intro_t - intro_ms) / 400.0, 0.0, 1.0)
		intro_sc.modulate.a = a
		if a <= 0.0:
			intro_sc.visible = false
			intro_sc.modulate.a = 1.0


# ------------------------------------------------------------------------------------------------ settings

func settings(s: Dictionary, from := "pause") -> void:
	_settings = s
	_from = from
	_render_settings()


func _render_settings() -> void:
	var n := "settings-" + _cat
	if not FileAccess.file_exists("res://assets/ui/layout/%s.json" % n):
		n = "settings"
	_screen(n, _settings_texts)


func _step_cat(d: int) -> void:
	_cat = CATS[posmod(CATS.find(_cat) + d, CATS.size())]
	_sfx("ui")
	_render_settings()


func _settings_texts() -> void:
	var cr := sc.qa("span", sc.q(".crumb"))
	if not cr.is_empty():
		_t(cr[0], "Paused" if _from == "pause" else "Main menu")
	_controls()
	# values shown by the rows: v_<key> spans (sliders) are rewritten from the settings
	for e: Dictionary in sc.dom.els:
		var id: String = e.get("id", "")
		if id.begins_with("v_"):
			var key := id.substr(2)
			if _settings.has(key):
				_t(e, _fmt_setting(key, _settings[key]), "right")


## ui.css .range: a 6 px track filled with --holo to --f, ringed in ink; an 18 x 30 paper thumb (yellow in the row in focus)
func _custom(ci: CanvasItem, e: Dictionary, r: Rect2, alpha: float) -> void:
	if not String(e.get("cls", "")).contains("range"):
		return
	var inp: Dictionary = e.get("input", {})
	var key := String(e.get("id", "")).trim_prefix("s_")
	var mn := String(inp.get("min", "0")).to_float()
	var mx := String(inp.get("max", "1")).to_float()
	var v := float(_settings.get(key, String(inp.get("value", "0")).to_float()))
	var f := clampf((v - mn) / maxf(0.0001, mx - mn), 0.0, 1.0)
	var ink := Color("15121C", alpha)
	var tr := Rect2(r.position.x, r.get_center().y - 3.0, r.size.x, 6.0)
	ci.draw_rect(tr.grow(2.0), ink)
	ci.draw_rect(Rect2(tr.position, Vector2(tr.size.x * f, 6.0)), Color("52E5F4", alpha))
	ci.draw_rect(Rect2(tr.position.x + tr.size.x * f, tr.position.y, tr.size.x * (1.0 - f), 6.0), Color(82 / 255.0, 229 / 255.0, 244 / 255.0, 0.2 * alpha))
	var row: Dictionary = sc.dom.els[int(e["p"])]
	var cur: bool = String(row.get("cls", "")).contains("cur")
	var th := Rect2(r.position.x + f * (r.size.x - 18.0), r.get_center().y - 15.0, 18.0, 30.0)
	ci.draw_rect(th, Color("FFD23F" if cur else "FFFDF7", alpha))
	InkCss.ring(ci, InkCss.round_rect(th, 0.0), InkCss.round_rect(th.grow(-3.0), 0.0), ink, ink)


## the switches and segmented controls show the settings' values (ui.css .switch:checked, .seg button[aria-pressed])
func _controls() -> void:
	for e: Dictionary in sc.dom.els:
		var cls: PackedStringArray = String(e.get("cls", "")).split(" ", false)
		if cls.has("switch"):
			var key := String(e.get("id", "")).trim_prefix("s_")
			var on := bool(_settings.get(key, (e.get("input", {}) as Dictionary).get("checked", false)))
			if not e.has("_s0"):
				e["_s0"] = (e["s"] as Dictionary).duplicate()
				e["_af0"] = (e.get("af", {}) as Dictionary).duplicate()
			e["s"] = (e["_s0"] as Dictionary).duplicate()
			e["af"] = (e["_af0"] as Dictionary).duplicate()
			if on:
				e["s"]["backgroundColor"] = "rgb(82, 229, 244)"
				e["s"]["boxShadow"] = "rgb(21, 18, 28) 0px 0px 0px 2px inset"
				e["af"]["backgroundColor"] = "rgb(21, 18, 28)"
				e["af"]["tf"] = "matrix(1, 0, 0, 1, 32, 0)"
			var txt := sc.q(".sw-txt", sc.dom.els[int(e["p"])])
			if txt.is_empty():
				continue
			_t(txt, "On" if on else "Off", "right")
		elif cls.has("seg"):
			var bts := sc.children(e)
			if not bts.is_empty():
				var key2 := String((bts[0].get("data", {}) as Dictionary).get("key", ""))
				if _settings.has(key2):
					_seg_select(e, String(_settings[key2]))


func _seg_select(seg: Dictionary, val: String) -> void:
	var bts := sc.children(seg)
	var on_s := {}
	var off_s := {}
	for b: Dictionary in bts:
		var pressed := String((b.get("attr", {}) as Dictionary).get("aria-pressed", "")) == "true"
		if pressed and on_s.is_empty():
			on_s = (b["s"] as Dictionary).duplicate()
		elif not pressed and off_s.is_empty():
			off_s = (b["s"] as Dictionary).duplicate()
	for b2: Dictionary in bts:
		var want := String((b2.get("data", {}) as Dictionary).get("val", "")) == val
		if want and not on_s.is_empty():
			b2["s"] = on_s.duplicate()
		elif not want and not off_s.is_empty():
			b2["s"] = off_s.duplicate()


static func _fmt_setting(key: String, v: Variant) -> String:
	if key == "fov":
		return "%d°" % int(v)
	if v is float:
		return "%d%%" % roundi(float(v) * 100.0) if float(v) <= 1.0 else str(v)
	return str(v)


## left / right on a focused control (or a click on one): change the value; true when it was a control
func _adjust(a: String, d: int) -> bool:
	if not a.begins_with("set:") and not _settings.has(a):
		return false
	var key := a.trim_prefix("set:")
	var v: Variant = _settings.get(key)
	if v is bool:
		_settings[key] = not v
	elif v is float or v is int:
		_settings[key] = float(v) + d * (5.0 if key == "fov" else 0.05)
	else:
		return false
	setting_changed.emit(key, _settings[key])
	_settings_texts()
	sc.dom.refresh()
	return true


# ------------------------------------------------------------------------------------------------ helpers

func _t(e: Dictionary, t: String, anchor := "") -> void:
	if e.is_empty():
		return
	sc.set_text(e, t, anchor)


func _bar(fill: Dictionary, track: Dictionary, f: float) -> void:
	if fill.is_empty() or track.is_empty():
		return
	sc.set_width(fill, float(track["l"][2]) * clampf(f, 0.0, 1.0))
