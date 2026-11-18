// Farmlands stream: surface.js 'world' with class 14 (water: dark body, sky reflection, Fresnel) on the vertex
// colour, a slow drift of the detail normal (FARM_WATER in farm_surface.gdshaderinc).
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_WORLD
#define INK_DETAIL 2
#define FARM_WATER
#include "res://shaders/farmlands/farm_surface.gdshaderinc"
