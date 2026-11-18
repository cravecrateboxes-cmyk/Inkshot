// Unlit display-colour mesh for the weapons code (weapons.js muzzle flash layers: MeshBasicMaterial, vertex colours,
// no depth test, double sided; launchers.js exhaust glow and element canister; throwables.js blast ring).
// COLOR / u_color are Inkbolt display values; ink_out() hands Godot the value that lands on screen unchanged.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 u_color = vec3(1.0);
uniform float u_alpha = 1.0;
void fragment() {
	ALBEDO = ink_out(COLOR.rgb * u_color);
	ALPHA = u_alpha;
}
