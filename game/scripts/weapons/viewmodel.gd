extends InkWeapons
## The first-person arms + guns node the player creates. Everything is in weapons.gd (InkWeapons, the port of
## Inkbolt's weapons.js: W.init / model / play / pose); this file only keeps the node's old script path and the two
## helpers older code calls.


## world-space muzzle point approximation for tracers (weapons.js W.muzzleWorld): from the WORLD camera
func muzzle_global(world_cam: Node3D = null) -> Vector3:
	return InkWeapons.muzzle_world(world_cam) if world_cam != null else global_position


## Rarity tier of a gun in the hands ("gray", "green", "blue", "purple", "orange"): skin material and layer meshes.
func set_tier(id: String, tier: String) -> void:
	var prev := tier_of
	tier_of = func(i: String) -> String: return tier if i == id else str(prev.call(i))
	if models.has(id):
		skin_model(id)
