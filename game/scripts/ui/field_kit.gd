class_name FieldKit
extends CanvasLayer
## Port of Inkbolt's field kit: src/ui/tabmenu.js (IB.TabMenu: tabs, skills, character) + src/ui/gear.js (IB.GearUI:
## inventory). Inkbolt's own DOM for every tab and every kind of item card is captured from the running page
## (assets/ui/layout/inventory.json, card-*.json, skills*.json, character.json) and painted by InkDom; the item pictures
## are InkThumbs (thumbs.js: the real gun / gear models through the ink look). The captures are templates: the screen
## is rebuilt from them for the player's own profile (InkProfile): header, the carried guns with their attachment
## chips, the worn shield / vest, the backpack lists, the item card of the selection, the skill tree states, the
## character sheet.
##   bind(loot_manager, player, hud)  or  set_profile(profile)
##   open(tab = 0)  close()  is_open      tabs: 0 inventory, 1 skills, 2 character
## Input: Tab / Esc close, Q / E (and the chevrons) step tabs, mouse selects, Enter acts (gear.js / tabmenu.js keys).
## Signals: closed, opened, changed (a gear or skill change was applied to the profile).
## Sounds (audio.md): game.js:633 'ui' on open, :641 'uiBack' on close, tabmenu.js:89 / 334 'ui' tab, :336 'ui' skill,
## :268 'dry' / :270 'pickup' pitch 1.2 buy, :280 'crunch' respec, gear.js:489 'ui' select, :504 / 530 / 535 'uiBack',
## :546 'magIn' fit / equip.

signal closed
signal opened
signal changed

const TABS := ["inventory", "skills", "character"]
## the player's name on the field kit (Inkbolt hardcodes "Scrapper"; the owner does not want junk theming)
const PLAYER_NAME := "Ranger"

var profile: InkProfile
var loot_mgr: Node
var player: Node
var hud: Node
var sc: InkScreen
var is_open := false
var tab := 0
var sel: Dictionary = {"k": "slot", "i": 0}
var skill_sel := ""
var slot_cur := 0            ## gear.js S.slot: the weapon slot the cursor is on
var confirm_respec := false
var confirm_discard := ""
## the carried guns' ammo for the tall layout's AMMO panel: [{id, mag, size, spare (INF = unlimited), cur}]
var ammo: Array = []
var max_hp := -1.0           ## the player's max health for the character sheet (> 0 overrides player.max_hp)
var run := {}                ## {level, name, time, kills, retries, deaths}: the character tab's "This level" block


func _ready() -> void:
	layer = 60
	process_mode = Node.PROCESS_MODE_ALWAYS
	sc = InkScreen.new()
	sc.name = "FieldKit"
	sc.mouse_filter = Control.MOUSE_FILTER_STOP
	sc.gui_input.connect(_gui)
	add_child(sc)
	visible = false


func bind(l: Node, p: Node = null, h: Node = null) -> void:
	loot_mgr = l
	player = p
	hud = h
	if l != null and "profile" in l:
		profile = l.get("profile")


func set_profile(p: InkProfile) -> void:
	profile = p


func open(at_tab: int = 0) -> void:
	if is_open or profile == null:
		return
	is_open = true
	tab = at_tab
	visible = true
	sel = {"k": "slot", "i": 0}
	confirm_respec = false
	if skill_sel == "":
		skill_sel = _first_suggested()
	Sfx.play("ui")
	if is_inside_tree():
		get_tree().paused = true
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if hud != null and hud is CanvasLayer:
		(hud as CanvasLayer).visible = false
	render()
	opened.emit()


func close() -> void:
	if not is_open:
		return
	is_open = false
	visible = false
	Sfx.play("uiBack")
	if profile != null:
		profile.save()
	if is_inside_tree():
		get_tree().paused = false
		if player != null and not bool(player.get("sim_input") if "sim_input" in player else false):
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if hud != null and hud is CanvasLayer:
		(hud as CanvasLayer).visible = true
	closed.emit()


func set_tab(t: int) -> void:
	tab = posmod(t, TABS.size())
	confirm_respec = false
	render()


# ------------------------------------------------------------------------------------------------ input

func _input(e: InputEvent) -> void:
	if profile == null:
		return
	if e.is_action_pressed("field_kit"):
		if is_open:
			close()
			get_viewport().set_input_as_handled()
		elif not get_tree().paused and (player == null or float(player.get("hp") if "hp" in player else 1.0) > 0.0):
			open(0)
			get_viewport().set_input_as_handled()
		return
	if not is_open:
		return
	if e.is_action_pressed("pause"):
		close()
		get_viewport().set_input_as_handled()
	elif e is InputEventKey and (e as InputEventKey).pressed and not (e as InputEventKey).echo:
		var kc := (e as InputEventKey).keycode
		if kc == KEY_Q or kc == KEY_E:
			Sfx.play("ui")
			set_tab(tab + (1 if kc == KEY_E else -1))
		elif kc == KEY_ENTER or kc == KEY_KP_ENTER:
			if tab == 1:
				_buy()
		else:
			return
		get_viewport().set_input_as_handled()


func _gui(e: InputEvent) -> void:
	if e is InputEventMouseButton and (e as InputEventMouseButton).pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		var hit := sc.dom.pick(sc.css_pos((e as InputEventMouseButton).position))
		if not hit.is_empty():
			_click_el(hit)


func _click_el(el: Dictionary) -> void:
	var d: Dictionary = el.get("data", {})
	if d.has("tab"):
		Sfx.play("ui")
		set_tab(TABS.find(String(d["tab"])))
		return
	if d.has("step"):
		Sfx.play("ui")
		set_tab(tab + int(String(d["step"])))
		return
	if d.has("skill"):
		Sfx.play("ui")
		if skill_sel == String(d["skill"]):
			_buy()
			return
		skill_sel = String(d["skill"])
		confirm_respec = false
		render()
		return
	var a: String = String(d.get("act", ""))
	if a == "close":
		close()
		return
	if a == "buy":
		_buy()
		return
	if a == "respec":
		_respec()
		return
	if d.has("gact"):
		_gact(String(d["gact"]), d)


## older string commands (scripts/loot/loot_flow_test.gd): "slot:<i>", "gun:<id>", "item:<id>", "skill:<id>", "buy",
## "tab:<i>", "close"; _act("equip" | "fit" | "wear" | "remove" | "scrap") on the selection
func _click(id: String) -> void:
	var p := id.split(":")
	match p[0]:
		"slot":
			_gact("slot", {"slot": p[1]})
		"gun":
			_gact("gun", {"gun": p[1]})
		"item":
			_gact("item", {"item": p[1]})
		"skill":
			skill_sel = p[1]
			render()
		"buy":
			_buy()
		"respec":
			_respec()
		"tab":
			set_tab(int(p[1]))
		"close":
			close()


func _act(what: String) -> void:
	match what:
		"equip":
			if String(sel.get("k", "")) == "gun":
				_gact("equipgun", {"gun": sel["id"], "slot": str(slot_cur)})
			else:
				_gact("equip", {"id": sel.get("id", "")})
		"fit":
			var lo: Array = profile.loadout()
			_gact("fit", {"id": sel.get("id", ""), "w": lo[mini(slot_cur, lo.size() - 1)] if not lo.is_empty() else ""})
		"wear":
			_gact("equip", {"id": sel.get("id", "")})
		"remove":
			_gact("unequip", {"id": sel.get("id", "")})
		"scrap":
			confirm_discard = String(sel.get("id", ""))
			_gact("discard", {"id": sel.get("id", "")})


