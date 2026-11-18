/* INKBOLT tactical look data (plan: Source/docs/tactical-look/PLAN.md, sections 4 and 6).
   Pure data + resolve(); loads in node for unit tests. A look = defaults <- family preset <- theme entry <- tier.
   Every map gets a correct look with no entry here: resolve() guesses the family from the theme's env (sky or not,
   fog brightness, sun height). A theme entry is tuning on top. Colours are display-referred [r, g, b] 0..1 unless
   named otherwise; light intensities are in the shader's linear light (section 5.4). */
(function (IB) {
  'use strict';
  var LOOKS = IB.LOOKS = {};

  LOOKS.defaults = {
    family: 'urban-ext', type: 'ext-day',
    sunI: 1.5, sunColor: null,                       // null: the theme's env.sunColor or white
    ambSky: [0.55, 0.66, 0.85], ambGround: [0.34, 0.30, 0.27], ambI: 0.40, ambFloor: 0.03,
    albSat: 0.96, albGain: 0.90, albCeil: 0.80,
    fog: { length: 160, far: null, color: null, sunGlow: [1.0, 0.86, 0.66] },   // length: metres to 63% haze at ground level
    ink: { color: '#0C0B10', px: 1.5, base: 0.0045, fade: [45, 110], vmPx: 1.3 },
    sky: { clouds: 0.5, sunDisc: true },
    floor: { cls: 1, gloss: 0.14 },                  // surface class of the code-built floor of this theme
    wet: 0, dust: null, exposure: 1.0,
    grade: { sat: 0.98, contrast: 0.20, lo: [0.96, 1.0, 1.06], hi: [1.05, 1.0, 0.94] },
    bloom: { amount: 0.5, knee: 0.35 }, vignette: 0.35, grain: 0.028,
    grid: { intensity: 1.0, radius: 13, emit: {} },  // emit: { cellName: multiplier }
    indoorAmb: 0.20,
    water: { body: 0.16, refl: 1.0, tint: [1, 1, 1], flat: 0, color: [0.5, 0.5, 0.5] }   // mirror class (water, glass): body = share of the palette colour kept, refl x tint scales the sky reflection
  };

  // section 4.4
  LOOKS.families = {
    'mil-ext': { type: 'ext-day', sunI: 1.6, ambI: 0.36, fog: { length: 230, sunGlow: [1.0, 0.84, 0.62] }, dust: 'wind',
      grade: { sat: 0.96, contrast: 0.22, lo: [0.95, 1.0, 1.07], hi: [1.06, 1.0, 0.92] } },
    'urban-ext': { type: 'ext-day', sunI: 1.5, ambI: 0.42, fog: { length: 260 },
      grade: { sat: 0.98, contrast: 0.20, lo: [0.95, 1.0, 1.07], hi: [1.03, 1.0, 0.97] } },
    'wild-ext': { type: 'ext-day', sunI: 1.4, ambI: 0.46, ambGround: [0.30, 0.34, 0.24], fog: { length: 150 }, dust: 'pollen',
      grade: { sat: 1.0, contrast: 0.18, lo: [0.97, 1.0, 1.04], hi: [1.03, 1.0, 0.96] } },
    'ind-int': { type: 'int-ind', ambI: 0.44, indoorAmb: 0.40, ambFloor: 0.035, fog: { length: 110 }, dust: 'beams',
      grade: { sat: 0.95, contrast: 0.22, lo: [0.94, 1.0, 1.08], hi: [1.06, 1.0, 0.92] }, floor: { cls: 1, gloss: 0.2 } },
    'dark-int': { type: 'int-dark', ambI: 0.42, indoorAmb: 0.42, ambFloor: 0.06, fog: { length: 55 }, dust: 'heavy', grid: { intensity: 0.55 },
      grade: { sat: 1.0, contrast: 0.28, lo: [0.93, 1.0, 1.09], hi: [1.05, 1.0, 0.93] }, bloom: { amount: 0.65, knee: 0.3 }, vignette: 0.42 },
    'civic-int': { type: 'int-lit', ambI: 0.50, indoorAmb: 0.55, ambFloor: 0.03, fog: { length: 320 },
      grade: { sat: 0.97, contrast: 0.18, lo: [0.98, 1.0, 1.03], hi: [1.02, 1.0, 0.98] }, floor: { cls: 10, gloss: 0.45 }, vignette: 0.28 },
    'giant-room': { type: 'int-lit', ambI: 0.62, indoorAmb: 0.78, ambSky: [0.80, 0.74, 0.66], ambGround: [0.46, 0.39, 0.32], ambFloor: 0.07,
      fog: { length: 1200, sunGlow: [0.35, 0.31, 0.25] }, dust: 'motes', floor: { cls: 4, gloss: 0.22 }, bloom: { amount: 0.18, knee: 0.55 }, grid: { intensity: 0.6 },
      grade: { sat: 1.0, contrast: 0.16, lo: [0.99, 1.0, 1.02], hi: [1.04, 1.0, 0.95] }, vignette: 0.28 }
  };

  /* Stage 9 dressing (dress.js): decal names from data/decals.gen.js with weights. floor: open floor; base: floor cells
     hemmed in by walls or props (bases, corners); wall: plain wall faces. density scales the rates (the tier's
     density multiplies at level build); wallRate scales the wall rate only; off: true builds nothing. clutter /
     wallClutter: pieces of fps-dress.glb (KIT_DRESS_<name>, blender/fam_dress.py) on floor cells by walls and props /
     on plain wall faces; clutterRate scales both. A theme entry
     may replace any list (Stage 10). */
  LOOKS.dress = {
    'mil-ext': { density: 1.0, clutter: [['RubbleA', 2], ['RubbleB', 2], ['BrickPile', 1], ['Carton', 1], ['Sandbags', 1], ['TyreOld', 0.6], ['PipeOffcut', 1], ['CanLying', 1], ['StonesA', 1]], wallClutter: [['JunctionBox', 2], ['SignWarn', 1], ['Conduit', 2], ['Extinguisher', 1]],
      floor: [['oil', 3], ['tyre', 2], ['grime', 3], ['crack', 2], ['crack2', 1], ['patch', 1], ['scuff', 1], ['chevrons', 0.4], ['paper', 0.5]],
      base: [['grime2', 3], ['oil2', 2], ['crack3', 1], ['leaves', 0.5]],
      wall: [['grimeBase', 4], ['rust', 2], ['sootStreak', 1], ['scars', 1], ['scars2', 0.6], ['stencilDanger', 0.6], ['stencilZone', 0.6], ['crack3', 0.6]] },
    'urban-ext': { density: 1.0, clutter: [['Litter', 3], ['Can', 1], ['CanLying', 1], ['Bottle', 1], ['Carton', 1], ['CartonFlat', 1], ['LeafPile', 1], ['RubbleB', 1], ['Brick', 1]], wallClutter: [['Conduit', 2], ['JunctionBox', 2], ['Vent', 1], ['SignPlate', 1]],
      floor: [['oil', 2], ['water', 2], ['crack', 2], ['crack2', 1], ['manhole', 0.5], ['drain', 0.6], ['paper', 1], ['leaves', 1], ['grime', 3], ['patch', 1], ['tyre', 0.6]],
      base: [['grime2', 3], ['paper', 1], ['leaves', 1], ['water2', 1]],
      wall: [['grimeBase', 4], ['leak', 2], ['water2', 1], ['poster', 1], ['poster2', 1], ['poster3', 1], ['stencilNo', 0.5], ['crack3', 0.6]] },
    'wild-ext': { density: 0.7, clutter: [['StonesA', 2], ['StonesB', 2], ['GrassTuft', 3], ['GrassTuft2', 3], ['LeafPile', 1]],
      floor: [['leaves', 3], ['moss', 2], ['grime', 2], ['prints', 0.5]],
      base: [['moss', 2], ['leaves', 2], ['grime2', 1]],
      wall: [['grimeBase', 3], ['moss', 2], ['water2', 1], ['crack3', 0.5]] },
    'ind-int': { density: 1.0, clutter: [['CableCoil', 2], ['PipeOffcut', 2], ['PalletBroken', 1], ['Bucket', 1], ['CableRun', 2], ['Carton', 1], ['Can', 1]], wallClutter: [['Conduit', 3], ['JunctionBox', 2], ['Vent', 2], ['Extinguisher', 1], ['SignWarn', 1]],
      floor: [['oil', 3], ['oil2', 2], ['grime', 3], ['crack', 1], ['scuff', 2], ['grate', 0.6], ['drain', 0.6], ['chevrons', 0.6], ['puddle', 0.6], ['patch', 1]],
      base: [['oil2', 2], ['grime2', 3], ['water', 1]],
      wall: [['grimeBase', 4], ['rust', 2], ['leak', 2], ['stencilZone', 0.6], ['stencilDanger', 0.6], ['digit1', 0.2], ['digit2', 0.2], ['digit3', 0.2], ['digit4', 0.2], ['scars', 0.5]] },
    'dark-int': { density: 1.0, clutter: [['Litter', 2], ['RubbleA', 1], ['Bottle', 1], ['CanLying', 1], ['CartonFlat', 1], ['Bucket', 0.6]], wallClutter: [['Conduit', 3], ['JunctionBox', 2], ['SignExit', 1], ['Vent', 1]],
      floor: [['water', 3], ['puddle', 2], ['grime', 3], ['crack', 2], ['crack2', 1], ['oil', 1], ['paper', 1], ['drain', 0.5]],
      base: [['grime2', 3], ['water2', 2], ['paper', 1]],
      wall: [['grimeBase', 4], ['leak', 3], ['rust', 1], ['poster', 0.6], ['poster3', 0.6], ['sootStreak', 1], ['crack3', 1]] },
    'civic-int': { density: 0.55, wallRate: 0.6, clutterRate: 0.4, clutter: [['Litter', 1], ['CartonFlat', 0.5], ['Bucket', 0.5]], wallClutter: [['Extinguisher', 2], ['SignExit', 1], ['Vent', 1]],
      floor: [['scuff', 3], ['water', 1], ['grime', 2], ['paper', 0.6]],
      base: [['grime2', 2], ['scuff', 1]],
      wall: [['grimeBase', 3], ['scars', 0.4], ['water2', 0.5]] },
    'giant-room': { density: 0.5, wallRate: 0.5, clutter: [], wallClutter: [],   // adult-scale clutter reads as crumbs in a giant room
      floor: [['scuff', 3], ['water', 1], ['grime', 1], ['paper', 0.8]],
      base: [['grime2', 1], ['scuff', 1]],
      wall: [['grimeBase', 3], ['scars', 0.3]] }
  };
  Object.keys(LOOKS.dress).forEach(function (f) { if (LOOKS.families[f]) LOOKS.families[f].dress = LOOKS.dress[f]; });

  // section 8: family and scene type of every theme; pilots carry rough tuning (final tuning is Stage 10)
  LOOKS.themes = {
    mountains: { family: 'wild-ext', type: 'ext-snow', albCeil: 0.80, sunI: 0.85, ambI: 0.38, fog: { length: 170 }, floor: { cls: 13, gloss: 0.25 },
      dress: { density: 0.35, floor: [['prints', 2], ['grime', 1]], base: [['grime2', 1]], wall: [['grimeBase', 2], ['crack3', 1]], clutter: [['StonesA', 1], ['StonesB', 1]] } },
    smallcity: { family: 'urban-ext', type: 'ext-day', sunI: 1.35, sunColor: '#FFDDB4', ambI: 0.38 },   // late afternoon: a warmer, lower-key sun
    classroom: { family: 'giant-room', type: 'int-lit' },
    office: { family: 'civic-int', type: 'int-lit', ambI: 0.30, indoorAmb: 0.30, grid: { intensity: 0.28 }, exposure: 0.88, albCeil: 0.70 },   // white open-plan floor under rows of light panels: was 52-80% clipped
    bedroom: { family: 'giant-room', type: 'int-lit', floor: { cls: 4, gloss: 0.24 }, ambI: 0.66, indoorAmb: 0.80, albSat: 1.0, grade: { sat: 1.06, contrast: 0.14 } },
    coalmine: { family: 'dark-int', type: 'int-dark', indoorAmb: 1.3, ambI: 0.9, ambFloor: 0.1, ambSky: [0.66, 0.70, 0.80], ambGround: [0.62, 0.54, 0.46], albGain: 1.15, grid: { intensity: 2.2 }, exposure: 1.15,
      fog: { length: 80, color: '#4A4139' }, grade: { contrast: 0.16 }, vignette: 0.32 },   // owner: murky brown, roof unreadable (was mean 37/255, 78% near black): cool rock fill against warm lamps, a lit roof, grey-brown smoke instead of black
    castle: { family: 'urban-ext', type: 'ext-day', floor: { cls: 8, gloss: 0.08 }, sunI: 1.3, albCeil: 0.74 },   // pale sandstone: keep it off white
    city2: { family: 'urban-ext', type: 'ext-dusk', exposure: 0.9, bloom: { amount: 0.38 } },   // lit windows everywhere: keep them off white
    factory: { family: 'ind-int', type: 'int-ind' },
    livingroom: { family: 'giant-room', type: 'int-lit', sunI: 1.15, grid: { intensity: 0.5 } },   // owner: looked dark and hazy (lamp and window glare): less glow, no indoor haze, more fill
    garden: { family: 'wild-ext', type: 'ext-day', floor: { cls: 7, gloss: 0.06 }, sunI: 1.25 },
    factory2: { family: 'ind-int', type: 'int-ind', indoorAmb: 0.8, ambFloor: 0.05, ambGround: [0.50, 0.47, 0.44], grid: { intensity: 1.3 } },   // owner: dark maps too dark   // heavy plant at dusk: was murky (mean 0.21); the roof (downward faces) lit by a lighter ground bounce
    island: { family: 'wild-ext', type: 'ext-day', floor: { cls: 6, gloss: 0.04 }, sunI: 1.15, albCeil: 0.70 },   // white sand: keep the beach off white
    mall: { family: 'civic-int', type: 'int-lit', floor: { cls: 10, gloss: 0.40 }, ambI: 0.42, indoorAmb: 0.45, grid: { intensity: 0.72 }, grade: { sat: 1.0, contrast: 0.22 } },
    police: { family: 'ind-int', type: 'int-ind', exposure: 0.86, albCeil: 0.72, indoorAmb: 0.24 },   // white tiled floor clipped
    grove: { family: 'wild-ext', type: 'ext-day', floor: { cls: 6, gloss: 0.04 }, sunI: 1.25, ambI: 0.68, ambGround: [0.42, 0.46, 0.32], grade: { contrast: 0.14 } },   // owner: a dark forest floor with one glaring sunbeam: more canopy fill, a softer sun
    spire: { family: 'civic-int', type: 'int-lit', ambI: 0.32, indoorAmb: 0.32, grid: { intensity: 0.32 }, exposure: 0.9, albCeil: 0.72 },   // white atrium: was 34-58% clipped
    foundry: { family: 'ind-int', type: 'int-ind', indoorAmb: 1.3, ambI: 0.6, ambFloor: 0.05, ambGround: [0.44, 0.42, 0.48], grid: { intensity: 1.5 }, exposure: 1.06, grade: { contrast: 0.16 } },   // owner: dark maps too dark   // 30 m halls: lamps far from the floor; more fill, the red / navy mood kept
    parking: { family: 'ind-int', type: 'int-ind', wet: 0.5 },
    hotel: { family: 'civic-int', type: 'int-lit' },
    techhq: { family: 'civic-int', type: 'int-lit' },
    cargoship: { family: 'mil-ext', type: 'ext-day', floor: { cls: 3, gloss: 0.3 }, wet: 0.3, ambI: 0.50, indoorAmb: 0.95, grid: { intensity: 1.5 } },   // open sea: lots of sky fill between the containers; owner: the engine room was near black: fill and lamps under the deckhead up
    datacenter: { family: 'ind-int', type: 'int-ind', floor: { cls: 10, gloss: 0.4 }, grid: { emit: {} } },
    downtown: { family: 'urban-ext', type: 'ext-day', floor: { cls: 12, gloss: 0.12 }, sunI: 1.35, ambI: 0.38 },
    highrise: { family: 'civic-int', type: 'int-lit' },
    gemmine: { family: 'dark-int', type: 'int-dark', indoorAmb: 1.15, ambI: 0.78, ambFloor: 0.08, ambSky: [0.66, 0.68, 0.82], ambGround: [0.58, 0.50, 0.50], albGain: 1.1, grid: { intensity: 1.8, emit: { lamp: 1.4, lampHot: 1.4 } }, exposure: 1.1,
      fog: { length: 75, color: '#3E3644' }, grade: { contrast: 0.18 }, vignette: 0.34 },   // owner: the coal seam was murky (mean 47/255, 58% near black): brighter seam lamps and rock fill; the cavern keeps its violet gem glow
    megastore: { family: 'ind-int', type: 'int-lit', ambI: 0.50, indoorAmb: 0.60, grid: { intensity: 1.2 } },
    townhomes: { family: 'urban-ext', type: 'ext-day' },
    arctic: { family: 'dark-int', type: 'int-dark', floor: { cls: 13, gloss: 0.3 } },
    resort: { family: 'wild-ext', type: 'ext-day' },
    scrapyard: { family: 'mil-ext', type: 'ext-night', sky: { sunDisc: false }, sunI: 1.0, sunColor: '#B4C6FF', ambI: 0.74, ambSky: [0.48, 0.58, 0.90], ambGround: [0.34, 0.34, 0.42], wet: 0.5,
      grid: { intensity: 1.1 }, grade: { contrast: 0.14 }, exposure: 1.08 },   // owner: sodium pools sat in black (mean 43/255, 60% near black): a stronger cold moonlight and sky fill, the warm pools on top
    seabase: { family: 'dark-int', type: 'int-dark', wet: 0.4, indoorAmb: 0.58, ambI: 0.46, ambFloor: 0.06, grid: { intensity: 1.4 }, exposure: 1.1 },   // owner: dark maps too dark   // was 0.10 mean, 18% near black
    stronghold: { family: 'mil-ext', type: 'ext-dusk', sky: { sunDisc: false }, sunI: 1.5, ambI: 0.38, ambSky: [0.62, 0.60, 0.72], ambGround: [0.52, 0.40, 0.30], sunColor: '#FFD6AE', indoorAmb: 4.0, grid: { intensity: 2.8 }, floor: { cls: 1, gloss: 0.12 }, albSat: 1.0, fog: { length: 260, sunGlow: [1.0, 0.72, 0.48] } },   // owner: the halls inside the mountain were near black: indoor fill (only roofed cells) and the hall lamps up
    airport: { family: 'civic-int', type: 'int-lit', grid: { intensity: 0.72 } },   // a hot pool under the check-in boards
    frontier: { family: 'wild-ext', type: 'ext-day' },
    academy: { family: 'civic-int', type: 'int-lit', exposure: 0.92, grid: { intensity: 0.7 }, albCeil: 0.74 },   // pale plaster and ceiling glow clipped
    mossgarden: { family: 'wild-ext', type: 'ext-day', sunI: 1.2, exposure: 0.92, albCeil: 0.74 },   // pale glasshouse and stream: keep under white
    pelagic: { family: 'mil-ext', type: 'ext-day', floor: { cls: 3, gloss: 0.3 } },
    icecream: { family: 'civic-int', type: 'int-lit', ambI: 0.66, indoorAmb: 0.68, albCeil: 0.76, grid: { emit: { lightK: 0.3 } } },   // owner: the white creamery was over-bright (mean 197/255): its kitchen panels (lightK) dimmed, whites held under the clip; the parlour as it was
    venetian: { family: 'urban-ext', type: 'ext-day', sunI: 1.3, sunColor: '#FFE2BE', albCeil: 0.76 },   // late afternoon on pale paving
    metro: { family: 'dark-int', type: 'int-dark', wet: 0.2, ambI: 0.36, indoorAmb: 0.40, grid: { intensity: 0.45 }, floor: { cls: 10, gloss: 0.35 } },
    toyfactory: { family: 'ind-int', type: 'int-lit', ambI: 0.55, indoorAmb: 0.55 },
    airfield7: { family: 'mil-ext', type: 'ext-day', floor: { cls: 12, gloss: 0.12 }, sunI: 1.4, exposure: 0.95 },   // hazy steppe: pale apron, keep it under white
    riviera: { family: 'civic-int', type: 'int-lit' },
    observatory: { family: 'mil-ext', type: 'ext-dusk', sky: { sunDisc: false } },
    /* maps 46-72 (docs/NEW-MAP-BRIEF.md): each map replaces its own reserved comment line below with its entry, on
       that one line and ending in a comma (e.g. `mesa: { family: 'wild-ext', type: 'ext-day' },`). Keep the blank
       lines between the slots: parallel map branches then merge without conflicts. */
    mesa: { family: 'wild-ext', type: 'ext-day', sunI: 1.45, sunColor: '#FFE0B6', ambI: 0.42, albCeil: 0.78, floor: { cls: 6, gloss: 0.05 }, fog: { length: 260 }, dust: 'wind', dress: { density: 0.45, clutter: [['StonesA', 2], ['StonesB', 2]], floor: [['grime', 2], ['crack', 1], ['prints', 0.5]], base: [['grime2', 2], ['crack3', 0.5]], wall: [['grimeBase', 2], ['crack3', 1]] } },   // late afternoon in a red canyon: warm sun, sand underfoot, wind-blown dust

    bigkitchen: { family: 'giant-room', type: 'int-lit', floor: { cls: 10, gloss: 0.32 }, sunI: 1.5, ambI: 0.62, indoorAmb: 0.7, albCeil: 0.8, exposure: 1.0, grid: { intensity: 0.72 }, bloom: { amount: 0.1, knee: 0.7 }, grade: { sat: 1.1, contrast: 0.24 } },   // a sunny morning kitchen at toy scale: daylight through the sash windows, the pendants' warm pools, a chequered floor; owner: was dim and grey with one hot spot, then the lamps blew the ceiling out

    titanworks: { family: 'ind-int', type: 'int-lit', floor: { cls: 1, gloss: 0.22 }, sunI: 1.4, ambI: 0.6, indoorAmb: 0.76, albCeil: 0.82, exposure: 1.08, grid: { intensity: 0.85 }, grade: { sat: 1.06, contrast: 0.23 } },   // daylight assembly halls under north lights: pale concrete, ivory titans, signal orange

    jungleruins: { family: 'wild-ext', type: 'ext-day', sunI: 1.6, sunColor: '#FFEFC8', ambI: 0.64, albCeil: 0.84, exposure: 1.2, floor: { cls: 6, gloss: 0.06 }, fog: { length: 170 }, dust: 'pollen', grade: { sat: 1.12, contrast: 0.2 }, dress: { density: 1.4, clutter: [['LeafPile', 4], ['StonesA', 1]], floor: [['leaves', 7], ['grime', 2], ['moss', 1]], base: [['leaves', 3], ['moss', 2]], wall: [['moss', 3], ['grimeBase', 2], ['water2', 1]] } },   // a humid rainforest morning over the ruins: warm sun through steam, mossy ground

    oilrig: { family: 'mil-ext', type: 'ext-dusk', exposure: 1.18, floor: { cls: 3, gloss: 0.26 }, wet: 0.35, sunI: 1.45, sunColor: '#FFD9A8', ambI: 0.46, fog: { length: 1500 } },   // gold sun under storm cloud, damp deck plate, the sea in view past the rails

    secondcity: { family: 'urban-ext', type: 'ext-day', sunI: 1.45, sunColor: '#FFE1B0', ambI: 0.5, wet: 0.05, albCeil: 0.8, fog: { length: 260 } },   // warm sunny afternoon on sandstone setts

    bayou: { family: 'wild-ext', type: 'ext-day', floor: { cls: 6, gloss: 0.06 }, wet: 0.25, sunI: 1.4, sunColor: '#FFC47E', ambI: 0.56, fog: { length: 170, sunGlow: [1.0, 0.82, 0.55] }, water: { flat: 1, color: [0.36, 0.30, 0.18], body: 0.40, refl: 0.60, tint: [0.80, 0.74, 0.55] } },   // humid late afternoon: gold haze, warm low sun

    hydrodam: { family: 'mil-ext', type: 'ext-day', exposure: 1.15, floor: { cls: 1, gloss: 0.16 }, sunI: 1.35, sunColor: '#FFF0D8', ambI: 0.48, indoorAmb: 0.55, fog: { length: 900 } },   // clear canyon morning (the dam's face clear across the yard); the turbine hall under its roof

    garage: { family: 'giant-room', type: 'int-lit', ambI: 0.6, indoorAmb: 0.74, sunI: 1.2, grid: { intensity: 0.55 }, albCeil: 0.78, floor: { cls: 1, gloss: 0.16 },
      dress: { density: 0.9, clutter: [], wallClutter: [], floor: [['oil', 2], ['oil2', 1.5], ['grime', 3], ['scuff', 3], ['crack', 1], ['crack2', 0.5], ['patch', 0.6], ['water', 0.5]], base: [['grime2', 3], ['oil2', 1], ['scuff', 1]], wall: [['grimeBase', 3], ['scars', 0.3]] } },   // drips, tyre scuffs and wear on the concrete (a decal metre is a drip here)

    lecturehall: { family: 'civic-int', type: 'int-lit', ambI: 0.52, indoorAmb: 0.6, grid: { intensity: 0.6 }, albCeil: 0.76, floor: { cls: 5, gloss: 0.06 },
      dress: { density: 0.35, wallRate: 0.4, clutterRate: 0, clutter: [], wallClutter: [['Extinguisher', 1], ['SignExit', 1]], floor: [['scuff', 2], ['paper', 0.3]], base: [['scuff', 1]], wall: [['scars', 0.3]] } },

    railyard: { family: 'mil-ext', type: 'ext-day', sunI: 1.6, sunColor: '#FFF0D6', ambI: 0.58, albCeil: 0.8, floor: { cls: 6, gloss: 0.06 }, fog: { length: 270, sunGlow: [1.0, 0.9, 0.74] }, dust: 'wind', dress: { density: 0.9, clutter: [['StonesA', 2], ['StonesB', 2], ['GrassTuft', 2], ['GrassTuft2', 2], ['PipeOffcut', 1], ['CanLying', 0.5]], floor: [['oil', 2], ['grime', 3], ['crack', 1], ['tyre', 1], ['leaves', 1]], base: [['grime2', 3], ['oil2', 1], ['leaves', 1]], wall: [['grimeBase', 3], ['rust', 2], ['stencilDanger', 0.5]] } },   // late morning over the yard: a warm high sun, ballast and grass, rust and paint

    derelictlab: { family: 'ind-int', type: 'int-lit', ambI: 0.62, indoorAmb: 0.9, sunI: 1.55, sunColor: '#FFF2DA', albCeil: 0.8, exposure: 1.06, grid: { intensity: 1.0 }, floor: { cls: 1, gloss: 0.1 }, fog: { length: 140 }, dust: 'beams', grade: { sat: 1.02, contrast: 0.22 }, dress: { density: 1.2, clutter: [['RubbleA', 2], ['RubbleB', 2], ['PipeOffcut', 1], ['CableCoil', 1], ['Carton', 1], ['LeafPile', 1], ['StonesA', 1]], floor: [['grime', 3], ['crack', 2], ['crack2', 1], ['leaves', 1], ['moss', 1], ['water', 1], ['patch', 1]], base: [['grime2', 3], ['leaves', 2], ['moss', 1]], wall: [['grimeBase', 3], ['leak', 2], ['water2', 1], ['crack3', 1], ['moss', 1]] } },   // twenty years abandoned: daylight through the broken roof and the windows, dust, moss and puddles

    volcanoforge: { family: 'mil-ext', type: 'ext-day', exposure: 1.2, sky: { sunDisc: false }, sunI: 1.45, sunColor: '#FFDDB2', ambI: 0.52, ambSky: [0.8, 0.74, 0.72], ambGround: [0.6, 0.46, 0.38], albCeil: 0.8, floor: { cls: 6, gloss: 0.05 }, fog: { length: 260, sunGlow: [1.0, 0.78, 0.56] }, dust: 'wind', dress: { density: 0.5, clutter: [['StonesA', 2], ['StonesB', 2]], floor: [['grime', 2], ['crack', 2], ['crack2', 1]], base: [['grime2', 2], ['crack3', 0.5]], wall: [['grimeBase', 2], ['sootStreak', 1], ['crack3', 1]] } },   // inside the caldera on a bright hazy afternoon: ash underfoot, the sun warm through the plume, lava light that lights nothing

    drydock: { family: 'urban-ext', type: 'ext-day', sunI: 1.45, sunColor: '#FFF2DC', ambI: 0.5, albCeil: 0.8, floor: { cls: 1, gloss: 0.14 }, fog: { length: 320 }, dress: { density: 0.55, clutter: [['PipeOffcut', 2], ['Carton', 1], ['CanLying', 0.5]], floor: [['oil', 2], ['grime', 2], ['crack', 1], ['patch', 1], ['tyre', 1]], base: [['grime2', 2], ['oil2', 1]], wall: [['grimeBase', 3], ['rust', 2], ['leak', 1]] } },   // a clear harbour morning: pale concrete, primer red, sea light

    uptown: { family: 'urban-ext', type: 'ext-day', sunI: 1.4, sunColor: '#FFE4BE', ambI: 0.5, albCeil: 0.8, floor: { cls: 1, gloss: 0.16 }, fog: { length: 320 }, dress: { density: 0.35, clutter: [['Litter', 0.5]], floor: [['leaves', 2], ['water', 1], ['scuff', 1], ['drain', 0.5]], base: [['grime2', 1]], wall: [['grimeBase', 2]] } },   // late afternoon on limestone, gilt and slate: kept clean, a few fallen leaves

    lighthouse: { family: 'wild-ext', type: 'ext-day', exposure: 0.9, sunI: 1.45, sunColor: '#FFF4E2', ambI: 0.52, albCeil: 0.8, floor: { cls: 6, gloss: 0.04 }, fog: { length: 1100 }, dress: { density: 0.45, clutter: [['StonesA', 2]], floor: [['moss', 2], ['prints', 1], ['leaves', 0.5]], base: [['grime2', 1]], wall: [['moss', 2], ['grimeBase', 1]] } },   // a bright windy morning on the headland: granite, whitewash, heather, the sea far below

    skiresort: { family: 'wild-ext', type: 'ext-snow', sunI: 1.3, sunColor: '#FFF7EC', ambI: 0.5, ambSky: [0.56, 0.68, 0.9], ambGround: [0.62, 0.64, 0.68], albCeil: 0.76, exposure: 0.9, floor: { cls: 13, gloss: 0.22 }, fog: { length: 900, sunGlow: [1.0, 0.94, 0.84] }, dust: null, dress: { density: 0.3, clutter: [['StonesA', 1]], floor: [['prints', 2]], base: [['grime2', 0.4]], wall: [['grimeBase', 1]] } },   // a bright blue winter morning: crisp sun on fresh snow, blue shade, warm timber

    undersea: { family: 'urban-ext', type: 'ext-day', sunI: 0.82, sunColor: '#D2F2F8', ambI: 0.42, exposure: 0.9, ambSky: [0.44, 0.7, 0.78], ambGround: [0.56, 0.6, 0.55], albCeil: 0.72, floor: { cls: 3, gloss: 0.2 }, fog: { length: 240, sunGlow: [0.55, 0.82, 0.9] }, bloom: { amount: 0.3, knee: 0.5 }, water: { body: 0.5, refl: 0.6, tint: [0.75, 1.0, 1.0] }, dust: 'motes', dress: { density: 0.3, clutter: [['StonesA', 0.3]], floor: [['scuff', 1], ['water', 1], ['drain', 0.5]], base: [['grime2', 0.4]], wall: [['grimeBase', 0.5]] } },   // a sunlit shallow sea: clear light from above, blue-green all round, deck plating and tile under white and teal domes, warm timber and green

    windfarm: { family: 'wild-ext', type: 'ext-day', sunI: 1.45, sunColor: '#FFF6E6', ambI: 0.5, albCeil: 0.8, floor: { cls: 0, gloss: 0.03 }, fog: { length: 1100, sunGlow: [1.0, 0.92, 0.78] }, dust: 'pollen', dress: { density: 0.4, clutter: [['StonesA', 2], ['GrassTuft', 3], ['GrassTuft2', 3]], floor: [['moss', 1], ['prints', 1], ['leaves', 0.5]], base: [['grime2', 1], ['moss', 1]], wall: [['moss', 1], ['grimeBase', 1]] } },   // a breezy spring day on the moor: high sun, big clouds, gold and green grass

    nuclearplant: { family: 'mil-ext', type: 'ext-day', sunI: 1.5, sunColor: '#FFF4E4', ambI: 0.55, indoorAmb: 1.35, ambFloor: 0.06, grid: { intensity: 1.25, emit: { scrB: 0.25, scrG: 0.25 } }, albCeil: 0.82, floor: { cls: 1, gloss: 0.14 }, fog: { length: 1200, sunGlow: [1.0, 0.94, 0.82] }, dress: { density: 0.45, clutter: [['StonesA', 0.5]], floor: [['oil', 1], ['scuff', 2], ['tyre', 1], ['crack', 0.5], ['drain', 0.5]], base: [['grime2', 0.8]], wall: [['grimeBase', 1], ['stencilDanger', 0.3]] } },   // a bright clear morning on the estuary: white and blue cladding, safety yellow, green bunds; the reactor hall bright and clean under its lamps

    bazaar: { family: 'urban-ext', type: 'ext-day', sunI: 1.5, sunColor: '#FFF1D8', ambI: 0.54, albCeil: 0.8, floor: { cls: 6, gloss: 0.05 }, fog: { length: 420, sunGlow: [1.0, 0.9, 0.72] }, dust: 'wind', dress: { density: 0.55, clutter: [['StonesA', 1], ['Litter', 0.5]], floor: [['grime', 2], ['prints', 1], ['crack', 0.6], ['leaves', 0.4]], base: [['grime2', 2], ['crack3', 0.4]], wall: [['grimeBase', 2], ['crack3', 0.6]] } },   // late morning in the oasis town: a high warm sun on plaster and packed earth, coloured shade under the awnings

    roboticslab: { family: 'civic-int', type: 'int-lit', ambI: 0.66, indoorAmb: 1.0, sunI: 1.45, sunColor: '#FFF6E8', albCeil: 0.84, exposure: 1.14, grid: { intensity: 0.9 }, floor: { cls: 0, gloss: 0.24 }, fog: { length: 150 }, grade: { sat: 1.04, contrast: 0.3 },
      dress: { density: 0.4, wallRate: 0.35, clutterRate: 0.3, clutter: [['CableCoil', 1], ['Carton', 0.6]], wallClutter: [['Extinguisher', 1], ['SignExit', 1]], floor: [['scuff', 2], ['paper', 0.3]], base: [['scuff', 1]], wall: [['scars', 0.2]] } },   // a working lab at mid-morning: skylights and white walls, glossy epoxy, nothing broken

    cruiseship: { family: 'urban-ext', type: 'ext-day', sunI: 1.5, sunColor: '#FFF6E6', ambI: 0.56, indoorAmb: 0.9, albCeil: 0.82, grid: { intensity: 1.2, emit: { lampE: 0.75 } }, floor: { cls: 4, gloss: 0.12 }, fog: { length: 900, sunGlow: [1.0, 0.95, 0.85] }, water: { flat: 0, color: [0.2, 0.55, 0.65], body: 0.55, refl: 0.55, tint: [0.85, 0.95, 1.0] }, dress: { density: 0.35, clutter: [['Litter', 0.3]], floor: [['water', 1], ['scuff', 1], ['prints', 0.6]], base: [['grime2', 1]], wall: [['grimeBase', 1]] } },   // a bright Caribbean noon on teak and gloss white paint; below decks marble, brass and the engine room's work light

    towersite: { family: 'urban-ext', type: 'ext-day', exposure: 0.88, sunI: 1.5, sunColor: '#FFE8C8', ambI: 0.56, albCeil: 0.8, floor: { cls: 1, gloss: 0.08 }, fog: { length: 1100, sunGlow: [1.0, 0.88, 0.7] }, dust: 'wind', dress: { density: 0.75, clutter: [['PipeOffcut', 1.5], ['Carton', 0.6], ['CanLying', 0.4]], floor: [['grime', 2], ['water', 1], ['crack', 0.6], ['patch', 1], ['prints', 0.8]], base: [['grime2', 2], ['oil2', 0.6]], wall: [['grimeBase', 1]] } },   // a warm afternoon 170 m up: raw concrete, formwork and steel in a high clear light

    // 70 ghosttown

    // 71 lithiumsite

    // 72 commandcore

    toytown: { family: 'urban-ext', type: 'ext-day' }
  };

  // section 6: what each tier draws. Tiers change quality, never the lighting design (hard rule 5).
  LOOKS.tiers = {
    high:   { shadow: 4096, shadowType: 'pcfsoft', shadowSpan: 70, detail: 2, normalDetail: true, flashes: 4, post: true, msaa: 4, bloom: 5, vignette: true, dust: 1, density: 1 },
    medium: { shadow: 2048, shadowType: 'pcf', shadowSpan: 70, detail: 1, normalDetail: true, flashes: 4, post: true, msaa: 2, bloom: 3, vignette: true, dust: 1, density: 0.75 },
    low:    { shadow: 1024, shadowType: 'basic', shadowSpan: 45, detail: 0, normalDetail: false, flashes: 2, post: false, msaa: 0, bloom: 0, vignette: false, dust: 0.4, density: 0.5 },
    potato: { shadow: 0, shadowType: 'none', shadowSpan: 0, detail: -1, normalDetail: false, flashes: 1, post: false, msaa: 0, bloom: 0, vignette: false, dust: 0, density: 0.25 }
  };

  function isObj(v) { return v && typeof v === 'object' && !Array.isArray(v); }
  function merge(dst, src) {
    if (!src) return dst;
    for (var k in src) {
      if (isObj(src[k])) dst[k] = merge(isObj(dst[k]) ? dst[k] : {}, src[k]);
      else if (Array.isArray(src[k])) dst[k] = src[k].slice();
      else if (src[k] !== undefined) dst[k] = src[k];
    }
    return dst;
  }
  function lum(hex) {
    var h = String(hex || '#888888').replace('#', ''), n = parseInt(h.length === 3 ? h.replace(/./g, '$&$&') : h, 16);
    return (0.2126 * ((n >> 16) & 255) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255;
  }

  // a theme with no entry (a future map): family and scene type from its env
  LOOKS.guess = function (env) {
    env = env || {};
    var fog = env.fog || {};
    if (!env.sky) {
      var l = lum(fog.color || env.clear);
      if (l < 0.28) return { family: 'dark-int', type: 'int-dark' };
      if (l < 0.55) return { family: 'ind-int', type: 'int-ind' };
      return { family: 'civic-int', type: 'int-lit' };
    }
    var s = env.sun || [0.42, 0.82, 0.38], L = Math.sqrt(s[0] * s[0] + s[1] * s[1] + s[2] * s[2]) || 1;
    var up = s[1] / L;
    if (lum(env.sky[0]) < 0.2) return { family: 'mil-ext', type: 'ext-night' };
    return { family: 'urban-ext', type: up < 0.5 ? 'ext-dusk' : 'ext-day' };
  };

  // defaults <- family <- theme (deep merge); env is the theme's env (used when the theme has no entry)
  LOOKS.resolve = function (themeId, env) {
    var t = LOOKS.themes[themeId] || LOOKS.guess(env);
    var fam = t.family || LOOKS.defaults.family;
    var out = merge(merge(merge({}, LOOKS.defaults), LOOKS.families[fam] || {}), t);
    out.family = fam; out.themeId = themeId; out.guessed = !LOOKS.themes[themeId];
    return out;
  };
  LOOKS.tier = function (name) { return LOOKS.tiers[name] || LOOKS.tiers.high; };
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
