extends SceneTree
# Hash probe: draws fract(sin(dot(p, k)) * 43758.5453) for integer lattice points, one per 8x8 pixel cell.
func _initialize() -> void:
	var r := ColorRect.new()
	r.size = Vector2(1080, 1080)
	var sh := Shader.new()
	sh.code = "shader_type canvas_item;\nfloat ib_h(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }\nvoid fragment() { vec2 c = floor(UV * 48.0); float h = ib_h(vec3(c.x - 20.0, c.y - 20.0, floor(c.x / 8.0) - 3.0)); COLOR = vec4(h, fract(h * 256.0), 0.0, 1.0); }"
	var m := ShaderMaterial.new()
	m.shader = sh
	r.material = m
	root.add_child(r)
	for i in 5:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("/tmp/claude-0/-home-user/0d4ff10b-a331-5d70-8354-3ee3bfb49bcb/scratchpad/look/probe.png")
	print("PROBE saved")
	quit()
