extends Node
## Autoload: registers input actions (keyboard + mouse + gamepad) so no editor setup is needed.

const KEYS := {
	"move_fwd": [KEY_W], "move_back": [KEY_S], "move_left": [KEY_A], "move_right": [KEY_D],
	"jump": [KEY_SPACE], "crouch": [KEY_CTRL, KEY_C, KEY_SHIFT], "grapple": [KEY_Q, KEY_E],
	"pause": [KEY_ESCAPE], "feedback": [KEY_F8], "restart": [KEY_R],
}
const PAD_BUTTONS := {
	"jump": [JOY_BUTTON_A], "crouch": [JOY_BUTTON_B], "grapple": [JOY_BUTTON_LEFT_SHOULDER],
	"pause": [JOY_BUTTON_START],
}
const PAD_AXES := {
	"move_fwd": [JOY_AXIS_LEFT_Y, -1.0], "move_back": [JOY_AXIS_LEFT_Y, 1.0],
	"move_left": [JOY_AXIS_LEFT_X, -1.0], "move_right": [JOY_AXIS_LEFT_X, 1.0],
}


func _init() -> void:
	for a in KEYS:
		if not InputMap.has_action(a):
			InputMap.add_action(a, 0.2)
		for k in KEYS[a]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)
	for a in PAD_BUTTONS:
		for b in PAD_BUTTONS[a]:
			var e := InputEventJoypadButton.new()
			e.button_index = b
			InputMap.action_add_event(a, e)
	for a in PAD_AXES:
		var e := InputEventJoypadMotion.new()
		e.axis = PAD_AXES[a][0]
		e.axis_value = PAD_AXES[a][1]
		InputMap.action_add_event(a, e)
