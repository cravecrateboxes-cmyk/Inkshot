class_name FxRand
extends RefCounted
## Math.random() of the effect code. Normally Godot's randf(); a bench seeds it with the same mulberry32 generator
## the Inkbolt capture scripts plant in Math.random (tools/ref: __seed), so both games draw the same numbers in the
## same order and an effect can be compared frame by frame.

static var seeded := false
static var _s := 0


static func seed_with(a: int) -> void:
	seeded = true
	_s = a & 0xFFFFFFFF


static func unseed() -> void:
	seeded = false


static func _imul(a: int, b: int) -> int:
	return ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) & 0xFFFFFFFF


## Math.random()
static func r() -> float:
	if not seeded:
		return randf()
	_s = (_s + 0x6D2B79F5) & 0xFFFFFFFF
	var t := _imul(_s ^ (_s >> 15), 1 | _s)
	t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
	return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0


## boom.js rnd(a, b)
static func rnd(a: float, b: float) -> float:
	return a + r() * (b - a)


## fx.js / boom.js rngFrom(seed): a private mulberry32 stream (canister placement, screen ink layout)
class Stream:
	var s := 0
	func _init(seed_value: int) -> void:
		s = seed_value & 0xFFFFFFFF
	func next() -> float:
		s = (s + 0x6D2B79F5) & 0xFFFFFFFF
		var t := FxRand._imul(s ^ (s >> 15), 1 | s)
		t = ((t + FxRand._imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
		return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0
