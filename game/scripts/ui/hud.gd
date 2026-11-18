class_name InkHud
extends CanvasLayer
## Port of Inkbolt src/ui/hud.js (IB.HUD) + src/ui/loothud.js (IB.LootHUD) + the cloak readout of skillhud.js.
## The HUD is Inkbolt's own DOM, captured from the running page in every state it can show (assets/ui/layout/hud-*.json:
## every element's box, computed CSS, text runs, inline SVG) and painted by InkDom. Each state class of a widget
## (".low", ".reloading", "t-epic" ...) is a captured variant of that widget's subtree; the calls below pick the
## variant and write the values (texts, bar widths, icons) exactly where hud.js writes them.
##
## Inkbolt API (same names in snake_case, same arguments; call every frame, only changes repaint):
##   health(hp, max)  weapon({id, name, cls, level, mag, magSize, reserve, reloading, reloadFrac})  ammo(mag, res)
##   stamina(f, sliding)  slots([{slot, cls, name, on}])  kit(melee_name, grenades)  level(lv, points, prog, gain)
##   gems(n, pulse)  score(zone, total, time, left)  pips(total, cur, cleared)  crosshair(spread_deg, vfov_deg, hidden)
##   hit(kind)  arc(angle)  feed(cls, name, gems, weapon_name)  use(d)  peek(src, spec)  toast(text, secs, lane)
##   elim(show, name, count, retries)  pickup(name, cls, slot)  dim(f)  damage_flash(f)  radar(d)  show(on)  reset()
##   LootHUD: shield(st)  scope(k)  shield_hit(broke)  shield_event(ev)  perk(id)  loot(item, note)  tick(dt)
##   cloak(state, k, text)   (skillhud.js: state "" | "ready" | "on" | "cool")
## The HUD runs hud.js H.tick by itself every frame; tick(dt) is LootHUD.tick (InkGear calls it).
## Older Inkshot calls (bind, toast(text, secs), banner, ticker, kill_feed, hit_marker, xp_gain, gems_changed,
## set_objective, set_zone, set_timer) are kept as thin wrappers at the end of the file.

const ICONS := {
	"pistol": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M12 7h45v3h2v7H12z\"/><path d=\"M12 17h23l-1 3h-5l-2 3h-2l-4 8h-9l4-11-4-3z\"/><path d=\"M14 4.5h4V7h-4zM53 4.5h4V7h-4z\"/><path d=\"M35 9h11v3H35z\" fill=\"#05080E\"/><path d=\"M17 9h1.4v6H17zM20.4 9h1.4v6h-1.4zM23.8 9h1.4v6h-1.4zM27.2 9h1.4v6h-1.4z\" fill=\"#05080E\" fill-opacity=\"0.75\"/><path d=\"M30 19.5h3l-.5 3H31z\" fill=\"#05080E\"/><path d=\"M18 24l-2 5M21 24l-2 5M24 24l-2 5\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.55\"/><path d=\"M13 16.2h22\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1.1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.8\"/><path d=\"M13 7.4h43v1.1H13z\" fill=\"#fff\" fill-opacity=\"0.45\"/><path d=\"M57 10.5h2v5h-2z\" fill=\"#05080E\" fill-opacity=\"0.6\"/></svg>",
	"smg": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M16 8h32v9H16z\"/><path d=\"M48 9h11v7H48z\"/><path d=\"M59 10h4v5h-4z\"/><path d=\"M2 9h14v4l-3 5H2z\"/><path d=\"M18 17h7l-2 11h-7z\"/><path d=\"M28 17h9l3 14h-9z\"/><path d=\"M22 4h22v4H22z\"/><path d=\"M50 11h1.8v3H50zM53.4 11h1.8v3h-1.8zM56.8 11h1.8v3h-1.8z\" fill=\"#05080E\" fill-opacity=\"0.8\"/><path d=\"M26 10h12v3H26z\" fill=\"#05080E\"/><path d=\"M24 5.5h2v1.5h-2zM30 5.5h2v1.5h-2zM36 5.5h2v1.5h-2zM40 5.5h2v1.5h-2z\" fill=\"#05080E\" fill-opacity=\"0.7\"/><path d=\"M30 21h7M30.8 24.5h7.2M31.6 28h7\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.65\"/><path d=\"M4 11h8\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M18 22l3-.3M17.5 25.5l3-.3\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.55\"/><path d=\"M17 8.4h30v1.1H17z\" fill=\"#fff\" fill-opacity=\"0.45\"/><path d=\"M20 17.6h6l-.5 2H19z\" fill=\"#05080E\" fill-opacity=\"0.7\"/></svg>",
	"rifle": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M1 10h12l1 9H3z\"/><path d=\"M13 9h22v10H13z\"/><path d=\"M35 10h17v7H35z\"/><path d=\"M52 12h6v3h-6z\"/><path d=\"M57 10.5h6v6h-6z\"/><path d=\"M19 3h14v6H19z\"/><path d=\"M24 19h8l2 12h-8z\"/><path d=\"M14 19h7l-2 10h-7z\"/><path d=\"M53 7h3v5h-3z\"/><path d=\"M36 11.5h2v4h-2zM40 11.5h2v4h-2zM44 11.5h2v4h-2zM48 11.5h2v4h-2z\" fill=\"#05080E\" fill-opacity=\"0.75\"/><path d=\"M21 5h4v3h-4z\" fill=\"#05080E\"/><path d=\"M28 5h4v3h-4z\" fill=\"#05080E\" fill-opacity=\"0.6\"/><path d=\"M17 12h14v3H17z\" fill=\"#05080E\" fill-opacity=\"0.85\"/><path d=\"M58.5 12v3M60.5 12v3\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.8\"/><path d=\"M25 23h6M25.6 26h6.4\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.6\"/><path d=\"M2 12l1 6\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M14 9.4h20v1.1H14z\" fill=\"#fff\" fill-opacity=\"0.45\"/><path d=\"M36 10.3h15v1H36z\" fill=\"#fff\" fill-opacity=\"0.35\"/></svg>",
	"sniper": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M1 11h10l4 4v5H3z\"/><path d=\"M11 12h18v7H11z\"/><path d=\"M29 13h27v3H29z\"/><path d=\"M55 11.5h8v6h-8z\"/><path d=\"M4 8h8v3H4z\"/><path d=\"M14 4h26v5H14z\"/><path d=\"M12 3h3v7h-3zM39 2.5h4v8h-4z\"/><path d=\"M22 9h2v3h-2zM33 9h2v3h-2z\"/><path d=\"M25 7.5h5v2h-5z\"/><path d=\"M19 19h8v4h-8z\"/><path d=\"M11 19h6l-1 8h-6z\"/><path d=\"M44 16h2l-3 11h-2zM50 16h-2l3 11h2z\"/><path d=\"M40.6 4.2h1.6v4.2h-1.6z\" fill=\"#05080E\"/><path d=\"M17 6.5h18\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.6\"/><path d=\"M13.4 5l0 4M44 4.2v4.2\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.4\"/><path d=\"M58 12.3v4.4M60.4 12.3v4.4\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.8\"/><path d=\"M14 14h12\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M15 4.4h24v1H15z\" fill=\"#fff\" fill-opacity=\"0.5\"/><path d=\"M26 15h4v1.6h-4z\" fill=\"#05080E\" fill-opacity=\"0.5\"/></svg>",
	"rocket": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M7 8h45v11H7z\"/><path d=\"M0 9l7-3v15l-7-3z\"/><path d=\"M52 5h6v17h-6z\"/><path d=\"M58 8l6 5.5-6 5.5z\"/><path d=\"M25 3h9v5h-9z\"/><path d=\"M21 19h8l-2 11h-8z\"/><path d=\"M38 19h7l-1 9h-5z\"/><path d=\"M14 8h1.8v11H14zM30 8h1.8v11H30zM44 8h1.8v11H44z\" fill=\"#05080E\" fill-opacity=\"0.8\"/><path d=\"M27 4.5h5v1.6h-5z\" fill=\"#05080E\"/><path d=\"M54.5 7h1.6v13h-1.6z\" fill=\"#05080E\" fill-opacity=\"0.6\"/><path d=\"M8 11.5h5M8 15.5h5\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M33 11.5h9M33 15.5h9\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M60.2 11l2.2 2.5-2.2 2.5\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1.1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.7\"/><path d=\"M8 8.4h43v1.2H8z\" fill=\"#fff\" fill-opacity=\"0.4\"/></svg>",
	"shotgun": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M1 11h14l1 4-3 6H2z\"/><path d=\"M15 10h15v9H15z\"/><path d=\"M30 10h32v3H30z\"/><path d=\"M30 14h27v2.6H30z\"/><path d=\"M35 16h14v5H35z\"/><path d=\"M17 19h7l-1 10h-7z\"/><path d=\"M59 7.5h3v3h-3z\"/><path d=\"M57 14h3v2.6h-3z\"/><path d=\"M19 12h8v3h-8z\" fill=\"#05080E\"/><path d=\"M37 17.2h1.4v2.6H37zM40 17.2h1.4v2.6H40zM43 17.2h1.4v2.6H43zM46 17.2h1.4v2.6H46z\" fill=\"#05080E\" fill-opacity=\"0.8\"/><path d=\"M16 22l-.7 5M19 22l-.7 5\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M3 13l1 6\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M30.6 12.6h28\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M31 10.3h30v1H31z\" fill=\"#fff\" fill-opacity=\"0.5\"/><path d=\"M16 10.4h13v1H16z\" fill=\"#fff\" fill-opacity=\"0.4\"/></svg>",
	"grenade": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M21 10h22a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H21a2 2 0 0 1-2-2V12a2 2 0 0 1 2-2z\"/><path d=\"M25 5h14v5H25z\"/><path d=\"M37 3h10l4 3-2 2h-8z\"/><circle cx=\"53\" cy=\"9\" r=\"3.6\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\"/><path d=\"M19 16h26v9H19z\" fill=\"#05080E\" fill-opacity=\"0.85\"/><path d=\"M21 12h22\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M21 28h22\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.5\"/><path d=\"M25 18.5h14M25 21h14M25 23.5h9\" fill=\"none\" stroke=\"#fff\" stroke-opacity=\".7\" stroke-width=\"1.1\" stroke-linecap=\"round\"/><path d=\"M21 10.4h8v1H21z\" fill=\"#fff\" fill-opacity=\"0.5\"/></svg>",
	"melee": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M24 12h34l6 3.5L58 19H24z\"/><path d=\"M19 7h5v17h-5z\"/><path d=\"M6 13h13v5H6z\"/><path d=\"M1 12h5v7H1z\"/><path d=\"M28 15.5h28\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1.3\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.8\"/><path d=\"M8 13v5M11 13v5M14 13v5M17 13v5\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.75\"/><path d=\"M25 12.4h32v1H25z\" fill=\"#fff\" fill-opacity=\"0.5\"/><path d=\"M20 9h3v1.6h-3z\" fill=\"#05080E\" fill-opacity=\"0.6\"/><path d=\"M2 15.5h3\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.6\"/></svg>",
	"shove": "<svg viewBox=\"0 0 64 32\" fill=\"currentColor\"><path d=\"M12 7h27c6 0 11 3 11 8v3c0 6-5 9-11 9H12z\"/><path d=\"M2 11h10v14H2z\"/><path d=\"M40 6h8c4 0 7 2 7 6v1H40z\"/><path d=\"M40 9v6M45 9.5v6M50 11v5\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.8\"/><path d=\"M20 11h14\" fill=\"none\" stroke=\"#05080E\" stroke-width=\"1\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-opacity=\"0.4\"/><path d=\"M13 7.5h26v1.1H13z\" fill=\"#fff\" fill-opacity=\"0.45\"/></svg>",
}
const CLS_NAME := {"pistol": "Pistol", "smg": "SMG", "rifle": "Rifle", "sniper": "Sniper", "rocket": "Launcher", "shotgun": "Shotgun", "grenade": "Grenade", "melee": "Melee", "shove": "Shove"}
const CLS_SLOT := {"pistol": 1, "smg": 2, "rifle": 3, "sniper": 4, "rocket": 5, "melee": 6, "shotgun": 9}
## loothud.js ICON (pickup card glyphs, 40 x 40 view box)
const LOOT_ICON := {
	"shield": "<svg viewBox=\"-20 -20 40 40\"><polygon points=\"0,-17 14.7,-8.5 14.7,8.5 0,17 -14.7,8.5 -14.7,-8.5\" fill=\"currentColor\" stroke=\"#15121C\" stroke-width=\"3\" stroke-linejoin=\"round\"/><path d=\"M2-11-6 2h5l-2 9 9-13H1z\" fill=\"#15121C\"/></svg>",
	"grip": "<svg viewBox=\"-20 -20 40 40\"><path d=\"M-12-15h24v7H5l1 4v19l-3 3h-8l-2-3V-4l1-4h-6z\" fill=\"currentColor\" stroke=\"#15121C\" stroke-width=\"3\" stroke-linejoin=\"round\"/><path d=\"M-3 0h7M-3 5h7M-3 10h7\" stroke=\"#15121C\" stroke-width=\"2.5\"/></svg>",
	"scope": "<svg viewBox=\"-20 -20 40 40\"><path d=\"M-17-8h8l3 3h12l3-4h8v14h-8l-3-4H-6l-3 3h-8z\" fill=\"currentColor\" stroke=\"#15121C\" stroke-width=\"3\" stroke-linejoin=\"round\"/><path d=\"M-4 5v6h8V5\" fill=\"none\" stroke=\"#15121C\" stroke-width=\"3\"/><circle cx=\"14\" cy=\"-2\" r=\"2.5\" fill=\"#15121C\"/></svg>",
	"acid": "<svg viewBox=\"-20 -20 40 40\"><path d=\"M-17-6h6v-3h22l4 3v12l-4 3h-22v-3h-6z\" fill=\"currentColor\" stroke=\"#15121C\" stroke-width=\"3\" stroke-linejoin=\"round\"/><path d=\"M-6-9v18M6-9v18\" stroke=\"#15121C\" stroke-width=\"2.5\"/><path d=\"M0-17c3 4 4 6 4 8a4 4 0 0 1-8 0c0-2 1-4 4-8z\" fill=\"#7BE34A\" stroke=\"#15121C\" stroke-width=\"2.5\"/></svg>",
	"mag": "<svg viewBox=\"-20 -20 40 40\"><path d=\"M-8-18h14l-1 22 6 6v8h-22v-8l3-6z\" fill=\"currentColor\" stroke=\"#15121C\" stroke-width=\"3\" stroke-linejoin=\"round\"/><path d=\"M-4-12h7M-4-6h7\" stroke=\"#15121C\" stroke-width=\"2.5\"/><path d=\"M-1 7v10M-6 12h10\" stroke=\"#15121C\" stroke-width=\"3\"/></svg>",
	"armor": "<svg viewBox=\"-20 -20 40 40\"><path d=\"M-15-17h7l3 5h10l3-5h7l2 12-3 4v17h-26V-1l-3-4z\" fill=\"currentColor\" stroke=\"#15121C\" stroke-width=\"3\" stroke-linejoin=\"round\"/><path d=\"M-8 0 0 5 8 0M-8 6 0 11 8 6\" fill=\"none\" stroke=\"#15121C\" stroke-width=\"2.6\"/></svg>",
}
const PERK_ICON := {
	"nova": "<svg viewBox=\"-12 -12 24 24\"><path d=\"M0-11 3-3 11 0 3 3 0 11-3 3-11 0-3-3z\"/></svg>",
	"overcharge": "<svg viewBox=\"-12 -12 24 24\"><path d=\"M-9 4 0-6 9 4M-9 10 0 0 9 10\" fill=\"none\" stroke-width=\"3.4\" stroke-linejoin=\"round\"/></svg>",
}
## radar pickup colours (hud.js PICK)
const PICK := {"health": "#5BCF4A", "ammo": "#5B9BF5", "weapon": "#FFB21E", "gem": "#2EEAD8", "rockets": "#FF7A2E"}

