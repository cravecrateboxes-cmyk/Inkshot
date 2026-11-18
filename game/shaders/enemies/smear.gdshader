// troops.js blade smear arc: an annulus sector trailing the blade; alpha fades along the arc (aA), a thin ink line at
// the outer edge (aInk); per-instance colour + strength (iCol). aA / aInk ride in UV, iCol in the MultiMesh colour.
// three.js ShaderMaterial without fog, transparent, depthWrite false, DoubleSide.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, blend_mix, depth_draw_never;
#include "res://shaders/ink_lib.gdshaderinc"
void fragment() {
	float a = UV.x;
	float ink = UV.y;
	ALBEDO = ink_out(mix(COLOR.rgb, u_ink, ink));
	ALPHA = a * COLOR.a * mix(0.85, 1.0, ink);
}
