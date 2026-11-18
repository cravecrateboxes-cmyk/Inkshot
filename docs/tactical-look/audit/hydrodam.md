# hydrodam: plain shapes, ranked

Columns: piece, kind, count, triangles, size (x*y*z m), centre in piece space, [palette cells], flags. "(unused?)" means the piece name does not appear in the theme layout file.

## Props and small things (under 2 m): plain boxes, sticks, low cylinders, blobs, clones (800)

```
Dam_Wall                   box   x8      8tri  0.7x1.6x1.38 m @(-10.5,83.2,-7.73)  [concS]  flat clone x8
Dam_Wall                   box   x6      2tri  1.1x1.3x0.12 m @(-6,22.65,2.12)  [hazK]  flat clone x6
Crane_Girder               box   x2     12tri  1.995x1.195x0.635 m @(0,1.57,1.5)  [craneY]  flat
Landmark_GantryTop         box   x1     12tri  1.684x0.072x1.484 m @(3.8,8.59,1.9)  [craneYD]  flat
Landmark_Unit              box   x2     12tri  0.893x1.693x0.027 m @(0,1.05,-3.01)  [genGD]  flat
Transformer                box   x8     12tri  0.059x1.639x0.459 m @(-1,1.42,1.01)  [steel]  flat clone x8
Cabinet                    card  x3     12tri  0.869x1.949x0.004 m @(-1,1.17,0.38)  [creamD]  flat clone x3
Transformer                box   x6     12tri  0.056x1.636x0.456 m @(-0.75,1.42,1.02)  [galv]  flat clone x6
Landmark_Unit              box   x1     12tri  0.8x1.58x0.01 m @(0,1.05,-3.04)  [genG]  flat
Landmark_Unit              box   x1     12tri  0.798x1.578x0.008 m @(0,1.05,3.04)  [genG]  flat
GateFrame                  box   x1     12tri  1.08x0.15x1.08 m @(2,3.67,0)  [concL]  flat
Jersey                     prism x1     28tri  1.94x0.81x0.6 m @(0,0.41,0)  [conc]  flat
GateFrame                  box   x1     12tri  1.069x0.139x1.069 m @(-2,3.67,0)  [concL]  flat
Par_A                      prism x1     20tri  0.997x0.19x1.1 m @(0,1.04,0)  [concL]  flat
Par                        prism x1     20tri  0.997x0.19x1.1 m @(0,1.04,0)  [concL]  flat
Par_Ring                   prism x1     20tri  0.997x0.19x1.1 m @(0,1.04,0)  [concL]  flat
Par_Sign                   prism x1     20tri  0.997x0.19x1.1 m @(0,1.04,0)  [concL]  flat
PH_Door                    prism x1     20tri  0.997x0.8x1.12 m @(0,11.6,0.06)  [conc]  flat
PH_Pier                    prism x1     20tri  0.997x0.8x1.12 m @(0,11.6,0.06)  [conc]  flat
PH_Win                     prism x1     20tri  0.997x0.8x1.12 m @(0,11.6,0.06)  [conc]  flat
GasRack                    box   x1     12tri  1.755x0.047x0.555 m @(0,0.02,0)  [craneYD]  flat
Transformer                box   x2     12tri  0.07x1.65x0.47 m @(-0.5,1.42,1.01)  [steel]  flat
PH_Door                    box   x1     12tri  1.1x0.1x0.82 m @(0,3,0.89)  [steelD]  flat
PH_Roof                    card  x6      2tri  0.7x0.9x0 m @(-2.5,0.95,1)  [glass]  flat clone x6
Rock_A                     box   x1     12tri  0.997x0.209x0.873 m @(0,3.51,-0.06)  [concL]  flat
Rock_B                     box   x1     12tri  0.997x0.209x0.873 m @(0,3.51,-0.06)  [concL]  flat
Rock_C                     box   x1     12tri  0.997x0.209x0.873 m @(0,3.51,-0.06)  [concL]  flat
Dam_Wall                   box   x5     12tri  0.595x0.795x0.435 m @(-12,85.15,-7.2)  [conc]  flat clone x5
Landmark_Runner            box   x3      8tri  1.4x0.12x0.43 m @(3,0.18,2.17)  [genGD]  flat clone x3
Transformer                box   x1     12tri  0.07x1.65x0.47 m @(-0.25,1.42,-1.01)  [galv]  flat
Transformer                box   x1     12tri  0.07x1.65x0.47 m @(0.75,1.42,-1.01)  [galv]  flat
Dam_Wall                   box   x4     12tri  0.589x0.789x0.429 m @(-9,85.15,-7.2)  [conc]  flat clone x4
Landmark_Unit              card  x2     12tri  0.759x1.149x0.004 m @(-2,0.88,3.9)  [steelD]  flat
Landmark_GantryTop         prism x1     14tri  1.3x1.1x0.06 m @(3.8,7.5,2.57)  [craneYD,glass,glassL]
Breaker                    box   x1     12tri  0.115x1.197x0.595 m @(-0.8,0.6,0)  [galv]  flat
Breaker                    box   x1     12tri  0.109x1.195x0.589 m @(0.8,0.6,0)  [galv]  flat
PH_Roof_B                  prism x1     28tri  0.995x0.145x0.995 m @(2,1.27,0)  [galvD]  flat
PH_Roof_B                  prism x1     28tri  0.984x0.134x0.984 m @(-2,1.27,0)  [galvD]  flat
Landmark_CraneMid          prism x1     14tri  1.3x1.05x0.06 m @(3.6,-0,-2.17)  [craneYD,glass,glassL]
GasRack                    box   x1     12tri  0.055x1.347x0.495 m @(-0.85,0.67,0)  [craneY]  flat
Landmark_Gantry            card  x1      2tri  0x0.72x1.32 m @(4.73,4.7,0)  [paperW]  flat
GasRack                    box   x1     12tri  0.049x1.345x0.489 m @(0.85,0.67,0)  [craneY]  flat
Unit_Top                   box   x1     12tri  0.691x0.891x0.035 m @(0,3.05,1.37)  [genGD]  flat
Crane_End                  box   x1     12tri  0.615x0.035x0.997 m @(-0.7,1.5,0)  [hazY]  flat
Landmark_Runner            box   x1      8tri  1.4x0.12x0.43 m @(3,0.18,1.06)  [genG]  flat
Landmark_Runner            box   x1      8tri  1.4x0.12x0.43 m @(3,0.18,-1.14)  [genG]  flat
Landmark_Runner            blob  x1     52tri  0.867x0.889x0.889 m @(0,1.7,0)  [steelD]  flat
Backdrop_Cliff_A           prism x1     14tri  1.871x0.794x1.763 m @(4.8,42.83,-14)  [pineD,pineL]
Backdrop_Cliff_A           prism x1     14tri  1.79x0.768x1.824 m @(-7.63,15.23,-4)  [pineD,pineL]
Landmark_Runner            prism x2     24tri  1x0.5x0.4 m @(-3.3,0.25,-2)  [craneYD]  flat
Backdrop_Cliff_A           box   x1     10tri  1.535x0.589x1.638 m @(-8.6,14.46,-3.69)  [pine,pineD,pineL]
HallLamp                   prism x1     36tri  0.84x0.38x0.799 m @(0,-1.61,0)  [galv]  flat
Hall_Col                   box   x1     12tri  0.988x0.494x0.043 m @(0,8.27,0.8)  [craneYD]  flat
Hall_Door                  box   x1     12tri  0.988x0.494x0.043 m @(0,8.27,0.8)  [craneYD]  flat
Hall_Panel                 box   x1     12tri  0.988x0.494x0.043 m @(0,8.27,0.8)  [craneYD]  flat
Hall_Pen                   box   x1     12tri  0.988x0.494x0.043 m @(0,8.27,0.8)  [craneYD]  flat
Hall_Win                   box   x1     12tri  0.988x0.494x0.043 m @(0,8.27,0.8)  [craneYD]  flat
YardGantry                 box   x1     12tri  1.996x0.244x0.022 m @(0,9,0)  [galv]  flat
Hall_Win                   card  x1      6tri  0.76x1.8x0 m @(0,7.7,0.36)  [glass,glassL]
Unit_Top                   box   x1     12tri  0.598x0.798x0.008 m @(0,3.05,1.39)  [steel]  flat
CableReel                  blob  x1     52tri  0.505x0.755x0.775 m @(0,0.5,0)  [cableB]  flat
Rock_A                     prism x1     14tri  1.935x0.665x1.613 m @(-0.04,10.4,-0.54)  [pine,pineD,pineL]
Hall_Panel                 card  x1     12tri  0.599x1.039x0.004 m @(0,1.3,0.7)  [redD]  flat
Landmark_Gantry            blob  x4     44tri  0.4x0.6x0.6 m @(-4.4,0.32,2.45)  [steelD]  flat clone x4
Backdrop_Cliff_A           box   x1     10tri  1.118x0.635x1.564 m @(7.78,14.15,-3.11)  [pine,pineD,pineL]
Landmark_GantryTop         card  x2      6tri  0x1x1 m @(3,7.45,1.9)  [glass,glassL]
Hall_Col                   box   x2     12tri  0.986x0.024x0.354 m @(0,8.01,0.8)  [craneYD]  flat
Hall_Door                  box   x2     12tri  0.986x0.024x0.354 m @(0,8.01,0.8)  [craneYD]  flat
Hall_Panel                 box   x2     12tri  0.986x0.024x0.354 m @(0,8.01,0.8)  [craneYD]  flat
Hall_Pen                   box   x2     12tri  0.986x0.024x0.354 m @(0,8.01,0.8)  [craneYD]  flat
Hall_Win                   box   x2     12tri  0.986x0.024x0.354 m @(0,8.01,0.8)  [craneYD]  flat
HallLamp                   prism x1     36tri  0.717x0.024x0.754 m @(0,-1.82,0)  [lampW]  flat
F_Rails                    card  x1     40tri  0.997x0x1.197 m @(0,0,0)  [concD,hazK,hazY]
Landmark_Gantry            blob  x4     44tri  0.389x0.589x0.589 m @(-4.4,0.32,3.55)  [steelD]  flat clone x4
YardGantry                 box   x2     12tri  1.994x0.024x0.174 m @(0,8.86,0)  [galv]  flat
Landmark_CraneMid          card  x2      6tri  0x0.95x1 m @(4.4,-0.05,-1.5)  [glass,glassL]
GateFrame                  box   x1     12tri  0.997x0.4x0.048 m @(0,4.5,-0.53)  [paperW]  flat
Par_Sign                   card  x1      2tri  0.77x0.73x0 m @(0,1.95,0.6)  [paperW]  flat
Backdrop_Cliff_A           box   x1     10tri  1.363x0.528x1.232 m @(-8.12,15.51,-4.29)  [pine,pineD,pineL]
Backdrop_Cliff_A           prism x1     14tri  1.474x0.603x1.401 m @(2.35,16.82,-3.92)  [pine,pineD,pineL]
Backdrop_Cliff_B           prism x1     14tri  1.71x0.833x1.917 m @(-4.95,28.5,-8.03)  [pine,pineD,pineL]
Toolbox                    box   x1     12tri  0.735x0.025x0.495 m @(0,1.22,0)  [rubber]  flat
PH_Roof_B                  prism x1     28tri  0.7x0.9x0.7 m @(2,0.75,0)  [galv]  flat
Backdrop_Cliff_A           prism x1     14tri  1.977x0.777x1.692 m @(-5.66,43.64,-14.01)  [pine,pineD,pineL]
Backdrop_Cliff_B           prism x1     14tri  1.644x0.828x1.999 m @(-2.03,15.63,-3.97)  [pine,pineD,pineL]
PH_Roof_B                  prism x1     28tri  0.689x0.889x0.689 m @(-2,0.75,0)  [galv]  flat
Backdrop_Cliff_B           prism x1     14tri  1.769x0.806x1.882 m @(8.23,29.79,-7.97)  [pine,pineD,pineL]
Backdrop_Cliff_B           prism x1     14tri  1.835x0.776x1.816 m @(2.06,43.43,-14.09)  [pine,pineD,pineL]
Backdrop_Cliff_B           prism x1     14tri  1.908x0.727x1.774 m @(4.54,15.16,-4.05)  [pine,pineD,pineL]
Par_A                      card  x1      6tri  0.997x0.95x0 m @(0,0.47,0.5)  [conc,concS]
Par                        card  x1      6tri  0.997x0.95x0 m @(0,0.47,0.5)  [conc,concS]
Par_Ring                   card  x1      6tri  0.997x0.95x0 m @(0,0.47,0.5)  [conc,concS]
Par_Sign                   card  x1      6tri  0.997x0.95x0 m @(0,0.47,0.5)  [conc,concS]
Backdrop_Cliff_B           box   x1     10tri  1.154x0.532x1.173 m @(2.61,43.7,-14.52)  [pine,pineD,pineL]
Backdrop_Cliff_A           box   x1     10tri  1.573x0.683x1.585 m @(-6.4,42.25,-14.1)  [pine,pineD,pineL]
Rock_A                     prism x1     14tri  1.319x0.562x1.385 m @(-0.14,11.24,-0.42)  [pine,pineD,pineL]
Dam_Wall                   box   x4     12tri  0.44x0.55x0.36 m @(-9,90.33,-8.9)  [steelD]  flat clone x4
Backdrop_Cliff_B           box   x1     10tri  1.561x0.625x1.497 m @(-8.27,42.26,-14.66)  [pine,pineD,pineL]
Backdrop_Cliff_B           box   x1     10tri  1.575x0.692x1.325 m @(8.43,28.87,-8.67)  [pine,pineD,pineL]
Landmark_Runner            box   x1     12tri  0.518x1.13x0.877 m @(1.25,1.82,-0.44)  [steel]  flat
Landmark_Runner            box   x1     12tri  0.873x1.13x0.522 m @(-0.26,1.82,-1.34)  [steelL]  flat
Landmark_Runner            box   x1     12tri  0.571x1.13x0.861 m @(-1.38,1.82,0.07)  [steel]  flat
Landmark_Runner            box   x1     12tri  0.892x1.13x0.636 m @(-0.09,1.82,1.39)  [steelL]  flat
Landmark_Runner            box   x1     12tri  0.692x1.13x0.911 m @(1.37,1.82,0.24)  [steel]  flat
Landmark_Runner            box   x1     12tri  0.804x1.13x0.84 m @(0.93,1.82,-1.04)  [steelL]  flat
Landmark_Runner            box   x1     12tri  0.916x1.13x0.742 m @(0.39,1.82,-1.34)  [steel]  flat
Landmark_Runner            box   x1     12tri  0.834x1.13x0.746 m @(-0.93,1.82,-1.03)  [steel]  flat
Landmark_Runner            box   x1     12tri  0.784x1.13x0.907 m @(-1.3,1.82,-0.54)  [steelL]  flat
Landmark_Runner            box   x1     12tri  0.676x1.13x0.847 m @(-1.12,1.82,0.78)  [steelL]  flat
Landmark_Runner            box   x1     12tri  0.886x1.13x0.815 m @(-0.68,1.82,1.23)  [steel]  flat
Landmark_Runner            box   x1     12tri  0.868x1.13x0.597 m @(0.61,1.82,1.19)  [steel]  flat
Landmark_Runner            box   x1     12tri  0.833x1.13x0.851 m @(1.15,1.82,0.81)  [steelL]  flat
Backdrop_Cliff_A           box   x1     10tri  1.515x0.677x1.678 m @(-7.58,14.32,-4.64)  [pine,pineD,pineL]
Backdrop_Cliff_B           box   x1     10tri  1.39x0.616x1.399 m @(4.31,13.84,-4.88)  [pine,pineD,pineL]
Backdrop_Cliff_B           box   x1     10tri  1.576x0.642x1.306 m @(2.96,42.45,-13.66)  [pine,pineD,pineL]
Backdrop_Cliff_A           prism x1     14tri  1.553x0.556x1.35 m @(-5.68,44.91,-14.01)  [pine,pineD,pineL]
Hall_Col                   box   x1     12tri  0.984x0.032x0.312 m @(0,4.22,0.68)  [galvD]  flat
Hall_Door                  box   x1     12tri  0.984x0.032x0.312 m @(0,4.22,0.68)  [galvD]  flat
Hall_Panel                 box   x1     12tri  0.984x0.032x0.312 m @(0,4.22,0.68)  [galvD]  flat
Hall_Pen                   box   x1     12tri  0.984x0.032x0.312 m @(0,4.22,0.68)  [galvD]  flat
```
680 more not listed.

