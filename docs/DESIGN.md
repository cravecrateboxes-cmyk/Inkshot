# Inkshot: Design Doc (v1)

## One sentence
Drop out of your base into a living comic book, fight through a different path every run with fast movement and a crazy build, call in your mech, beat the boss, and come home stronger, even when you lose. Solo or co-op with up to 3 players.

## Story

### The world
The world of Inkshot is a hand-drawn comic. Its creator vanished mid-series, leaving the last pages unfinished: half-inked cities and pencil-sketch horizons. This unfinished region is called **the Margins**.

### The enemy: the Press
A machine empire called **the Press** is spreading across the pages. It doesn't draw; it stamps. Everything it touches is overwritten with flat, identical copies: the same building, the same street, the same soldier, again and again. Its army:
- **Loaders and robot troopers:** faceless industrial machines that do the stamping.
- **The Blanks:** human soldiers the Press has "reprinted". They wear sealed, face-covering tactical helmets because the Press erased their faces.
- **Press officers and bosses:** the giant machines that run each region.

### You: an Inker
You are one of the last **Inkers**, soldiers who can still draw the world back. You carry ink-loaded weapons; every shot leaves real, hand-drawn marks on a world the Press is trying to flatten.

### Your partner: BOLT
BOLT is a heavy mech the creator was drawing when they disappeared. It was never finished. At the start, BOLT is mostly **pencil lines**: a rough sketch of a machine with a single ink-light panel where a face would be, and no face. As you win runs and recover lost pages, BOLT gets **inked in, piece by piece**. Players can literally see the story's progress on their partner.

BOLT talks to you over the radio during runs. It's dry, curious and a little lost, and it wants to know who drew it and why it was left unfinished. That question is the thread of the whole campaign.

### The campaign: five Issues
Each biome is an **Issue**. Beating an Issue's boss for the first time unlocks the next Issue and a new comic page of story, read at the base.

| Issue | Biome | The twist | What it looks like |
|---|---|---|---|
| 1 | **The Margins** | Parts of the world are only pencil sketch. Sketched ground can't hold you until you shoot ink into it and draw it solid. | Wide-open countryside and outskirts that fade from finished ink to pencil roughs on the horizon. Big skies. |
| 2 | **Sound-FX Foundry** | The Press's factories. Giant sound-effect letters (BOOM, KRAK, CLANG) are physical: ride them, hide behind them, shoot them to detonate. | Huge industrial valley with rail lines, cranes and furnaces visible for miles. |
| 3 | **Splash Skyline** | A vertical megacity of oversized "splash page" rooftops. Wall-runs, grapple swings and long falls. | Rooftops above the clouds, with streets far below. |
| 4 | **The Erased Wastes** | Eraser storms sweep through and delete cover; you move between storm windows. | A white-paper desert with half-erased ruins and enormous distances. |
| 5 | **The Press** | The stamping citadel. Rooms get reprinted as copies mid-fight. | A mechanical mountain of printing machinery. |

**Ending:** beat the Press, and BOLT is fully inked. The final pages reveal who the creator was and why the comic was abandoned. *(The exact reveal will be written once the core game is proven fun.)*

After the campaign, the game continues with **Ink Levels 1–20** (harder versions of every Issue), the Daily Issue, and new Issues in updates.

## How a run plays
1. **Home Base:** BOLT's hangar. Upgrade tree, loadout, story pages, Sim Archive (training maps, later).
2. **Drop:** you fall from the sky into the first zone of an Issue.
3. **Zones:** about 6 zones per run, each one a large open area with several routes. Zones are hand-designed and picked and ordered differently each run, with branching paths and secret areas.
4. **Cards:** after each zone, pick 1 of 3 upgrade cards. These stack into a unique build.
5. **Loot:** enemies drop guns, gear and gems (rarity tiers carried over from Inkbolt).
6. **BOLT drop:** fill the meter by fighting, call BOLT in, and pilot it for about 25 seconds.
7. **Boss:** a splash-page arena fight with 2–3 variants and random phases per boss.
8. **Return:** win or lose, bring back scrap and spend it on permanent upgrades. Each run lasts 20–30 minutes.

## Movement
Wall-run, slide, slide-hop, double jump, mantle and grapple. Every space is built for these moves.

## Level design rules (non-negotiable)
1. **Open and spacious.** Zones are big outdoor or large-scale spaces with sight lines to distant landmarks. No small sealed boxes.
2. **No fake borders.** The world never visibly ends. Edges are natural: cliffs, water, drops, dense terrain, or the diegetic pencil-fade of the Margins. No invisible walls in plain sight, no flat ground planes that stop, no fences around nothing.
3. **Real distance.** Every zone has a far horizon: mountains, skylines and the next zone visible ahead.
4. **Greybox first.** Every zone is built from plain blocks and must be fun to move and fight in before any art is added.
5. **Movement everywhere.** Wall-run surfaces, grapple points, slide slopes, high and low ground, and at least 3 routes through every zone.
6. **Hand-crafted.** Every zone is designed by hand; only the order and enemy mix are randomized.
7. **One art bible.** Fixed palette per Issue, fixed ink line weights, consistent silhouettes. Nothing generic, nothing off-style.

## Character rules (carried over)
- No dog-like or four-legged robots.
- Robots have no facial features.
- Human soldiers wear face-covering tactical helmets.

## Tech
- Godot 4.4+, Forward+ renderer, Jolt physics.
- Co-op: host-authoritative, Steam Networking via GodotSteam, Steam lobbies and friend invites.
- Online services (leaderboards, Daily Issue seed, analytics): Supabase.
- Targets: Windows and Linux, Steam Deck Verified.

## Build order
1. **Vertical slice:** movement, one greybox zone, shooting, a few enemies, ink look, cards, BOLT drop, one boss.
2. **Issue 1 art pass** (The Margins).
3. **Co-op**, 2–3 players.
4. **Sharing hooks:** Panel Cam and Daily Issue.
5. **Steam demo:** Issue 1 plus a boss.
6. **Early Access:** 3 Issues, 3 bosses.
7. **Later:** Sim Archive training maps at the base.