## gear.js act(): selecting and the gear changes, applied through InkProfile (the ported Inkbolt rules)
func _gact(a: String, d: Dictionary) -> void:
	var lo: Array = profile.loadout()
	match a:
		"slot":
			Sfx.play("ui")
			sel = {"k": "slot", "i": int(String(d.get("slot", "0")))}
			slot_cur = int(sel["i"])
		"gun":
			Sfx.play("ui")
			sel = {"k": "gun", "id": String(d.get("gun", ""))}
		"item":
			Sfx.play("ui")
			sel = {"k": "item", "id": String(d.get("item", "")), "w": String(d.get("w", ""))}
		"chip":
			Sfx.play("ui")
			sel = {"k": "empty", "w": String(d.get("w", "")), "slot": String(d.get("sl", ""))}
		"lock":
			Sfx.play("ui")
			Sfx.play("dry")
		"moveslot", "equipgun":
			var si := int(String(d.get("to", d.get("slot", "0"))))
			profile.equip_gun(si, String(d.get("w", d.get("gun", ""))))
			Sfx.play("magIn")
			sel = {"k": "slot", "i": si}
			_changed()
		"unequipgun":
			var wid := String(d.get("w", ""))
			var nl: Array = lo.duplicate()
			nl.erase(wid)
			if not nl.is_empty():
				profile.slot["loadout"] = InkLoadout.fix(nl, profile.arsenal(), profile.loadout_max())
			Sfx.play("uiBack")
			sel = {"k": "slot", "i": 0}
			_changed()
		"fit":
			if profile.fit(String(d.get("w", "")), String(d.get("id", ""))):
				Sfx.play("magIn")
				_changed()
		"equip", "wear":
			var it: Variant = InkLoot.find(profile.gear(), String(d.get("id", "")))
			if it != null:
				profile.wear(InkLoot.slot_of(it), String(d.get("id", "")))
				Sfx.play("magIn")
				_changed()
		"unequip", "detach":
			var it2: Variant = InkLoot.find(profile.gear(), String(d.get("id", "")))
			if it2 != null:
				var at: Variant = InkLoot.attached_to(profile.gear(), String(d.get("id", "")))
				if at != null:
					profile.unfit(String(at["weapon"]), String(at["slot"]))
				elif InkLoot.is_worn(it2):
					profile.wear(InkLoot.slot_of(it2), null)
				Sfx.play("ui")
				_changed()
		"drop", "dropgun":
			Sfx.play("uiBack")
		"discard":
			var id := String(d.get("id", ""))
			if confirm_discard != id:
				confirm_discard = id
				Sfx.play("ui")
			else:
				confirm_discard = ""
				profile.scrap(id)
				Sfx.play("uiBack")
				sel = {"k": "slot", "i": 0}
				_changed()
		_:
			Sfx.play("ui")
	render()


func _changed() -> void:
	if loot_mgr != null and loot_mgr.has_method("refresh_gear"):
		loot_mgr.call("refresh_gear")
	changed.emit()


func _buy() -> void:
	if skill_sel == "":
		return
	if profile.buy_skill(skill_sel):
		Sfx.play("pickup", {"pitch": 1.2})
		confirm_respec = false
		_changed()
	else:
		Sfx.play("dry")
	render()


func _respec() -> void:
	if not confirm_respec:
		confirm_respec = true
		render()
		return
	var r: Dictionary = profile.respec()
	confirm_respec = false
	if r.get("ok", false):
		Sfx.play("crunch")
		skill_sel = _first_suggested()
		_changed()
	render()


func _first_suggested() -> String:
	for s: Dictionary in InkData.skills():
		if int(s.get("tier", 1)) == 1:
			return String(s["id"])
	return ""


# ------------------------------------------------------------------------------------------------ render

func render() -> void:
	if profile == null:
		return
	sc.hi_res = true
	InkScreen.hi_lib = sc.window_px.y >= 900.0
	match TABS[tab]:
		"inventory":
			sc.show_layout(_card_layout())
			_inventory()
		"skills":
			sc.show_layout("skills-spent" if InkSkills.spent(profile.skills()) > 0 else "skills")
			_skills()
		"character":
			sc.show_layout("character")
			_character()
	_only_menu()
	_header()
	sc.commit()
	sc.dom.refresh()


## the captures hold the whole page; the field kit shows #tabmenu only
func _only_menu() -> void:
	for e: Dictionary in sc.dom.els:
		if int(e.get("p", -1)) == -1:
			var id: String = e.get("id", "")
			if id != "tabmenu" and id != "fkDefs":
				e["hide"] = true
	sc._dirty = true
	for e2: Dictionary in sc.dom.els:
		var d: Variant = e2.get("data")
		if d is Dictionary:
			var dd: Dictionary = d
			if dd.has("tab") or dd.has("act") or dd.has("gact") or dd.has("skill") or dd.has("step"):
				e2["hit"] = "1"


func _header() -> void:
	var lv := profile.level()
	_t(sc.q("b", sc.q(".tm-lv")), str(lv), "centre")
	# Inkbolt prints the fixed name "Scrapper" here; Inkshot's is PLAYER_NAME (no junk theming, owner rule)
	_t(sc.q(".tm-title"), PLAYER_NAME)
	var hi := int(profile.slot.get("highest", 0))
	_t(sc.q(".tm-sub"), "Player level %d%s" % [lv, (" · level %d cleared" % hi) if hi > 0 else ""])
	_t(sc.q("b", sc.q(".tm-gems")), str(profile.gems()), "left")
	# the skills tab badge (points to spend)
	var badge := sc.q(".tm-badge")
	if not badge.is_empty():
		var pts := profile.points()
		sc.hide_el(badge, pts <= 0)
		_t(badge, str(pts), "centre")


# ------------------------------------------------------------------------------------------------ inventory

## which captured card fits the selection (gear.js cardFor kinds)
func _card_layout() -> String:
	match String(sel.get("k", "slot")):
		"slot":
			return "inventory"
		"gun":
			return "card-gun-backpack"
		"empty":
			return "card-empty-chip"
		"item":
			var it: Variant = InkLoot.find(profile.gear(), String(sel.get("id", "")))
			if it is Dictionary:
				var t: String = it.get("type", "")
				var r: String = it.get("rarity", "common")
				for n: String in ["card-%s-%s" % [r, t], "card-%s-%s" % [r, "shield" if t == "shield" else "mag"]]:
					if _has(n):
						return n
				if t == "armor":
					return "card-legendary-vest"
				if t == "shield":
					return "card-%s-shield" % r if _has("card-%s-shield" % r) else "card-rare-shield"
				if t == "scope":
					return "card-legendary-scope"
				if t == "grip":
					return "card-rare-grip"
				return "card-epic-mag"
	return "inventory"


static func _has(n: String) -> bool:
	return FileAccess.file_exists("res://assets/ui/layout/%s.json" % n)


func _gun_key(w: String) -> String:
	var def: Dictionary = InkData.weapons().get(w, {})
	return "gun:" + w + ("" if String(def.get("cls", "")) == "melee" else "@" + profile.tier_of(w))


## a gun's name dressed by its tier (gunskins.js: 'Cobalt Rivet'; the Standard tier keeps the plain name)
func _gun_name(w: String) -> String:
	var def: Dictionary = InkData.weapons().get(w, {})
	var nm: String = def.get("name", w)
	if String(def.get("cls", "")) == "melee":
		return nm
	return InkGunSkins.gun_name(w, profile.tier_of(w), nm)


