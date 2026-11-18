// Map kits and code-built floors / walls: surface.js kind 'world' (detail array, three projections) with the sun
// shadow map of shadows.js. See zone_surface.gdshaderinc.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_WORLD
#define INK_DETAIL 2
#include "res://shaders/world/zone_surface.gdshaderinc"
