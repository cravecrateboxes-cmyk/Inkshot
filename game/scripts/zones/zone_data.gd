class_name ZoneData
extends RefCounted
## Reading the exported Inkbolt world data (game/data/inkbolt/world, written by tools/world/export_world.js).
## Bit-exact numbers travel as base64 blocks with a type prefix: "f64:", "f32:", "u32:", "i32:", "u16:", "i16:", "u8:".

const DIR := "res://data/inkbolt/world/"

static var _cache := {}


static func read_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	return JSON.parse_string(FileAccess.get_file_as_string(path))


## plans.json / themes.json / zones.json / kits.json / index.json, cached
static func table(name: String) -> Dictionary:
	if not _cache.has(name):
		var v: Variant = read_json(DIR + name + ".json")
		_cache[name] = v if v is Dictionary else {}
	return _cache[name]


static func plan(plan_id: String) -> Dictionary:
	var p: Dictionary = table("plans").get("plans", {})
	return p.get(plan_id, {})


static func theme(theme_id: String) -> Dictionary:
	return table("themes").get(theme_id, {})


## the plan id of a campaign level number (1-based: plans.json "campaign"), "" when there is none
static func plan_of_level(level: int) -> String:
	var c: Array = table("plans").get("campaign", [])
	return String(c[level - 1]) if level >= 1 and level <= c.size() else ""


static func raw(s: String) -> PackedByteArray:
	return Marshalls.base64_to_raw(s.substr(s.find(":") + 1))


static func f64(s: Variant) -> PackedFloat64Array:
	return raw(s).to_float64_array() if s is String else PackedFloat64Array()


static func f32(s: Variant) -> PackedFloat32Array:
	return raw(s).to_float32_array() if s is String else PackedFloat32Array()


static func i32(s: Variant) -> PackedInt32Array:
	return raw(s).to_int32_array() if s is String else PackedInt32Array()


static func u8(s: Variant) -> PackedByteArray:
	return raw(s) if s is String else PackedByteArray()


static func u16(s: Variant) -> PackedInt32Array:
	var out := PackedInt32Array()
	if not (s is String):
		return out
	var b := raw(s)
	out.resize(b.size() / 2)
	for i in out.size():
		out[i] = b.decode_u16(i * 2)
	return out


static func i16(s: Variant) -> PackedInt32Array:
	var out := PackedInt32Array()
	if not (s is String):
		return out
	var b := raw(s)
	out.resize(b.size() / 2)
	for i in out.size():
		out[i] = b.decode_s16(i * 2)
	return out


## any block by its prefix
static func block(s: String) -> Variant:
	match s.substr(0, s.find(":")):
		"f64": return f64(s)
		"f32": return f32(s)
		"u32", "i32": return i32(s)
		"u16": return u16(s)
		"i16": return i16(s)
		_: return u8(s)


static func is_block(v: Variant) -> bool:
	if not (v is String):
		return false
	var s: String = v
	var k := s.find(":")
	return k >= 2 and k <= 3 and s.substr(0, k) in ["f64", "f32", "u32", "i32", "u16", "i16", "u8", "i8"]


static func v3(a: Variant, d := Vector3.ZERO) -> Vector3:
	if a is Array and (a as Array).size() >= 3:
		return Vector3(float(a[0]), float(a[1]), float(a[2]))
	return d


## SHA-256 of a packed array's bytes, hex (the check values in the level files are digests of Inkbolt's typed arrays)
static func sha(bytes: PackedByteArray) -> String:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	if not bytes.is_empty():
		h.update(bytes)
	return h.finish().hex_encode()


## Int32 values as Inkbolt's Int16Array bytes
static func as_i16_bytes(a: PackedInt32Array) -> PackedByteArray:
	var b := PackedByteArray()
	b.resize(a.size() * 2)
	for i in a.size():
		b.encode_s16(i * 2, a[i])
	return b


## raw little-endian Float32 triples / pairs / RGBA quads as packed arrays (decoded natively through the Variant
## binary format: type id, element count, then the floats)
static func _packed(type_id: int, bytes: PackedByteArray, stride: int) -> Variant:
	var hdr := PackedByteArray()
	hdr.resize(8)
	hdr.encode_u32(0, type_id)
	hdr.encode_u32(4, bytes.size() / stride)
	hdr.append_array(bytes)
	return bytes_to_var(hdr)


static func vec3s(s: Variant) -> PackedVector3Array:
	return _packed(TYPE_PACKED_VECTOR3_ARRAY, raw(s), 12) if s is String else PackedVector3Array()


static func vec2s(s: Variant) -> PackedVector2Array:
	return _packed(TYPE_PACKED_VECTOR2_ARRAY, raw(s), 8) if s is String else PackedVector2Array()


static func colors(s: Variant) -> PackedColorArray:
	return _packed(TYPE_PACKED_COLOR_ARRAY, raw(s), 16) if s is String else PackedColorArray()