func _gear_key(it: Dictionary) -> String:
	var t: String = it.get("type", "")
	var td: Dictionary = InkLoot.T()["types"].get(t, {})
	var models: Dictionary = td.get("models", {})
	var per := false
	if not models.is_empty():
		var first: Variant = models.values()[0]
		for v: Variant in models.values():
			if v != first:
				per = true
	return "gear:" + (t + "." + String(it.get("rarity", "")) if per else t)


func _inventory() -> void:
	var g: Dictionary = profile.gear()
	var lo: Array = profile.loadout()
	var mx := _loadout_max()
	# ---- EQUIPPED: weapon rows (captured: three rows; row 3 locked until the third slot opens)
	var rows := sc.qa(".inv-wrow")
	var eq_h := sc.q(".inv-eq")
	_t(sc.q("span", sc.q(".ep-h", eq_h)), "%d/%d" % [lo.size(), mx], "right")
	var chip_tpl := _chip_templates()
	# the cursor slot (gear.js S.slot): its tile frame is yellow (.sel) and its number badge too (.inv-wrow.cur)
	var styl := _slot_styles()
	for i in rows.size():
		if i < mx and not styl.is_empty():
			var on := i == slot_cur
			_copy_styles(sc.q(".inv-wslot", rows[i]), styl["tile_on" if on else "tile_off"])
			_copy_styles(sc.q(".inv-num", rows[i]), styl["num_on" if on else "num_off"])
	for i in rows.size():
		var row: Dictionary = rows[i]
		if i >= mx:
			_collapse(row)
			continue
		var w: String = String(lo[i]) if i < lo.size() else ""
		var tile := sc.q(".inv-wslot", row)
		var pic := sc.q(".ws-pic", tile)
		pic["thumb"] = _gun_key(w) if w != "" else ""
		sc.hide_el(pic, w == "")
		_t(sc.q(".ws-name", tile), _gun_name(w) if w != "" else "Empty slot")
		tile["data"] = {"gact": "slot", "slot": str(i)}
		# selected slot frame (.sel) and the yellow number (.cur): styles from the captured selected row
		_chips(row, w, g, chip_tpl)
	# ---- worn: shield, vest
	var worn := sc.qa(".inv-worn")
	var slots := ["shield", "armor"]
	for k in mini(worn.size(), 2):
		var it: Variant = profile.worn(slots[k])
		var tile2: Dictionary = worn[k]
		if it is Dictionary:
			var item: Dictionary = it
			_style_like(tile2, ".inv-worn.filled." + String(item.get("rarity", "common")))
			var pic2 := sc.q(".sh-pic", tile2)
			pic2["thumb"] = _gear_key(item)
			var nm := sc.q(".ws-name", tile2)
			_t(nm, String(item.get("name", "")))
			var cap := sc.q(".sh-cap", tile2)
			var st: Dictionary = item.get("stats", {})
			if slots[k] == "shield":
				_t(cap, str(int(st.get("capacity", 0))), "right")
				_t(sc.q("small", cap), "/%d" % int(st.get("capacity", 0)), "right")
				var pk := sc.q(".ws-perk", tile2)
				var perk: Variant = item.get("perk")
				sc.hide_el(pk, not (perk is Dictionary))
				if perk is Dictionary:
					_t(pk, String(InkLoot.T()["perks"].get(String(perk["id"]), {}).get("name", "")))
			else:
				_t(cap, "-%d%%" % roundi(float(st.get("dr", 0.0)) * 100.0), "right")
				_t(sc.q("small", cap), "+%d hp" % int(st.get("hp", 0)), "right")
			tile2["data"] = {"gact": "item", "item": String(item.get("id", ""))}
		else:
			sc.hide_el(sc.q(".sh-pic", tile2), true)
			sc.hide_el(sc.q(".sh-cap", tile2), true)
			_t(sc.q(".ws-name", tile2), "No shield" if slots[k] == "shield" else "No vest")
	# ---- bag count, gems digits
	var inv: Array = g.get("inv", [])
	var bag := sc.q(".inv-bag")
	_t(sc.q("b", bag), "%d/%d" % [inv.size(), profile.bag_cap()], "right")
	_gem_digits(sc.q(".inv-gems"), profile.gems())
	# ---- AMMO (gear.js ammoPanel: only in the tall layout): one row per carried gun, the one in hand marked
	var am := sc.q(".am-list")
	if not am.is_empty():
		var cur_src: Array = []
		var plain_src: Array = []
		var Lb: Array = InkScreen.lib("inventory").get("els", [])
		var j := 0
		while true:
			var r5 := InkScreen.find_in(Lb, "li", j, InkScreen.find_in(Lb, ".am-list"))
			if r5 < 0:
				break
			j += 1
			if String(Lb[r5].get("cls", "")).contains("cur"):
				cur_src = [Lb, r5]
			elif plain_src.is_empty():
				plain_src = [Lb, r5]
		sc.vlist(am, ammo.size(), func(row: Dictionary, i: int) -> void:
			var a: Dictionary = ammo[i]
			var src: Array = cur_src if a.get("cur", false) else plain_src
			if not src.is_empty():
				_copy_styles(row, src)
			sc.q(".am-pic", row)["thumb"] = _gun_key(String(a.get("id", "")))
			var bs := sc.qa("b", row)
			if bs.size() >= 2:
				_t(bs[0], str(int(a.get("mag", 0))), "right")
				_t(sc.q("small", bs[0]), "/%d" % int(a.get("size", 0)), "right")
				var sp: Variant = a.get("spare", 0)
				_t(bs[1], "∞" if (sp is float and is_inf(float(sp))) else str(int(sp)), "right"))
	# ---- BACKPACK
	_backpack(g, lo)
	# ---- the item card on the left
	_card(g, lo)


## the captured chip of each kind, as [layout els, index]: "<geom>|filled|<rarity>" / "<geom>|empty"
## captured styles of a plain and of the selected weapon slot (inventory.json: slot 3 is the selected one)
func _slot_styles() -> Dictionary:
	var L: Array = InkScreen.lib("inventory").get("els", [])
	var out := {}
	var k := 0
	while true:
		var r := InkScreen.find_in(L, ".inv-wrow", k)
		if r < 0:
			break
		k += 1
		var on: bool = String(L[r].get("cls", "")).contains("cur")
		var t := InkScreen.find_in(L, ".inv-wslot", 0, r)
		var n := InkScreen.find_in(L, ".inv-num", 0, r)
		if t >= 0 and not out.has("tile_on" if on else "tile_off"):
			out["tile_on" if on else "tile_off"] = [L, t]
			out["num_on" if on else "num_off"] = [L, n]
	return out if out.size() == 4 else {}


func _copy_styles(e: Dictionary, src: Array) -> void:
	if e.is_empty():
		return
	var L: Array = src[0]
	var a := InkScreen.subtree_of(L, int(src[1]))
	var b := InkScreen.subtree_of(sc.dom.els, int(e["i"]))
	for k in mini(a.size(), b.size()):
		var x: Dictionary = sc.dom.els[b[k]]
		var y: Dictionary = L[a[k]]
		if String(x.get("tag", "")) != String(y.get("tag", "")):
			continue
		x["s"] = (y["s"] as Dictionary).duplicate()
		for kk: String in ["bf", "af"]:
			if y.has(kk):
				x[kk] = (y[kk] as Dictionary).duplicate()
			else:
				x.erase(kk)


