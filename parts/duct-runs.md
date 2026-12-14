# Duct runs

One row per run, then the straight duct those runs add up to. Part of [the parts list](../ducting-parts-list.md); generated from the model.

Lengths are centre-line and **do not deduct for fittings**, so they run long at every junction. Bend counts are inferred from segment-to-segment direction changes rather than drawn. Runs marked *future* are drawn but out of scope, and are excluded from the material totals.

## Supply runs

| Run | Levels | Segs | Section | Material | Length | Bends |
|---|---|:-:|:-:|:-:|---:|:-:|
| North supply branch for kitchen | Basement | 2 | 6x8 | rect | 11.7 ft | 1 |
| North supply branch for living room hallway | basement-main-transition | 1 | 5x8 | rect | 2.0 ft | 0 |
| North supply branch for main bathroom | basement-main-transition | 1 | 4x9 | rect | 1.7 ft | 0 |
| North supply riser for kitchen | Basement | 1 | 6x14 | rect | 2.7 ft | 0 |
| North supply trunk | Basement | 4 | 12x12 / 8x8 / 6x10 | rect | 16.1 ft | 3 |
| SE supply trunk | Basement, Main | 6 | 12x16 / 8x18 / 8x10 / 6x10 | rect | 21.7 ft | 3 |
| SW supply trunk | Basement | 1 | 11x16 | rect | 2.6 ft | 0 |
| Supply branch for little kids room | Basement, basement-main-transition | 5 | 8″ round / 8x8 / 8x10 / 4x10 | dwspiral / rect | 20.3 ft | 4 |
| Supply branch for main bed north | Basement | 1 | 6x8 | rect | 2.8 ft | 0 |
| Supply branch for main bed north and basement east | Basement | 3 | 6″ round | dwspiral | 10.2 ft | 2 |
| Supply branch for main bed west | Main | 1 | 6x8 | rect | 0.9 ft | 0 |
| Supply branch for office east | Basement, basement-main-transition | 5 | 6″ round / 8x8 / 4x10 | dwspiral / rect | 28.0 ft | 3 |
| Supply branch for office west | Main | 1 | 8x8 | rect | 1.2 ft | 0 |
| Supply branch for play room east | Basement | 2 | 6″ round / 4x10 | dwspiral / rect | 14.7 ft | 0 |
| Supply branch for play room south | Main, 2nd floor | 3 | 6x8 | rect | 10.7 ft | 2 |
| Supply branch for west kitchen and west basement | Basement | 4 | 8″ round / 4x10 | dwspiral / rect | 23.0 ft | 3 |
| Supply branch for west living room | Basement | 2 | 6″ round / 4x10 | dwspiral / rect | 8.7 ft | 1 |
| Supply branch for west living room and future mud room | Basement | 2 | 8″ round | dwspiral | 16.7 ft | 1 |
| Supply plenum | Basement | 1 | 12x20 | rect | 2.0 ft | 0 |
| FUTURE supply branch for mud room *(future)* | Basement | 3 | 6″ round | dwspiral | 6.5 ft | 2 |

## Return runs

| Run | Levels | Segs | Section | Material | Length | Bends |
|---|---|:-:|:-:|:-:|---:|:-:|
| North return branch for kitchen | Basement | 4 | 6x14 | rect | 35.7 ft | 3 |
| North return trunk | Basement | 2 | 12x24 / 14x18 | rect | 12.2 ft | 1 |
| Return branch for kids room and basement NE | basement-main-transition, Basement, Main | 3 | 6x10 / 8x8 | rect | 12.5 ft | 2 |
| Return branch for main bedroom | basement-main-transition | 3 | 4x8 / 4x10 | rect | 26.4 ft | 2 |
| Return branch for office | 2nd floor | 2 | 6x10 | rect | 11.0 ft | 1 |
| Return branch for play room south | 2nd floor | 2 | 6x10 | rect | 20.6 ft | 1 |
| Return riser for kitchen | Crawlspace | 1 | 6x10 | rect | 2.0 ft | 0 |
| SE return trunk | Basement, Main | 4 | 9x9 | rect | 25.2 ft | 2 |
| SW return branch for living room | Basement | 1 | 4x12 | rect | 1.8 ft | 0 |
| SW return trunk | Basement | 2 | 8x9 / 8″ round | rect / dwspiral | 19.9 ft | 1 |

## Materials summary

Future runs excluded. Round sizes are **airway** — confirm whether a supplier quotes inner or outer diameter on double-wall before ordering, because getting it backwards costs two inches of diameter on every round run at once.

**An `oval` section is the box it must fit inside, not its airway.** A flat oval turns each corner into a semicircular end, so a run listed 14x18 carries about 210 in² against the 252 the two numbers multiply to — roughly 20% less on every oval run here. The box is what is printed because the box is what has to clear the framing; size the airflow off the airway.

| Section | Material | Linear feet |
|---|---|---:|
| 8″ round | dwspiral | 65.5 |
| 6x10 | rect | 47.5 |
| 6x14 | rect | 38.3 |
| 6″ round | dwspiral | 34.4 |
| 4x10 | rect | 28.8 |
| 6x8 | rect | 26.1 |
| 9x9 | rect | 25.2 |
| 4x8 | rect | 24.4 |
| 8x8 | rect | 19.1 |
| 8x10 | rect | 14.1 |
| 14x18 | rect | 6.8 |
| 8x18 | rect | 6.0 |
| 12x24 | rect | 5.3 |
| 8x9 | rect | 4.5 |
| 12x12 | rect | 4.4 |
| 12x16 | rect | 4.0 |
| 11x16 | rect | 2.6 |
| 12x20 | rect | 2.0 |
| 5x8 | rect | 2.0 |
| 4x12 | rect | 1.8 |
| 4x9 | rect | 1.7 |
| **Total** | | **364.7** |