var sc: InkScreen
var V := {}               ## widget id -> {state: root element}
var SNAP := {}            ## "id|state" -> captured styles of a top-level layer's subtree ("id|" = the base capture)
var cur_state := {}       ## widget id -> state shown
var wpn := {"id": "", "name": "", "cls": "pistol", "level": 0, "mag": 0, "magSize": 0, "reserve": 0, "reloading": false, "reloadFrac": 0.0}
var last := {}
var hidden_hud := false
var _changed := false

# hud.js timers
var hit_t := 0.0
var toast_t := 0.0
var nt_t := 0.0
var pick_t := 0.0
var arcs: Array = []      ## [{t, ang}] x 6
var feed_rows: Array = [] ## [{t, out, data}] newest first, at most 4
var rows: Array = []      ## ticker / call rows {box, t, life, key, text, tone}
var xh_gap := 6.0         ## crosshair gap (CSS px) as captured
var xh_hidden := false
var xh_kick := 0.0
var radar_d: Dictionary = {}
var hp_pct := -1.0
var low_hp := false
var dim_q := 0.0
var flash_q := 0.0
var scope_k := 0.0
var _peek := {"use": null, "rack": null, "drop": null, "gear": null}
var _peek_key := ""
var peek_world := Vector3.INF
var peek_cam: Camera3D

# loothud.js
var card_t := 0.0
var flash_t := 0.0
var queue: Array = []
var _lh_ticked := -1

# older Inkshot API state (bind)
var player: Node
var alarm: Node
var bolt: Node
var loot_mgr: Node


func _ready() -> void:
	layer = 40
	process_mode = Node.PROCESS_MODE_ALWAYS
	sc = InkScreen.new()
	sc.name = "Hud"
	add_child(sc)
	sc.dom.custom_paint = _custom
	_build()


func _build() -> void:
	sc.show_layout("hud-v-base")
	for i in 6:
		arcs.append({"t": 0.0, "ang": 0.0})
	# widgets whose CSS state is a captured variant
	_variants("shieldBar", {"common": "", "rare": "hud-v-shield-rare", "epic": "hud-v-shield-epic", "epic-lit": "hud-v-shield-epic-lit",
		"legendary": "hud-v-shield-legendary", "legendary-lit": "hud-v-shield-legendary-lit", "empty": "hud-v-shield-empty", "charging": "hud-v-shield-charging"})
	_variants("health", {"ok": "", "low": "hud-v-hp-low"})
	_variants("stamina", {"on": "", "slide": "hud-v-st-slide", "low": "hud-v-st-low", "full": "hud-v-st-full"})
	_variants("weapon", {"ok": "", "low": "hud-v-wp-low", "empty": "hud-v-wp-empty", "out": "hud-v-wp-out", "reload": "hud-v-wp-reload", "melee": "hud-v-wp-melee", "inf": "hud-v-wp-inf"})
	_variants("prompt", {"low": "hud-v-wp-low", "empty": "hud-v-wp-empty", "out": "hud-v-wp-out", "reload": "hud-v-wp-reload"}, "#callouts", true)
	_variants("lvTag", {"ok": "", "gain": "hud-v-xp-gain", "max": "hud-v-xp-max"})
	_variants("lvPts", {"on": "hud-v-xp-pts"}, "", true)
	_variants("hitmark", {"off": "", "hit": "hud-v-hit-hit", "core": "hud-v-hit-core", "kill": "hud-v-hit-kill"})
	_variants("score", {"ok": "", "zero": "hud-v-score-zero"})
	_variants("pips", {"ok": "", "zero": "hud-v-score-zero"})
	_variants("toast", {"plain": "hud-v-toast-plain", "yl": "hud-v-toast-yl", "level": "hud-v-toast-level"}, "", true)
	_variants("notice", {"on": "hud-v-note"}, "", true)
	_variants("pickup", {"on": "hud-v-pickup", "melee": "hud-v-pickup-melee"}, "", true)
	_variants("usePrompt", {"on": "hud-v-use"}, "", true)
	_variants("kit", {"both": "hud-v-kit", "none": "hud-v-kit-none", "gren": "hud-v-kit-gren"}, "", true)
	_variants("elim", {"on": "hud-v-elim"}, "", true)
	_variants("scopeView", {"off": "", "on": "hud-v-scope"})
	_variants("hurt", {"ok": "", "flash": "hud-v-hurt", "low": "hud-v-hp-low"})
	_variants("dim", {"off": "", "on": "hud-v-dim"})
	_variants_cls(".cloakhud", "cloak", {"ready": "hud-v-cloak-ready", "on": "hud-v-cloak-on", "cool": "hud-v-cloak-cool"})
	# pools of rows: the kill feed (4), the ticker (4 + tone variants), the call rows (3)
	_pool_rows("feed", ".kf", "hud-v-base", 4)
	_pool_rows("ticker", ".tkr", "hud-v-ticker", 4)
	_pool_rows("callRows", ".c1", "hud-v-calls", 3)
	_pool_rows("callRows", ".c1", "hud-v-call-one", 3, "one")
	# loot cards: one variant per captured rarity x type (texts are rewritten)
	var lv := {}
	for f: String in DirAccess.get_files_at("res://assets/ui/layout"):
		if f.begins_with("hud-v-loot-") and f.ends_with(".json"):
			lv[f.trim_prefix("hud-v-loot-").trim_suffix(".json")] = f.trim_suffix(".json")
	_variants("lootCard", lv, "", true)
	_variants("peekCard", {"gun": "peek-gun", "item": "peek-item"}, "#hud", true)
	# rows that re-flow after text changes remember their captured gaps now, before any value is written
	for st0: String in V["weapon"].keys():
		var am := sc.q("#ammo", V["weapon"][st0])
		if not am.is_empty():
			sc.reflow_row(am, "right")
	for st1: String in V["score"].keys():
		var sz := sc.q("#scZone", V["score"][st1])
		if not sz.is_empty():
			sc.reflow_row(sc.dom.els[int(sz["p"])], "centre")
	for k: String in V.keys():
		for st: String in V[k].keys():
			sc.hide_el(V[k][st], true)
	for k2: String in ["shieldBar", "health", "stamina", "weapon", "lvTag", "hitmark", "score", "pips", "scopeView", "hurt", "dim"]:
		var first: String = "common" if k2 == "shieldBar" else ("on" if k2 == "stamina" else ("off" if k2 in ["hitmark", "scopeView", "dim"] else "ok"))
		_show(k2, first)
	sc.commit()
	# what the base capture showed
	wpn = {"id": "rivet", "name": "AR-22 Rivet", "cls": "rifle", "level": 0, "mag": 22, "magSize": 30, "reserve": 150, "reloading": false, "reloadFrac": 0.0}
	var xi := sc.q(".xdot")
	if not xi.is_empty():
		xi["custom"] = false
	var ar := sc.q("#arcs")
	if not ar.is_empty():
		ar["custom"] = true
		ar.erase("svg")
		ar["tag"] = "div"
	var cv := sc.q("#radarCv")
	if not cv.is_empty():
		cv["custom"] = true
	# the name over the bars: Inkbolt's fixed "Scrapper" -> FieldKit.PLAYER_NAME (no junk theming)
	sc.set_text(sc.q("span", sc.q(".vh")), FieldKit.PLAYER_NAME, "left")


# ------------------------------------------------------------------------------------------------ variants

