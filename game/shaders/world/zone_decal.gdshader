// dress.js decals: surface.js kind 'decal' (tint in the vertex colour, strength in its alpha), alpha blended, no depth
// write, receives the sun shadow. See zone_surface.gdshaderinc.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled, blend_mix, depth_draw_never;
#define INK_DECAL
#include "res://shaders/world/zone_surface.gdshaderinc"