## Drawings, posters, signs, painted pictures made of a few flat shapes (20)

```
Drums_A                    drawing x1     20tri  0.93x0x0.9 m @(0,0.87,0)  [steelD]  2 shapes
Toolbox                    drawing x1     60tri  0.68x0.73x0 m @(0,0.55,0.26)  [redD]  5 shapes
F_Keep                     drawing x1     90tri  1.02x0x0.42 m @(0.47,0.01,0.13)  [ink,paperW]  8 shapes
Hall_Panel                 drawing x1     30tri  0.48x0.7x0.01 m @(0,1.35,0.71)  [glass,glassL,redD]  2 shapes
F_Keep                     drawing x1     96tri  0.82x0x0.41 m @(-0.55,0.01,0.13)  [ink,paperW]  8 shapes
GateFrame                  drawing x1     56tri  0.92x0.34x0.01 m @(0,4.5,-0.56)  [ink,paperW]  6 shapes
PH_Door                    drawing x1      8tri  0.46x0.49x0.01 m @(0,3.54,0.51)  [craneYD,hazK,hazY,ink]  5 shapes
Stand                      drawing x1     36tri  0.8x0.27x0 m @(0,0.31,0.4)  [redD]  3 shapes
F_Bund                     drawing x1     69tri  0.66x0x0.21 m @(-0.16,0.16,2.27)  [hazY]  5 shapes
Hall_Door                  drawing x1     56tri  0.56x0.24x0.01 m @(0,2.76,0.53)  [ink,paperW]  6 shapes
GateShutter                drawing x1     45tri  0.58x0.23x0 m @(0.26,1.71,0.06)  [hazK]  4 shapes
GateShutter                drawing x1     48tri  0.46x0.22x0 m @(-0.32,1.71,0.06)  [hazK]  4 shapes
Transformer_Top            drawing x1      4tri  0.32x0.28x0.01 m @(-0.6,1.43,0.76)  [craneYD,hazY,ink,paperW]  4 shapes
Landmark_GantryTop         drawing x1    119tri  0.55x0.12x0 m @(-1,2.9,0.37)  [paperW]  8 shapes
Stoplogs                   drawing x1    104tri  0.54x0.12x0 m @(0,0.7,0.43)  [paperW]  7 shapes
Crate_B                    drawing x1     53tri  0.43x0.12x0 m @(0,0.31,0.39)  [ink]  4 shapes
Crate_A                    drawing x1     89tri  0.39x0.12x0 m @(0,0.4,0.43)  [ink]  5 shapes
F_Bund                     drawing x1     16tri  0.21x0x0.2 m @(0.39,0.16,2.27)  [hazY]  2 shapes
Landmark_Unit              drawing x1     28tri  0.23x0.12x0 m @(0,1.56,-3.05)  [paperW]  3 shapes
Landmark_Unit              drawing x1     28tri  0.23x0.12x0 m @(-0,1.56,3.05)  [paperW]  3 shapes
```

