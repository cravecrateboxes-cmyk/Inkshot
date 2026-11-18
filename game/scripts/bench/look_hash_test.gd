extends Node
## GPU check of the look's noise hash (shaders/ink_lib.gdshaderinc ib_h / ib_h2): draws the hash of 96 x 96 lattice
## points three times (3D at z = 3, 3D at z = -17, 2D) and compares every value with the reference backend's values
## (scripts/bench/data/look_hash_ref.bin, made by look_hash_probe.js + look_hash_check.py from Chromium's software GL,
## the renderer of every Inkbolt reference picture).
##   tools/gd.sh shot res://scenes/bench/look_hash_test.tscn        (any machine: it needs a real renderer)
## Prints "HASH TEST layer <n>: equal <share> max diff <d>" and "HASH TEST passed" / "HASH TEST FAILED".
## Run it once on every new GPU / driver family: if it fails there, gun patterns sit in other places than in the
## reference pictures (same look, other placement).

const N := 48
const SHADER := """shader_type canvas_item;
#include "res://shaders/ink_lib.gdshaderinc"
uniform int u_layer = 0;
void fragment() {
	vec2 i = floor(FRAGCOORD.xy) - 48.0;
	float h = u_layer == 0 ? ib_h(vec3(i, 3.0)) : (u_layer == 1 ? ib_h(vec3(i, -17.0)) : ib_h2(i));
	float hi = floor(h * 255.0);
	COLOR = vec4(hi / 255.0, h * 255.0 - hi, 0.0, 1.0);
}
"""


func _ready() -> void:
	var ref := FileAccess.get_file_as_bytes("res://scripts/bench/data/look_hash_ref.bin").to_float32_array()
	var ok := ref.size() == 3 * 4 * N * N
	if not ok:
		print("HASH TEST FAILED: reference file missing")
	var sh := Shader.new()
	sh.code = SHADER
	for layer in 3:
		if not ok:
			break
		var sv := SubViewport.new()
		sv.size = Vector2i(2 * N, 2 * N)
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		sv.disable_3d = true
		add_child(sv)
		var rect := ColorRect.new()
		rect.size = Vector2(2 * N, 2 * N)
		var mat := ShaderMaterial.new()
		mat.shader = sh
		mat.set_shader_parameter("u_layer", layer)
		rect.material = mat
		sv.add_child(rect)
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := sv.get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		var px := img.get_data()
		var same := 0
		var worst := 0.0
		for y in 2 * N:
			for x in 2 * N:
				var o := (y * 2 * N + x) * 4
				var h := (float(px[o]) + float(px[o + 1]) / 255.0) / 255.0
				var d := absf(h - ref[layer * 4 * N * N + y * 2 * N + x])
				d = minf(d, 1.0 - d)   # 0.99999 and 0.00001 are neighbours
				worst = maxf(worst, d)
				if d < 2.5e-4:   # the two bytes carry 1 / 65025 steps
					same += 1
		var share := float(same) / float(4 * N * N)
		print("HASH TEST layer %d: equal %.4f max diff %.6f" % [layer, share, worst])
		if share < 0.999:
			ok = false
		sv.queue_free()
	print("HASH TEST passed" if ok else "HASH TEST FAILED")
	get_tree().quit(0 if ok else 1)
