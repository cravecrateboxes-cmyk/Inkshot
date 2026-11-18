// Robots, troopers, drops, pickups standing in a level: surface.js kind 'actor' (cool rim, per-instance flash / tint)
// with the sun shadow map of shadows.js (Inkbolt: shadows.js markActors sets receiveShadow on every 'actor' mesh).
// ZoneLook.with_shadow(material) moves an InkLook actor material onto this shader. See zone_surface.gdshaderinc.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_ACTOR
#include "res://shaders/world/zone_surface.gdshaderinc"
