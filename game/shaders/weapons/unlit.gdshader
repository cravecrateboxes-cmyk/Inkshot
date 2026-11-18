// Unlit display-colour mesh WITH depth test (launchers.js rocket exhaust flare, the Hothead element canister glow,
// gear.js muzzle-can glass core, throwables.js fuse ring when u_alpha < 1). Per-instance colour through COLOR.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 u_color = vec3(1.0);
void fragment() {
	ALBEDO = ink_out(COLOR.rgb * u_color);
}