func _chip_templates() -> Dictionary:
	var out := {}
	var L: Array = InkScreen.lib("inventory").get("els", [])
	var k := 0
	while true:
		var r := InkScreen.find_in(L, ".inv-chip", k)
		if r < 0:
			break
		k += 1
		var parent: Dictionary = L[int(L[r]["p"])]
		var geom := "n4" if String(parent.get("cls", "")).contains("n4") else "n3"
		var cls: String = L[r].get("cls", "")
		var key := geom + "|" + ("empty" if cls.contains("empty") else "filled|" + cls.split(" ")[-1])
		if not out.has(key):
			out[key] = r
	return out


func _chips(row: Dictionary, w: String, g: Dictionary, tpl: Dictionary) -> void:
	var box := sc.q(".inv-chips", row)
	if box.is_empty():
		return
	var old := sc.children(box)
	for c: Dictionary in old:
		sc.hide_el(c, true)
		c["data"] = {}
	if w == "":
		return
	var def: Dictionary = InkData.weapons().get(w, {})
	var sl: Array = InkLoot.slots_for(w, def)
	var items: Dictionary = profile.attached(w)
	var geom := "n4" if sl.size() >= 4 else "n3"
	var L: Array = InkScreen.lib("inventory").get("els", [])
	# geometry: 4 columns (gap 6) or 3 columns (gap 8) over the chips box (fieldkit.css .inv-chips)
	var bw := float(box["l"][2])
	var cols := 4 if geom == "n4" else 3
	var gap := 6.0 if geom == "n4" else 8.0
	var cw := (bw - gap * (cols - 1)) / cols
	for k in sl.size():
		var slot_name: String = sl[k]
		var it: Variant = items.get(slot_name)
		var key := geom + "|" + ("filled|" + String(it.get("rarity", "common")) if it is Dictionary else "empty")
		if not tpl.has(key):
			key = geom + "|filled|rare" if it is Dictionary else geom + "|empty"
		if not tpl.has(key):
			for k2: String in tpl.keys():
				if k2.begins_with(geom) and k2.contains("empty") == not (it is Dictionary):
					key = k2
		if not tpl.has(key):
			continue
		var at := Vector2(float(box["l"][0]) + k * (cw + gap), float(box["l"][1]))
		var c2 := sc.graft_list(L, int(tpl[key]), box, at)
		var lab := sc.q(".chip-l", c2)
		var pic := sc.q(".chip-pic", c2)
		if it is Dictionary:
			_t(lab, String(it.get("name", "")), "centre")
			pic["thumb"] = _gear_key(it)
			c2["data"] = {"gact": "item", "item": String(it.get("id", "")), "w": w}
		else:
			_t(lab, String(InkLoot.T()["slotNames"].get(slot_name, slot_name)), "centre")
			pic["thumb"] = "gear:" + InkLoot.type_for_slot(slot_name)
			c2["data"] = {"gact": "chip", "w": w, "sl": slot_name}


## copy the styles of the first element matching sel in the inventory capture onto e's subtree
func _style_like(e: Dictionary, sel_s: String) -> void:
	for src: String in ["inventory", "inventory-worn-shield-card"]:
		var L: Array = InkScreen.lib(src).get("els", [])
		var r := InkScreen.find_in(L, sel_s)
		if r >= 0:
			var a := InkScreen.subtree_of(L, r)
			var b := InkScreen.subtree_of(sc.dom.els, int(e["i"]))
			if a.size() != b.size():
				var x0: Dictionary = sc.dom.els[b[0]]
				x0["s"] = (L[a[0]]["s"] as Dictionary).duplicate()
				return
			for k in a.size():
				var x: Dictionary = sc.dom.els[b[k]]
				x["s"] = (L[a[k]]["s"] as Dictionary).duplicate()
			return


func _gem_digits(box: Dictionary, n: int) -> void:
	if box.is_empty():
		return
	var b := sc.q("b", box)
	var digs := sc.children(b)
	var s := str(n)
	# right-aligned digit boxes: the captured four; more digits reuse the pitch to the left
	for i in digs.size():
		var d: Dictionary = digs[i]
		var k := s.length() - digs.size() + i
		sc.hide_el(d, k < 0)
		if k >= 0:
			_t(d, s.substr(k, 1), "centre")


func _collapse(e: Dictionary) -> void:
	# hide e and move the siblings below it up by its height (+ the grid gap)
	if e.is_empty():
		return
	sc.hide_el(e, true)
	var p: int = int(e.get("p", -1))
	if p < 0:
		return
	var h := float(e["l"][3]) + 10.0
	for c: Dictionary in sc.children(sc.dom.els[p]):
		if float(c["l"][1]) > float(e["l"][1]) + 1.0:
			sc.shift_tree(c, Vector2(0, -h))
	var gp: int = int(sc.dom.els[p].get("p", -1))
	if gp >= 0:
		for c2: Dictionary in sc.children(sc.dom.els[gp]):
			if float(c2["l"][1]) > float(e["l"][1]) + 1.0 and int(c2["i"]) != p:
				sc.shift_tree(c2, Vector2(0, -h))


