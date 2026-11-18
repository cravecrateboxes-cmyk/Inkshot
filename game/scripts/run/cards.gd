extends CanvasLayer
## Upgrade cards: after each job, pick 1 of 3. Run-only; they stack on Inkbolt's permanent gear and skills.

signal picked(card: Dictionary)

const CARDS := [
	{"id": "hot_rounds", "name": "Hot Rounds", "text": "+15% gun damage.", "rarity": "common"},
	{"id": "quick_hands", "name": "Quick Hands", "text": "Reload 25% faster.", "rarity": "common"},
	{"id": "deep_mags", "name": "Deep Mags", "text": "+30% magazine size.", "rarity": "common"},
	{"id": "trigger_happy", "name": "Trigger Happy", "text": "+15% fire rate.", "rarity": "rare"},
	{"id": "thick_skin", "name": "Thick Skin", "text": "+25 max health.", "rarity": "common"},
	{"id": "wall_ace", "name": "Wall Ace", "text": "Kills while wall-running refill a grenade.", "rarity": "rare"},
	{"id": "slide_loader", "name": "Slide Loader", "text": "Sliding tops up 25% of your magazine.", "rarity": "rare"},
	{"id": "shrapnel", "name": "Shrapnel", "text": "Knocking off armour plates blasts nearby enemies for 60.", "rarity": "epic"},
	{"id": "bolt_link", "name": "BOLT Link", "text": "BOLT's meter charges 40% faster.", "rarity": "rare"},
	{"id": "second_wind", "name": "Second Wind", "text": "Health regenerates 2 s sooner.", "rarity": "common"},
]
const RARITY_COLOR := {"common": Color("E4DFD3"), "rare": Color("4A9BFF"), "epic": Color("B77BFF"), "legendary": Color("FF9A2E")}

var owned: Array = []
var rng := RandomNumberGenerator.new()
var panel: Control


func _ready() -> void:
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	rng.randomize()


func has(id: String) -> bool:
	return owned.any(func(c): return c.id == id)


## Show three cards and pause the game until one is picked.
func offer() -> void:
	var pool := CARDS.duplicate()
	pool.shuffle()
	var choice := pool.slice(0, 3)
	panel = Control.new()
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(panel)
	var dim := ColorRect.new()
	dim.color = Color(0.05, 0.04, 0.08, 0.72)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.add_child(dim)
	var title := Label.new()
	title.text = "PICK AN UPGRADE"
	title.add_theme_font_size_override("font_size", 46)
	title.add_theme_color_override("font_outline_color", Color.BLACK)
	title.add_theme_constant_override("outline_size", 10)
	title.set_anchors_preset(Control.PRESET_CENTER_TOP)
	title.position = Vector2(-220, 90)
	panel.add_child(title)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 36)
	row.set_anchors_preset(Control.PRESET_CENTER)
	row.position = Vector2(-560, -200)
	panel.add_child(row)
	for c in choice:
		row.add_child(_card(c))
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true


func _card(c: Dictionary) -> Control:
	var b := Button.new()
	b.custom_minimum_size = Vector2(340, 420)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.97, 0.95, 0.89)
	sb.border_color = RARITY_COLOR[c.rarity]
	sb.set_border_width_all(8)
	sb.set_corner_radius_all(6)
	sb.shadow_color = Color(0.05, 0.04, 0.08)
	sb.shadow_size = 10
	b.add_theme_stylebox_override("normal", sb)
	var sbh := sb.duplicate()
	sbh.bg_color = Color(1, 0.98, 0.9)
	sbh.set_border_width_all(12)
	b.add_theme_stylebox_override("hover", sbh)
	b.add_theme_stylebox_override("pressed", sbh)
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 26
	v.offset_right = -26
	v.offset_top = 30
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 22)
	b.add_child(v)
	var r := Label.new()
	r.text = String(c.rarity).to_upper()
	r.add_theme_color_override("font_color", RARITY_COLOR[c.rarity].darkened(0.3))
	r.add_theme_font_size_override("font_size", 20)
	v.add_child(r)
	var n := Label.new()
	n.text = c.name
	n.add_theme_color_override("font_color", Color(0.08, 0.07, 0.11))
	n.add_theme_font_size_override("font_size", 36)
	n.autowrap_mode = TextServer.AUTOWRAP_WORD
	v.add_child(n)
	var tx := Label.new()
	tx.text = c.text
	tx.add_theme_color_override("font_color", Color(0.15, 0.13, 0.2))
	tx.add_theme_font_size_override("font_size", 24)
	tx.autowrap_mode = TextServer.AUTOWRAP_WORD
	tx.custom_minimum_size.x = 280
	v.add_child(tx)
	b.pressed.connect(func(): _pick(c))
	return b


func _pick(c: Dictionary) -> void:
	owned.append(c)
	panel.queue_free()
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	picked.emit(c)


## Apply a card to the player (weapons and health). Event-driven cards are checked by the mission.
static func apply(c: Dictionary, player: Node) -> void:
	var w: Node = player.weapons
	match String(c.id):
		"hot_rounds": w.dmg_mul *= 1.15
		"quick_hands": w.reload_mul *= 0.75
		"deep_mags": w.mag_mul *= 1.3
		"trigger_happy": w.rof_mul *= 1.15
		"thick_skin":
			player.max_hp += 25.0
			player.hp += 25.0
		"second_wind": player.regen_delay = max(1.0, player.regen_delay - 2.0)
