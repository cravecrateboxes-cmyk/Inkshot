# Inkshot: Design Doc (v3)

_Approved plan. Supersedes v2 (tactical campaign draft)._


## Context
You want Inkshot to keep **all of Inkbolt's functionality**: every weapon, rarity, tab, menu, skill and loot card, plus the enemies. Specifically:
- The **3rd weapon slot unlocks at level 10**.
- The **max level is 50**.
- **Bosses drop certain legendaries.**
- The **enemy system is rebuilt** so enemies have more health and every weapon has a reason to be used.

The new parts are the simple "save Halden" campaign, the movement kit, the tactical fights, and a **Titanfall 2-style experience**: hand-crafted story missions and genuine named bosses fought mech-vs-mech in BOLT, with cutscenes.

**This plan covers three things:**
1. What carries over from Inkbolt, system by system. I checked it against the actual Inkbolt code.
2. How the enemy system is rebuilt.
3. The story, combat and tactics in short form, plus the build order.

---

## 1. Carried over from Inkbolt: everything
Source: `reference/inkbolt-js/` in the Inkshot repo (the copied Inkbolt `data/`, `core/` and `ui/`). The numbers and rules are ported to Godot. The models come from `game/assets/models/`.

| System | What Inkbolt has (from the code) | In Inkshot |
|---|---|---|
| **Weapons** | **23 weapons**: pistols (P-12, Ironjaw revolver, Twinfire), SMGs (Buzzsaw, Whiplash, Hornet), rifles (Rivet, Tribolt, Longtom DMR, Bricklayer LMG, Vanguard), snipers (Needle, Railspike), shotguns (Scrapper, Thunderclap), launchers (Canister, Hothead, Murmur), grenades (Frag Can, Pop Flash), melee (Stinger, Twin Strikers, Ronin Blade, Voltaxe) | **All 23**, same stats as the starting point, with the same models and launcher elements (Blast, Volt, Acid) |
| **Rarities** | Common, Rare, Epic, Legendary, with odds rising by level (legendaries from level 6) | **Same 4 rarities, colours and odds table**, keyed to player level and region |
| **Loot items and cards** | Shield cells, armour vests, grips, scopes and muzzle cans (Acid, Arc, Boom, Void), with stat rolls per rarity and shield perks (Overcharge, Nova and others) | **All of them**, with the same item cards (the hover and pickup card UI) |
| **Gems** | Chip, Shard and Core currency from robots | **Kept**, as the main currency for upgrades in Halden |
| **Gun levels** | Guns level up with use | **Kept** |
| **Gun skins** | Skin system | **Kept** |
| **Loadout** | 2 weapon slots, **3rd slot unlocks at level 10**, plus grenade (Q) and melee (V) | **Exactly the same** |
| **Player level** | Up to **LV 50**, with the XP curve and taper | **Same.** LV 50 lands around the end of the story (region 5) |
| **Skills** | Skill trees: Trunk, Rounds, Hazards, Arsenal, Tricks, Grit, Endgame | **All trees kept.** New nodes are added for movement and BOLT |
| **Upgrades and unlocks** | Upgrade and unlock tables | **Kept**, and tied to rebuilding Halden |
| **Tabs and menus** | The field kit with Inventory, Skills and Character tabs, the gear-found log, main menu, settings and loader screens | **Same tabs, layout and look**, rebuilt in Godot UI. The new tabs are **Map** (region select) and **BOLT** |
| **HUD** | The protected Inkbolt HUD | **Same design**, plus an alarm meter, call-in icons and the BOLT meter |
| **Damage numbers, HP bars, status effects** | `dmgnum`, `hpbars`, `status` | **Kept** |
| **Saves** | Save system | **Kept**, plus Steam Cloud |
| **Enemies (models)** | Gunner, Bomber, Tosser, Drone, Shieldbot, Bruiser, Bin Hive, Soldier, Blader, Jet troopers | **Military ones kept** (Bin Hive dropped), **behaviour rebuilt** (section 2) |
| **Bosses (models)** | Skimmer, Dumpster Tank, Cart Colossus, Compactor Prime | **Not carried over** (junk-themed). Replaced by the Iron Five's war mechs and military mini-bosses |

