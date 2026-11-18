# factory: plain shapes, ranked

Columns: piece, kind, count, triangles, size (x*y*z m), centre in piece space, [palette cells], flags. "(unused?)" means the piece name does not appear in the theme layout file.

## Props and small things (under 2 m): plain boxes, sticks, low cylinders, blobs, clones (633)

```
Arm_A                      box   x1     12tri  1.8x0.12x1.8 m @(0,0.06,0)  [conc2]  flat
Arm_B                      box   x1     12tri  1.8x0.12x1.8 m @(0,0.06,0)  [conc2]  flat
Pallet_Bins                box   x1     12tri  1.8x0.14x1.8 m @(0,0.07,0)  [crate2]  flat
Pallet_Bottles             box   x1     12tri  1.8x0.14x1.8 m @(0,0.07,0)  [crate2]  flat
Pallet_Cans                box   x1     12tri  1.8x0.14x1.8 m @(0,0.07,0)  [crate2]  flat
Hazard_A                   card  x1      2tri  1.9x0x1.9 m @(0,0.03,0)  [hazard]  flat
Hazard_B                   card  x1      2tri  1.9x0x1.9 m @(0,0.03,0)  [hazard]  flat
Landmark_Booth             box   x1     12tri  1.4x0.2x1.6 m @(2.9,3.2,-1.2)  [steelDark]  flat
Arm_A                      card  x1      2tri  1.72x0x1.72 m @(0,0.12,0)  [hazard]  flat
Arm_B                      card  x1      2tri  1.72x0x1.72 m @(0,0.12,0)  [hazard]  flat
TrailWall                  box   x1     12tri  1.997x0.08x1 m @(1.25,4.24,0)  [ceil]  flat
Machine_Mill               box   x1     12tri  1.5x1.3x0.03 m @(-0.25,1.25,0.81)  [mullion]  flat
Line_Exit                  box   x1     12tri  1.24x0.08x1.42 m @(0,2.16,0)  [steelDark]  flat
Line_Feed                  box   x1     12tri  1.24x0.08x1.42 m @(0,2.16,0)  [steelDark]  flat
Line_Exit                  box   x1     12tri  0.06x1.41x1.22 m @(0.56,1.41,0)  [siding2]  flat
Line_Feed                  box   x1     12tri  0.06x1.41x1.22 m @(-0.56,1.41,0)  [siding2]  flat
Hazard_A                   card  x1      2tri  1.5x0x1.5 m @(0,0.03,0)  [conc2]  flat
Hazard_B                   card  x1      2tri  1.5x0x1.5 m @(0,0.03,0)  [conc2]  flat
Landmark_Press             prism x2     36tri  1.236x0.6x1.3 m @(1.3,9.6,0)  [steelDark]  flat
Wall_Win_A                 box   x1     12tri  1x1.4x1 m @(0,9.7,0)  [siding]  flat
Wall_Win_B                 box   x1     12tri  1x1.4x1 m @(0,9.7,0)  [siding]  flat
Wall_Win_Hose              box   x1     12tri  1x1.4x1 m @(0,9.7,0)  [siding]  flat
Wall_Win_Panel             box   x1     12tri  1x1.4x1 m @(0,9.7,0)  [siding]  flat
Wall_Win_Sign              box   x1     12tri  1x1.4x1 m @(0,9.7,0)  [siding]  flat
Wall_Win_Vent              box   x1     12tri  1x1.4x1 m @(0,9.7,0)  [siding]  flat
Arm_A                      card  x1      2tri  1.4x0x1.4 m @(0,0.13,0)  [conc2]  flat
Arm_B                      card  x1      2tri  1.4x0x1.4 m @(0,0.13,0)  [conc2]  flat
GateFrame                  box   x2     12tri  1.5x0.7x0.04 m @(0,4.65,0.72)  [label]  flat
Pallet_Bottles             box   x4     12tri  0.86x0.36x0.86 m @(-0.45,0.32,0.45)  [steel2]  flat clone x4
Machine_Mill               card  x1      2tri  1.4x1.2x0 m @(-0.25,1.25,0.83)  [screen2]  flat
Landmark_Press             card  x1      8tri  1.239x0x1.768 m @(-2.7,0.06,0.03)  [lampWarm]  flat
Landmark_Press             box   x1     12tri  1.8x0.6x0.02 m @(0,8.8,2.32)  [label]  flat
Landmark_Press             box   x1     12tri  0.04x0.9x1.2 m @(-3.68,1.05,0)  [soot]  flat
Conveyor_Exit              box   x1     12tri  1.04x0.08x1 m @(0,1.76,0)  [steelDark]  flat
Conveyor_Feed              box   x1     12tri  1.04x0.08x1 m @(0,1.76,0)  [steelDark]  flat
Corner                     card  x2      2tri  1x1.2x0 m @(0,0.6,0.51)  [hazard]  flat
Corner                     card  x2      2tri  0x1.2x1 m @(-0.51,0.6,0)  [hazard]  flat
Landmark_Press             card  x4      2tri  0.6x1.5x0 m @(-2.95,2.25,2.13)  [hazard]  flat clone x4
Conveyor_Exit              box   x2     12tri  1x0.796x0.07 m @(0,1.32,0.44)  [steel2]  flat
Conveyor_Feed              box   x2     12tri  1x0.796x0.07 m @(0,1.32,0.44)  [steel2]  flat
GateFrame                  box   x2     12tri  0.603x0.046x1.3 m @(-1.8,0.03,0)  [steelDark]  flat
Hatch                      card  x1      8tri  1.282x0x1.316 m @(-0.01,0.09,-1.8)  [pool2]  flat
CeilTruss                  prism x1     36tri  1.046x0.5x1.1 m @(0,-2.85,-3)  [steelDark]  flat
Pallet_Cans                prism x8     28tri  0.72x0.48x0.72 m @(-0.42,0.38,-0.42)  [tin]  flat clone x8
Stand                      box   x1     12tri  0.9x0.92x0.8 m @(0,0.46,0)  [crate]  flat
Crate_Cans                 box   x1     12tri  0.92x0.86x0.8 m @(0,0.43,0)  [crate]  flat
Crate_Closed               box   x1     12tri  0.92x0.86x0.8 m @(0,0.43,0)  [crate]  flat
Crate_Wheels               box   x1     12tri  0.92x0.86x0.8 m @(0,0.43,0)  [crate]  flat
Conveyor                   box   x1     12tri  1x0.08x0.76 m @(0,0.82,0)  [rubber]  flat
Machine_Lathe              box   x3     12tri  0.8x0.66x0.011 m @(-0.9,0.47,0.5)  [panelG]  flat clone x3
Hatch                      box   x1     12tri  1.2x0.6x0.04 m @(0,3.5,-2.6)  [label]  flat
Wall_Win_Vent              box   x1     12tri  0.84x0.85x0.16 m @(0,3.67,0.58)  [steelDark]  flat
Pallet_Bins                card  x3      2tri  0.4x0x1.8 m @(-0.6,0.14,0)  [crate]  flat clone x3
Pallet_Bottles             card  x3      2tri  0.4x0x1.8 m @(-0.6,0.14,0)  [crate]  flat clone x3
Pallet_Cans                card  x3      2tri  0.4x0x1.8 m @(-0.6,0.14,0)  [crate]  flat clone x3
ToolChest                  box   x1     12tri  0.8x0.88x0.56 m @(0,0.56,0)  [red]  flat
Wall_Col                   box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Panel                 box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Plain                 box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Win_A                 box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Win_B                 box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Win_Hose              box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Win_Panel             box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Win_Sign              box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Wall_Win_Vent              box   x1     12tri  0.994x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Landmark_Press             box   x1     12tri  0.726x1.012x0.726 m @(0,2.26,0)  [bin]  flat
Pallet_Bins                box   x4     12tri  0.561x0.782x0.561 m @(-0.42,0.53,0.42)  [bin]  flat clone x4
Machine_Lathe              box   x1     12tri  0.7x0.72x0.9 m @(-0.95,1.34,0)  [panel]  flat
Conveyor_Exit              box   x1     12tri  0.06x0.796x0.8 m @(0.46,1.32,0)  [siding2]  flat
Conveyor_Feed              box   x1     12tri  0.06x0.796x0.8 m @(-0.46,1.32,0)  [siding2]  flat
Line_Bomber                prism x2     28tri  0.84x0.18x0.84 m @(-1.8,0.09,-1.55)  [steelDark]  flat
Line_Crawler               prism x2     28tri  0.84x0.18x0.84 m @(-1.8,0.09,-1.55)  [steelDark]  flat
Line_Drone                 prism x2     28tri  0.84x0.18x0.84 m @(-1.8,0.09,-1.55)  [steelDark]  flat
Line_Gunner                prism x2     28tri  0.84x0.18x0.84 m @(-1.8,0.09,-1.55)  [steelDark]  flat
Wall_EndL                  box   x1     12tri  0.854x0.7x0.08 m @(0.07,10.05,0.54)  [roofEdge]  flat
Wall_EndR                  box   x1     12tri  0.854x0.7x0.08 m @(-0.07,10.05,0.54)  [roofEdge]  flat
Hazard_A                   card  x3      2tri  1.9x0x0.317 m @(0,0.03,0.79)  [ink]  flat clone x3
Hazard_B                   card  x3      2tri  0.317x0x1.9 m @(-0.79,0.03,0)  [ink]  flat clone x3
LineBot_Gunner             box   x1     12tri  0.66x0.92x0.66 m @(0,0.46,0)  [bin]  flat
LineBot_GunnerBare         box   x1     12tri  0.66x0.92x0.66 m @(0,0.46,0)  [bin]  flat
TestCage                   box   x1     12tri  0.901x0.92x0.901 m @(0,0.6,-0.2)  [bin]  flat
Landmark_Booth             box   x6     12tri  1x0.05x0.28 m @(3,0.52,2.16)  [grate]  flat clone x6
Wall_Win_A                 prism x1     24tri  0.994x1.1x0.12 m @(0,9.6,-0.56)  [ext,roofEdge]
Wall_Win_B                 prism x1     24tri  0.994x1.1x0.12 m @(0,9.6,-0.56)  [ext,roofEdge]
Wall_Win_Hose              prism x1     24tri  0.994x1.1x0.12 m @(0,9.6,-0.56)  [ext,roofEdge]
Wall_Win_Panel             prism x1     24tri  0.994x1.1x0.12 m @(0,9.6,-0.56)  [ext,roofEdge]
Wall_Win_Sign              prism x1     24tri  0.994x1.1x0.12 m @(0,9.6,-0.56)  [ext,roofEdge]
Wall_Win_Vent              prism x1     24tri  0.994x1.1x0.12 m @(0,9.6,-0.56)  [ext,roofEdge]
WeldScreen                 box   x4     12tri  0.2x1.7x0.03 m @(-0.32,1,0)  [curtain]  flat clone x4
Landmark_Press             box   x1     12tri  0.737x0.066x0.737 m @(0,2.8,0)  [bin2]  flat
Landmark_Press             card  x1      2tri  0x0.77x1 m @(-3.66,1.03,0)  [hot]  flat
Pallet_Bins                box   x4     12tri  0.569x0.051x0.569 m @(-0.42,0.95,0.42)  [bin2]  flat clone x4
Catwalk                    box   x2     12tri  1.8x0.24x0.2 m @(0,3.82,3.7)  [steel2]  flat
TestCage                   box   x1     12tri  0.984x0.06x0.984 m @(0,1.15,-0.2)  [bin2]  flat
CeilTruss                  card  x1     36tri  0.951x0.004x1 m @(0,-3.12,-3)  [lamp]  flat
Landmark_Booth             card  x2      2tri  1x0.6x0 m @(-2.5,4.6,2.15)  [screen]  flat
ToolChest                  box   x1     12tri  0.84x0.04x0.6 m @(0,1.02,0)  [steelDark]  flat
TestCage                   box   x1     12tri  1x0.5x0.04 m @(0,1.65,1.93)  [label]  flat
Wall_EndLR                 box   x1     12tri  0.714x0.7x0.08 m @(0,10.05,0.54)  [roofEdge]  flat
Arm_A                      prism x1     28tri  0.789x0.18x0.789 m @(0.35,0.21,-0.45)  [steelDark]  flat
Arm_B                      prism x1     28tri  0.811x0.18x0.811 m @(0.35,0.21,-0.45)  [steelDark]  flat
Machine_Lathe              box   x1     12tri  0.4x0.62x0.8 m @(1.15,1.29,0)  [panel]  flat
Line_Bomber                box   x1     12tri  0.7x0.6x0.7 m @(-3.6,0.3,-1.1)  [bin2]  flat
Line_Crawler               box   x1     12tri  0.7x0.6x0.7 m @(-3.6,0.3,-1.1)  [bin2]  flat
Line_Drone                 box   x1     12tri  0.7x0.6x0.7 m @(-3.6,0.3,-1.1)  [bin2]  flat
Line_Gunner                box   x1     12tri  0.7x0.6x0.7 m @(-3.6,0.3,-1.1)  [bin2]  flat
Landmark_Press             box   x1     12tri  0.594x0.828x0.594 m @(4.3,0.41,-1.2)  [bin]  flat
Landmark_Press             box   x1     12tri  0.761x0.828x0.761 m @(4.1,0.41,-2.2)  [bin]  flat
Landmark_Press             box   x1     12tri  0.837x0.828x0.837 m @(3.6,0.41,-2.9)  [bin]  flat
Wall_Panel                 box   x1     12tri  0.42x1.1x0.25 m @(-0.15,1.55,0.65)  [panel]  flat
Wall_Win_Panel             box   x1     12tri  0.42x1.1x0.25 m @(-0.15,1.55,0.65)  [panel]  flat
Wall_Win_Sign              card  x1      2tri  0.6x1.1x0 m @(0,4.65,0.51)  [ink]  flat
Landmark_RobotRack         prism x4     28tri  0.63x0.045x0.63 m @(-2.2,0.95,0)  [tin2]  flat clone x4
LineBot_Gunner             box   x1     12tri  0.67x0.06x0.67 m @(0,0.95,0)  [bin2]  flat
LineBot_GunnerBare         box   x1     12tri  0.67x0.06x0.67 m @(0,0.95,0)  [bin2]  flat
TestCage                   box   x1     12tri  0.915x0.06x0.915 m @(0,1.09,-0.2)  [bin2]  flat
Landmark_Booth             box   x4     12tri  1x0.05x0.28 m @(3,0.25,2.46)  [grate]  flat clone x4
Landmark_Press             card  x1      2tri  1.6x0.4x0 m @(0,8.8,2.33)  [ink]  flat
Crate_Cans                 card  x1      2tri  0.86x0x0.74 m @(0,0.8,0)  [crate2]  flat
Crate_Wheels               card  x1      2tri  0.86x0x0.74 m @(0,0.8,0)  [crate2]  flat
```
513 more not listed.

