# Reference library notes (area: reference)

## Where things are
- Images: /home/user/inkshot/reference/shots/<category>/*.jpg   (categories: viewmodel enemies hud fieldkit vfx maps)
  1280x720 JPEG q90 from the CURRENT Inkbolt build; strips / crops / sheets are marked in the manifest (kind, cropPx).
- Per-image reproduction data: /home/user/inkshot/reference/shots/manifest.json  (read "conventions" first)
- How to regenerate: /home/user/inkshot/reference/shots/README.md
- Capture scripts: /home/user/inkshot/tools/ref/{viewmodel,enemies,hud,fieldkit,vfx,maps}.js + lib.js + build_library.py
- Real item pictures straight from the game (transparent PNG, one per gun x rarity tier, melee, gear):
  /home/user/inkshot/reference/shots/fieldkit/thumbs/*.png  (index.json lists kind + id). These are what the Tab menu shows.

## Compare tool
    python3 /home/user/inkshot/tools/sbs.py <inkbolt img> <godot img> <out.jpg> [--title "..."] [--crop x,y,w,h] [--diff]
    python3 /home/user/inkshot/tools/sbs.py --grid <out.jpg> a_inkbolt a_godot b_inkbolt b_godot ... [--titles "row1|row2"]
Left = INKBOLT, right = INKSHOT, same height, width <= 1800 px. --crop = fractions 0..1 (x,y top-left), both sides.
--diff adds an abs-difference x4 panel (only meaningful when the camera is the same).

## One more reference shot, quickly  (each launch: 15-60 s boot, then about 10 s per shot on this box)
    cd /home/user/inkshot/tools/ref ; OUT=<scratchpad>/x
    SHOTS=hornet:Reload:0.4,twintap:Idle:0:ads,brick:Idle:0::purple node viewmodel.js $OUT   # weapon:clip:time[:sprint|slide|ads][:tier]
    FIRE=brick,longtom node viewmodel.js $OUT          # live firing frame
    STRIPS=buzz-reload,needle-fire SET=none node viewmodel.js $OUT   # kinds: fire reload swap sprint strike throw ads
    TYPES=hawk,jet ONLY=strips SECONDS=14 node enemies.js $OUT ;  TYPES=gunner ONLY=portraits node enemies.js $OUT
    ONLY=dmgnums node hud.js $OUT ; ONLY=skills,character node fieldkit.js $OUT ; ONLY=blast,rocket node vfx.js $OUT
    node maps.js $OUT castle metro                     # any plan id; SPOTS=file.json for hand-placed cameras
A new script is about 15 lines on lib.js (session / open / takeOverLoop / shot): see lib.js top comments.
Stepping trick: after takeOverLoop(pg), page-side __step(n) runs n frames of exactly 1/60 s and draws only the last one;
__step(n, false, true) draws none. Seed Math.random with __seed(n) (defined by each script) before live actions.

## Inkbolt runtime facts (measured in the running game at 1280x720, tier high)
Camera
- three.js r128. World camera: PerspectiveCamera, rotation order YXZ, near 0.1, far 420 (theme env.far overrides: mountains 560).
- FOV setting is HORIZONTAL 100 deg; camera.fov (VERTICAL) = 2*atan(tan(50deg)/aspect) = 67.673 deg at 16:9.
  Aiming multiplies it (fovMul = 1 + (aimZoom-1)*aim; aimZoom 0.85 default, scoped guns 1/scopeZoom); sprint +5 %, slide +10 %.
- Axes: right-handed, +Y up, camera looks down -Z. yaw = rotation.y: 0 looks at -Z, positive turns LEFT;
  forward = (-sin yaw, 0, -cos yaw). pitch = rotation.x, positive up. Same as Godot: numbers carry over unchanged.
- Metres. Eye 1.55 m above the feet. Zone cells are 1 m; zone origin (ox, oz) = its north-west corner.
- Player start on mountains: (0.5, 0, -6.5), yaw 0.
Viewmodel
- Second scene + camera drawn after a depth clear: VERTICAL fov 58 deg (landscape), near 0.01, far 10, at the origin.
- Root (arms rig + gun) scale 0.85; hip position (0.19 + hipX, -0.13 + hipY, -0.5 + hipZ), yaw 0.06 rad (hip only).
  Launchers: hipX 0.035, hipY -0.03, hipZ -0.16. All motion constants: src/game/weapons.js VM_TUNE / VM_CLASS.
- Viewmodel sun direction (0.3, 0.9, 0.5); world sun default (0.42, 0.82, 0.38), per theme env.sun.
- The muzzle flash is three flat unlit meshes on the gun's MUZZLE socket (6-point star: ink rim r 0.12/0.058, amber
  0.095/0.04, paper core 5-point 0.05/0.028; two side petals; a forward cone), random roll each frame, scale per class
  (pistol 0.95, smg 1.0, rifle 1.2, sniper 1.55, shotgun 1.7, rocket 1.4, handcannon 1.45) x (0.85..1.25), shown while
  flashT > 0 (0.055 s per shot; second frame 0.62 size, no cone), never when aimed. A flash light also lights the gun.
- Outline: inverted-hull ink shell; viewmodel width uniforms outlineUniforms(0.0035, 2.2), world (0.012, 3.2); the
  tactical look sets ink colour #0C0B10, 1.5 px world / 1.3 px viewmodel, fading out between 45 and 110 m.
Colour / tone (important for matching pixels)
- renderer.outputEncoding = LinearEncoding, toneMapping = NoToneMapping: three.js does NO conversion at the end.
- The tactical-look surface shader does its own: albedo -> pow(2.2) -> light maths in linear -> pow(1/2.2) -> display
  values with headroom into a half-float target (surface.js). Godot's normal sRGB-albedo / linear-light / sRGB-out path
  is the equivalent; unlit HUD-style colours (flash, tracers, words) are raw display values.
- Post composite (post.js), applied IN DISPLAY SPACE in this order: x exposure; + bloom (bright pass above 1.0, soft knee
  0.35, 5-level dual filter) x amount; saturation mix on Rec.709 luma; split tone x mix(lo, hi, smoothstep(0.05, 0.85, luma));
  contrast = mix(c, smoothstep-curve(c), con); shoulder c/(1+max(c-0.82,0)*0.9); vignette 1 - vig*smoothstep(0.28, 0.95, 2*r^2);
  grain +-(0.5)*grain*mix(1, 0.45, luma); 1/255 triangular dither. HUD bars + comic words are drawn AFTER it (no grade).
- Values per map (also in every maps/ manifest entry under mapInfo.post / look / lookUniforms / env):
    mountains    expo 1.00 bloom 0.5 sat 1.00 con 0.18 vig 0.35 grain 0.028 lo (0.97,1,1.04) hi (1.03,1,0.96)  sunI 0.85 ambI 0.38
                 sky #7FBDEE -> #D5E3F0, fog #D5E3F0 haze length 170 m (far 420), sun dir (0.5, 0.8, 0.35)
    greybox      expo 1.00 bloom 0.5 sat 0.98 con 0.20 vig 0.35 grain 0.028 lo (0.95,1,1.07) hi (1.03,1,0.97)  sunI 1.5  ambI 0.42
                 sky #8ED2FF -> #FFF1D6, fog #FFF0DC haze 260 m, sun dir (0.42, 0.82, 0.38)
    roboticslab  expo 1.14 bloom 0.5 sat 1.04 con 0.30 vig 0.28 grain 0.028 lo (0.98,1,1.03) hi (1.02,1,0.98)  sunI 1.45 ambI 0.66
                 sky #7FB2DE -> #E4EEF2, fog #E6EDF0 haze 150 m, sun (0.32, 0.86, 0.4) colour #FFF6E8
  ambient sky (0.55, 0.66, 0.85), ambient ground (0.30-0.34, 0.30-0.34, 0.24-0.27), albedo gain 0.9, albedo sat 0.96.
Game data seen while shooting
- Default plan of a new game: IB.CAMPAIGN[0] = 'mountains' ("Pine Ridge", level 1, 3 zones: mountains_1/2/3).
  'greybox' is the plan named "Toy Town" (theme toytown, 2 zones). 'roboticslab' = map 67, 2 zones.
- Enemy types in the runtime: crawler gunner bomber drone soldier mech grenadier rocketeer blader hawk jet (11). The other
  rows in enemies.json (tosser, shieldbot, bruiser, binhive, bosses) are not spawned by the current build.
- Weapons: 17 modelled guns + 4 melee. cancannon and popflash have no model and no viewmodel. frag = the can thrown by the
  support hand over the gun in hand (<GUN>_Throw clip, can shown 16%..52%).
- AI state names (strip labels): alert -> chase|keep|stalk (home) -> windup[:act] -> attack[:act] -> recover[:act]; acts:
  fire, gl, rl, nade, melee, dash, spin, gun, rise, volley. Windup tell = body flashes paper white twice.
- Loot: gear drops are a pod + rarity beam, picked up by walking over (radius 1.25 m, arm time 0.6 s) -> toast card top
  right; looking at one within 6 m shows its big item card. Gun drops lie in a taller beam of the tier colour
  (gray #C9C6BE, green #6BE05A, blue #4A9BFF, purple #B77BFF, orange #FF9A2E) and need E ("TAKE <name>").
- dev.html without ?autotest=1 loads devmax.js: a maxed dev save (player level 50) and a level picker on the title
  screen. That is NOT the shipped first run; fieldkit/title-first-run.jpg blocks it, title-dev-build.jpg shows it.

## STATUS: all six categories captured (final build 17:55)
211 manifest entries, 44.96 MB on disk: viewmodel 79, enemies 47, hud 14, fieldkit 26 (+102 item PNGs in fieldkit/thumbs),
vfx 30, maps 15. `python3 tools/ref/build_library.py <raw>` is additive: shoot one more image into a scratch folder, run it,
and the image + its manifest entry are added without touching the rest. tools/ref/exclude.txt lists raw frames left out.

File names that changed after the 16:45 checkpoint commit (nobody referenced them when checked):
- enemies/<type>-close-front|close-34|close-back.jpg were replaced by ONE image per type: enemies/<type>-turnaround.jpg
  (the same three 2.8 m views, cropped to the enemy and joined). The jet trooper was re-shot (it was cut off at the top).
- viewmodel/strip-rivet-fire.jpg and strip-rivet-reload.jpg were re-shot (a leftover rocket blast was in the background).
Everything else published earlier is unchanged (all 79 viewmodel names the weapons tests index are still there).

## What to compare against, per area
- weapons / viewmodel: viewmodel/<id>-idle.jpg (manifest.weaponHipIdle), -sprint25-sprint, -reload53, -idle-ads,
  -slide30-slide, -fire (pip buzz rivet scrapper needle hothead), rivet-idle-<tier>, strip-*.jpg for motion.
  Every entry: camera (world), viewmodel.vmRoot pos/rot/scale in the 58 deg viewmodel camera, clip name + time.
- enemies: <type>-front / -34 (6 m, true in-game size), <type>-turnaround (model detail), <type>-strip (motion; the manifest
  entry has the AI timeline and per-frame robot values), lineup.jpg (relative sizes).
- hud: hud-clean (start of level), hud-fight (+ -settled), hud-hurt, hud-enemy-bars (+ -crop), hud-damage-numbers (+ -crop,
  -late), loot-drop-world, loot-pickup-card (+ -crop), weapon-drops-tiers, hud-sniper-scope.
- fieldkit: inventory / skills / skills-spent / character (1280x720) and inventory / skills-spent / character /
  item-card-gun at 1920x1080 (full panels, nothing scrolled), item-card-*, thumbs-*.jpg sheets, thumbs/*.png (the real
  pictures: use them or reproduce IB.Thumbs exactly: orthographic side view, toon + ink shell, 420x210), pause, settings,
  results, fail, loader (+ loader-2), title-first-run, title-continue, level-intro.
- vfx: muzzle-smg-f1/f9, muzzle-shotgun-f1, tracer-rifle-f6, impact-robot-f5, impact-world-f8, death-*, explosion-f5/f9/f16,
  grenade-air, grenade-blast-f8, rocket-launch-f1, rocket-f6, rocket-blast-f9, status-shock-acid,
  skill-chain-lightning-f2, skill-undercover-cloak (+ -hud), and the *-strip.jpg sequences (far effects cropped).
- maps: <plan>-z0-long / z0-back / z0-open / z1-long (clean) and <plan>-all-on, plan = mountains | greybox | roboticslab.
  mapInfo in each entry: zones (origin, size, entry), spawn, env (sky, fog, sun), look, post and look uniforms.

## Known gaps (also in README "What the manifest does not hide")
- No viewmodel exists in Inkbolt for cancannon and popflash; frag is the thrown can only.
- The frag can lying on the ground (fuse light + red ring) is not in the library (it landed behind cover in the staged throw).
- Enemy fire seen from the player's eye (bolts flying at the camera) is not in vfx/ (the first attempt was too far away and
  was left out); the enemy strips show muzzle flashes and projectiles from a side camera.
- Bosses and the enemy rows that the runtime never spawns (tosser, shieldbot, bruiser, binhive) are not shot.
- Only three maps are shot. `node tools/ref/maps.js <out> <plan>` adds any other plan in about 4 minutes.
- hawk-front / hawk-34 at 6 m: the flat wing is nearly edge-on and hard to see; use hawk-turnaround and hawk-strip.
- All shots are from software GL at tier 'high'. Timing-driven CSS animations in HUD shots were paused at a fixed time.
- level-intro.jpg: the banner element got a z-index only so headless Chromium would repaint it; stacking is unchanged.