**Dropped:** the Crawler and Armoured Crawler are four-legged, which breaks the no-quadruped rule. They're replaced or rebuilt without legs. All old maps stay in Inkbolt (the training area is discussed later).

---

## 2. Rebuilt enemy system: more health, every weapon useful
**The problem in Inkbolt:** enemies died too fast, so a few guns did everything.

**The fix has four parts:**

**a) Health targets by time-to-kill.** Every enemy tier has a target time to kill it with a same-level gun of fitting type:

| Tier | Examples | Target time to kill |
|---|---|---|
| Fodder | Drone, Gunner, Soldier | 1–2 s |
| Standard | Bomber, Tosser, Blader, Jet trooper | 2–4 s |
| Heavy | Bruiser, Shieldbot, drone carrier | 6–10 s |
| Elite (any enemy) | Elite tag | ×2.5 health, plus a trick |
| Mini-boss | Gunship, Siege Walker, Heavy Tank Mech, Drone Carrier | 40–70 s |
| Iron Five boss | Kodiak, Rook, Vesper, Volta, Marshal (mech vs mech, in BOLT) | 3–5 min, in phases |

Enemy health scales with level, and gun damage scales with rarity and gun level, so these times stay true from LV 1 to LV 50.

**b) Armour types.** Each weapon class gets a reason to exist:

| Armour | Who has it | Best against it |
|---|---|---|
| **Flesh** | Hardline soldiers (human, helmeted) | SMGs, pistols, Acid |
| **Plating** | Bruiser, Loader-type robots | Snipers, DMRs, Boom/Blast, explosives |
| **Shields** | Shieldbot bubble, shield cells | Volt/Arc (shock), rapid fire |
| **Swarm** | Drones, drone carrier spawns | Shotguns, launchers, area damage |

**c) Weak points.** Robots have **armour plates** you can shoot off and glowing **cores** for bonus damage. Soldier helmets work as headshots. Aim matters.

**d) Enemy roles.** These are the tactics from v4: Spotters raise the **alarm**, Shieldbots protect, Patchers repair, Mortar types punish camping, Bladers rush, Jet troopers dive. You pick targets in order.

---

## 3. The Titanfall 2 experience: genuine bosses
### The campaign has two kinds of missions
1. **Story Missions (the Titanfall 2 part).** Each region has **2–3 hand-crafted story missions**, with no randomness:
   - scripted set pieces, a signature gimmick per region, BOLT banter and cutscenes
   - each region's story ends with **the boss**
   - you play them once for the story, and can replay them later on harder Threat Levels
2. **Operations (the Roboquest and Inkbolt part).** These are the replayable runs: random jobs, upgrade cards, loot, gems and XP. They're where you farm, level up to LV 50 and rebuild Halden. Clearing operations in a region **unlocks its next story mission**.

So players get a real campaign with memorable moments, *and* an endless loot game.

### The bosses: the Iron Five, five named pilots in real war mechs
The enemy soldiers belong to **Hardline**, a professional mercenary army that holds the land alongside the Works' robots. Hardline is led by **the Iron Five**: five ace pilots, each in their own **custom heavy war mech**. These are proper military titans built for battle, not converted machines and nothing made of junk.

Each pilot has a personality, a voice and a history with Halden. They're **characters you get to know before you fight them**:
- **Radio taunts** during that region's operations and story missions. They comment on what you've been doing.
- They **show up early**: their mech stomping past in the distance, an ambush you have to escape, a warning broadcast.
- When you finally face them, mech to mech, it's personal.

Pilots are always sealed in their cockpits or wearing face-covering helmets, so they're never shown with faces. The mechs have no faces either: only sensor lights, armour and weapons.

