extends Node
## Autoload: registers input actions (keyboard + mouse + gamepad) so no editor setup is needed.

const KEYS := {
	"move_fwd": [KEY_W], "move_back": [KEY_S], "move_left": [KEY_A], "move_right": [KEY_D],
	"jump": [KEY_SPACE], "crouch": [KEY_CTRL, KEY_C], "sprint": [KEY_SHIFT], "grapple": [KEY_Q],
	"pause": [KEY_ESCAPE], "feedback": [KEY_F8], "restart": [KEY_F5],
	"reload": [KEY_R], "weapon_1": [KEY_1], "weapon_2": [KEY_2], "weapon_3": [KEY_3],
	"grenade": [KEY_G], "melee": [KEY_V], "interact": [KEY_E], "field_kit": [KEY_TAB], "ping": [KEY_Z],
	"respawn_camp": [KEY_F6], "call_bolt": [KEY_H], "melee_cycle": [KEY_B], "cloak": [KEY_F], "debug_next_gun": [KEY_BRACKETRIGHT], "debug_prev_gun": [KEY_BRACKETLEFT],
}
const MOUSE := {"fire": MOUSE_BUTTON_LEFT, "aim": MOUSE_BUTTON_RIGHT, "weapon_next": MOUSE_BUTTON_WHEEL_DOWN, "weapon_prev": MOUSE_BUTTON_WHEEL_UP, "ping": MOUSE_BUTTON_MIDDLE}
const PAD_BUTTONS := {
	"jump": [JOY_BUTTON_A], "crouch": [JOY_BUTTON_B], "grapple": [JOY_BUTTON_LEFT_SHOULDER],
	"reload": [JOY_BUTTON_X], "weapon_next": [JOY_BUTTON_Y], "melee": [JOY_BUTTON_RIGHT_STICK], "grenade": [JOY_BUTTON_RIGHT_SHOULDER],
	"pause": [JOY_BUTTON_START], "sprint": [JOY_BUTTON_LEFT_STICK],
}
const PAD_AXES := {
	"move_fwd": [JOY_AXIS_LEFT_Y, -1.0], "move_back": [JOY_AXIS_LEFT_Y, 1.0],
	"move_left": [JOY_AXIS_LEFT_X, -1.0], "move_right": [JOY_AXIS_LEFT_X, 1.0],
	"fire": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "aim": [JOY_AXIS_TRIGGER_LEFT, 1.0],
}


func _init() -> void:
	for a in KEYS:
		if not InputMap.has_action(a):
			InputMap.add_action(a, 0.2)
		for k in KEYS[a]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)
	for a in MOUSE:
		if not InputMap.has_action(a):
			InputMap.add_action(a, 0.2)
		var me := InputEventMouseButton.new()
		me.button_index = MOUSE[a]
		InputMap.action_add_event(a, me)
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
