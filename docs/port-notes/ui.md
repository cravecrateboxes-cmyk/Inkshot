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

## How the captures were made (to re-make them)
`tools/scratch/ui/` (Playwright on /home/user/inkbolt_/Source/dev.html, outputs into a scratch folder):
- `dom_dump2.js <out>`: HUD states, loot drop / pickup card, gun peek, the field kit (inventory, every card kind, skills,
  skills-spent, character), pause, settings, results, fail, level intro, loader, title (continue / first run).
  `W=1920 H=1080 ONLY=kit` for the tall field kit.
- `dom_hud.js <out>`: HUD composites, loot cards per rarity, peek cards, scope.
- `dom_variants.js <out>` (`PNG=1` adds flat-backdrop screenshots): one JSON per HUD CSS state (60 states, see V in the
  script) -> layouts `hud-v-<state>`; also `v-loot-items.json` (the items of the loot cards, used by the bench).
- `dom_menus.js <out>`: keyboard focus variants (`<screen>@f<i>`) of pause, every settings category, results, fail.
- `build_layouts.sh <root>`: dumps -> game/assets/ui/layout (+ 1080/), prunes what no screen loads.
- `ui_layout_build.py` also repairs boxes captured under a running CSS transition (`unstick`: the skill-tree nodes keep
  their transform while the capture switches transforms off; their boxes are mapped back through it).
- The capture's own save (profile) is `game/scripts/bench/data/ui_save*.json`; the bench rebuilds an InkProfile from it,
  so the Godot screens are driven by the same data as the captured ones.

## Results (flat #5A7896 backdrop, both sides; Inkbolt capture left, Godot right; pixel statistics from ui_proof.py)
| screen (1280 x 720) | px > 8/255 | px > 32/255 | mean |
|---|---|---|---|
| hud-fight | 2.75% | 1.76% | 1.27 |
| hud-fight-hit | 3.14% | 2.07% | 1.75 |
| hud-hurt | 3.30% | 2.09% | 1.64 |
| peek-gun | 5.88% | 2.24% | 2.07 |
| peek-item | 5.32% | 2.01% | 1.93 |
| inventory | 25.71% | 8.44% | 8.94 |
| card-gun-slot0 | 39.69% | 17.04% | 15.83 |
| card-gun-backpack | 27.85% | 9.92% | 10.02 |
| card-empty-chip | 27.25% | 9.99% | 9.00 |
| card-epic-mag | 32.29% | 14.35% | 14.17 |
| card-legendary-vest | 31.91% | 15.46% | 15.21 |
| card-rare-shield | 32.13% | 15.49% | 14.82 |
| card-legendary-scope | 31.56% | 13.81% | 13.52 |
| skills | 18.72% | 6.59% | 6.84 |
| skills-spent | 20.68% | 7.38% | 7.24 |
| character | 18.80% | 6.84% | 7.31 |
| pause | 12.34% | 6.04% | 6.33 |
| settings | 17.41% | 4.70% | 6.60 |
| results | 19.36% | 6.92% | 7.94 |
| fail | 10.26% | 4.22% | 4.07 |
| title-continue | 9.09% | 5.38% | 5.75 |
| level-intro | 7.85% | 6.89% | 5.60 |
| loader | 10.09% | 7.28% | 6.32 |
| field kit at 1920 x 1080: inventory / gun card / epic mag card / skills / character | 22.7 / 33.7 / 26.4 / 12.1 / 10.2 % | 5.9 / 11.7 / 9.4 / 3.6 / 3.1 % | 7.4 / 12.3 / 10.4 / 4.4 / 4.2 |
| 60 HUD states (hud-v-*: shield tiers, health, stamina, weapon / prompt states, xp, hit markers, toasts, ticker, calls, notice, pickup, use, kit, elim, cloak, scope, hurt, dim, slots, 11 loot cards) | each < 5 % | each < 1.8 % | average 0.92 |


Thumbnails (InkThumbs, the real models through InkLook, thumbs.js pipeline) against Inkbolt's own exported pictures
(reference/shots/fieldkit/thumbs, 102 pictures): 102 of 102 drawn; mean colour difference 0.69/255 (worst 5.9, triplet@orange), silhouette pixels differing 0.37 % on average; 95 identical in size, longtom 1 px wider, epic / legendary shield cells 1-3 px smaller.

What the pixel numbers mean: almost all remaining difference on the field-kit screens is the #fkInk wobble filter on the
frames (an SVG turbulence displacement the painter reproduces with its own noise, so edges sit 1-2 px apart), JPEG-level
text anti-aliasing, and the radar contents (the Inkbolt captures show live robots / pickups, the bench feeds none).
Every screen was opened and looked at side by side; the deviations still visible are listed under Known gaps.

## Inkshot deviations on purpose
- Logo reads INKSHOT (Inkbolt: INKB + bolt + LT); tagline, tips and fail text without trash-bot wording (owner rule: no
  junk theming); the player name on the field kit and over the HUD bars is FieldKit.PLAYER_NAME = "Ranger" (Inkbolt
  hardcodes "Scrapper").

