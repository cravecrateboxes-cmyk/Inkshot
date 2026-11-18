# UI port notes (area: ui)

Port of Inkbolt's UI (src/ui/hud.js, loothud.js incl. the sniper scope, skillhud.js cloak readout, tabmenu.js, gear.js,
menus.js, loader.js, thumbs.js, and hud.css / hudf.css / fieldkit.css / ui.css / loader.css) to Godot 4.4.1.

## How it works (read this first)
Inkbolt's UI is HTML + CSS. Re-drawing it by hand in Godot is what produced the rejected first pass. This port does not
re-draw anything: it **captures Inkbolt's own DOM from the running page** and paints it.
- `tools/scratch/ui/dom_dump2.js`, `dom_hud.js`, `dom_variants.js`, `dom_menus.js` (Playwright on Inkbolt's dev.html) walk
  every element of the page in a given UI state and write its layout box (all transforms off), its transform matrix and
  origin, its computed style (60 properties), its text line boxes, its ::before / ::after boxes, inline SVG with the
  computed paint inlined, data-* attributes (data-act, data-gact, data-thumb ...). One JSON per state.
- `tools/scratch/ui/build_layouts.sh <dump root>` slims them into `game/assets/ui/layout/*.json` (via
  `game/scripts/bench/ui_layout_build.py`; files named `<screen>@<state>.json` fold into `<screen>.json` as "variants").
- `game/scripts/ui/ink_css.gd` (InkCss) paints one CSS box the way Chromium does: backgrounds (colours, linear / radial /
  repeating gradients, the grunge image), borders, radii, clip-path polygons / inset, box-shadows (outer, inset, spread,
  blur), outlines, text with letter-spacing / text-transform / text-shadow / -webkit-text-stroke, the four fonts
  (Archivo variable, Barlow Condensed, Rajdhani, Ranchers, Share Tech Mono from Inkbolt's vendor/fonts), SVG via ThorVG,
  CSS filters (drop-shadow, grayscale, brightness ...), the #fkInk wobble filter.
- `ink_dom.gd` (InkDom) paints an element list in CSS paint order (z-index groups, pseudo elements); elements with a 3D
  transform (the tilted field-kit panels and HUD corners) are painted flat into a SubViewport and mapped with their
  CSS projective matrix (shaders/ui/homography.gdshader); scroll panes become clipping Controls.
- `ink_screen.gd` (InkScreen) is one full-window layer: CSS px -> window (InkCss.dpr = window px per CSS px), captured
  variants (`state(name)`), text rewrite keeping the captured anchoring (`set_text`, with re-wrapping of paragraphs),
  and the template tools the screens are built with: `lib(layout)`, `q / qa` selectors (#id, .cls, tag.cls), `graft`
  (copy any element subtree of any capture into the screen), `shift_tree`, `set_width`, `reflow_row` (flex rows after
  a text change), `adopt_styles` (a CSS state class from another capture), `commit`.
- Every screen script is the port of one JS file: it decides **which captured variant** shows (the CSS state classes of
  the JS: `.low`, `.reloading`, `t-epic`, `.sel`, `st-part` ...) and **writes the values exactly where the JS writes
  them** (texts, bar widths, clip-path of the mag strip, icons, thumbnails). Painting only happens on change.

## Files (all owned by ui)
| File | Class | Port of |
|---|---|---|
| scripts/ui/hud.gd | InkHud | hud.js + loothud.js + skillhud.js readout (radar canvas and damage arcs drawn in code from the JS) |
| scripts/ui/field_kit.gd | FieldKit | tabmenu.js + gear.js |
| scripts/ui/menus.gd | InkMenus | menus.js (title, settings, pause, results, fail, level intro) |
| scripts/ui/loader.gd | InkLoader | loader.js + loader.css (3D gear scene with its toon-metal shader, edges, halos) |
| scripts/ui/thumbs.gd | InkThumbs | thumbs.js (item pictures from the real models through InkLook) |
| scripts/ui/game_ui.gd | InkGameUI | game.js glue: creates all of the above, pause / resume / menu signals |
| scripts/ui/ink_css.gd, ink_dom.gd, ink_screen.gd | InkCss, InkDom, InkScreen | the CSS painter |
| scripts/ui/item_card.gd, ink_ui.gd | InkCard, InkUI | first pass, kept only because loot/loot_manager.gd calls InkUI.rarity_color / tier_color / tier_name and InkCard.item_card; not drawn anywhere any more |
| scripts/bench/ui_bench.gd, scenes/bench/ui_bench.tscn | | bench (below) |
| assets/ui/layout/*.json, assets/ui/img_*.png | | the captures, the grunge texture |

## Integration API (for the level)
```
var ui := InkGameUI.new(); add_child(ui); ui.setup(profile, player)    # profile: InkProfile
ui.intro({level, name, zones, line})                                   # level banner
# every frame (game.js does the same calls in the same order):
ui.hud.health(hp, max_hp)
ui.hud.weapon({id, name, cls, level, mag, magSize, reserve, reloading, reloadFrac})   # from weapon_system.ws:
#   w = ws.guns[ws.cur]; mag = w.mag; reserve = InkWeapons.get_reserve(ws, w) (INF = infinite); reloading = ws.state == 'reload';
#   reloadFrac = ws.t / ws.reloadT; magSize = InkWeapons.mag_size(ws, def)
ui.hud.stamina(stamina / stamina_max, sliding)
ui.hud.slots([{slot, cls, name, on}])        ui.hud.kit(melee_name_or_null, grenades_or_-1)
ui.hud.score(zone, zones, time, robots_left) ui.hud.pips(zones, zone_index, cleared)   ui.hud.gems(profile.gems())
ui.hud.crosshair(spread_deg, camera_vfov_deg, sprinting)
ui.hud.radar({px, pz, yaw, range: 30, robots: [{x, z, alert}], gates: [{x, z, open}], pickups: [{x, z, kind, color}], exit})  # every 0.1 s
ui.hud.scope(ws.scopeK)                      # the sniper scope overlay, 0..1 (weapons publish ws["scopeK"])
ui.hud.shield(st)                            # {cur, max, charging, rarity, perk: {id}, nova, boostT} or null; InkGear.hud = ui.hud does this
# events:
ui.hud.hit("hit" | "core" | "kill")          ui.hud.arc(angle_rad_right_positive)       ui.hud.damage_flash(0..1)
ui.hud.feed(cls, robot_name, gems)            ui.hud.toast(text, secs, lane)   # lanes: "banner" (default), "tick[:hp|ammo|gear]", "call", "note"
ui.hud.level(lv, points, InkSkills.xp_progress(xp), xp_gained)
ui.hud.loot(item, note)                       ui.hud.pickup(name, cls, slot)   ui.hud.use({key, text, sub, color}) / use(null)
ui.hud.elim(true, name, count, retries)       ui.hud.dim(0..1)                 ui.hud.cloak(state, k, text)
WeaponsEnv.hud = ui.hud ; InkGear.hud = ui.hud   # the weapons area already calls hit / toast / shield / scope / tick on these
# end of level:
ui.results({time, kills, corePct, deaths, gemsRobots, gemsClear, gemsNoDeath, gemsTotal, xp, levelUp, playerLevel, pointsUp})
ui.fail()
ui.loader.show_loader({level, name, line}); ui.loader.progress(f); ui.loader.hide_loader(320, callback)
```
Signals on InkGameUI: `paused`, `resumed`, `restart_requested`, `quit_requested`, `next_requested` (results Continue),
`replay_requested`, `retry_requested`, `setting_changed(key, value)`. FieldKit: `opened`, `closed`, `changed` (gear or
skills changed: re-apply the profile to the player). InkMenus: `act(name)` for every button.
Input actions used (registered by core/boot.gd): `pause` (Esc), `field_kit` (Tab); inside the menus the keys Inkbolt
uses (arrows, Enter, Q / E, Esc) are read directly.
Damage numbers are the fx area's (scripts/fx/dmgnum.gd, DmgNum); enemy health bars are the enemies area's (hpbars.gd).
The HUD layer is 40, field kit 60, menus 70, loader 90.

## Bench
`tools/gd.sh shot res://scenes/bench/ui_bench.tscn -- --out=<dir> [--only=thumbs] [--hud=a,b] [--kit=a,b] [--menus=a,b] [--dom=a,b]`
- `--only=thumbs`: every gun x tier, melee, gear picture -> <dir>/thumbs/*.png + index.json (names as reference/shots/fieldkit/thumbs).
- `--hud=`: hud-fight, hud-fight-hit, hud-hurt, hud-v-<variant> (every state dom_variants.js captured), driven through the
  InkHud API with the values the Inkbolt capture used.
- `--kit=`: inventory, card-gun-slot0, card-gun-backpack, card-empty-chip, card-<rarity>-<type>, skills, skills-spent, character
  with the capture's own profile (scripts/bench/data/ui_save.json = Inkbolt's save in the capture).
- `--menus=`: pause, settings, results, fail, title-continue, title-first-run, level-intro, loader.
- `--dom=`: paint a capture as it is (painter check).
Compare: `python3 game/scripts/bench/ui_proof.py <inkbolt pngs> <godot pngs> <out> name ...` (flat #5A7896 backdrop,
pixel difference) and `tools/sbs.py` against reference/shots; thumbs: `ui_thumb_proof.py`.

## Results
(filled in below)

## Inkshot deviations on purpose
- Logo reads INKSHOT (Inkbolt: INKB + bolt + LT); tagline and fail text without trash-bot wording (owner rule: no junk
  theming); the rank title is InkSkills.rank_title (Inkbolt hardcodes "Scrapper").

## Known gaps
(filled in below)