## graft each captured state of widget #id under the base copy's parent (parent_sel overrides). A state whose layout is
## "" is the base document's own copy. optional: the base capture has no copy (the widget was hidden there).
func _variants(id: String, states: Dictionary, parent_sel := "", optional := false) -> void:
	var base := sc.q("#" + id)
	var parent := {}
	if parent_sel != "":
		parent = sc.q(parent_sel)
	elif not base.is_empty() and int(base.get("p", -1)) >= 0:
		parent = sc.dom.els[int(base["p"])]
	V[id] = {}
	for st: String in states.keys():
		var src: String = states[st]
		if src == "":
			if not base.is_empty():
				V[id][st] = base
			continue
		if parent.is_empty() and parent_sel == "" and base.is_empty():
			# no copy in the base: find the parent in the source capture by its id and graft under ours
			var L: Array = InkScreen.lib(src).get("els", [])
			var r := InkScreen.find_in(L, "#" + id)
			if r < 0:
				continue
			var pp: Dictionary = L[int(L[r]["p"])] if int(L[r]["p"]) >= 0 else {}
			if not pp.is_empty() and String(pp.get("id", "")) != "":
				parent = sc.q("#" + String(pp["id"]))
			elif not pp.is_empty():
				parent = sc.q(String(pp["tag"]) + "." + String(pp.get("cls", "")).replace(" ", "."))
		if not base.is_empty() and int(base.get("p", -1)) == -1:
			# a top-level layer (#dim, #hurt): grafting would paint it over the HUD; its states restyle the base copy
			var L0: Array = InkScreen.lib(src).get("els", [])
			var r0 := InkScreen.find_in(L0, "#" + id)
			if r0 >= 0:
				var snap: Array = []
				for i0: int in InkScreen.subtree_of(L0, r0):
					var x0: Dictionary = L0[i0]
					snap.append({"s": (x0["s"] as Dictionary).duplicate(), "vis": x0.get("vis", 1), "bf": x0.get("bf"), "af": x0.get("af")})
				SNAP[id + "|" + st] = snap
				V[id][st] = base
				if not SNAP.has(id + "|") :
					var base_snap: Array = []
					for i1: int in InkScreen.subtree_of(sc.dom.els, int(base["i"])):
						var x1: Dictionary = sc.dom.els[i1]
						base_snap.append({"s": (x1["s"] as Dictionary).duplicate(), "vis": x1.get("vis", 1), "bf": x1.get("bf"), "af": x1.get("af")})
					SNAP[id + "|"] = base_snap
			continue
		var g := sc.graft(src, "#" + id, parent)
		if not g.is_empty():
			V[id][st] = g
			# the parent's own box / transform in that capture (a parent that hugs the widget: #callouts)
			var L2: Array = InkScreen.lib(src).get("els", [])
			var r2 := InkScreen.find_in(L2, "#" + id)
			if r2 >= 0 and int(L2[r2]["p"]) >= 0 and not parent.is_empty():
				var pe: Dictionary = L2[int(L2[r2]["p"])]
				g["_pgeo"] = {"l": pe["l"], "tf": pe.get("tf"), "to": pe.get("to")}
	if not optional and base.is_empty():
		push_warning("InkHud: no #%s in the base capture" % id)


func _variants_cls(sel: String, key: String, states: Dictionary) -> void:
	V[key] = {}
	for st: String in states.keys():
		var L: Array = InkScreen.lib(states[st]).get("els", [])
		var r := InkScreen.find_in(L, sel)
		if r < 0:
			continue
		var pp: Dictionary = L[int(L[r]["p"])] if int(L[r]["p"]) >= 0 else {}
		var parent := {}
		if not pp.is_empty() and String(pp.get("id", "")) != "":
			parent = sc.q("#" + String(pp["id"]))
		var g := sc.graft_list(L, r, parent)
		V[key][st] = g


## the rows a list widget shows (kill feed, ticker, call rows), grafted from a capture that shows them: pool[i] is the
## row captured at position i (newest first). Rows past the captured ones repeat the last pitch.
var pools := {}


func _pool_rows(box_id: String, row_sel: String, src: String, n: int, tag := "") -> void:
	var box := sc.q("#" + box_id)
	var L: Array = InkScreen.lib(src).get("els", [])
	var found: Array = []
	var k := 0
	while true:
		var r := InkScreen.find_in(L, row_sel, k)
		if r < 0:
			break
		found.append(r)
		k += 1
	var key := box_id + ("@" + tag if tag != "" else "")
	pools[key] = []
	if found.is_empty():
		return
	# the list box takes its geometry from the capture that shows rows (an empty box was captured 0 x 0, and #ticker
	# is a 3D layer whose picture is sized by its box)
	var sb := InkScreen.find_in(L, "#" + box_id)
	if src != "hud-v-base" and sb >= 0 and not box.is_empty():
		box["l"] = (L[sb]["l"] as Array).duplicate()
		for kk: String in ["tf", "to"]:
			if L[sb].has(kk):
				box[kk] = L[sb][kk]
		box.erase("_m")
		sc.dom._prepare(box)
	# a base-document copy of these rows is replaced by the pool
	if src == "hud-v-base":
		for e: Dictionary in sc.qa(row_sel, box):
			sc.hide_el(e, true)
			e["dead"] = true
	var pitch := 0.0
	if found.size() > 1:
		pitch = float(L[found[1]]["l"][1]) - float(L[found[0]]["l"][1])
	for i in n:
		var r2: int = found[mini(i, found.size() - 1)]
		var at := Vector2(float(L[r2]["l"][0]), float(L[r2]["l"][1]) + pitch * maxf(0.0, i - (found.size() - 1)))
		var g := sc.graft_list(L, r2, box, at)
		sc.hide_el(g, true)
		if box_id == "feed":
			g["hug"] = true
			sc.reflow_row(g, "right")   # remembers the captured gaps before any text changes
		pools[key].append({"el": g, "y": at.y, "src": src, "r": r2})


func _show(id: String, st: String) -> void:
	if not V.has(id):
		return
	if cur_state.get(id, "#") == st:
		return
	cur_state[id] = st
	var snap_key := id + "|" + (st if SNAP.has(id + "|" + st) else "")
	if SNAP.has(snap_key):
		var b: Dictionary = V[id].values()[0]
		var list := InkScreen.subtree_of(sc.dom.els, int(b["i"]))
		var snap: Array = SNAP[snap_key]
		for k0 in mini(list.size(), snap.size()):
			var x: Dictionary = sc.dom.els[list[k0]]
			x["s"] = (snap[k0]["s"] as Dictionary).duplicate()
			x["vis"] = snap[k0]["vis"]
			for kk: String in ["bf", "af"]:
				if snap[k0][kk] != null:
					x[kk] = (snap[k0][kk] as Dictionary).duplicate()
				else:
					x.erase(kk)
		sc.hide_el(b, false)
		_changed = true
		return
	for k: String in V[id].keys():
		var e: Dictionary = V[id][k]
		sc.hide_el(e, k != st)
		if k == st and e.has("_pgeo") and int(e.get("p", -1)) >= 0:
			var par: Dictionary = sc.dom.els[int(e["p"])]
			var pg: Dictionary = e["_pgeo"]
			par["l"] = pg["l"]
			if pg["tf"] != null:
				par["tf"] = pg["tf"]
				par["to"] = pg["to"]
			par.erase("_m")
			sc.dom._prepare(par)
	_changed = true


func _cur(id: String) -> Dictionary:
	var st: String = cur_state.get(id, "")
	return V.get(id, {}).get(st, {})


## the element sel inside every variant of widget id
func _each(id: String, sel: String) -> Array:
	var out: Array = []
	for k: String in V.get(id, {}).keys():
		var e := sc.q(sel, V[id][k])
		if not e.is_empty():
			out.append(e)
	return out


func _txt(e: Dictionary, t: String, anchor := "") -> float:
	if e.is_empty():
		return 0.0
	var old: Array = e.get("txt", [])
	if not old.is_empty() and String(old[0][2]) == t:
		return 0.0
	_changed = true
	return sc.set_text(e, t, anchor)


func _wfrac(e: Dictionary, f: float, track := -1.0) -> void:
	if e.is_empty():
		return
	var w := (track if track >= 0.0 else sc.base_w(e)) * clampf(f, 0.0, 1.0)
	if absf(float(e["l"][2]) - w) > 0.01:
		sc.set_width(e, w)
		_changed = true