## Drawings, posters, signs, painted pictures made of a few flat shapes (1)

```
Hatch                      drawing x1     20tri  2.38x0x2.3 m @(-0.01,0.09,-1.83)  [pool,pool2]  2 shapes
```

## Big plain faces and blocks (2 m and over) (227)

```
Backdrop_Works             blob  x1     52tri  23.398x26x24 m @(-40,11,-30)  [far]  flat
Backdrop_Works             box   x1     12tri  15.419x19.903x21.118 m @(-4.43,7.94,-11.16)  [far]  flat
Backdrop_Works             box   x1     12tri  19.524x17.359x21.394 m @(-102.24,6.68,-10.7)  [far2]  flat
Backdrop_Works             box   x1     12tri  19.639x16.653x20.739 m @(70.69,6.32,-10.37)  [far]  flat
Backdrop_Works             box   x1     12tri  21.539x17.713x15.26 m @(15.05,6.84,-7.63)  [far2]  flat
Backdrop_Works             box   x1     12tri  22.93x14.595x16.427 m @(-41.51,5.27,-8.21)  [far]  flat
Backdrop_Works             box   x1     12tri  15.907x18.858x19.248 m @(-21.09,7.43,-9.92)  [far2]  flat
Backdrop_Works             box   x1     12tri  21.624x16.774x15.625 m @(113.52,6.36,-8.41)  [far]  flat
Backdrop_Works             box   x1     12tri  19.656x17.057x18.399 m @(-81.65,6.52,-9.5)  [far]  flat
Backdrop_Works             box   x1     12tri  20.191x17.862x17.698 m @(91.61,6.91,-9.15)  [far2]  flat
Backdrop_Works             box   x1     12tri  16.847x17.091x18.439 m @(-62.4,6.53,-9.82)  [far2]  flat
Backdrop_Works             box   x1     12tri  16.902x15.452x13.641 m @(51.42,5.73,-7.42)  [far2]  flat
Backdrop_Works             box   x1     12tri  15.15x17.2x14.176 m @(34.4,6.57,-7.39)  [far]  flat
Backdrop_Works             prism x1     36tri  10.271x3x10.8 m @(70,28.5,-12)  [far]  flat
Backdrop_Works             prism x1     36tri  9.511x7x10 m @(70,23.5,-12)  [far2]  flat
Backdrop_Works             box   x2     12tri  1.6x32x1.6 m @(34,14,3.2)  [beam2]  flat
Backdrop_Works             box   x1     12tri  24x2.5x2.2 m @(24,31.25,3.2)  [beam]  flat
Backdrop_Works             prism x4     28tri  3.2x26x3.2 m @(-79.08,28.05,-9.35)  [brick2]  flat clone x4
Landmark_Press             box   x1     12tri  7.04x0.15x4.64 m @(0,8.27,0)  [beam2]  flat
Landmark_Press             box   x1     12tri  7x1.7x4.6 m @(0,8.45,0)  [beam]  flat
Hatch                      box   x2     12tri  0.18x6.04x4.27 m @(0.86,7.34,-0.59)  [siding2]  flat
GateFrame                  box   x1     12tri  4.8x6.33x0.5 m @(0,7.27,0)  [siding]  flat
Landmark_Press             box   x1     12tri  6.8x1.3x4.4 m @(0,0.65,0)  [steelDark]  flat
Landmark_Booth             box   x1     12tri  5.8x0.15x4.7 m @(-0.55,5.68,0)  [steelDark]  flat
Landmark_Booth             prism x1     24tri  5.5x1.2x4.4 m @(-0.55,3.6,0)  [panel,steelDark]
Landmark_Booth             box   x1     12tri  5.5x0.3x4.4 m @(-0.55,5.45,0)  [panel]  flat
Landmark_Booth             box   x1     12tri  5.4x1.1x4.3 m @(-0.55,4.75,0)  [screen2]  flat
Backdrop_Works             card  x1      5tri  22.93x2.6x0 m @(-41.51,13.86,0.02)  [far2]  flat
Backdrop_Works             card  x1      5tri  21.624x2.6x0 m @(113.52,16.04,-0.58)  [far2]  flat
Backdrop_Works             card  x1      5tri  21.539x2.6x0 m @(15.05,16.99,0.02)  [far]  flat
CeilTruss                  card  x1     14tri  6x0x5.817 m @(-0.06,-9.98,-2.99)  [pool]  flat
Backdrop_Works             card  x1      5tri  20.191x2.6x0 m @(91.61,17.14,-0.28)  [far]  flat
Backdrop_Works             card  x1      5tri  19.657x2.6x0 m @(-81.65,16.35,-0.28)  [far2]  flat
Backdrop_Works             card  x1      5tri  19.639x2.6x0 m @(70.69,15.94,0.02)  [far2]  flat
Backdrop_Works             card  x1      5tri  19.524x2.6x0 m @(-102.24,16.66,0.02)  [far]  flat
Landmark_Press             box   x1     12tri  5.2x0.3x3.4 m @(0,1.45,0)  [steel2]  flat
Backdrop_Works             box   x4     12tri  1.2x22.032x1.2 m @(73.15,9,-8.85)  [far2]  flat clone x4
Backdrop_Works             box   x1     12tri  4x4x2.8 m @(24,28,3.2)  [hazard]  flat
Backdrop_Works             card  x1      4tri  16.902x2.6x0 m @(51.42,14.75,-0.58)  [far]  flat
Backdrop_Works             card  x1      4tri  16.847x2.6x0 m @(-62.4,16.37,-0.58)  [far]  flat
Backdrop_Works             card  x1      4tri  15.907x2.6x0 m @(-21.09,18.16,-0.28)  [far]  flat
Backdrop_Works             card  x1      4tri  15.419x2.6x0 m @(-4.43,19.19,-0.58)  [far2]  flat
Backdrop_Works             card  x1      4tri  15.15x2.6x0 m @(34.4,16.47,-0.28)  [far2]  flat
Landmark_RobotRack         box   x3     12tri  5.9x0.04x1.56 m @(0,0.26,0)  [grate]  flat clone x3
Landmark_Press             box   x1     12tri  4.9x1.2x2.6 m @(0,5,0)  [steel2]  flat
Hatch                      box   x1     12tri  1.8x6.02x0.56 m @(0,7.34,1.25)  [siding2]  flat
Backdrop_Works             blob  x4     56tri  7.789x6.3x6.075 m @(-72.88,48.05,-9.51)  [smoke]  flat clone x4
Block_Arrow                box   x1     12tri  1x10.4x1 m @(0,5.2,0)  [block]  flat
Block_Num                  box   x1     12tri  1x10.4x1 m @(0,5.2,0)  [block]  flat
Block_Plain                box   x1     12tri  1x10.4x1 m @(0,5.2,0)  [block]  flat
```
177 more not listed.