## backpack (gear.js backpackCol): guns not carried, then loose attachments, shields, armour (rarity, then level)
func _backpack(g: Dictionary, lo: Array) -> void:
	var list := sc.q(".inv-bplist")
	if list.is_empty():
		return
	var L: Array = InkScreen.lib("inventory").get("els", [])
	var tpl_cat := InkScreen.find_in(L, ".inv-cat")
	var tpl_gun := InkScreen.find_in(L, ".inv-item.gun")
	var tpl_item := {}
	var k := 0
	while true:
		var r := InkScreen.find_in(L, ".gu-item", k)
		if r < 0:
			break
		k += 1
		var rar: String = String(L[r].get("cls", "")).split(" ")[-1]
		var has_perk := InkScreen.find_in(L, ".it-perk", 0, r) >= 0
		if not tpl_item.has(rar) and not has_perk:
			tpl_item[rar] = r
		if has_perk and not tpl_item.has("perk"):
			tpl_item["perk"] = r
	for c: Dictionary in sc.children(list):
		sc.hide_el(c, true)
	var x0 := float(list["l"][0]) + 2.0
	var y := float(L[tpl_cat]["l"][1]) if tpl_cat >= 0 else float(list["l"][1])
	var guns: Array = []
	for w: String in profile.arsenal():
		if not lo.has(w) and InkData.weapons().has(w):
			guns.append(w)
	var inv: Array = (g.get("inv", []) as Array).duplicate()
	var loose: Array = []
	for it: Dictionary in inv:
		var wsl := InkLoot.worn_slot(g, it.get("id"))
		var at: Variant = InkLoot.attached_to(g, it.get("id"))
		if wsl != "":
			continue
		if at is Dictionary and lo.has(String(at["weapon"])):
			continue
		loose.append(it)
	var rank := {"legendary": 0, "epic": 1, "rare": 2, "common": 3}
	loose.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var ra: int = rank.get(a.get("rarity", "common"), 4)
		var rb: int = rank.get(b.get("rarity", "common"), 4)
		if ra != rb:
			return ra < rb
		if float(a.get("level", 0)) != float(b.get("level", 0)):
			return float(a.get("level", 0)) > float(b.get("level", 0))
		return String(a.get("id", "")) < String(b.get("id", "")))
	var cats := [["Weapons", "gun", guns], ["Attachments", "att", loose.filter(func(it: Dictionary) -> bool: return InkLoot.is_attachment(it))],
		["Shields", "shield", loose.filter(func(it: Dictionary) -> bool: return String(it.get("type", "")) == "shield")],
		["Armour", "armor", loose.filter(func(it: Dictionary) -> bool: return String(it.get("type", "")) == "armor")]]
	var first := true
	var count := 0
	for cat: Array in cats:
		var items: Array = cat[2]
		if items.is_empty():
			continue
		if tpl_cat >= 0:
			y += 0.0 if first else 14.0
			var h4 := sc.graft_list(L, tpl_cat, list, Vector2(float(L[tpl_cat]["l"][0]), y))
			var span := sc.q("span", h4)
			_t(span, String(cat[0]), "centre")
			y += float(L[tpl_cat]["l"][3]) + 8.0
		first = false
		if cat[1] == "gun":
			for w2: String in items:
				var t := sc.graft_list(L, tpl_gun, list, Vector2(float(L[tpl_gun]["l"][0]), y))
				sc.q(".it-pic", t)["thumb"] = _gun_key(w2)
				_t(sc.q(".it-name", t), _gun_name(w2), "centre")
				t["data"] = {"gact": "gun", "gun": w2}
				y += float(L[tpl_gun]["l"][3]) + 10.0
			y -= 10.0
		else:
			var col := 0
			var tw := 133.89
			var th := 96.0
			for it2: Dictionary in items:
				count += 1
				var rar2: String = it2.get("rarity", "common")
				var src: int = tpl_item.get(rar2, tpl_item.values()[0])
				var has_p: bool = it2.get("perk") is Dictionary
				var t2 := sc.graft_list(L, src, list, Vector2(x0 - 2.0 + col * (tw + 10.0), y))
				tw = float(t2["l"][2])
				th = float(t2["l"][3])
				sc.q(".it-pic", t2)["thumb"] = _gear_key(it2)
				_t(sc.q(".it-name", t2), String(it2.get("name", "")), "centre")
				var pk := sc.q(".it-perk", t2)
				if not pk.is_empty():
					sc.hide_el(pk, not has_p)
				t2["data"] = {"gact": "item", "item": String(it2.get("id", ""))}
				col += 1
				if col == 2:
					col = 0
					y += th + 10.0
			if col == 1:
				y += th + 10.0
			y -= 10.0
	var bp := sc.q(".inv-bp")
	_t(sc.q("span", sc.q(".ep-h", bp)), str(count + guns.size()), "right")
	list["scroll"] = [0, 0, list["l"][2], y - float(list["l"][1]), list["l"][2], list["l"][3]]


## the card on the left (gear.js cardFor): rewrites the captured card of the same kind for the selection; the blocks
## (stats, notes, fitted mods, foot, actions) are lists cloned from their captured rows and stacked again
func _card(g: Dictionary, lo: Array) -> void:
	var card := sc.q(".inv-card")
	if card.is_empty():
		return
	sc.vflow_init(card)
	for e: Dictionary in sc.qa("li", sc.q(".ic-notes", card)):
		if not e.has("_txt0n"):
			e["_txt0n"] = (e.get("txt", []) as Array).size()
	var k: String = sel.get("k", "slot")
	var T: Dictionary = InkLoot.T()
	if k == "slot" or k == "gun":
		var w: String = String(lo[int(sel.get("i", 0))]) if k == "slot" and int(sel.get("i", 0)) < lo.size() else String(sel.get("id", ""))
		if w == "":
			return
		var def: Dictionary = InkData.weapons().get(w, {})
		var at := lo.find(w)
		var req := sc.qa("span", sc.q(".ic-req", card))
		var tier := profile.tier_of(w)
		var tname: String = {"gray": "Standard", "green": "Tuned", "blue": "Rare", "purple": "Epic", "orange": "Prime"}.get(tier, "Standard")
		if req.size() >= 2:
			_t(req[0], "%s %s" % [tname, InkHud.cls_name(String(def.get("cls", "pistol")))])
			_t(req[1], "Lv %d" % int(profile.gun_level(w)), "right")
		_t(sc.q(".ic-name", card), _gun_name(w))
		var gst: Array = InkCard.gun_stats(w, profile)
		# a rolled magazine (wdrops.js roll: slot.gunRoll[w].mag) replaces the def's
		var roll: Variant = (profile.slot.get("gunRoll", {}) as Dictionary).get(w)
		if roll is Dictionary and roll.has("mag"):
			for st0: Dictionary in gst:
				if st0.get("key", "") == "mag":
					var mg := roundf(float(roll["mag"]) * float(profile.skill_fx().get("magMul", 1.0)))
					st0["txt"] = str(int(mg))
		_stat_rows(card, gst)
		# notes (gear.js: acid, shock, optic, extended mag, built-in scope, splash, unlimited ammo)
		var md: Dictionary = InkLoot.apply_mods(def, profile.attached(w))
		var notes: Array = []
		if float(md.get("acid", 0.0)) > 0.0:
			notes.append("Acid +%d%% of each hit over %.1f s" % [roundi(float(md["acid"]) * 100.0), float(md.get("acidDur", 0.0))])
		if bool(profile.skill_fx().get("shock", false)):
			notes.append("Shock rounds")
		if md.get("optic", false) and float(md.get("aimZoom", 0.0)) > 0.0:
			notes.append("Scope %.1fx zoom" % (1.0 / float(md["aimZoom"])))
		var mods: Dictionary = md.get("mods", {})
		if mods.has("mag") and def.get("mag") != null:
			notes.append("Extended mag: +%d rounds, %d%% faster reload" % [int(float(md.get("mag", 0)) - float(def.get("mag", 0))), roundi(float(mods["mag"]["stats"].get("reload", 0.0)) * 100.0)])
		if float(def.get("scopeZoom", 0) if def.get("scopeZoom") != null else 0) > 0.0:
			notes.append("Built-in %sx scope" % str(def["scopeZoom"]))
		if def.get("splash", false):
			notes.append("Splash damage, %s m" % str(def.get("radius", 0)))
		var rv: Variant = def.get("reserve")
		if rv is float and is_inf(float(rv)):
			notes.append("Unlimited spare ammo")
		_notes(card, notes)
		var items: Dictionary = profile.attached(w)
		var keys: Array = items.keys()
		var mods_ul := sc.q(".ic-mods", card)
		sc.vlist(mods_ul, keys.size(), func(row: Dictionary, i: int) -> void:
			var it: Dictionary = items[keys[i]]
			sc.q(".ic-modpic", row)["thumb"] = _gear_key(it)
			_t(sc.q("b", row), String(it.get("name", "")))
			sc.recolour(row, String(T["rarityById"]["rare"]["color"]), String(T["rarityById"][it.get("rarity", "common")]["color"])))
		_t(sc.q(".ic-tag", card), ("Key %d" % (at + 1)) if at >= 0 else "Backpack", "centre")
		var elem := sc.q(".ic-elem", card)
		if not elem.is_empty():
			sc.hide_el(elem, float(md.get("acid", 0.0)) <= 0.0)
		sc.q(".ic-pic", card)["thumb"] = _gun_key(w)
		# actions: To slot N (each other slot), Unequip, Drop; a backpack gun: Swap into / Carry in, Drop
		var acts: Array = []
		var mx := _loadout_max()
		if at >= 0:
			for k2 in mx:
				if k2 != at and (k2 < lo.size() or (k2 == lo.size() and at != lo.size() - 1)):
					acts.append(["To slot %d" % (k2 + 1), {"gact": "moveslot", "w": w, "to": str(k2)}])
			if lo.size() > 1:
				acts.append(["Unequip", {"gact": "unequipgun", "w": w}])
				acts.append(["Drop", {"gact": "dropgun", "w": w}])
		else:
			var tgt := mini(int(sel.get("i", 0)), mx - 1)
			acts.append([("Swap into slot %d" if tgt < lo.size() else "Carry in slot %d") % (tgt + 1), {"gact": "equipgun", "gun": w, "slot": str(tgt)}])
			acts.append(["Drop", {"gact": "dropgun", "w": w}])
		_acts(card, acts)
	elif k == "item":
		var it2: Variant = InkLoot.find(g, String(sel.get("id", "")))
		if not (it2 is Dictionary):
			return
		var item: Dictionary = it2
		var req2 := sc.qa("span", sc.q(".ic-req", card))
		if req2.size() >= 2:
			_t(req2[0], "%s %s" % [T["rarityById"][item["rarity"]]["name"], T["types"].get(item["type"], {}).get("name", "Gear")])
			_t(req2[1], "Lv %d" % int(item.get("level", 1)), "right")
		_t(sc.q(".ic-name", card), String(item.get("name", "")))
		var vs := sc.q(".ic-vs", card)
		if not vs.is_empty():
			sc.hide_el(vs, true)
		var st: Array = []
		for l: Dictionary in InkLoot.stat_lines(item):
			st.append({"label": l["k"], "txt": l["v"]})
		_stat_rows(card, st)
		var inotes: Array = []
		var td: Dictionary = T["types"].get(item["type"], {})
		if not InkLoot.is_worn(item):
			inotes.append(_fits_note(td))
		if String(item["type"]) == "armor":
			inotes.append("Cuts the damage that gets past your shield")
		_notes(card, inotes)
		sc.q(".ic-pic", card)["thumb"] = _gear_key(item)
		var wsl := InkLoot.worn_slot(g, item.get("id"))
		var at2: Variant = InkLoot.attached_to(g, item.get("id"))
		_t(sc.q(".ic-tag", card), "Equipped" if wsl != "" else (("On " + _short(String(at2["weapon"]))) if at2 is Dictionary else "Backpack"), "centre")
		var seg := sc.q(".gu-fit", card)
		if not seg.is_empty():
			var fits_w: Array = []
			for x: String in lo:
				if InkLoot.compatible(item, x, InkData.weapons()[x]):
					fits_w.append(x)
			var bts := sc.children(seg)
			for i2 in bts.size():
				var bt: Dictionary = bts[i2]
				sc.hide_el(bt, i2 >= fits_w.size())
				if i2 < fits_w.size():
					var x2: String = fits_w[i2]
					sc.q(".gu-wpic", bt)["thumb"] = _gun_key(x2)
					_t(sc.q("span", bt, 1) if not sc.q("span", bt, 1).is_empty() else {}, _short(x2), "centre")
					bt["data"] = {"gact": "detach" if (at2 is Dictionary and String(at2["weapon"]) == x2) else "fit", "id": String(item["id"]), "w": x2}
		for b2: Dictionary in sc.qa("button", card):
			var bd2: Dictionary = b2.get("data", {})
			if bd2.has("id"):
				bd2["id"] = String(item.get("id", ""))
	sc.vflow(card)


