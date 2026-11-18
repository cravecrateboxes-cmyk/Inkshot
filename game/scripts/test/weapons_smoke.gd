extends Node3D
# smoke: the real player scene on a floor, real rendering: equip / fire / reload / swap / melee / throw through the weapon system
func _ready() -> void:
	var fl := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(200, 1, 200)
	cs.shape = b
	fl.add_child(cs)
	fl.position.y = -0.5
	add_child(fl)
	var wall := StaticBody3D.new()
	var cw := CollisionShape3D.new()
	var bw := BoxShape3D.new()
	bw.size = Vector3(20, 6, 1)
	cw.shape = bw
	wall.add_child(cw)
	wall.position = Vector3(0, 3, -14)
	add_child(wall)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(20, 6, 1)
	mi.mesh = bm
	wall.add_child(mi)
	var p: Node = load("res://scenes/player.tscn").instantiate()
	p.sim_input = true
	p.start_weapons.assign(["rivet", "hothead", "murmur", "frag", "katana"])
	add_child(p)
	p.global_position = Vector3(0, 0.1, 0)
	var w: Node = p.weapons
	var out: String = OS.get_cmdline_user_args()[0]
	for i in 20:
		await get_tree().process_frame
	w.fire()
	for i in 2:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + "/smoke_fire.png")
	for i in 10:
		await get_tree().process_frame
	w.reload()
	for i in 40:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + "/smoke_reload.png")
	w.vm.equip(w.ws, "hothead")
	for i in 60:
		await get_tree().process_frame
	w.fire()
	for i in 12:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + "/smoke_rocket.png")
	w.vm.equip(w.ws, "murmur")
	for i in 60:
		await get_tree().process_frame
	w.fire()
	for i in 30:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + "/smoke_salvo.png")
	w.melee()
	for i in 12:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + "/smoke_melee.png")
	for i in 60:
		await get_tree().process_frame
	w.throw_grenade()
	for i in 14:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + "/smoke_throw.png")
	for i in 200:
		await get_tree().process_frame
	print("SMOKE state ", w.ws["state"], " cur ", w.cur, " mag ", w.mag(), " grenades ", w.grenades, " rockets ", w.ws["ammo"], " stats ", w.launchers.stats)
	get_tree().quit()