## Big plain faces and blocks (2 m and over) (257)

```
Backdrop_Ridge_A           prism x1     18tri  220x125.816x120 m @(0,52.91,-60)  [pine,pineD,rockL]
Backdrop_Ridge_B           prism x1     18tri  220x123.813x120 m @(0,51.91,-60)  [pine,pineD,rockL]
Dam_Spill                  box   x2     12tri  3.2x96x28.1 m @(-10.4,40,-3.75)  [conc]  flat
Dam_Spill                  prism x1     12tri  17.6x87x31.297 m @(0,37.5,6.95)  [concD]  flat
Backdrop_Cliff_A           prism x1     32tri  20x50.287x23.421 m @(0,15.53,-10.29)  [pine,pineD,rock,rockD]
Backdrop_Cliff_B           prism x1     34tri  20x50.504x23.439 m @(0,15.33,-10.28)  [pine,pineD,rock,rockD]
Dam_Wall                   box   x1     12tri  23.995x0.545x9.395 m @(0,84.28,-11.7)  [concL]  flat
Dam_Wall                   box   x1     12tri  23.994x0.024x5.794 m @(0,84.57,-12.5)  [rubber]  flat
Dam_Spill                  box   x1     12tri  17.195x0.595x7.995 m @(0,87.2,-11.4)  [concL]  flat
Dam_Wall                   prism x4     16tri  1.8x72x20.213 m @(-9,28,3.67)  [concD,concS,rockD]  clone x4
PH_Roof                    box   x1     12tri  7.995x0.297x7.995 m @(0,0.15,0)  [concD]  flat
PH_Roof_B                  box   x1     12tri  7.995x0.297x7.995 m @(0,0.15,0)  [concD]  flat
Dam_Spill                  prism x3     12tri  6.6x87x31.297 m @(3.3,37.5,7.6)  [foam,waterL]  clone x3
Dam_Spill                  prism x2     12tri  6.6x87x31.297 m @(5.5,37.5,7.3)  [foam,water,waterL]
Dam_Spill                  prism x1      8tri  4.4x67x18.607 m @(6.6,47.5,1.11)  [foam,waterL]
Dam_Spill                  prism x1     12tri  6.6x87x31.297 m @(-1.1,37.5,7.3)  [foam,water]
Dam_Wall                   box   x1      2tri  1.995x27.077x4.207 m @(0.06,56.4,-4.72)  [concW]  flat
Dam_Wall                   box   x1      2tri  1.942x26.028x3.858 m @(6.52,59.04,-5.14)  [concW]  flat
Dam_Spill                  box   x1      2tri  2.2x16x3.913 m @(7.7,68,-4.06)  [waterL]  flat
Dam_Wall                   box   x1      2tri  1.224x38.676x5.866 m @(2.85,58.3,-4.76)  [concW]  flat
Dam_Spill                  box   x1      2tri  2.2x14x7.09 m @(-7.7,7,14.11)  [foam]  flat
Dam_Wall                   box   x1      2tri  1.412x30.868x4.622 m @(10.04,58.66,-5)  [concW]  flat
Dam_Wall                   box   x1      2tri  1.589x26.642x3.708 m @(-11.28,62.66,-5.66)  [concW]  flat
Dam_Wall                   box   x1      2tri  1.685x23.1x3.108 m @(-7.58,64.43,-5.96)  [concW]  flat
Dam_Spill                  prism x1      8tri  4.4x66x25.355 m @(-6.6,27,10.27)  [foam,water,waterL]
Dam_Wall                   box   x1     12tri  23.984x1.034x0.584 m @(0,85.07,-15.7)  [conc]  flat
GateFrame                  box   x1     12tri  2.995x8.245x0.997 m @(0,7.88,0)  [conc]  flat
Dam_Wall                   box   x1      2tri  0.878x32.568x5.826 m @(-4.06,48.38,-3.24)  [concW]  flat
ControlRoom                box   x1     12tri  5.795x0.077x3.495 m @(0,0.04,-0.15)  [steelD]  flat
Dam_Spill                  box   x1     12tri  17.189x1.089x0.189 m @(0,88.05,-7.45)  [galv]  flat
Dam_Spill                  box   x1      2tri  2.2x6x5.6 m @(7.7,-3,20.3)  [waterL]  flat
Dam_Spill                  box   x2      8tri  4x1.6x7.4 m @(-10.4,92.8,-10.9)  [brickD,steelD]
Dam_Spill                  prism x1     14tri  9.36x7.143x9.036 m @(-8.47,2.8,21.81)  [foam]  flat
ControlRoom                box   x1     12tri  5.789x2.809x0.109 m @(0,1.49,-1.84)  [cream]  flat
Dam_Spill                  prism x1     14tri  8.997x6.755x7.391 m @(-4.66,3.51,25.85)  [foam]  flat
Landmark_CraneMid          box   x2     12tri  9.995x1.195x0.635 m @(0,1.57,1.5)  [craneY]  flat
Dam_Spill                  prism x1     14tri  6.2x4.77x5.705 m @(4.21,4.13,24.52)  [foam]  flat
PH_Roof                    box   x1      8tri  6.2x0.6x2.2 m @(0,1.9,0)  [steel]  flat
Dam_Wall                   box   x1     12tri  24x0.17x0.5 m @(0,85.64,-7.2)  [concL]  flat
GateFrame                  box   x1     12tri  0.995x11.997x0.997 m @(-2,6,0)  [conc]  flat
Hall_Col                   box   x1     12tri  0.997x11.997x0.896 m @(0,6,-0.05)  [creamD]  flat
Hall_Door                  box   x1     12tri  0.997x11.997x0.896 m @(0,6,-0.05)  [creamD]  flat
Hall_End                   box   x1     12tri  0.997x11.997x0.896 m @(0,6,-0.05)  [creamD]  flat
Hall_Panel                 box   x1     12tri  0.997x11.997x0.896 m @(0,6,-0.05)  [creamD]  flat
Hall_Pen                   box   x1     12tri  0.997x11.997x0.896 m @(0,6,-0.05)  [creamD]  flat
Hall_Win                   box   x1     12tri  0.997x11.997x0.896 m @(0,6,-0.05)  [creamD]  flat
PH_Door                    box   x1     12tri  0.997x11.997x0.876 m @(0,6,-0.06)  [brickD]  flat
PH_Pier                    box   x1     12tri  0.997x11.997x0.876 m @(0,6,-0.06)  [brickD]  flat
PH_Win                     box   x1     12tri  0.997x11.997x0.876 m @(0,6,-0.06)  [brickD]  flat
TrailWall                  box   x1     12tri  0.295x11.997x0.997 m @(-0.15,6,0)  [concD]  flat
```
207 more not listed.

## Whole pieces under 80 triangles (11)

```
Backdrop_Ridge_A           slab  x1     18tri  220x125.82x120 m  []  whole piece
Backdrop_Ridge_B           slab  x1     18tri  220x123.81x120 m  []  whole piece
River_A                    slab  x1     62tri  42.91x0.02x40 m  []  whole piece
River_B                    slab  x1     62tri  40x0.02x40 m  []  whole piece
Hall_End                   slab  x1     56tri  1x12x1 m  []  whole piece
Corner_Hall                slab  x1     36tri  1x12x1 m  []  whole piece
Corner_PH                  slab  x1     24tri  1x12x1 m  []  whole piece
PH_Roof                    slab  x1     50tri  8x2.2x7.99 m  []  whole piece
F_Bay                      slab  x1     12tri  4x0x6 m  []  whole piece
Jersey                     slab  x1     36tri  1.94x0.81x0.6 m  []  whole piece
F_Trench                   slab  x1     48tri  0.96x0x0.84 m  []  whole piece
```
