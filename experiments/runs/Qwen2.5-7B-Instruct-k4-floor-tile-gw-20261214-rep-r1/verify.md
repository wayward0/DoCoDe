## Qwen2.5-7B-Instruct-k4-floor-tile-gw-20261214-rep-r1

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/29 (0%) | 69 | 2/69 (3%) | 36/69 (52%) | 37/69 (54%) | 38/69 (55%) | 41/69 (59%) | 2 |
| L1 | 0/28 (0%) | 70 | 2/70 (3%) | 36/70 (51%) | 37/70 (53%) | 38/70 (54%) | 41/70 (59%) | 2 |
| L2 | 0/28 (0%) | 72 | 2/72 (3%) | 36/72 (50%) | 37/72 (51%) | 39/72 (54%) | 42/72 (58%) | 0 |
| L3 | 0/29 (0%) | 71 | 2/71 (3%) | 36/71 (51%) | 37/71 (52%) | 39/71 (55%) | 42/71 (59%) | 0 |
| L3n | 0/1 (0%) | 12 | 1/12 (8%) | 4/12 (33%) | 4/12 (33%) | 10/12 (83%) | 11/12 (92%) | 0 |
| L4p | 0/17 (0%) | 80 | 5/80 (6%) | 45/80 (56%) | 50/80 (62%) | 49/80 (61%) | 53/80 (66%) | 0 |

What the invariants saw in wrong, conforming answers:

- task 181624 (floor-tile, L0): init: [+] robot1 has no color (robot-has)
- task 182415 (floor-tile, L0): goal: [+] tile2 is painted 3 colors
- task 181624 (floor-tile, L1): init: [+] robot1 has no color (robot-has)
- task 182415 (floor-tile, L1): goal: [+] tile2 is painted 3 colors

What the description check saw in wrong, conforming answers:

- task 180842 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 183162 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 180878 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 182446 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