| # | Region | Pilot | Their mech | Mech type | Personality | Fight |
|---|---|---|---|---|---|---|
| 1 | Farmlands | **Kodiak** | **BULWARK** | Heavy assault: tower shield, autocannon, shoulder charge | A loud brawler who loves a crowd | Through farms and windmills; break its shield to expose the cockpit armour |
| 2 | Rail Yards | **Rook** | **JUGGERNAUT** | Artillery: mortar barrages, rail cannon, bunker deploy | A gruff veteran who never leaves high ground | On and around a moving armoured train; close the distance under shellfire |
| 3 | Old Town | **Vesper** | **WRAITH** | Duelist: a heat blade, a precision rifle, a cloak dash | A calm, precise fighter who respects a good duel | A fast, vertical duel across rooftops and collapsing towers |
| 4 | Power Plant | **Volta** | **TEMPEST** | Energy: lightning arcs, a shield dome, an overload core | A cold engineer who sees people as numbers | In a storm; use the plant's conductors to turn its lightning back on it |
| 5 | The Works | **Marshal** | **SOVEREIGN** | Command: takes control of nearby robots, adapts to how you fight | The leader of Hardline | The final duel, in the heart of the Works |

**The final reveal, with no superweapon:** the Works didn't go rogue on its own. **Marshal switched it into war mode** so Hardline could rule the land with an endless robot army behind it. It's power and greed, nothing more. Beating Marshal and switching the Works off for good ends the story.

**Mini-bosses** inside operations are **military heavies** too: a gunship, a siege walker, a heavy tank mech and a drone carrier. They're new designs. Inkbolt's junk-themed bosses (Dumpster Tank, Cart Colossus, Compactor Prime) and junk-themed enemies (the Bin Hive) are **not carried over**. Every enemy fits the military world.

### How boss fights work (like Titanfall 2's)
- **Intro cutscene:** the camera reveals the boss arriving, they taunt you, and a **big ink-style name card** slams onto the screen ("KODIAK, BULWARK", in our war-comic lettering). This is our signature moment, and the screenshot people share.
- **Mech vs mech:** for boss fights, **BOLT is yours for the whole fight**. You pilot it the entire time, with its own weapons, dash, shield and core ability.
- **On-foot moments:** at key points, you **jump out of BOLT**, grapple onto the boss, and rip off a panel or plant a charge. Then you jump back in.
- **Phases:** each boss changes attacks and taunts as it loses health, and the arena changes too (the windmills fall, the train speeds up, a tower collapses).
- **The finisher:** at low health, press **E** for a **finisher cutscene**: a short, brutal BOLT move against the boss's machine (machines only, never people).
- **Outro cutscene:** the pilot's last words before they eject or go down, and a Halden story beat.
- **Rematches:** after the story, every boss can be fought again on harder Threat Levels, with new attacks, for their legendaries.

### Bosses drop certain legendaries
- **Each Iron Five pilot drops 2 signature legendaries,** themed on their mech. For example, Kodiak might drop a shield-breaking autocannon-style LMG and a shoulder-charge melee. The first kill guarantees one; rematches give a chance.
- **Each mini-boss drops 1 signature legendary.**
- Regular legendaries still drop anywhere from level 6 (Inkbolt odds), but **signature legendaries only come from their boss**. That's the long-term farming goal.
- **Launch total: 10 Iron Five legendaries and 4 mini-boss legendaries.** Names and effects will be designed with you.

### Cutscene production (realistic)
- Cutscenes are **made in the game engine** with our own models, camera moves and animation. No pre-rendered video.
- **Name cards, story beats and briefings** use comic-panel art in our ink style. It's cheaper than full animation and very much our look.
- **Voice:** text and radio subtitles first. Voice actors come later, before release.

---

## 4. Story (simple)
**Halden** is the last free city. **The Works**, an automated factory, has been flooding the land with robots ever since it switched into war mode. **Hardline**, a mercenary army in face-covering helmets led by five ace mech pilots, **the Iron Five**, holds the land with it. You are a **Ranger**. **BOLT** is Halden's old mountain rescue mech: your partner in every fight, it carries you home whenever you go down, and it's the mech you pilot against the Iron Five (it starts as a rescue mech and is upgraded into a true war mech over the campaign). Clear 5 regions, beat the Iron Five, switch off the Works, and save Halden. Each region you clear brings part of the city back. There's no violence against civilians.

