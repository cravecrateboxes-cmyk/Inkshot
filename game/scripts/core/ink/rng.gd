class_name InkRng
extends RefCounted
## Seeded random helpers (core/rng.js). An InkRng is the JS `rng()` closure: call next_float() for a float in [0, 1).
## Modes: mulberry32 (seed) or a fixed repeating sequence (InkRng.from_seq, the JS tests' `seq(vals)`).

const MASK := 0xFFFFFFFF

var _a: int = 0
var _seq: Array = []
var _i: int = 0
var _use_seq: bool = false


static func mulberry32(seed_value: int) -> InkRng:
	var r := InkRng.new()
	r._a = seed_value & MASK
	return r


static func from_seq(vals: Array) -> InkRng:
	var r := InkRng.new()
	r._seq = vals.duplicate()
	r._use_seq = true
	return r


## Math.imul on unsigned 32-bit values (result kept unsigned 32-bit).
static func imul(a: int, b: int) -> int:
	return ((a & MASK) * (b & MASK)) & MASK


func next_float() -> float:
	if _use_seq:
		var v: float = _seq[_i % _seq.size()]
		_i += 1
		return v
	_a = (_a + 0x6D2B79F5) & MASK
	var t: int = _a
	t = imul(t ^ (t >> 15), t | 1)
	t = (t ^ ((t + imul(t ^ (t >> 7), t | 61)) & MASK)) & MASK
	return float((t ^ (t >> 14)) & MASK) / 4294967296.0


static func pick(rng: InkRng, arr: Array) -> Variant:
	if arr == null or arr.is_empty():
		return null
	return arr[int(floorf(rng.next_float() * arr.size()))]


## Float in [a, b).
static func range_f(rng: InkRng, a: float, b: float) -> float:
	return a + (b - a) * rng.next_float()


## Integer in [a, b] inclusive.
static func int_range(rng: InkRng, a: int, b: int) -> int:
	return a + int(floorf(rng.next_float() * float(b - a + 1)))


## Fisher-Yates on a copy; the input is not modified.
static func shuffle(rng: InkRng, arr: Array) -> Array:
	var out: Array = arr.duplicate()
	var i: int = out.size() - 1
	while i > 0:
		var j: int = int(floorf(rng.next_float() * float(i + 1)))
		var t: Variant = out[i]
		out[i] = out[j]
		out[j] = t
		i -= 1
	return out