static func _fmt_int(n: int) -> String:   # Number.toLocaleString('en-US')
	var s := str(absi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + out


## the class silhouette; ThorVG does not inherit fill from the root <svg>, so the paths are wrapped in a <g>
static func icon(cls: String) -> String:
	var sv: String = ICONS.get(cls, ICONS["pistol"])
	var i := sv.find(" fill=\"currentColor\">")
	return sv.substr(0, i) + "><g fill=\"currentColor\">" + sv.substr(i + 21).replace("</svg>", "</g></svg>")


static func cls_name(cls: String) -> String:
	return CLS_NAME.get(cls, "Weapon")


# ------------------------------------------------------------------------------------------------ hud.js

func show_hud(on: bool) -> void:
	hidden_hud = not on
	var h := sc.q("#hud")
	if not h.is_empty():
		sc.hide_el(h, not on)
	_changed = true


func reset() -> void:
	last.clear()
	for f: Dictionary in feed_rows:
		pass
	feed_rows.clear()
	rows.clear()
	low_hp = false
	hp_pct = -1.0
	damage_flash(0.0)
	_hide_widget("pickup")
	_hide_widget("prompt")
	_hide_widget("toast")
	_hide_widget("notice")
	pick_t = 0.0
	toast_t = 0.0
	hit_t = 0.0
	nt_t = 0.0
	# loothud reset
	_hide_widget("lootCard")
	card_t = 0.0
	scope(0.0)
	queue.clear()
	_layout_rows()


func _hide_widget(id: String) -> void:
	cur_state[id] = ""
	for k: String in V.get(id, {}).keys():
		sc.hide_el(V[id][k], true)
	_changed = true


func _chg(key: String, val: Variant) -> bool:
	if last.has(key) and last[key] == val:
		return false
	last[key] = val
	return true


## player XP bar: LV badge, progress to the next level, unspent points
func level(lv: int, points: int, prog: Dictionary = {}, gain: float = 0.0) -> void:
	if prog.is_empty():
		prog = {"lv": lv, "into": 0, "span": 0, "frac": 0.0}
	var mx: bool = float(prog.get("span", 0)) == 0.0
	var pct := 100.0 if mx else clampf(float(prog.get("frac", 0.0)) * 100.0, 0.0, 100.0)
	if _chg("lv", "%d|%d" % [lv, points]):
		for e: Dictionary in sc.qa("#lvNum"):
			_txt(e, str(lv))
		if points > 0:
			_show("lvPts", "on")
			for e2: Dictionary in _each("lvPts", "#lvPtsN"):
				_txt(e2, "+%d" % points)
		else:
			_hide_widget("lvPts")
	if _chg("xp", "%d|%.1f" % [lv, pct]):
		var prev: float = float(last.get("xp_pct", -1.0)) if int(last.get("xp_lv", -1)) == lv else -1.0
		for st: String in V["lvTag"].keys():
			var root: Dictionary = V["lvTag"][st]
			var fill := sc.q("#xpFill", root)
			var track := sc.q(".xp-bar", root)
			var tw := float(track["l"][2]) if not track.is_empty() else 0.0
			_wfrac(fill, pct / 100.0, tw)
			var g := sc.q("#xpGain", root)
			if not g.is_empty() and not track.is_empty():
				var from := 0.0 if (prev < 0.0 or prev > pct) else prev
				g["l"] = [float(track["l"][0]) + tw * from / 100.0, g["l"][1], tw * maxf(0.0, pct - from) / 100.0, g["l"][3]]
			var num := sc.q("#xpNum", root)
			if not num.is_empty() and st != "max":
				var small := sc.q("small", num)
				var dw := _txt(num, str(int(floor(float(prog.get("into", 0))))), "right")
				var dw2 := _txt(small, "/%d XP" % int(prog.get("span", 0)), "right")
				# the number sits left of the small part; both end at the right edge of the row
				if not small.is_empty():
					sc.shift_tree(num, Vector2(0, 0))
					var t: Array = num.get("txt", [])
					if not t.is_empty():
						t[0][0] = float(small["l"][0]) - InkCss.text_width(String(t[0][2]), num["s"])
		last["xp_pct"] = pct
		last["xp_lv"] = lv
		_show("lvTag", "max" if mx else "ok")
	if gain > 0.0:
		var now := Time.get_ticks_msec()
		var xs: float = float(last.get("xp_sum", 0.0))
		var xa: int = int(last.get("xp_at", -100000))
		xs = xs + gain if now - xa < 1200 else gain
		last["xp_sum"] = xs
		last["xp_at"] = now
		for e3: Dictionary in _each("lvTag", "#xpPlus"):
			_txt(e3, "+%d XP" % roundi(xs))
		if not mx:
			_show("lvTag", "gain")
			last["xp_gain_t"] = 1.2


func gems(n: int, pulse := false) -> void:
	if _chg("gems", n):
		_txt(sc.q("#gemCount"), _fmt_int(n), "left")


static func mmss(t: float) -> String:
	var s := maxi(0, int(floor(t)))
	return "%02d:%02d" % [s / 60, s % 60]


func score(zone: int, total: int, _time: float, left: int) -> void:
	if _chg("zone", "%d/%d" % [zone, total]):
		for e: Dictionary in _each("score", "#scZone"):
			_txt(sc.q("b", e), "%d/%d" % [zone, total], "left")
			sc.reflow_row(sc.dom.els[int(e["p"])], "centre")
	if _chg("left", left):
		_show("score", "zero" if left == 0 else "ok")
		for e2: Dictionary in _each("score", "#scLeft"):
			var b := sc.q("b", e2)
			var dw := _txt(b, str(left), "left")
			if dw != 0.0:
				var t: Array = e2.get("txt", [])
				if not t.is_empty():
					t[0][0] = float(t[0][0]) + dw
				e2["l"] = [e2["l"][0], e2["l"][1], float(e2["l"][2]) + dw, e2["l"][3]]
			sc.reflow_row(sc.dom.els[int(e2["p"])], "centre")


func pips(total: int, cur: int, cleared: int) -> void:
	if not _chg("pips", "%d:%d:%d" % [total, cur, cleared]):
		return
	# captured pip styles: plain / cur (base), done (score-zero variant), read from the captures themselves
	var styles := {}
	for src: String in ["hud-v-base", "hud-v-score-zero"]:
		var L: Array = InkScreen.lib(src).get("els", [])
		var r := InkScreen.find_in(L, "#pips")
		for k0: int in InkScreen.subtree_of(L, r).slice(1):
			var cls: String = L[k0].get("cls", "")
			if not styles.has(cls):
				styles[cls] = L[k0]
	var root: Dictionary = V["pips"]["ok"]
	_show("pips", "ok")
	var kids := children_of(root)
	for k in kids.size():
		var want := "done" if k < cleared else ("cur" if k == cur else "")
		var src: Dictionary = styles.get(want, {})
		var e: Dictionary = kids[k]
		sc.hide_el(e, k >= total)
		if not src.is_empty():
			e["s"] = (src["s"] as Dictionary).duplicate()
			e["tf"] = src.get("tf")
			e.erase("_m")
			sc.dom._prepare(e)
	_changed = true


func children_of(e: Dictionary) -> Array:
	return sc.children(e) if not e.is_empty() else []


func health(hp: float, mx: float) -> void:
	var v := maxi(0, ceili(hp))
	if not _chg("hp", "%d/%s" % [v, mx]):
		return
	var pct := clampf(hp / mx * 100.0, 0.0, 100.0)
	var heal := hp_pct < 0.0 or pct > hp_pct
	hp_pct = pct
	var low := hp < 30.0 and hp > 0.0
	_show("health", "low" if low else "ok")
	for st: String in V["health"].keys():
		var root: Dictionary = V["health"][st]
		var ticks := sc.q(".hp-ticks", root)
		var tw := float(ticks["l"][2]) if not ticks.is_empty() else 308.0
		_wfrac(sc.q("#hpFill", root), pct / 100.0, tw)
		var chip := sc.q("#hpChip", root)
		if heal:
			_wfrac(chip, pct / 100.0, tw)
		chip["_to"] = pct / 100.0 * tw
		_ticks(ticks, maxi(2, roundi(mx / 10.0)))
		_txt(sc.q("#hpNum", root), str(v), "left")
	if low != low_hp:
		low_hp = low
		_show("hurt", "low" if low else ("flash" if flash_q > 0.0 else "ok"))
	last["chip_wait"] = 0.0 if heal else 0.35


## --ticks: the segment count of a bar's tick overlay (repeating gradient sized to 100% / ticks)
func _ticks(e: Dictionary, n: int) -> void:
	if e.is_empty():
		return
	var bs: String = e["s"].get("backgroundSize", "")
	if not e.has("_bs0"):
		e["_bs0"] = bs
		e["_n0"] = n
	if int(e["_n0"]) == n:
		e["s"]["backgroundSize"] = e["_bs0"]
		return
	var w := float(e["l"][2]) / float(n)
	var parts := String(e["_bs0"]).split(" ", false)
	e["s"]["backgroundSize"] = "%.3fpx %s" % [w, parts[1] if parts.size() > 1 else "100%"]


func weapon(d: Dictionary) -> void:
	for k: String in d.keys():
		wpn[k] = d[k]
	var w := wpn
	var cls: String = w["cls"]
	var melee := cls == "melee" or cls == "shove"
	var size := maxi(1, int(w.get("magSize", 0)) if int(w.get("magSize", 0)) > 0 else maxi(1, int(w.get("mag", 0))))
	var res: Variant = w.get("reserve")
	var inf := res == null or (res is float and is_inf(float(res)))
	var resn: int = 0 if inf else int(res)
	var mag: int = int(w.get("mag", 0))
	var frac := clampf(float(mag) / float(size), 0.0, 1.0)
	var state := "ok" if melee else ("reload" if w.get("reloading", false) else ("empty" if mag == 0 else ("low" if frac <= 0.25 else "ok")))
	var fill := clampf(float(w.get("reloadFrac", 0.0)), 0.0, 1.0) if w.get("reloading", false) else frac
	var out_all := state == "empty" and not inf and resn == 0
	var vstate := "melee" if melee else ("out" if out_all else state)
	if vstate == "ok" and inf:
		vstate = "inf"
	_show("weapon", vstate)
	var key := "%s|%d|%s|%d|%d" % [vstate, mag, "inf" if inf else str(resn), roundi(fill * 200.0), size]
	if _chg("wpn", key):
		for st: String in V["weapon"].keys():
			var root: Dictionary = V["weapon"][st]
			if st != "melee":
				var mg := sc.q("#ammoMag", root)
				var rs := sc.q("#ammoRes", root)
				_txt(mg, str(mag), "right")
				if not rs.is_empty() and st != "inf":
					var dw := _txt(rs, str(resn), "left")
					if dw != 0.0:
						rs["l"] = [rs["l"][0], rs["l"][1], float(rs["l"][2]) + dw, rs["l"][3]]
				sc.reflow_row(sc.q("#ammo", root), "right")
			var mf := sc.q("#magFill", root)
			if not mf.is_empty():
				mf["s"]["clipPath"] = "inset(0px %.1f%% 0px 0px)" % ((1.0 - roundi(fill * 200.0) / 200.0) * 100.0)
			var strip := sc.q("#magStrip", root)
			_seg(strip, (100.0 / ceil(size / 5.0)) if size > 40 else 100.0 / size)
		_changed = true
	# reload / low ammo prompt under the crosshair
	var pstate := ""
	if state == "empty" or state == "reload" or (state == "low" and (inf or resn != 0)):
		pstate = "out" if out_all else state
	if _chg("prompt", pstate):
		if pstate == "":
			_hide_widget("prompt")
		else:
			_show("prompt", pstate)
	if state == "reload":
		var pq := roundi(fill * 100.0)
		if _chg("pfill", pq):
			for e: Dictionary in _each("prompt", "#promptFill"):
				var bar: Dictionary = sc.dom.els[int(e["p"])]
				_wfrac(e, pq / 100.0, float(bar["l"][2]) - 2.0)


## --seg: the magazine strip's segment width (percent of the strip)
func _seg(e: Dictionary, pct: float) -> void:
	if e.is_empty():
		return
	for x: Dictionary in [e] + children_of(e):
		var bs: String = x["s"].get("backgroundSize", "")
		if bs == "" or bs == "auto":
			continue
		if not x.has("_bs0"):
			x["_bs0"] = bs
			x["_seg0"] = pct
		if is_equal_approx(float(x["_seg0"]), pct):
			x["s"]["backgroundSize"] = x["_bs0"]
			continue
		var parts := String(x["_bs0"]).split(",")
		var outp: PackedStringArray = []
		for p: String in parts:
			var q := p.strip_edges().split(" ", false)
			outp.append("%.4f%% %s" % [pct, q[1] if q.size() > 1 else "100%"])
		x["s"]["backgroundSize"] = ", ".join(outp)


func ammo(mag: int, res: Variant) -> void:
	weapon({"mag": mag, "reserve": res, "magSize": maxi(int(wpn.get("magSize", 0)), mag)})


## equipment row over the weapon plate: melee weapon on V and frag cans on G (-1 = not owned)
func kit(melee_name: Variant, grenades: int) -> void:
	if not _chg("kit", "%s|%d" % [melee_name, grenades]):
		return
	var has_m: bool = melee_name != null and String(melee_name) != ""
	if not has_m and grenades < 0:
		_hide_widget("kit")
		return
	var st := ("none" if grenades == 0 else "both") if has_m else "gren"
	if has_m and grenades < 0:
		st = "both"
	_show("kit", st)
	var root := _cur("kit")
	if has_m:
		_txt(sc.q("#kitMeleeName", root), String(melee_name).to_upper())
	var gm := sc.q("#kitMelee", root)
	if not gm.is_empty():
		sc.hide_el(gm, not has_m)
	var gr := sc.q("#kitGren", root)
	if not gr.is_empty():
		sc.hide_el(gr, grenades < 0)
		_txt(sc.q("#kitGrenN", root), "×%d" % maxi(0, grenades))


## list: [{slot, cls, name, on}]
func slots(list: Array) -> void:
	var key := ""
	for s: Dictionary in list:
		key += "%d%s%s," % [int(s["slot"]), s["cls"], "*" if s.get("on", false) else ""]
	if not _chg("slots", key):
		return
	var box := sc.q("#slots")
	var tiles: Array = []
	for c: Dictionary in children_of(box):
		if not c.get("dead", false):
			tiles.append(c)
	# captured on / off styles per slot position (s1..s3)
	if not last.has("slot_styles"):
		var ss := {}
		for src: String in ["hud-v-base", "hud-v-slots-2", "hud-v-slots-shotgun"]:
			var L: Array = InkScreen.lib(src).get("els", [])
			for n in 3:
				var r := InkScreen.find_in(L, ".wd", n)
				if r < 0:
					continue
				var cls: String = L[r].get("cls", "")
				var k2 := ("s%d" % (n + 1)) + ("*" if cls.split(" ").has("on") else "")
				if not ss.has(k2):
					ss[k2] = [L, r]
		last["slot_styles"] = ss
	var styles: Dictionary = last["slot_styles"]
	for i in tiles.size():
		var t: Dictionary = tiles[i]
		var s2: Dictionary = list[i] if i < list.size() else {}
		sc.hide_el(t, s2.is_empty())
		if s2.is_empty():
			continue
		var want := "s%d%s" % [i + 1, "*" if s2.get("on", false) else ""]
		if styles.has(want):
			var L2: Array = styles[want][0]
			var r2: int = styles[want][1]
			var a := InkScreen.subtree_of(L2, r2)
			var b := InkScreen.subtree_of(sc.dom.els, int(t["i"]))
			for k3 in mini(a.size(), b.size()):
				var x: Dictionary = sc.dom.els[b[k3]]
				var y: Dictionary = L2[a[k3]]
				x["s"] = (y["s"] as Dictionary).duplicate()
				for kk: String in ["bf", "af"]:
					if y.has(kk):
						x[kk] = (y[kk] as Dictionary).duplicate()
					else:
						x.erase(kk)
		var num := sc.q("em", t)
		_txt(num, str(int(s2["slot"])), "centre")
		var sv := sc.q("svg", t)
		if not sv.is_empty():
			sv["svg"] = icon(String(s2["cls"]))
	_changed = true


## spread_deg, vfov_deg (vertical, degrees), hidden (sprinting)
func crosshair(spread_deg: float, vfov: float, hidden := false) -> void:
	var gap := 4.0 + tan(deg_to_rad(spread_deg)) / tan(deg_to_rad(vfov) * 0.5) * (sc.css_size.y / 2.0)
	gap = roundf(minf(60.0, gap))
	if not _chg("xh", "%d%s" % [gap, "h" if hidden else ""]):
		return
	var d := gap - xh_gap
	xh_gap = gap
	var xs := sc.qa("i", sc.q("#xhair"))
	# hudf.css: the first child of .xhair is the bracket <svg>, so i:nth-child(2..4) are the right / top / bottom ticks
	if xs.size() >= 3:
		sc.shift_tree(xs[0], Vector2(d, 0))
		sc.shift_tree(xs[1], Vector2(0, -d))
		sc.shift_tree(xs[2], Vector2(0, d))
	xh_hidden = hidden
	var x := sc.q("#xhair")
	if not x.is_empty():
		x["s"]["opacity"] = "0" if (hidden or scope_k > 0.5) else "1"
	_changed = true


func hit(kind: String) -> void:
	_show("hitmark", "off")
	_show("hitmark", "core" if kind == "core" else ("kill" if kind == "kill" else "hit"))
	hit_t = 0.32 if kind == "kill" else 0.14
	if kind == "kill":
		xh_kick = 0.2


## angle: radians, 0 = straight ahead, positive = to the right
func arc(angle: float) -> void:
	var a: Dictionary = arcs[0]
	for i in range(1, arcs.size()):
		if float(arcs[i]["t"]) < float(a["t"]):
			a = arcs[i]
	a["t"] = 0.8
	a["ang"] = angle
	_changed = true


## kill feed: weapon class name, robot name, gem gain
func feed(cls: String, name: String, gem_n: int = 0, weapon_name := "") -> void:
	feed_rows.push_front({"t": 0.0, "cls": cls, "name": name, "gems": gem_n})
	while feed_rows.size() > 4:
		feed_rows.pop_back()
	_layout_feed()


func _layout_feed() -> void:
	var pool: Array = pools.get("feed", [])
	for i in pool.size():
		var row: Dictionary = pool[i]["el"]
		if i >= feed_rows.size():
			sc.hide_el(row, true)
			continue
		var f: Dictionary = feed_rows[i]
		sc.hide_el(row, false)
		row["s"]["opacity"] = "0" if f.get("out", false) else "1"
		var kids := children_of(row)
		if kids.size() >= 2:
			_txt(kids[0], cls_name(String(f["cls"])), "left")
			_txt(kids[1], String(f["name"]), "left")
		if kids.size() >= 3:
			sc.hide_el(kids[2], int(f["gems"]) <= 0)
			_txt(kids[2], "+%d" % int(f["gems"]), "left")
		row["hug"] = true
		sc.reflow_row(row, "right")
	_changed = true


## "E  Take ..." prompt for loot within reach (and the item card over it)
func use(d: Variant) -> void:
	var on: bool = d != null and d is Dictionary
	if not on:
		if _chg("use", ""):
			_hide_widget("usePrompt")
		peek("rack", null)
		return
	var dd: Dictionary = d
	peek("rack", dd.get("gun", null) if dd.has("gun") else ({"item": dd["item"], "uid": dd.get("uid", 0)} if dd.has("item") else null))
	if _chg("use", "%s|%s|%s" % [dd.get("text", ""), dd.get("sub", ""), dd.get("color", "")]):
		_show("usePrompt", "on")
		var root := _cur("usePrompt")
		_txt(sc.q(".key", root), String(dd.get("key", "E")), "centre")
		_txt(sc.q(".ut", root), String(dd.get("text", "")), "left")
		_txt(sc.q(".us", root), String(dd.get("sub", "")), "left")
		_recolour(root, "#3D8BFF", String(dd.get("color", "#12C7B6")))


## replace one captured colour (a CSS variable's value, e.g. --rar) by another in a subtree's styles
func _recolour(root: Dictionary, from_hex: String, to_hex: String) -> void:
	if root.is_empty():
		return
	var fc := Color(from_hex)
	var tc := Color(to_hex)
	if not root.has("_rar0"):
		root["_rar0"] = fc
	var cur_c: Color = root.get("_rar", fc)
	if cur_c.is_equal_approx(tc):
		return
	var a := "%d, %d, %d" % [roundi(cur_c.r8), roundi(cur_c.g8), roundi(cur_c.b8)]
	var b := "%d, %d, %d" % [roundi(tc.r8), roundi(tc.g8), roundi(tc.b8)]
	var ha := "#" + cur_c.to_html(false).to_upper()
	var hb := "#" + tc.to_html(false).to_upper()
	for i: int in InkScreen.subtree_of(sc.dom.els, int(root["i"])):
		var e: Dictionary = sc.dom.els[i]
		for st: Dictionary in [e["s"], e.get("bf", {}), e.get("af", {})]:
			for k: String in st.keys():
				var v: Variant = st[k]
				if v is String and (String(v).contains(a) or String(v).contains(ha)):
					st[k] = String(v).replace(a, b).replace(ha, hb)
		if e.has("svg"):
			e["svg"] = String(e["svg"]).replace(a, b).replace(ha, hb)
	root["_rar"] = tc
	_changed = true


## the item card over a gun / gear in the world (hud.js H.peek + gear.js peekHtml / peekItemHtml): source use | rack |
## drop | gear (that priority); spec {id, tier, level, roll, melee} for a gun or {item} for gear, plus the world point
## wx, wy, wz the card floats over (peek_track places it every frame); null clears that source
var profile: InkProfile   ## the player's profile: the card's stats and the "vs yours" comparison
var _peek_spec: Variant = null
var _peek_w := Vector3.INF


func peek(src: String, spec: Variant) -> void:
	_peek[src] = spec
	var p: Variant = _peek["use"] if _peek["use"] != null else (_peek["rack"] if _peek["rack"] != null else (_peek["drop"] if _peek["drop"] != null else _peek["gear"]))
	var key := "" if p == null else JSON.stringify(p)
	if key == _peek_key:
		return
	_peek_key = key
	_peek_spec = p
	if p == null or not (p is Dictionary):
		_hide_widget("peekCard")
		return
	var d: Dictionary = p
	_peek_w = Vector3(float(d.get("wx", 0)), float(d.get("wy", 0)), float(d.get("wz", 0))) if d.has("wx") else Vector3.INF
	if d.has("item"):
		_peek_item(d["item"])
	else:
		_peek_gun(d)


func peek_key() -> String:
	return _peek_key


func _peek_rows(root: Dictionary, lines: Array, mine: Array) -> void:
	var L: Array = InkScreen.lib("peek-gun").get("els", [])
	var up := InkScreen.find_in(L, ".cmp.up")
	var dn := InkScreen.find_in(L, ".cmp.dn")
	sc.vlist(sc.q(".ic-stats", root), lines.size(), func(row: Dictionary, i: int) -> void:
		var l: Dictionary = lines[i]
		_txt(sc.q("span", row), String(l.get("label", "")), "left")
		_txt(sc.q("b", row), String(l.get("txt", "")), "right")
		var cm := sc.q(".cmp", row)
		if cm.is_empty():
			return
		var c := 0
		for m: Dictionary in mine:
			if m.get("key", "") == l.get("key", "") and l.has("v") and m.has("v"):
				c = InkCard._cmp(float(l["v"]), m["v"], int(l.get("better", 0)))
		sc.hide_el(cm, c == 0)
		if c != 0:
			var src := up if c > 0 else dn
			if src >= 0:
				cm["s"] = (L[src]["s"] as Dictionary).duplicate()
			_txt(cm, "▲" if c > 0 else "▼", "centre"))


func _peek_gun(d: Dictionary) -> void:
	var id: String = d.get("id", "")
	var def: Dictionary = InkData.weapons().get(id, {})
	if def.is_empty():
		_hide_widget("peekCard")
		return
	_show("peekCard", "gun")
	var root := _cur("peekCard")
	var tiers := {"gray": ["Standard", "#C9C6BE"], "green": ["Tuned", "#6BE05A"], "blue": ["Rare", "#4A9BFF"], "purple": ["Epic", "#B77BFF"], "orange": ["Legendary", "#FF9A2E"]}
	var tier: String = d.get("tier", "gray")
	var T: Array = tiers.get(tier, tiers["gray"])
	var lines: Array = []
	var mine: Array = []
	var have := false
	if profile != null:
		have = profile.arsenal().has(id)
		if have:
			mine = InkCard.gun_stats(id, profile)
		var S0: Dictionary = profile.slot
		for k: String in ["gunTier", "gunLevel", "gunRoll"]:
			if not (S0.get(k) is Dictionary):
				S0[k] = {}
		var keep := [S0["gunTier"].get(id), S0["gunLevel"].get(id), S0["gunRoll"].get(id)]
		S0["gunTier"][id] = tier
		S0["gunLevel"][id] = maxf(1.0, float(d.get("level", 1)))
		if d.get("roll") is Dictionary:
			S0["gunRoll"][id] = d["roll"]
		lines = InkCard.gun_stats(id, profile, false)   # gear.js: gunStats(G, id, null): the drop without your mods
		var names := ["gunTier", "gunLevel", "gunRoll"]
		for i in 3:
			if keep[i] == null:
				S0[names[i]].erase(id)
			else:
				S0[names[i]][id] = keep[i]
	var req := sc.qa("span", sc.q(".ic-req", root))
	if req.size() >= 2:
		_txt(req[0], "%s %s" % [T[0], cls_name(String(def.get("cls", "pistol")))], "left")
		_txt(req[1], "Lv %d" % maxi(1, int(d.get("level", 1))), "right")
	_txt(sc.q(".ic-name", root), InkGunSkins.gun_name(id, tier, String(def.get("name", id))), "centre")
	var vs := sc.q(".ic-vs", root)
	sc.hide_el(vs, not have)
	if have:
		_txt(vs, "vs yours · " + InkGunSkins.gun_name(id, profile.tier_of(id), String(def.get("name", id))), "left")
	_peek_rows(root, lines, mine)
	var pic := sc.q(".ic-pic", root)
	if not pic.is_empty():
		pic["thumb"] = "gun:%s@%s" % [id, tier]
	_txt(sc.q(".ic-tag", root), "Owned" if have else "New gun", "centre")
	_recolour(sc.q(".inv-card", root), "#FF9A2E", T[1])
	_peek_flow(root)


func _peek_item(it: Dictionary) -> void:
	_show("peekCard", "item")
	var root := _cur("peekCard")
	var TL: Dictionary = InkLoot.T()
	var rc: Dictionary = TL["rarityById"].get(it.get("rarity", "common"), {})
	var req := sc.qa("span", sc.q(".ic-req", root))
	if req.size() >= 2:
		_txt(req[0], "%s %s" % [rc.get("name", ""), TL["types"].get(it.get("type", ""), {}).get("name", "Gear")], "left")
		_txt(req[1], "Lv %d" % int(it.get("level", 1)), "right")
	_txt(sc.q(".ic-name", root), String(it.get("name", "")), "centre")
	var lines: Array = []
	for l: Dictionary in InkLoot.stat_lines(it):
		lines.append({"label": l["k"], "txt": l["v"]})
	var vs := sc.q(".ic-vs", root)
	var other: Variant = profile.worn(InkLoot.slot_of(it)) if profile != null and InkLoot.is_worn(it) else null
	sc.hide_el(vs, not (other is Dictionary))
	if other is Dictionary:
		_txt(vs, "vs yours · " + String(other.get("name", "")), "left")
	_peek_rows(root, lines, [])
	var pic := sc.q(".ic-pic", root)
	if not pic.is_empty():
		pic["thumb"] = "gear:" + String(it.get("type", ""))
	_recolour(sc.q(".inv-card", root), "#4A9BFF", String(rc.get("color", "#E4DFD3")))
	_peek_flow(root)


func _peek_flow(root: Dictionary) -> void:
	var card := sc.q(".inv-card", root)
	sc.vflow_init(card)
	sc.vflow(card)
	root["l"] = [root["l"][0], root["l"][1], card["l"][2], card["l"][3]]
	root["s"]["opacity"] = "0" if _peek_w == Vector3.INF else root["s"].get("opacity", "1")
	_changed = true


## hud.js peekTrack: anchor the card's bottom centre over its world point, scale with distance, keep it on screen
func peek_track(cam: Camera3D, player_pos: Vector3) -> void:
	var root := _cur("peekCard")
	if root.is_empty() or _peek_w == Vector3.INF or cam == null:
		return
	if cam.is_position_behind(_peek_w):
		root["s"]["opacity"] = "0"
		_changed = true
		return
	var sp := cam.unproject_position(_peek_w)
	var vs := cam.get_viewport().get_visible_rect().size
	var p := sp / vs * sc.css_size
	var d := Vector2(_peek_w.x - player_pos.x, _peek_w.z - player_pos.z).length()
	var k := clampf(3.2 / maxf(1.0, d), 0.55, 1.0)
	var w := float(root["l"][2]) * k
	var h := float(root["l"][3]) * k
	var W := sc.css_size.x
	var Hh := sc.css_size.y
	var x := clampf(p.x, w / 2.0 + 8.0, W - w / 2.0 - 8.0)
	var y := clampf(p.y, h + 8.0, Hh - 8.0)
	root["s"]["opacity"] = "1"
	root["tf"] = "matrix(%f, 0, 0, %f, %f, %f)" % [k, k, x - w / 2.0 - float(root["l"][0]), y - h - float(root["l"][1])]
	root["to"] = "0px 0px"
	root.erase("_m")
	sc.dom._prepare(root)
	_changed = true


## lanes: 'call' (under the crosshair), 'tick[:tone]' (pickup ticker), 'note' (notice card), 'banner' (default)
func toast(text: String, secs: float = 2.5, lane: String = "banner") -> void:
	var ln := lane.split(":")
	var kind := ln[0]
	var life := secs if secs > 0.0 else 2.5
	if kind == "tick":
		_add_row("ticker", "t" + text, text, ln[1] if ln.size() > 1 else "", life, 4)
		return
	if kind == "call":
		_add_row("callRows", "c" + text, text, "", life, 3)
		return
	if kind == "note":
		var P := split_at(text)
		_show("notice", "on")
		var root := _cur("notice")
		_txt(sc.q("#noteT", root), P[0], "left")
		_key_text(sc.q("#noteS", root), P[1])
		nt_t = life
		return
	var lv := text.to_upper().begins_with("LEVEL UP")
	var P2: Array = []
	if lv:
		var a := text.split(" · ")
		P2 = [" · ".join(a.slice(0, 2)), " · ".join(a.slice(2))]
	else:
		P2 = split_at(text)
	var st := "level" if lv else ("yl" if String(P2[0]).to_lower().contains("clear") else "plain")
	_show("toast", st)
	var root2 := _cur("toast")
	_txt(sc.q("#toastT", root2), ("Level up · " + String(P2[0]).split(" · ")[1]) if lv else String(P2[0]), "centre")
	_key_text(sc.q("#toastS", root2), String(P2[1]))
	toast_t = life


## 'Title · rest' | 'Title: rest' | 'Title. rest'
static func split_at(text: String) -> Array:
	var re := RegEx.new()
	re.compile("^(.*?)(?: · |: |\\. )(.*)$")
	var m := re.search(text)
	if m != null:
		return [m.get_string(1), m.get_string(2).trim_suffix(".")]
	return [text.trim_suffix("."), ""]


## text with an optional "(Tab)" key chip: the chip (span.k) captured in the variant is kept and moved
func _key_text(e: Dictionary, t: String) -> void:
	if e.is_empty():
		return
	var re := RegEx.new()
	re.compile("\\((Tab|\\w)\\)")
	var m := re.search(t)
	var chip := sc.q(".k", e)
	if m == null or chip.is_empty():
		if not chip.is_empty():
			sc.hide_el(chip, true)
		_txt(e, t.replace("(", "").replace(")", "") if m != null else t, "centre" if String(e["s"].get("textAlign", "")) == "center" else "left")
		return
	sc.hide_el(chip, false)
	var before := t.substr(0, m.get_start()).strip_edges(false, true)
	var after := t.substr(m.get_end()).strip_edges(true, false)
	_txt(chip, m.get_string(1), "centre")
	# text runs: before the chip, after the chip (the captured runs give the baseline and the spacing)
	var s: Dictionary = e["s"]
	var txt: Array = e.get("txt", [])
	var y: float = float(txt[0][1]) if not txt.is_empty() else float(e["l"][1]) + InkCss.ascent(s)
	var sp := InkCss.text_width(" ", s)
	var wb := InkCss.text_width(before, s)
	var wa := InkCss.text_width(after, s)
	var cw := float(chip["l"][2])
	var total := wb + sp + cw + sp + wa
	var x0 := float(txt[0][0]) if not txt.is_empty() else float(e["l"][0]) + InkCss.px(s.get("paddingLeft", 0)) + InkCss.px(s.get("borderLeftWidth", 0))
	if not e.has("_kx0"):
		e["_kx0"] = x0
	x0 = float(e["_kx0"])
	if String(s.get("textAlign", "")) == "center":
		x0 = float(e["l"][0]) + (float(e["l"][2]) - total) * 0.5
	e["txt"] = [[x0, y, before], [x0 + wb + sp + cw + sp, y, after]]
	sc.shift_tree(chip, Vector2(x0 + wb + sp - float(chip["l"][0]), 0))
	_changed = true


func _add_row(box: String, key: String, text: String, tone: String, life: float, mx: int) -> void:
	for r: Dictionary in rows:
		if r["key"] == key and r["box"] == box:
			r["t"] = 0.0
			r["life"] = life
			r["out"] = false
			_layout_rows()
			return
	rows.push_front({"box": box, "key": key, "text": text, "tone": tone, "t": 0.0, "life": life, "out": false})
	var n := 0
	var i := 0
	while i < rows.size():
		if rows[i]["box"] == box:
			n += 1
			if n > mx:
				rows.remove_at(i)
				continue
		i += 1
	_layout_rows()


func _layout_rows() -> void:
	for box: String in ["ticker", "callRows"]:
		var list: Array = []
		for r: Dictionary in rows:
			if r["box"] == box:
				list.append(r)
		var pool: Array = pools.get(box, [])
		var pool1: Array = pools.get(box + "@one", [])
		for p: Dictionary in pool + pool1:
			sc.hide_el(p["el"], true)
		for i in list.size():
			var r2: Dictionary = list[i]
			var use_pool := pool
			if box == "callRows" and list.size() == 1 and not pool1.is_empty():
				use_pool = pool1
			if i >= use_pool.size():
				break
			var row: Dictionary = use_pool[i]["el"]
			sc.hide_el(row, false)
			row["s"]["opacity"] = "0.0" if r2.get("out", false) else "1"
			if box == "ticker":
				_tick_row(row, String(r2["text"]), String(r2["tone"]), use_pool[i])
			else:
				_call_row(row, String(r2["text"]))
	_changed = true


func _tick_row(row: Dictionary, text: String, tone: String, pool_e: Dictionary) -> void:
	# tone styles: rows of the ticker capture carry 'hp', 'ammo', 'gear' and '' (plain)
	var want := "tkr" + (" " + tone if tone != "" else "")
	if String(row.get("cls", "")).strip_edges() != want:
		var L: Array = InkScreen.lib("hud-v-ticker").get("els", [])
		var k := 0
		while true:
			var r := InkScreen.find_in(L, ".tkr", k)
			if r < 0:
				break
			if String(L[r].get("cls", "")).strip_edges() == want:
				var a := InkScreen.subtree_of(L, r)
				var b := InkScreen.subtree_of(sc.dom.els, int(row["i"]))
				for j in mini(a.size(), b.size()):
					var x: Dictionary = sc.dom.els[b[j]]
					x["s"] = (L[a[j]]["s"] as Dictionary).duplicate()
					for kk: String in ["bf", "af"]:
						if L[a[j]].has(kk):
							x[kk] = (L[a[j]][kk] as Dictionary).duplicate()
						else:
							x.erase(kk)
				row["cls"] = want
				break
			k += 1
	var chip := sc.q(".k", row)
	if text.contains("(") or not chip.is_empty():
		_key_text(row, text)
		return
	# a plain row hugs its text and stays right-aligned (the ticker is a right-aligned column)
	var old: Array = row.get("txt", [])
	if not old.is_empty() and String(old[0][2]) == text:
		return
	var x0 := float(row["l"][0])
	sc.set_text(row, text, "right")
	var moved := float(row["l"][0]) - x0
	if moved != 0.0:
		for c: Dictionary in sc.children(row):
			sc.shift_tree(c, Vector2(moved, 0))
	_changed = true


func _call_row(row: Dictionary, text: String) -> void:
	var P := split_at(text)
	var small := sc.q("small", row)
	_txt(row, String(P[0]), "centre")
	if not small.is_empty():
		sc.hide_el(small, String(P[1]) == "")
		_key_text(small, String(P[1]))


func elim(on: bool, name := "", count := 0, retries := 0) -> void:
	if not on:
		if _chg("elim", ""):
			_hide_widget("elim")
		return
	if _chg("elim", "%s%d:%d" % [name, count, retries]):
		_show("elim", "on")
		var root := _cur("elim")
		_txt(sc.q("#elimName", root), name, "centre")
		_txt(sc.q("#elimCount", root), "Back in %d" % count, "centre")
		_txt(sc.q("#elimRetries", root), "Retries left %d" % retries, "centre")


## new-weapon banner
func pickup(name: String, cls: String, slot: int = 0) -> void:
	if slot <= 0:
		slot = int(CLS_SLOT.get(cls, 0))
	var how := "press V to strike · B: next melee" if cls == "melee" else ("press G to throw" if cls == "grenade" else ("press %d to equip" % slot if slot > 0 else "equipped"))
	_show("pickup", "melee" if cls == "melee" else "on")
	var root := _cur("pickup")
	var ic := sc.q("svg", sc.q("#pickupIcon", root))
	if not ic.is_empty():
		ic["svg"] = icon(cls)
	_txt(sc.q("#pickupName", root), name.to_upper(), "left")
	_txt(sc.q("#pickupHdL", root), "New " + cls_name(cls).to_lower().replace("smg", "SMG"), "left")
	var line := how.substr(0, 1).to_upper() + how.substr(1)
	var re := RegEx.new()
	re.compile("^Press (\\w) ")
	var m := re.search(line)
	_key_text(sc.q("#pickupLine", root), ("Press (%s) " % m.get_string(1)) + line.substr(m.get_end()) if m != null else line)
	toast_t = 0.0
	_hide_widget("toast")
	pick_t = 3.2


## sprint stamina 0..1; the bar shows while not full
func stamina(f: float, sliding := false) -> void:
	var qv := roundi(clampf(f, 0.0, 1.0) * 100.0)
	if not _chg("st", qv + (1000 if sliding else 0)):
		return
	_show("stamina", "full" if qv >= 100 else ("slide" if sliding else ("low" if qv < 25 else "on")))
	for st: String in V["stamina"].keys():
		var root: Dictionary = V["stamina"][st]
		_wfrac(sc.q("#stFill", root), qv / 100.0, float(root["l"][2]))


## full-screen ink darkening 0..1; the HUD fades out over the last 40 %
func dim(f: float) -> void:
	var qv := roundf(clampf(f, 0.0, 1.0) * 500.0) / 500.0
	if not _chg("dim", qv):
		return
	dim_q = qv
	_show("dim", "on" if qv > 0.0 else "off")
	var root := _cur("dim")
	if qv > 0.0 and not root.is_empty():
		# captured at 0.5: --tone = 0.5^1.35, --vig = 0.9; children opacity scale with them
		var kids := children_of(root)
		if kids.size() >= 2:
			var snap2: Array = SNAP.get("dim|on", [])
			kids[0]["_op0"] = String(snap2[1]["s"].get("opacity", "1")).to_float() if snap2.size() > 2 else 1.0
			kids[1]["_op0"] = String(snap2[2]["s"].get("opacity", "1")).to_float() if snap2.size() > 2 else 1.0
			kids[0]["s"]["opacity"] = str(float(kids[0]["_op0"]) * pow(qv, 1.35) / pow(0.5, 1.35))
			kids[1]["s"]["opacity"] = str(float(kids[1]["_op0"]) * minf(1.0, qv * 1.8) / 0.9)
			if kids.size() >= 3 and snap2.size() > 3:
				kids[2]["s"]["opacity"] = str(String(snap2[3]["s"].get("opacity", "1")).to_float() * minf(1.0, qv * 1.8) / 0.9)
	var hud_a := 1.0 if qv <= 0.6 else maxf(0.0, 1.0 - (qv - 0.6) / 0.35)
	var h := sc.q("#hud")
	if not h.is_empty():
		h["s"]["opacity"] = str(hud_a)
	_changed = true


## hurt: Alert Red ink hatching at the screen edges, 0..1
func damage_flash(f: float) -> void:
	var qv := roundi(clampf(f, 0.0, 1.0) * 100.0)
	if not _chg("dmg", qv):
		return
	flash_q = qv / 100.0
	if qv > 0:
		_show("hurt", "flash")
	else:
		_show("hurt", "low" if low_hp else "ok")
	for st: String in V["hurt"].keys():
		var fl := sc.q("#hurtFlash", V["hurt"][st])
		if not fl.is_empty() and st == "flash":
			fl["s"]["opacity"] = "%.2f" % flash_q
	_changed = true


func radar(d: Dictionary) -> void:
	radar_d = d
	var cv := sc.q("#radarCv")
	if not cv.is_empty():
		sc.dom.refresh_el(cv)


# ------------------------------------------------------------------------------------------------ loothud.js

## st: player shield {cur, max, charging, rarity, perk {id}, nova, boostT} or null (no shield: the bar hides)
func shield(st: Variant) -> void:
	var on: bool = st != null and st is Dictionary
	if not on:
		if _chg("sh_on", false):
			_hide_widget("shieldBar")
			var h := sc.q("#hud")
		return
	last["sh_on"] = true
	var s: Dictionary = st
	var rar: String = s.get("rarity", "common")
	var pk: String = ""
	if s.get("perk") is Dictionary:
		pk = String(s["perk"].get("id", ""))
	var lit := bool(s.get("nova", false)) if pk == "nova" else (float(s.get("boostT", 0.0)) > 0.0 if pk == "overcharge" else false)
	var cur := float(s.get("cur", 0.0))
	var mx := float(s.get("max", 1.0))
	var vst := rar
	if V["shieldBar"].has(rar + "-lit") and lit:
		vst = rar + "-lit"
	if cur <= 0.0:
		vst = "empty"
	elif bool(s.get("charging", false)):
		vst = "charging"
	if not V["shieldBar"].has(vst):
		vst = "common"
	_show("shieldBar", vst)
	var qv := maxi(0, ceili(cur))
	var f := roundi(cur / mx * 400.0)
	if _chg("sh", "%d|%s|%d|%s" % [qv, mx, f, vst]):
		for k: String in V["shieldBar"].keys():
			var root: Dictionary = V["shieldBar"][k]
			var ticks := sc.q(".sh-ticks", root)
			var tw := float(ticks["l"][2]) if not ticks.is_empty() else 308.0
			_wfrac(sc.q("#shFill", root), f / 400.0, tw)
			_ticks(ticks, maxi(2, roundi(mx / 10.0)))
			_txt(sc.q("#shNum", root), str(qv), "left")


## mounted-scope view 0..1 (driven by the aim blend: weapon_system.ws["scopeK"])
func scope(k: float) -> void:
	var qv := roundf(k * 50.0) / 50.0
	if not _chg("scope", qv):
		return
	scope_k = qv
	_show("scopeView", "on" if qv > 0.0 else "off")
	var root := _cur("scopeView")
	if qv > 0.0 and not root.is_empty():
		root["s"]["opacity"] = "%.2f" % qv
		var s := 1.12 - 0.12 * qv
		root["tf"] = "matrix(%f, 0, 0, %f, 0, 0)" % [s, s]
		root.erase("_m")
		sc.dom._prepare(root)
	var x := sc.q("#xhair")
	if not x.is_empty():
		x["s"]["opacity"] = "0" if (xh_hidden or qv > 0.5) else "1"
	_changed = true


func shield_hit(broke: bool) -> void:
	flash_t = 0.5 if broke else 0.18


func shield_event(_ev: String) -> void:
	pass


func perk(_id: String) -> void:
	flash_t = maxf(flash_t, 0.6)


## loot card: item {type, rarity, name, level, stats, perk}; note: the second line ('Shield equipped', 'In your bag')
func loot(item: Dictionary, note := "") -> void:
	if card_t > 0.9 and cur_state.get("lootCard", "") != "":
		queue.append([item, note])
		if queue.size() > 3:
			queue.pop_front()
		card_t = minf(card_t, 1.6)
		return
	var rar: String = item.get("rarity", "common")
	var typ: String = item.get("type", "grip")
	var vk := rar + "-" + typ
	if not V["lootCard"].has(vk):
		# same rarity, any type; else any card (the colour is rewritten)
		vk = ""
		for k: String in V["lootCard"].keys():
			if k.begins_with(rar + "-"):
				vk = k
				break
		if vk == "":
			vk = V["lootCard"].keys()[0]
	_show("lootCard", vk)
	var root := _cur("lootCard")
	var T: Dictionary = InkLoot.T()
	var rc: Dictionary = T["rarityById"][rar]
	var td: Dictionary = T["types"].get(typ, {})
	var ic := sc.q("svg", sc.q("#lootIcon", root))
	if not ic.is_empty():
		ic["svg"] = LOOT_ICON.get(typ, "")
	_txt(sc.q("#lootRar", root), "%s %s · LV %d" % [rc["name"], td.get("name", "Gear"), int(item.get("level", 1))], "left")
	_txt(sc.q("#lootName", root), String(item.get("name", "")).to_upper(), "left")
	_txt(sc.q("#lootNote", root), note, "left")
	# stat lines: the captured <i> rows are reused in order; missing rows hide
	var stats := sc.q("#lootStats", root)
	var lines: Array = InkLoot.stat_lines(item)
	var pl: Variant = InkLoot.perk_line(item)
	var rows_i: Array = []
	for c: Dictionary in children_of(stats):
		rows_i.append(c)
	var plain: Array = []
	var perk_row: Dictionary = {}
	for c2: Dictionary in rows_i:
		if String(c2.get("cls", "")).contains("loot-perk"):
			perk_row = c2
		else:
			plain.append(c2)
	for i in plain.size():
		var row: Dictionary = plain[i]
		sc.hide_el(row, i >= lines.size())
		if i < lines.size():
			var l: Dictionary = lines[i]
			_txt(row, String(l["k"]), "left")
			var b := sc.q("b", row)
			_txt(b, String(l["v"]), "left")
			b["l"] = [float(row.get("txt", [[row["l"][0]]])[0][0]) + InkCss.text_width(String(l["k"]) + " ", row["s"]), b["l"][1], b["l"][2], b["l"][3]]
			if b.has("txt"):
				b["txt"][0][0] = float(b["l"][0])
	if not perk_row.is_empty():
		sc.hide_el(perk_row, pl == null)
		if pl is Dictionary:
			_txt(sc.q("b", perk_row), String(pl["name"]), "left")
			_txt(perk_row, String(pl.get("short", "")), "left")
	if root.has("_rar") or true:
		var cap := String(vk.split("-")[0])
		_recolour(sc.q("#lootCardIn", root), String(T["rarityById"][cap]["color"]) if T["rarityById"].has(cap) else "#E4DFD3", String(rc["color"]))
	card_t = 3.6


func _lh_tick(dt: float) -> void:
	if card_t > 0.0:
		card_t -= dt
		var root := _cur("lootCard")
		if card_t <= 0.3 and not root.is_empty():
			root["s"]["opacity"] = str(maxf(0.0, card_t / 0.3))
			_changed = true
		if card_t <= 0.0:
			if not root.is_empty():
				root["s"]["opacity"] = "1"
			_hide_widget("lootCard")
			if not queue.is_empty():
				var qq: Array = queue.pop_front()
				loot(qq[0], qq[1])
	if flash_t > 0.0:
		flash_t -= dt


## LootHUD.tick (InkGear calls it); the hud.js part runs by itself in _process
func tick(dt: float) -> void:
	_lh_ticked = Engine.get_process_frames()
	_lh_tick(dt)


## skillhud.js cloak readout: state "" (hidden) | "ready" | "on" | "cool"; text 'UNDERCOVER' / '6s' / '12'
func cloak(state: String, k: float = 1.0, text := "") -> void:
	if not _chg("cloak", "%s|%.2f|%s" % [state, k, text]):
		return
	if state == "":
		_hide_widget("cloak")
		return
	_show("cloak", state)
	var root := _cur("cloak")
	if text != "":
		for i: int in InkScreen.subtree_of(sc.dom.els, int(root["i"])):
			var e: Dictionary = sc.dom.els[i]
			if e.has("txt") and not (e["txt"] as Array).is_empty():
				_txt(e, text, "centre")
				break


# ------------------------------------------------------------------------------------------------ per frame

func _process(dt: float) -> void:
	# hud.js H.tick
	if hit_t > 0.0:
		hit_t -= dt
		if hit_t <= 0.0:
			_show("hitmark", "off")
	if toast_t > 0.0:
		toast_t -= dt
		if toast_t <= 0.0:
			_hide_widget("toast")
	if nt_t > 0.0:
		nt_t -= dt
		var nr := _cur("notice")
		if nt_t <= 0.3 and not nr.is_empty():
			nr["s"]["opacity"] = str(maxf(0.0, nt_t / 0.3))
			_changed = true
		if nt_t <= 0.0:
			if not nr.is_empty():
				nr["s"]["opacity"] = "1"
			_hide_widget("notice")
	var relayout := false
	for i in range(rows.size() - 1, -1, -1):
		var rw: Dictionary = rows[i]
		rw["t"] = float(rw["t"]) + dt
		if float(rw["t"]) > float(rw["life"]) - 0.25 and not rw["out"]:
			rw["out"] = true
			relayout = true
		if float(rw["t"]) > float(rw["life"]):
			rows.remove_at(i)
			relayout = true
	if relayout:
		_layout_rows()
	if pick_t > 0.0:
		pick_t -= dt
		var pr := _cur("pickup")
		if pick_t <= 0.3 and not pr.is_empty():
			pr["s"]["opacity"] = str(maxf(0.0, pick_t / 0.3))
			_changed = true
		if pick_t <= 0.0:
			if not pr.is_empty():
				pr["s"]["opacity"] = "1"
			_hide_widget("pickup")
	var arcs_on := false
	for a: Dictionary in arcs:
		if float(a["t"]) > 0.0:
			a["t"] = float(a["t"]) - dt
			arcs_on = true
	if arcs_on:
		var ar := sc.q("#arcs")
		if not ar.is_empty():
			sc.dom.refresh_el(ar)
	var fl := false
	for i2 in range(feed_rows.size() - 1, -1, -1):
		var r: Dictionary = feed_rows[i2]
		r["t"] = float(r["t"]) + dt
		if float(r["t"]) > 4.0 and not r.get("out", false):
			r["out"] = true
			fl = true
		if float(r["t"]) > 4.3:
			feed_rows.remove_at(i2)
			fl = true
	if fl:
		_layout_feed()
	# the damage chip drains after a beat
	_chip(dt)
	if last.has("xp_gain_t"):
		last["xp_gain_t"] = float(last["xp_gain_t"]) - dt
		if float(last["xp_gain_t"]) <= 0.0:
			last.erase("xp_gain_t")
			if cur_state.get("lvTag", "") == "gain":
				_show("lvTag", "ok")
	if xh_kick > 0.0:
		xh_kick -= dt
		var x := sc.q("#xhair")
		if not x.is_empty():
			# @keyframes xkick { 30% { transform: scale(1.35) } } over 0.2 s, ease-out
			var t := 1.0 - maxf(0.0, xh_kick) / 0.2
			var s := 1.0 + 0.35 * (t / 0.3 if t < 0.3 else (1.0 - t) / 0.7)
			x["tf"] = "matrix(%f, 0, 0, %f, 0, 0)" % [s, s] if xh_kick > 0.0 else null
			if x["tf"] == null:
				x.erase("tf")
			x.erase("_m")
			sc.dom._prepare(x)
			_changed = true
	if _lh_ticked < Engine.get_process_frames() - 1:
		_lh_tick(dt)
	_poll()
	if _changed:
		_changed = false
		sc.dom.refresh()


func _chip(dt: float) -> void:
	for st: String in V.get("health", {}).keys():
		var chip := sc.q("#hpChip", V["health"][st])
		if chip.is_empty() or not chip.has("_to"):
			continue
		var to := float(chip["_to"])
		var w := float(chip["l"][2])
		if absf(w - to) < 0.01:
			continue
		if last.get("chip_wait", 0.0) > 0.0:
			last["chip_wait"] = float(last["chip_wait"]) - dt / 2.0
			continue
		# hudf.css: .hp-chip { transition: width .45s ease-in .35s }
		sc.set_width(chip, maxf(to, w - maxf(1.0, (w - to)) * minf(1.0, dt / 0.15)))
		_changed = true


## custom painting: the radar canvas (hud.js H.radar) and the damage direction arcs
func _custom(ci: CanvasItem, e: Dictionary, r: Rect2, alpha: float) -> void:
	var id: String = e.get("id", "")
	if id == "arcs":
		_paint_arcs(ci, r, alpha)
	elif id == "radarCv":
		_paint_radar(ci, r, alpha)


## hudf.css .arcs: ink path 13 px, red 7 px (--rh #FF6B63), tip polygon; svg viewBox -150..150 in a 380 px box
func _paint_arcs(ci: CanvasItem, r: Rect2, alpha: float) -> void:
	var k := r.size.x / 300.0
	var c := r.get_center()
	var rh := Color("FF6B63")
	var ink := Color("05080E")
	for a: Dictionary in arcs:
		var t := float(a["t"])
		if t <= 0.0:
			continue
		var op := clampf(t / 0.3, 0.0, 1.0) * alpha
		var xf := Transform2D(float(a["ang"]), c) * Transform2D(0.0, Vector2.ZERO).scaled(Vector2(k, k))
		ci.draw_set_transform_matrix(ci.get_transform().affine_inverse() * ci.get_transform() * xf)
		_svg_arc(ci, Vector2(-44, -124), Vector2(44, -124), 131.0, 13.0, Color(ink, op))
		_svg_arc(ci, Vector2(-42, -124.5), Vector2(42, -124.5), 131.0, 7.0, Color(rh, op))
		var tip := PackedVector2Array([Vector2(-9, -133), Vector2(0, -143), Vector2(9, -133), Vector2(0, -137)])
		ci.draw_colored_polygon(tip, Color(rh, op))
		var loop := tip.duplicate()
		loop.append(tip[0])
		ci.draw_polyline(loop, Color(ink, op), 2.0, true)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)


