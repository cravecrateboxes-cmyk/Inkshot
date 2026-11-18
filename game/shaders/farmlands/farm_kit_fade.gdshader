// Small kit pieces scattered over the open map (grass, flowers, stones, clutter): the kit surface model with the sun
// shadow, thinning out by ordered dither before their draw range ends (FARM_FADE in farm_surface.gdshaderinc), so
// they do not pop.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_WORLD
#define INK_DETAIL 1
#define FARM_FADE
#include "res://shaders/farmlands/farm_surface.gdshaderinc"
