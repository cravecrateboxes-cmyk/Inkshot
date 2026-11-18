# Inkshot: Design Doc (v2)

## One sentence
A fast co-op tactical shooter in a war-comic ink style: pick operations on a war table, drop behind enemy lines, build a crazy loadout mid-mission, call in your mech, hunt the enemy commanders, and liberate the Reach one sector at a time. Solo or co-op with up to 3 players.

## Pillars
1. **Tactical brain:** you choose where to strike, gather intel and plan commander hunts.
2. **Roboquest fun:** fast movement, loud guns, and build-crafting cards inside every operation.
3. **Always progressing:** every operation, win or lose, moves a permanent bar forward.
4. **Hand-crafted open world:** big open maps with natural borders. Nothing generic.

## Story

### The Reach
A large frontier region of highlands, factory valleys, a vertical city and salt deserts. Overnight, a private military corporation, **the Directorate**, seized it.

### The Directorate's army
- **Loader robots and drones:** faceless industrial war machines. The heavy muscle.
- **Contractors:** human soldiers in sealed, face-covering tactical helmets.
- **Commanders:** five elite leaders, one per sector. These are the bosses.

### You
An operator in **Task Force INKSHOT**, a small unit dropped behind enemy lines to break the Directorate's grip one sector at a time.

### BOLT
A prototype heavy frame mech and your partner. It has no face, only a single light panel. It starts as a bare, unfinished frame; through the campaign you recover its armour, weapons and systems, and it visibly becomes a war machine. Its AI is quiet and dry, and it's learning what it was built for.

**The thread:** intel files slowly reveal that BOLT was built *by* the Directorate, and its missing parts are scattered across their sectors. Why it was abandoned, and what it was meant to become, carries the story to the final sector.

### Presentation
The comic ink look is the art style. Briefings are drawn as war-comic pages, explosions get lettering, and the whole game reads like a classic war comic. The plot is a grounded military campaign.

## The War Table (meta layer, at the base)
1. **Pick an operation** on the map of the Reach. Each shows its objective, resistance level and rewards.
2. **Gather intel** in operations (data drives, radio intercepts, captured officers). Intel reveals commander locations, commander weaknesses (armour type, weak phase, bodyguards), shortcuts and supply caches.
3. **Liberate sectors.** Won operations turn areas from Directorate grey to your colours for good, and freed areas become **outposts**: new drop points, starting gear or vendors.
4. **Counterattacks.** Every few operations, the Directorate hits a freed area. Defend it or lose its bonus.
5. **HVT strikes.** With enough intel on a commander, the boss mission unlocks, played on your terms.

## An operation (the Roboquest layer)
1. **Insertion:** jump from the dropship into the sector map.
2. **Route:** 3–4 areas of the sector, with the route, entry point, objectives, enemy mix and time of day varied every time.
3. **Objectives,** varied so it never becomes "kill everything" again: sabotage artillery, hack and hold an uplink, rescue an operator, destroy a convoy, steal intel and escape.
4. **Requisition cards:** after each objective, pick 1 of 3 field mods; they stack into a build.
5. **Call-ins,** charged by fighting: supply drop, airstrike, and **BOLT** (pilot it for about 25 seconds).
6. **Extraction:** reach evac and survive the final push, or push deeper for better loot.
7. **Loot** throughout: guns, gear and gems in rarity tiers (carried over from Inkbolt), with legendaries.

One operation takes 20–30 minutes.

## Progression
| Layer | Persists | What |
|---|---|---|
| Operation | No | Cards, found guns, call-ins |
| Operator Level 1–50 | Yes | XP every operation; skill points, perk slots |
| Armory | Yes | Keep 1 found gun per successful extraction |
| BOLT | Yes | Armour, weapons, systems; from a bare frame to a war machine |
| War Table | Yes | Freed areas, outposts, intel, commanders defeated |
| Endgame | Ongoing | Threat Levels 1–20, Daily Op (same seed for everyone, leaderboard), legendary hunting |

## Campaign: five sectors
| # | Sector | Terrain and twist | Commander |
|---|---|---|---|
| 1 | **The Highlands** | Open hills and farmland; sniper towers, a fog-bound valley | **The Warden**, a heavy armoured brute |
| 2 | **Foundry Valley** | A huge industrial valley; rail lines, cranes, molten metal | **The Foreman**, a giant loader rig |
| 3 | **Skyline** | A vertical city; rooftops, wall-runs, grapples | **The Marksman**, a long-range hunter |
| 4 | **The Salt Flats** | A vast desert; sandstorms cut visibility and shift cover | **The Storm**, a jet-squad leader |
| 5 | **Directorate Command** | The fortress mountain; the final assault | **The Director** |

## Maps
- **5 large open sector maps,** each a continuous piece of land roughly 600–800 m across, with about **8 areas** each (around 40 areas in total).
- **5 commander arenas** and the **home base**.
- Operations reuse each sector map with different routes, objectives, enemies and time of day; counterattacks reuse freed areas, fortified by the player's side.

## Playtime
| | Estimate |
|---|---|
| One operation | 20–30 min |
| Per sector (about 7–9 operations, including failures, intel runs and counterattacks) | 3–4 h |
| Story campaign (5 sectors) | 15–20 h |
| Full clear (all intel, all BOLT parts, LV 50) | 35–50 h |
| Endgame | 100+ h for dedicated players |

**Early Access** launches with 3 sectors (about 9–12 h of story). Sectors 4 and 5 arrive as updates.

## Movement
Wall-run, slide, slide-hop, double jump, mantle and grapple. Every space is built for these moves.

## Level design rules (non-negotiable)
1. **Open and spacious.** Big outdoor or large-scale spaces with sight lines to distant landmarks. No small sealed boxes.
2. **No fake borders.** The world never visibly ends. Edges are mountains, sea, cliffs and drops. No invisible walls in plain sight, no flat ground planes that stop, no fences around nothing.
3. **Real distance.** Every area has a far horizon, and the commander's stronghold is visible from the sector.
4. **Greybox first.** Every area is built from plain blocks and must be fun to move and fight in before any art is added.
5. **Movement everywhere.** Wall-run surfaces, grapple points, slide slopes, high and low ground, and at least 3 routes through every area.
6. **Hand-crafted.** Every area is designed by hand; only routes, objectives, enemy mix and time of day vary.
7. **One art bible.** Fixed palette per sector, fixed ink line weights, consistent silhouettes. Nothing generic, nothing off-style.

## Character rules
- No dog-like or four-legged robots.
- Robots have no facial features.
- Human soldiers wear face-covering tactical helmets.

## Tech
- Godot 4.4+, Forward+ renderer, Jolt physics.
- Co-op: host-authoritative, Steam Networking via GodotSteam, Steam lobbies and friend invites.
- Online services (leaderboards, Daily Op seed, analytics): Supabase.
- Targets: Windows and Linux, Steam Deck Verified.

## Build order
1. **Vertical slice:** movement, one greybox Highlands area, shooting, a few enemies, the ink look, cards, BOLT drop, one objective type.
2. **Sector 1 complete:** the full Highlands map, the War Table, the Warden boss.
3. **Co-op,** 2–3 players.
4. **Sharing hooks:** Panel Cam (end-of-operation comic page) and Daily Op.
5. **Steam demo:** Sector 1, part of the map, plus one commander.
6. **Early Access:** 3 sectors, 3 commanders.
7. **Later:** sectors 4 and 5; Sim Archive training maps at the base (60–80% of the best old Inkbolt maps).
