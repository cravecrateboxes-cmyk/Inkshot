// Farmlands ground: the surface light model of the tactical look (surface.js 'world', detail array, sun shadow map)
// on the painted heightfield; see farm_surface.gdshaderinc (FARM_GROUND).
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_WORLD
#define INK_DETAIL 2
#define FARM_GROUND
#include "res://shaders/farmlands/farm_surface.gdshaderinc"
