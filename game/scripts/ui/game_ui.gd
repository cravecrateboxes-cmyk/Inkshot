class_name InkGameUI
extends Node
## The whole Inkbolt UI for one level, wired the way src/game/game.js wires IB.HUD / IB.LootHUD / IB.TabMenu /
## IB.Menus / IB.Loader. A level does:
##   var ui := InkGameUI.new(); add_child(ui); ui.setup(profile, player)
##   per frame: ui.hud.health(..) / weapon(..) / stamina(..) / slots(..) / crosshair(..) / radar(..) ... (see hud.gd)
##   events:    ui.hud.hit(kind) / arc(angle) / feed(..) / toast(..) / loot(item, note) / pickup(..) / use(d) ...
##   end:       ui.results(d) / ui.fail()        level start: ui.intro({level, name, zones, line})
##   loading:   ui.loader.show_loader(d) / progress(f) / hide_loader(ms, cb)
## Pause (action "pause", Esc) opens the pause menu and pauses the tree; "field_kit" (Tab) opens the field kit.
## Signals carry the menu choices; the level decides what they do.

signal resumed
signal paused
signal restart_requested      ## pause > Restart level
signal quit_requested         ## pause > Quit to title, fail > Quit to title
signal next_requested         ## results > Continue
signal replay_requested       ## results > Replay level
signal retry_requested        ## fail > Retry level
signal setting_changed(key: String, value: Variant)

var hud: InkHud
var kit: FieldKit
var menus: InkMenus
var loader: InkLoader
var profile: InkProfile
var player: Node
var settings := {"fov": 100, "graphics": "auto", "reduceFlash": false, "sfx": true}
var level_info := {"level": 1, "name": "", "zone": 1, "zones": 1}
var _in_pause := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	hud = InkHud.new()
	add_child(hud)
	kit = FieldKit.new()
	add_child(kit)
	menus = InkMenus.new()
	add_child(menus)
	loader = InkLoader.new()
	add_child(loader)
	menus.act.connect(_on_act)
	menus.setting_changed.connect(func(k: String, v: Variant) -> void:
		settings[k] = v
		if k == "sfx":
			Sfx.set_enabled(bool(v))
		setting_changed.emit(k, v))
	kit.closed.connect(func() -> void:
		if _in_pause:
			get_tree().paused = true
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			hud.visible = false
			_show_pause())


func setup(p: InkProfile, pl: Node = null) -> void:
	profile = p
	player = pl
	kit.set_profile(p)
	hud.profile = p
	kit.player = pl
	kit.hud = hud
	if p != null:
		hud.gems(p.gems())
		var pr: Dictionary = p.progress()
		hud.level(p.level(), p.points(), pr, 0)


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("pause") and not kit.is_open and not menus.is_open() and not loader.visible_now():
		pause_game()
		get_viewport().set_input_as_handled()


func pause_game() -> void:
	_in_pause = true
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	hud.visible = false
	_show_pause()
	paused.emit()


func _show_pause() -> void:
	menus.pause({"level": level_info["level"], "name": level_info["name"], "zone": level_info["zone"], "zones": level_info["zones"], "gems": profile.gems() if profile else 0})


func resume_game() -> void:
	_in_pause = false
	menus.hide_menu()
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	hud.visible = true
	resumed.emit()


func results(d: Dictionary) -> void:
	hud.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menus.results(d)


func fail() -> void:
	hud.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menus.fail()


func intro(d: Dictionary, ms := 2600.0) -> void:
	level_info["level"] = d.get("level", 1)
	level_info["name"] = d.get("name", "")
	level_info["zones"] = d.get("zones", 1)
	menus.intro(d, ms)


func _on_act(a: String) -> void:
	match a:
		"resume":
			resume_game()
		"fieldkit", "kit":
			menus.hide_menu()
			kit.open(0)
		"settings":
			menus.settings(settings, "pause" if _in_pause else "title")
		"back":
			if _in_pause:
				_show_pause()
			else:
				menus.hide_menu()
		"restart":
			_in_pause = false
			menus.hide_menu()
			get_tree().paused = false
			restart_requested.emit()
		"quit":
			_in_pause = false
			menus.hide_menu()
			get_tree().paused = false
			quit_requested.emit()
		"next":
			menus.hide_menu()
			next_requested.emit()
		"replay":
			menus.hide_menu()
			replay_requested.emit()
		"retry":
			menus.hide_menu()
			retry_requested.emit()
