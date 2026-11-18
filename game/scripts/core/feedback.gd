extends CanvasLayer
## F8: type a note; saves the note, a screenshot and the player's position to the Feedback folder.
## On macOS: ~/Library/Application Support/Godot/app_userdata/Inkshot/feedback

var box: LineEdit
var toast: Label
var shot: Image
var info := ""


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	box = LineEdit.new()
	box.placeholder_text = "Type feedback, ENTER to save, ESC to cancel"
	box.set_anchors_preset(Control.PRESET_CENTER_TOP)
	box.custom_minimum_size = Vector2(900, 54)
	box.position = Vector2(-450, 90)
	box.add_theme_font_size_override("font_size", 24)
	box.visible = false
	box.text_submitted.connect(_save)
	add_child(box)
	toast = Label.new()
	toast.set_anchors_preset(Control.PRESET_CENTER_TOP)
	toast.position = Vector2(-300, 160)
	toast.add_theme_font_size_override("font_size", 22)
	toast.add_theme_color_override("font_outline_color", Color.BLACK)
	toast.add_theme_constant_override("outline_size", 6)
	add_child(toast)


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("feedback") and not box.visible:
		shot = get_viewport().get_texture().get_image()
		var p := get_tree().get_first_node_in_group("player") as Node3D
		info = "scene: %s\n" % get_tree().current_scene.scene_file_path
		if p:
			info += "position: %s\nfacing_deg: %.0f\nstate: %s\n" % [p.global_position, p.rotation_degrees.y, p.get("state")]
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		get_tree().paused = true
		box.text = ""
		box.visible = true
		box.grab_focus()
		get_viewport().set_input_as_handled()
	elif box.visible and e.is_action_pressed("pause"):
		_close()
		get_viewport().set_input_as_handled()


func _save(text: String) -> void:
	var dir := "user://feedback"
	DirAccess.make_dir_recursive_absolute(dir)
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	shot.save_png("%s/%s.png" % [dir, stamp])
	var f := FileAccess.open("%s/%s.txt" % [dir, stamp], FileAccess.WRITE)
	f.store_string("note: %s\n%s" % [text, info])
	f.close()
	toast.text = "Saved to " + ProjectSettings.globalize_path(dir)
	get_tree().create_timer(4.0).timeout.connect(func(): toast.text = "")
	_close()


func _close() -> void:
	box.visible = false
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