func _stat_rows(card: Dictionary, stats: Array) -> void:
	var ul := sc.q(".ic-stats", card)
	if ul.is_empty():
		return
	sc.vlist(ul, stats.size(), func(row: Dictionary, i: int) -> void:
		var st: Dictionary = stats[i]
		_t(sc.q("span", row), String(st.get("label", "")))
		_t(sc.q("b", row), String(st.get("txt", "")), "right")
		var ic := sc.q(".ic-si", row)
		if not ic.is_empty() and st.has("icon"):
			ic["svg"] = _si_svg(String(st["icon"]), String(ic.get("svg", "")))
		var cm := sc.q(".cmp", row)
		if not cm.is_empty():
			sc.hide_el(cm, true))


## gear.js SI stat glyphs (24 x 24, currentColor)
const SI := {
	"dmg": "<circle cx=\"12\" cy=\"12\" r=\"8\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.6\"/><path d=\"M12 1v7M12 16v7M1 12h7M16 12h7\" stroke=\"currentColor\" stroke-width=\"2.6\"/>",
	"acc": "<path d=\"M12 3v18M3 12h18\" stroke=\"currentColor\" stroke-width=\"2\"/><circle cx=\"12\" cy=\"12\" r=\"4\" fill=\"currentColor\"/>",
	"rate": "<path d=\"M4 6h10l-2-3M4 12h14M4 18h10l-2 3\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.6\"/>",
	"reload": "<path d=\"M19 12a7 7 0 1 1-2.05-4.95\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"3\"/><path d=\"M21 3v7h-7z\" fill=\"currentColor\"/>",
	"mag": "<path d=\"M8 2h8l-1.2 20H9.2z\" fill=\"currentColor\"/><path d=\"M10 7h4M10 11h4M10 15h4\" stroke=\"#15121C\" stroke-width=\"1.8\"/>",
	"recoil": "<path d=\"M4 20 18 6M12 4h8v8\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"3\"/>",
}


func _si_svg(icon: String, old: String) -> String:
	if not SI.has(icon) or old == "":
		return old
	var head := old.substr(0, old.find(">") + 1)
	return head + SI[icon] + "</svg>"


func _loadout_max() -> int:
	# gear.js maxSlots: IB.Skills.loadoutMax(levels cleared); Inkshot keeps "highest" in step with the player level
	return InkSkills.loadout_max(int(profile.slot.get("highest", profile.level())))


static func _short(w: String) -> String:
	var nm: String = InkData.weapons().get(w, {}).get("name", w)
	var p := nm.split(" ")
	return " ".join(p.slice(1)) if p.size() > 1 else nm


static func _fits_note(td: Dictionary) -> String:
	var cl: Array = []
	for c: String in td.get("classes", []):
		cl.append(InkHud.cls_name(c))
	var t := "Fits " + ", ".join(cl)
	if td.get("noScoped", false):
		t += " without optics"
	if td.get("noActions") is Array:
		var acts: Array = []
		for a: String in td["noActions"]:
			acts.append(a + "s")
		t += " (not " + ", ".join(acts) + ")"
	return t


func _notes(card: Dictionary, notes: Array) -> void:
	var ul := sc.q(".ic-notes", card)
	if ul.is_empty():
		return
	sc.vlist(ul, notes.size(), func(row: Dictionary, i: int) -> void:
		if not row.has("_txt0n"):
			row["_txt0n"] = 1
			row["_lh"] = 20.69
		_t(row, String(notes[i]))
		sc.fit_lines(row))


## the action buttons (captured: a 2 x 2 grid of .gu-btn); labels and data rewritten, extra ones hidden
func _acts(card: Dictionary, acts: Array) -> void:
	var bts := sc.qa(".gu-btn", card)
	for i in bts.size():
		var b: Dictionary = bts[i]
		sc.hide_el(b, i >= acts.size())
		if i < acts.size():
			var lbl := sc.q(".btn-l", b)
			_t(lbl if not lbl.is_empty() else b, String(acts[i][0]), "centre")
			b["data"] = acts[i][1]