| # | Region | Mini-boss | Iron Five boss | Halden gets back |
|---|---|---|---|---|
| 1 | Farmlands | Gunship | **Kodiak (BULWARK)** | Food and the market |
| 2 | Rail Yards | Siege Walker | **Rook (JUGGERNAUT)** | Trains and fast travel |
| 3 | Old Town | Heavy Tank Mech | **Vesper (WRAITH)** | Families come home |
| 4 | Power Plant | Drone Carrier | **Volta (TEMPEST)** | Power and lights |
| 5 | The Works | All four, upgraded | **Marshal (SOVEREIGN)** | Halden is saved |

## 5. Fighting and tactics (from v4, short)
- **Fast movement:** slide, wall-run, double jump, mantle, grapple. This is already built.
- **Alarm meter:** being spotted raises it, and reinforcement dropships arrive. Destroy relays or kill Spotters first to keep it down.
- **Approach:** every job has 3+ ways in, plus a scout ping to mark enemies.
- **Call-ins:** supply drop, airstrike, and the BOLT drop (you pilot BOLT for about 25 s).
- **Upgrade cards** each run: pick 1 of 3 after each job. These are run-only and stack *on top of* Inkbolt's permanent skills and loot.
- **Rangers (classes):** Ranger (start), plus Breacher, Scout and Engineer, unlocked by rescuing them. Co-op for 2–4 players (solo also supported).

## 6. One run
Halden (loadout, skills, upgrades) → pick a region and route → 3–5 jobs with loot, cards and the alarm → mini-boss → region boss → home with gems, XP, gun levels and the loot you keep → upgrade, and Halden rebuilds. One run lasts 20–30 min. The story takes 15–20 h; everything takes 35–50 h.

---

## 7. Build order
**Stage 2: port the core of Inkbolt and add combat.**
1. Data: port `weapons`, `loot`, `skills`, `upgrades`, `unlocks` and `enemies` tables, plus `core/` logic (damage, loot rolls, gems, gun levels, loadout, saves) into Godot data and scripts. Port the unit tests too.
2. Models: un-quantize the GLBs (they currently fail to import in Godot) and set up weapons in first person.
3. Combat: all 23 weapons firing (hitscan, pellets, projectiles, melee, grenades), damage numbers, HP bars and status effects.
4. Enemies: rebuild Gunner, Soldier (Hardline), Shieldbot and Bruiser first with the new health, armour, weak points and alarm.
5. UI: the HUD and the field kit (Inventory, Skills, Character) in the Inkbolt style; loot drops with item cards.
6. Area: a greybox Farmlands area with one job (destroy the robot factory), a relay, and 3 ways in.
7. Upgrade cards, then the BOLT call-in.

Then **send one zip**.

**Stage 3:** BOLT as a fully pilotable mech, the remaining enemies, the Gunship mini-boss, Farmlands story mission 1, and **the Kodiak / BULWARK boss fight** with its intro cutscene, name card, finisher and 2 signature legendaries. Plus Halden v1.

**Stage 4:** the ink art pass on the Farmlands.

**Stage 5:** regions 2–5, co-op and the Steam features.

## Verification
- Ported unit tests (from `Source/tests/unit`) must give the same numbers in Godot: damage, rarity odds, loot rolls, gun levels, the XP curve to LV 50, and the 3rd slot at LV 10.
- A headless test fires every weapon class at every armour type and checks time to kill against the table in section 2.
- A headless run completes the Farmlands job.
- Screenshots of the HUD and field kit are compared side by side with Inkbolt.
- The zip is built for macOS and tested to launch.

## Maps
- **5 large open region maps** (Farmlands, Rail Yards, Old Town, Power Plant, the Works), each a continuous piece of land roughly 600–800 m across with about 8 areas. Operations and story missions both play on them.
- **5 boss arenas**, one per Iron Five pilot, built into or next to their region.
- **Story set-piece spaces** inside each region (e.g. the moving train in the Rail Yards).
- **Halden**, the home city hub, which visibly rebuilds.
- **Later:** the Sim Archive training maps (the best old Inkbolt maps), at Halden.
