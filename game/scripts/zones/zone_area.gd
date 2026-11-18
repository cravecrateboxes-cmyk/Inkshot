class_name ZoneArea
extends RefCounted
## One zone of a built level (the `zone` object of zones.js buildLevel). Positions are world metres; a zone's cell
## (c, r) of its ASCII map covers x in [ox + c, ox + c + 1], z in [oz + r, oz + r + 1]; row 0 is the north (-Z) edge,
## where the exit gate stands; the entry (the player's 'P' cell, the entry gate) is at the south (+Z) edge.

var idx := 0
var ox := 0.0
var oz := 0.0
var w := 0
var h := 0
var map := ""                      # zone map id (zones.json)
var rows := PackedStringArray()    # the floor plan
var layers: Array = []             # [{ y, rows: [...], data: bool }] "@layer <y>" grids
var plan := {}                     # the zone's plan entry: { map, waves: [[[robot, count], ...], ...], floor?, ceiling?, ... }
var entry := Vector2.ZERO          # (x, z) where the player enters / restarts
var spawns: Array = []             # [{ x, y, z, can: { piv: Node3D, yaw, a, v, hold } }] spawn cans
var pickups: Array = []            # [{ kind: "ammo" | "health", x, y, z }]
var mounts: Array = []             # [{ x, y, z, yaw, kind, piece, fill, opt, lock (door index or -1) }]
var doors: Array = []              # breakable doors (ZoneDoors records)
var elevators: Array = []          # indices into ZoneWorld.elevators
var lines: Array = []              # moving lines (ZoneLines records)
var line_meshes: Array = []
var wall_mods: Array = []          # [{ name, c, r, yaw, face }] wall modules (for the look's wall decals, dress.js)
var entry_gate := {}               # {} when the zone has none (zone 0)
var exit_gate := {}
var group: Node3D                  # everything drawn for this zone
var ground: MeshInstance3D         # the code-built floor / terrain mesh
var meshes: Array = []             # merged kit meshes (MeshInstance3D), one per family and ground tile
var nav: ZoneNav
var has_terrain := false
var has_sunk := false
var tris := 0
var raw := {}                      # the zone's full record from the level file (anything not broken out above)

## game state the game loop keeps per zone (game.js resetLevelState): "idle" | "active" | "cleared"
var state := "idle"


func at(c: int, r: int, out_ch := "#") -> String:
	if r < 0 or r >= rows.size() or c < 0 or c >= w:
		return out_ch
	return rows[r][c]


func contains(x: float, z: float) -> bool:
	return x > ox and x < ox + w and z > oz and z < oz + h
