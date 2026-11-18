# Inkshot

A fast co-op comic-ink shooter, built in Godot 4.

| Folder | What it holds |
|---|---|
| `game/` | The Godot project. Open `game/project.godot` in Godot 4.4+. |
| `game/assets/models/` | Enemy, trooper, weapon, gear and prop models (GLB) carried over from Inkbolt. |
| `game/assets/palettes/`, `game/assets/fonts/` | Ink palettes and HUD fonts (OFL licences included). |
| `blender/` | The Blender scripts that build every model. Run headless: `blender -b --python blender/build_assets.py`. |
| `reference/inkbolt-js/` | The old game's data and logic (weapons, loot, enemies, skills, HUD). Read-only reference for porting numbers and rules; not shipped. |
| `docs/` | Design doc (`DESIGN.md`), art rules and the old briefs. |

Start with `docs/DESIGN.md`.