# ------------------------------------------------------------------------------------------------ skills

func _skills() -> void:
	var sk: Dictionary = profile.skills()
	var h := profile.gained()
	# node styles by state class (tabmenu.js node(): st-max | st-part | st-open | st-locked, buyable, sel, cap)
	var lib_nodes := {}
	for src: String in ["skills", "skills-spent"]:
		var L: Array = InkScreen.lib(src).get("els", [])
		var k := 0
		while true:
			var r := InkScreen.find_in(L, ".sk-node", k)
			if r < 0:
				break
			k += 1
			var cls := _node_key(String(L[r].get("cls", "")))
			if not lib_nodes.has(cls):
				lib_nodes[cls] = [L, r]
	for n: Dictionary in sc.qa(".sk-node"):
		var id: String = String(n.get("data", {}).get("skill", ""))
		if id == "":
			continue
		var s: Dictionary = InkData.skill_by_id().get(id, {})
		var q := _state(s, sk, h)
		var cls := "st-" + String(q["st"]) + (" cap" if String(n.get("cls", "")).contains("cap") else "") + (" buyable" if q["ok"] else "") + (" sel" if skill_sel == id else "")
		var key := _node_key(cls)
		var src_n: Variant = lib_nodes.get(key)
		if src_n == null:
			src_n = lib_nodes.get(_node_key("st-" + String(q["st"])))
		if src_n != null:
			var L2: Array = src_n[0]
			var r2: int = src_n[1]
			var a := InkScreen.subtree_of(L2, r2)
			var b := InkScreen.subtree_of(sc.dom.els, int(n["i"]))
			for j in mini(a.size(), b.size()):
				var x: Dictionary = sc.dom.els[b[j]]
				if L2[a[j]].get("tag") == "svg":
					continue
				x["s"] = (L2[a[j]]["s"] as Dictionary).duplicate()
			n["tf"] = L2[r2].get("tf")
			if n["tf"] == null:
				n.erase("tf")
			n.erase("_m")
			sc.dom._prepare(n)
		var rk := sc.q(".sk-rank", n)
		_t(rk, "%d/%d" % [int(q["r"]), int(s.get("max", 1))], "centre")
	# plate: level, points, respec
	var plate := sc.q(".sk-plate")
	_t(sc.q("b", sc.q(".fk-lv", plate)), str(profile.level()), "centre")
	_t(sc.q(".sk-whoname", plate), PLAYER_NAME)
	_t(sc.q("b", sc.q(".sk-points", plate)), str(profile.points()), "centre")
	_t(sc.q(".hint", sc.q(".sk-rbtn", plate)), str(int(InkSkills.respec_cost(h))), "left")
	_t(sc.q(".btn-l", sc.q(".sk-rbtn", plate)), "Confirm reset" if confirm_respec else "Respec")
	# tree foot: points spent
	_t(sc.q(".sk-spent"), str(InkSkills.spent(sk)), "right")
	# detail card of the selection
	var s2: Dictionary = InkData.skill_by_id().get(skill_sel, {})
	if not s2.is_empty():
		var card := sc.q(".sk-card")
		var q2 := _state(s2, sk, h)
		_t(sc.q("b", sc.q(".sk-dtxt", card)), String(s2.get("name", "")))
		_t(sc.q(".sk-rank", card), "%d/%d" % [int(q2["r"]), int(s2.get("max", 1))], "centre")
		_t(sc.q(".sk-text", card), String(s2.get("text", "")))
		var cost := int(s2.get("cost", 1))
		var lbl := ("Spend %d point%s" % [cost, "s" if cost > 1 else ""]) if q2["ok"] else (("Maxed" if int(s2.get("max", 1)) > 1 else "Owned") if String(q2["reason"]) == "max" else "Locked")
		_t(sc.q(".btn-l", sc.q(".sk-buy", card)), lbl, "centre")
	if not s2.is_empty():
		var card2 := sc.q(".sk-card")
		var q3 := _state(s2, sk, h)
		var r3: int = int(q3["r"])
		var tx: Dictionary = InkSkills.rank_text(skill_sel, r3)
		var tier: Dictionary = InkSkills.tier_info(int(s2.get("tier", 1)))
		var kind := "Endgame" if String(s2.get("kind", "")) == "capstone" else String(tier.get("name", "Tier %d" % int(s2.get("tier", 1)))) + (" · special" if String(s2.get("kind", "")) == "special" else "")
		_t(sc.q("small", sc.q(".sk-dtxt", card2)), kind)
		var lines := sc.q(".sk-lines", card2)
		var ps := sc.children(lines)
		if int(s2.get("max", 1)) > 1 and ps.size() >= 2:
			sc.hide_el(ps[0], r3 <= 0)
			_t(ps[0], " " + String(tx.get("now", "")))
			_t(ps[1], " " + String(tx["next"]) if tx.get("next") != null else "Maxed out")
		var rk := sc.q(".sk-ranks", card2)
		var spans := sc.children(rk)
		var ranks: Array = s2.get("ranks", [])
		var styl := {}
		for sp: Dictionary in spans:
			styl[String(sp.get("cls", ""))] = (sp["s"] as Dictionary).duplicate()
		for i in spans.size():
			var sp2: Dictionary = spans[i]
			sc.hide_el(sp2, i >= ranks.size())
			if i < ranks.size():
				var want := "on" if i < r3 else ("next" if i == r3 else "")
				if styl.has(want):
					sp2["s"] = (styl[want] as Dictionary).duplicate()
				_t(sp2, "+%s%s" % [InkData.js_str(float(ranks[i])), String(s2.get("unit", ""))], "centre")
	# active list (bonus panel): one row per owned skill, icon from its tree node
	var icons := {}
	for n2: Dictionary in sc.qa(".sk-node"):
		var sid: String = String(n2.get("data", {}).get("skill", ""))
		var ic := sc.q("svg", n2)
		if sid != "" and not ic.is_empty():
			icons[sid] = ic.get("svg", "")
	var owned: Array = []
	for s4: Dictionary in InkData.skills():
		if InkSkills.rank(sk, String(s4["id"])) > 0:
			owned.append(s4)
	var ul := sc.q("ul", sc.q(".sk-blist"))
	if not ul.is_empty():
		sc.vlist(ul, owned.size(), func(row: Dictionary, i: int) -> void:
			var s5: Dictionary = owned[i]
			var r5 := InkSkills.rank(sk, String(s5["id"]))
			var ic2 := sc.q("svg", row)
			if not ic2.is_empty() and icons.has(String(s5["id"])):
				ic2["svg"] = icons[String(s5["id"])]
			_t(sc.q("b", row), String(s5.get("name", "")))
			_t(sc.q("small", row), String(s5.get("stat", "")))
			var v := ("+%s%s" % [InkData.js_str(float(s5["ranks"][mini(r5, int(s5["max"])) - 1])), String(s5.get("unit", ""))]) if int(s5.get("max", 1)) > 1 else "On"
			_t(sc.q("em", row), v, "right"))
	# active list (bonus panel) counts
	var total := 0
	for s3: Dictionary in InkData.skills():
		total += int(s3.get("max", 1)) * int(s3.get("cost", 1))
	var bf := sc.q(".sk-bfoot")
	var bb := sc.q("b", bf)
	_t(sc.q("small", bf), "/%d" % total, "left")
	_t(bb, str(InkSkills.spent(sk)), "right")