## Whole pieces under 80 triangles (13)

```
Block_Arrow                slab  x1     37tri  1x10.4x1.01 m  []  whole piece
Block_Num                  slab  x1     48tri  1x10.4x1.03 m  []  whole piece
Block_Plain                slab  x1     32tri  1x10.4x1.01 m  []  whole piece
Hazard_A                   slab  x1     10tri  1.9x0.01x1.9 m  []  whole piece
Hazard_B                   slab  x1     10tri  1.9x0.01x1.9 m  []  whole piece
LineBot_GunnerBare         slab  x1     36tri  0.67x0.98x0.67 m  []  whole piece
Crate_Closed               slab  x1     36tri  0.93x0.86x0.81 m  []  whole piece
Stand                      slab  x1     36tri  0.91x0.92x0.81 m  []  whole piece
Line_Cleat                 slab  x1     12tri  0.06x0.03x0.88 m  []  whole piece
Belt_Cleat                 slab  x1     12tri  0.06x0.03x0.72 m  []  whole piece
Item_Wheels                slab  x1     76tri  0.7x0.1x0.37 m  []  whole piece
Crate_Lid                  slab  x1     16tri  0.64x0.5x0.52 m  []  whole piece
Item_Can                   slab  x1     56tri  0.54x0.34x0.54 m  []  whole piece
```
