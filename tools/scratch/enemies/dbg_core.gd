extends SceneTree
func _init():
	EnemyEnv.mute = true
	var ai := EnemyAI.new(); ai.draw = false
	root.add_child(ai)
	ai.set_world(EnemyWorld.flat(120, []))
	ai.set_level(1); ai.init_ai()
	for t in ai.VIS:
		var v: Dictionary = ai.VIS[t]
		print(t, " r=", v["radius"], " y0=", v["y0"], " y1=", v["y1"], " coreY=", v.get("coreY"), " coreZ=", v.get("coreZ"), " coreR=", v.get("coreR"), " head=", v.get("headY"), "/", v.get("headR"))
	quit()
