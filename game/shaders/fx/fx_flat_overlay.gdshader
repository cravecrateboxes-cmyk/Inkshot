// weapons.js muzzle flash layers: MeshBasicMaterial({ vertexColors, depthTest: false, depthWrite: false, DoubleSide }).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_test_disabled, depth_draw_never;
#include "res://shaders/ink_lib.gdshaderinc"

void fragment() {
	ALBEDO = ink_out(COLOR.rgb);
	ALPHA = 1.0;   // blended queue: layers draw in render_priority order (three: renderOrder), never depth tested
}