static func _svg_arc(ci: CanvasItem, a: Vector2, b: Vector2, rad: float, w: float, col: Color) -> void:
	# SVG "A rad rad 0 0 1": the small arc, clockwise in screen space, from a to b
	var mid := (a + b) * 0.5
	var h := sqrt(maxf(0.0, rad * rad - a.distance_squared_to(b) * 0.25))
	var n := (b - a).normalized().orthogonal()
	var ctr := mid - n * h
	if (a - ctr).angle_to(b - ctr) < 0.0:
		ctr = mid + n * h
	var a0 := (a - ctr).angle()
	var a1 := a0 + (a - ctr).angle_to(b - ctr)
	var pts := PackedVector2Array()
	for i in 25:
		var t := lerpf(a0, a1, i / 24.0)
		pts.append(ctr + Vector2(cos(t), sin(t)) * rad)
	ci.draw_polyline(pts, col, w, true)


func _paint_radar(ci: CanvasItem, r: Rect2, alpha: float) -> void:
	var d := radar_d
	var S := r.size.x
	var c := r.position + Vector2(S, S) * 0.5
	var R := S / 2.0 - 2.0
	var rng: float = d.get("range", 30.0)
	var k := R / rng
	var yaw: float = d.get("yaw", 0.0)
	var sy := sin(yaw)
	var cy := cos(yaw)
	var fx := -sy
	var fz := -cy
	var rx := cy
	var rz := -sy
	var px: float = d.get("px", 0.0)
	var pz: float = d.get("pz", 0.0)
	var mp := func(x: float, z: float, clamp_it: bool) -> Variant:
		var dx := x - px
		var dz := z - pz
		var u := (dx * rx + dz * rz) * k
		var v := -(dx * fx + dz * fz) * k
		var m := maxf(absf(u), absf(v))
		var lim := R - 8.0
		if m > lim:
			if not clamp_it:
				return null
			u *= lim / m
			v *= lim / m
		return c + Vector2(u, v)
	# glass face (rounded square, radius 5 %)
	var face := InkCss.round_rect(r, S * 0.05)
	InkCss.fill(ci, face, Color(5 / 255.0, 8 / 255.0, 14 / 255.0, 0.62 * alpha))
	# view cone (radial gradient 0.24 -> 0.06 white), clipped to the face
	var cone := PackedVector2Array([c])
	for i in 17:
		var t := -PI / 2.0 - 0.62 + 1.24 * i / 16.0
		cone.append(c + Vector2(cos(t), sin(t)) * R * 1.5)
	var cols := PackedColorArray()
	for q in Geometry2D.intersect_polygons(cone, face):
		cols.clear()
		for p in q:
			var f := clampf(p.distance_to(c) / (R * 1.1), 0.0, 1.0)
			cols.append(Color(244 / 255.0, 247 / 255.0, 251 / 255.0, lerpf(0.24, 0.06, f) * alpha))
		ci.draw_polygon(q, cols)
	# range ring (dashed 4 / 4, 1.5 px)
	var n := int(PI * R / 4.0)
	for i in n:
		if i % 2 == 1:
			continue
		var a0 := float(i) / n * TAU
		var a1 := float(i + 1) / n * TAU
		ci.draw_arc(c, R / 2.0, a0, a1, 3, Color(244 / 255.0, 247 / 255.0, 251 / 255.0, 0.4 * alpha), 1.5, true)
	var dark := Color(8 / 255.0, 12 / 255.0, 22 / 255.0, 0.85 * alpha)
	for g: Dictionary in d.get("gates", []):
		var p: Vector2 = mp.call(float(g["x"]), float(g["z"]), true)
		ci.draw_rect(Rect2(p + Vector2(-7, -3.5), Vector2(14, 7)), dark)
		ci.draw_rect(Rect2(p + Vector2(-5.5, -2), Vector2(11, 4)), Color("2EEAD8" if g.get("open", false) else "1C8F86", alpha))
		if not g.get("open", false):
			ci.draw_rect(Rect2(p + Vector2(-1, -2), Vector2(2, 4)), Color(dark, 0.9 * alpha))
	for pk: Dictionary in d.get("pickups", []):
		var kind: String = pk.get("kind", "")
		var pp: Variant = mp.call(float(pk["x"]), float(pk["z"]), kind == "loot")
		if pp == null:
			continue
		var p2: Vector2 = pp
		if kind == "loot":
			_diamond(ci, p2, 7.0, Color(8 / 255.0, 12 / 255.0, 22 / 255.0, 0.9 * alpha))
			_diamond(ci, p2, 4.8, Color(String(pk.get("color", "#FFFDF7")), alpha))
			continue
		ci.draw_rect(Rect2(p2 - Vector2(4.5, 4.5), Vector2(9, 9)), Color(8 / 255.0, 12 / 255.0, 22 / 255.0, 0.9 * alpha))
		ci.draw_rect(Rect2(p2 - Vector2(3, 3), Vector2(6, 6)), Color(String(pk.get("color", PICK.get(kind, "#FFFDF7"))), alpha))
	if d.get("exit") is Dictionary:
		var pe: Vector2 = mp.call(float(d["exit"]["x"]), float(d["exit"]["z"]), true)
		_hex(ci, pe, 8.0, Color(8 / 255.0, 12 / 255.0, 22 / 255.0, 0.9 * alpha))
		_hex(ci, pe, 5.6, Color("2EEAD8", alpha))
		ci.draw_circle(pe, 1.8, Color(8 / 255.0, 12 / 255.0, 22 / 255.0, 0.9 * alpha))
	for rb: Dictionary in d.get("robots", []):
		var pr: Variant = mp.call(float(rb["x"]), float(rb["z"]), false)
		if pr == null:
			continue
		var p3: Vector2 = pr
		var al: bool = rb.get("alert", false)
		var rad := (4.4 if al else 3.6) * (1.0 if S > 140.0 else 0.85)
		ci.draw_circle(p3, rad * 2.1, Color(1, 75 / 255.0, 62 / 255.0, 0.28 * alpha) if al else Color(1, 1, 1, 0.14 * alpha))
		ci.draw_circle(p3, rad + 1.2, Color(8 / 255.0, 12 / 255.0, 22 / 255.0, 0.9 * alpha))
		ci.draw_circle(p3, rad, Color("FF5A52" if al else "D9605A", alpha))
	var arrow := PackedVector2Array([c + Vector2(0, -8.5), c + Vector2(6.5, 7), c + Vector2(0, 3.5), c + Vector2(-6.5, 7)])
	var lp := arrow.duplicate()
	lp.append(arrow[0])
	ci.draw_polyline(lp, Color(8 / 255.0, 12 / 255.0, 22 / 255.0, 0.9 * alpha), 2.5, true)
	ci.draw_colored_polygon(arrow, Color(1, 1, 1, alpha))
	# hudf.css: the canvas has border 2.5 px white, radius 10 px, box-shadow 0 0 0 3px ink
	var outer := InkCss.round_rect(r, 10.0)
	InkCss.ring(ci, InkCss.round_rect(r.grow(3.0), 13.0), outer, Color("05080E", alpha), Color("05080E", alpha))
	InkCss.ring(ci, outer, InkCss.round_rect(r.grow(-2.5), 7.5), Color("F4F7FB", alpha), Color("F4F7FB", alpha))