static func _node_key(cls: String) -> String:
	var parts := cls.split(" ", false)
	var keep: Array = []
	for p: String in parts:
		if p.begins_with("st-") or p in ["cap", "buyable", "sel"]:
			keep.append(p)
	keep.sort()
	return " ".join(keep)


func _state(s: Dictionary, sk: Dictionary, h: int) -> Dictionary:
	var id: String = s.get("id", "")
	var r := InkSkills.rank(sk, id)
	var cb: Dictionary = InkSkills.can_buy(sk, h, id)
	var open := InkSkills.tier_unlocked(sk, int(s.get("tier", 1)))
	var owner := InkSkills.group_owner(sk, s.get("group"))
	var shut := owner != "" and owner != id
	var st := "max" if r >= int(s.get("max", 1)) else ("part" if r > 0 else ("open" if open and not shut else "locked"))
	return {"r": r, "ok": bool(cb.get("ok", false)), "reason": String(cb.get("reason", "")), "st": st}


# ------------------------------------------------------------------------------------------------ character

func _character() -> void:
	var lv := profile.level()
	var xpp: Dictionary = profile.progress()
	var id := sc.q(".ch-id")
	_t(sc.q("b", sc.q(".ch-badge", id)), str(lv), "centre")
	_t(sc.q(".ch-title", id), PLAYER_NAME, "centre")
	_t(sc.q(".ch-sub", id), "Player level %d of %d" % [lv, InkData.player_level_cap()], "centre")
	var bars := sc.qa(".ch-bar", id)
	var span := float(xpp.get("span", 0))
	if bars.size() >= 2:
		var tr := sc.q("i", bars[0])
		_wbar(sc.q("i", tr), tr, float(xpp.get("frac", 0.0)))
		_t(sc.q("b", bars[0]), ("%s/%s" % [InkHud._fmt_int(int(floor(float(xpp.get("into", 0))))), InkHud._fmt_int(int(span))]) if span > 0.0 else "Max", "right")
		var earned := InkSkills.earned(profile.gained())
		var tot := InkSkills.total_points()
		var tr2 := sc.q("i", bars[1])
		_wbar(sc.q("i", tr2), tr2, float(earned) / maxf(1.0, tot))
		_t(sc.q("b", bars[1]), "%d/%d" % [earned, tot], "right")
	var nx := sc.q(".ch-next", id)
	if span > 0.0:
		_t(sc.q("b", nx), "%s XP" % InkHud._fmt_int(int(ceil(span - float(xpp.get("into", 0))))), "left")
		_t(nx, " to LV %d" % (lv + 1), "centre")


	# combat stats (tabmenu.js characterPanel): health, shield, armour, then every multi-rank skill; owned rows .hl
	var g: Dictionary = profile.gear()
	var sk: Dictionary = profile.skills()
	var sh: Variant = profile.worn("shield")
	var vs: Variant = profile.worn("armor")
	var vals: Array = []
	var mhp := max_hp if max_hp > 0.0 else 100.0
	if max_hp <= 0.0 and player != null and "max_hp" in player:
		mhp = float(player.get("max_hp"))
	vals.append([str(roundi(mhp)), false])
	if sh is Dictionary:
		var shp: Variant = InkLoot.perk_line(sh)
		vals.append(["%s · %s/s%s" % [InkData.js_str(float(sh["stats"]["capacity"])), InkData.js_str(float(sh["stats"]["rate"])), (" · " + String(shp["name"])) if shp is Dictionary else ""], true])
	else:
		vals.append(["None", false])
	if vs is Dictionary:
		var va: Dictionary = InkLoot.armor_of(vs)
		vals.append(["-%d%% · +%s hp" % [roundi(float(va["dr"]) * 100.0), InkData.js_str(float(va["hp"]))], true])
	else:
		vals.append(["None", false])
	for s3: Dictionary in InkData.skills():
		if int(s3.get("max", 1)) > 1:
			var r3 := InkSkills.rank(sk, String(s3["id"]))
			vals.append([("+%s%s" % [InkData.js_str(float(s3["ranks"][mini(r3, int(s3["max"])) - 1])), String(s3.get("unit", ""))]) if r3 > 0 else "—", r3 > 0])
	var lis := sc.qa("li", sc.q(".ch-stats"))
	var hl_src: Array = []
	var pl_src: Array = []
	var L: Array = InkScreen.lib("character").get("els", [])
	var kk := 0
	while hl_src.is_empty() or pl_src.is_empty():
		var r4 := InkScreen.find_in(L, "li", kk, InkScreen.find_in(L, ".ch-stats"))
		if r4 < 0:
			break
		kk += 1
		if String(L[r4].get("cls", "")).contains("hl"):
			if hl_src.is_empty():
				hl_src = [L, r4]
		elif pl_src.is_empty():
			pl_src = [L, r4]
	for i in mini(lis.size(), vals.size()):
		var li: Dictionary = lis[i]
		var src: Array = hl_src if vals[i][1] else pl_src
		if not src.is_empty():
			var a := InkScreen.subtree_of(src[0], int(src[1]))
			var b := InkScreen.subtree_of(sc.dom.els, int(li["i"]))
			for k in mini(a.size(), b.size()):
				if String(sc.dom.els[b[k]].get("tag")) != "svg":
					sc.dom.els[b[k]]["s"] = ((src[0] as Array)[a[k]]["s"] as Dictionary).duplicate()
		_t(sc.q("b", li), String(vals[i][0]), "right")
	# record: this level, career
	var st: Dictionary = profile.slot.get("stats", {})
	var rn := run
	var lists := sc.qa(".ch-list")
	var rec1 := [("%d · %s" % [int(rn.get("level", 1)), String(rn.get("name", ""))]) if rn.has("name") else "—", InkHud.mmss(float(rn.get("time", 0))), str(int(rn.get("kills", 0))), str(maxi(0, int(rn.get("retries", 0))))]
	# weapons.js W.playable: not thrown, melee or projectile, and a model (InkThumbs knows the models)
	var nweap := 0
	for w: String in InkData.weapons().keys():
		var fire: String = String(InkData.weapons()[w].get("fire", ""))
		if fire != "throw" and fire != "melee" and fire != "projectile" and not InkThumbs.parts("gun", w).is_empty():
			nweap += 1
	var rec2 := [str(int(profile.slot.get("highest", 0))), str(int(st.get("kills", 0)) + int(rn.get("kills", 0))), str(int(st.get("deaths", 0)) + int(rn.get("deaths", 0))),
		InkHud.mmss(float(st.get("time", 0)) + float(rn.get("time", 0))), "%d/%d" % [profile.arsenal().size(), nweap], str(int(g.get("found", 0))), str(profile.gems())]
	for li_i in lists.size():
		var vals2: Array = rec1 if li_i == 0 else rec2
		var rows2 := sc.qa("li", lists[li_i])
		for j in mini(rows2.size(), vals2.size()):
			_t(sc.q("b", rows2[j]), String(vals2[j]), "right")


func _wbar(fill: Dictionary, track: Dictionary, f: float) -> void:
	if fill.is_empty() or track.is_empty():
		return
	sc.set_width(fill, float(track["l"][2]) * clampf(f, 0.0, 1.0))


# ------------------------------------------------------------------------------------------------ helpers

func _t(e: Dictionary, t: String, anchor := "") -> void:
	if e.is_empty():
		return
	sc.set_text(e, t, anchor)
