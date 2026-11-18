// dress.js decals: surface light model, kind 'decal' (tint in the vertex colour), alpha blended, no depth write.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled, blend_mix, depth_draw_never;
#define INK_DECAL
#include "ink_surface.gdshaderinc"