static func _diamond(ci: CanvasItem, p: Vector2, r: float, col: Color) -> void:
	ci.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r), p + Vector2(r, 0), p + Vector2(0, r), p + Vector2(-r, 0)]), col)


static func _hex(ci: CanvasItem, p: Vector2, r: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 6:
		var a := i * PI / 3.0
		pts.append(p + Vector2(cos(a), sin(a)) * r)
	ci.draw_colored_polygon(pts, col)


# ------------------------------------------------------------------------------------------------ older Inkshot API

## per-frame polling of the older level glue (player.hp / max_hp, player.weapons.ws, loot.profile); every read is guarded
func bind(p: Node, a: Node = null, b: Node = null, l: Node = null) -> void:
	player = p
	alarm = a
	bolt = b
	loot_mgr = l


func _poll() -> void:
	if player == null or not is_instance_valid(player):
		return
	if "hp" in player and "max_hp" in player:
		health(float(player.get("hp")), maxf(1.0, float(player.get("max_hp"))))
	var w: Variant = player.get("weapons")
	if w is Object and is_instance_valid(w) and "ws" in w:
		var ws: Variant = w.get("ws")
		if ws is Dictionary and ws.has("cur") and ws.has("guns"):
			var g: Variant = ws["guns"].get(ws["cur"])
			if g is Dictionary and g.has("def"):
				var def: Dictionary = g["def"]
				weapon({"id": ws["cur"], "name": def.get("name", ""), "cls": def.get("cls", "pistol"), "mag": int(g.get("mag", 0)),
					"magSize": int(def.get("mag", 0)), "reserve": g.get("reserve", 0), "reloading": ws.get("state", "") == "reload",
					"reloadFrac": clampf(float(ws.get("t", 0.0)) / maxf(0.001, float(ws.get("reloadT", 1.0))), 0.0, 1.0) if ws.get("state", "") == "reload" else 0.0})
			if ws.has("scopeK"):
				scope(float(ws["scopeK"]))


func set_objective(_lines: Array) -> void:
	pass   # hud.js: no on-screen objective


func set_zone(_text: String) -> void:
	pass


func set_timer(_secs: float) -> void:
	pass   # hud.js: no on-screen timer


func banner(title: String, sub: String = "", secs: float = 2.5, _style: String = "") -> void:
	toast(title + (" · " + sub if sub != "" else ""), secs)


func ticker(text: String, kind: String = "") -> void:
	var tone: String = {"ammo": "ammo", "gear": "gear", "hp": "hp", "item": ""}.get(kind, "")
	toast(text, 2.5, "tick:" + String(tone))


func kill_feed(cls: String, name: String, gem_n: int = 0) -> void:
	feed(cls.to_lower(), name, gem_n)


func hit_marker(kind: String = "hit") -> void:
	hit(kind)


func xp_gain(_n: float) -> void:
	pass   # the level glue calls level(lv, points, prog, gain) with the gain


func gems_changed() -> void:
	pass