## Known gaps (honest list)
1. State coverage. Every visual state is a captured variant; states that were not captured fall back to the nearest one:
   shield bar charging / empty only in the Common tint; weapon slot 3 locked tile, an empty weapon slot, empty worn
   shield / vest tiles, the "bag not full" colour and empty backpack categories (Inkbolt's "inv-none" line) are not
   captured (texts are rewritten, styles stay those of the captured state). Settings rows are captured per category,
   but a row whose control type differs from the capture is not re-laid out.
2. Skill tree: node states, rank badges, the detail card (lines, rank chips, buy label), plate, active list and totals
   are bound to the profile; the ink branch colours (own / lit / off) and the lock badges between rows stay as captured
   in the nearest capture (skills or skills-spent). Keyboard navigation of the tree is not ported (mouse only).
3. Field kit actions use InkProfile (equip_gun, fit, wear, unfit, scrap, buy_skill, respec); "drop" (to the floor) only
   plays the sound: the world drop belongs to the loot / level code (request below).
4. Mouse hover states of tiles (gear.js :hover rings) are not captured; buttons in menus have keyboard focus states
   (captured) and the mouse moves that focus.
5. CSS features approximated by the painter: `mask-image` (radial / linear gradient masks, per-vertex grid),
   `border-image` on the overlay holo panels (re-applied from fieldkit.css because the capture did not record it), SVG
   `<pattern>` / `<mask>` (the scope's dot screen is missing: ThorVG does not draw them), the drop-shadow filter of the
   menu panels (slightly larger than Chromium's), the #fkInk turbulence wobble (own noise).
6. Loader: the gear is extruded without three.js's bevel, so the rounded edge glints of the bevel are missing; the hub
   boss reads as a hexagon where Inkbolt's looks round. Shading, rim colours, edges, halos, motion and caption are ported.
7. Resolutions: the field kit has both Inkbolt layouts (1280 x 720 and 1920 x 1080, picked by window height >= 900);
   HUD, menus, loader use the 720 captures scaled to the window (Inkbolt's HUD scales the same way, --hs; its menus
   at 1080 keep CSS px sizes, so on a 1080 window Godot's menus are 1.5x Inkbolt's size). Non-16:9 windows keep the
   1280-wide layout anchored left (right-anchored HUD groups are not re-anchored).
8. Not ported: the touch controls (phone buttons), the title screen's dev level picker, the field-kit gun "roll"
   elements notes (rocket elements), the sk-tree scroll-to-selection.
9. Thumbnails: the orange (Legendary) tier pictures differ by up to 6/255 mean (its skin's animated sheen sampled at
   another time); Epic / Legendary shield cells come out 1-3 px smaller.
10. Performance: a change repaints the whole HUD document (about 110-150 boxes, cached gradients / SVG / text shaping);
    per-frame callers only cause repaints when a value changes (as hud.js). Not measured on the A18 Pro target.

## Requests to other areas
- level / integrator: create InkGameUI (above), feed it every frame like game.js does, set WeaponsEnv.hud and InkGear.hud
  to `ui.hud`, call `ui.hud.peek_track(camera, player_pos)` each frame while a peek card shows, give `ui.kit.ammo` the
  carried guns' ammo, `ui.kit.run` the run record and `ui.kit.max_hp`; handle the gear-drop action (gear.js 'drop' /
  'dropgun' put the item / gun on the floor in front of the player) by connecting `ui.kit.changed`.
- loot (loot_manager.gd): still calls the old InkUI / InkCard helpers (kept); its hud.banner / ticker / kill_feed calls
  map to the Inkbolt lanes through thin wrappers in hud.gd; switch them to hud.toast(text, secs, lane), hud.feed,
  hud.loot(item, note) when convenient.
- weapons: publish the reload / spread / scope values (ws.state, ws.t / ws.reloadT, W.spread, ws.scopeK) as the HUD
  example above reads them.

## Proof images
In the repository: docs/port-notes/proof/ui-*.jpg (thumbnail sheets, inventory 720 and 1080, skills, HUD hit, peek
card, menus next to the in-game reference shots). Every pair was rendered by `scripts/bench/ui_bench.gd` and compared
with `ui_proof.py` / `tools/sbs.py`; renders were made locally under /tmp/inkshot-render.lock (software Vulkan).

## State at hand-off
- Headless smoke test: `tools/gd.sh run -s res://../tools/scratch/ui/t_hud.gd` (HUD + menus API calls, no errors).
- scripts/loot/loot_flow_test.gd drives the field kit with the older string commands; FieldKit keeps `_click(id)` /
  `_act(what)` for it. That test could not be run: it loads scenes/levels/farmlands.tscn, and levels/farmlands.gd does
  not compile at the moment (`Identifier not found: Fx`, line 427: the old Fx placeholder; not a UI file).
- The AWS render farm was not used for this work: the session's permission system refused it; all renders were local.
