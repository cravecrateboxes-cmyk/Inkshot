extends SceneTree
## Builds res://scripts/weapons/data/weapon_clips.res: the arm clips of fps-weapons.glb with their ORIGINAL keys and
## interpolation (glTF LINEAR / STEP). Godot's scene importer re-bakes every track to linear keys at 30 fps and runs
## its optimizer over them, which turns Inkbolt's stepped tracks (1607 of 5614) into ramps: the Fire clips then sit up
## to 6 mm off between keys. three.js samples the raw glTF tracks, so InkWeapons does too, from this library.
##   tools/gd.sh run --script res://scripts/weapons/tools/build_clips.gd
## Re-run whenever assets/models/fps-weapons.glb changes.

const SRC := "res://assets/models/fps-weapons.glb"
const DST := "res://scripts/weapons/data/weapon_clips.res"


func _init() -> void:
	var f := FileAccess.open(SRC, FileAccess.READ)
	f.seek(12)
	var clen := f.get_32()
	f.get_32()
	var js: Dictionary = JSON.parse_string(f.get_buffer(clen).get_string_from_utf8())
	var blen := f.get_32()
	f.get_32()
	var bin := f.get_buffer(blen)
	var nodes: Array = js["nodes"]
	var accs: Array = js["accessors"]
	var views: Array = js["bufferViews"]
	var lib := AnimationLibrary.new()
	var keys := 0
	var steps := 0
	for a: Dictionary in js["animations"]:
		var an := Animation.new()
		var length := 0.0
		for ch: Dictionary in a["channels"]:
			var smp: Dictionary = a["samplers"][int(ch["sampler"])]
			var path: String = ch["target"]["path"]
			if not (path in ["translation", "rotation", "scale"]):
				continue
			var bone: String = nodes[int(ch["target"]["node"])]["name"]
			var times := _floats(bin, accs, views, int(smp["input"]), 1)
			var comps := 4 if path == "rotation" else 3
			var vals := _floats(bin, accs, views, int(smp["output"]), comps)
			var step: bool = smp.get("interpolation", "LINEAR") == "STEP"
			var t := an.add_track(Animation.TYPE_ROTATION_3D if path == "rotation" else (Animation.TYPE_POSITION_3D if path == "translation" else Animation.TYPE_SCALE_3D))
			an.track_set_path(t, NodePath("ARMS_Rig/Skeleton3D:" + bone))
			an.track_set_interpolation_type(t, Animation.INTERPOLATION_NEAREST if step else Animation.INTERPOLATION_LINEAR)
			if step:
				steps += 1
			for i in times.size():
				var tm := times[i]
				length = maxf(length, tm)
				if path == "rotation":
					an.rotation_track_insert_key(t, tm, Quaternion(vals[i * 4], vals[i * 4 + 1], vals[i * 4 + 2], vals[i * 4 + 3]).normalized())
				elif path == "translation":
					an.position_track_insert_key(t, tm, Vector3(vals[i * 3], vals[i * 3 + 1], vals[i * 3 + 2]))
				else:
					an.scale_track_insert_key(t, tm, Vector3(vals[i * 3], vals[i * 3 + 1], vals[i * 3 + 2]))
				keys += 1
		an.length = length
		an.loop_mode = Animation.LOOP_NONE
		lib.add_animation(StringName(str(a["name"])), an)
	var err := ResourceSaver.save(lib, DST, ResourceSaver.FLAG_COMPRESS)
	print("weapon_clips: %d clips, %d keys, %d stepped tracks -> %s (err %d)" % [lib.get_animation_list().size(), keys, steps, DST, err])
	quit(0 if err == OK else 1)


func _floats(bin: PackedByteArray, accs: Array, views: Array, ai: int, comps: int) -> PackedFloat32Array:
	var acc: Dictionary = accs[ai]
	var bv: Dictionary = views[int(acc["bufferView"])]
	var off := int(bv.get("byteOffset", 0)) + int(acc.get("byteOffset", 0))
	var n := int(acc["count"])
	var stride := int(bv.get("byteStride", comps * 4))
	var out := PackedFloat32Array()
	out.resize(n * comps)
	if int(acc["componentType"]) != 5126:
		push_error("build_clips: accessor %d is not float" % ai)
		return out
	for i in n:
		for c in comps:
			out[i * comps + c] = bin.decode_float(off + i * stride + c * 4)
	return out
