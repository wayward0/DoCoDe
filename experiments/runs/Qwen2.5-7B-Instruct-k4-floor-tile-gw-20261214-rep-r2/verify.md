## Qwen2.5-7B-Instruct-k4-floor-tile-gw-20261214-rep-r2

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/29 (0%) | 69 | 2/69 (3%) | 36/69 (52%) | 37/69 (54%) | 38/69 (55%) | 41/69 (59%) | 2 |
| L1 | 0/29 (0%) | 69 | 2/69 (3%) | 36/69 (52%) | 37/69 (54%) | 38/69 (55%) | 41/69 (59%) | 2 |
| L2 | 0/30 (0%) | 70 | 2/70 (3%) | 35/70 (50%) | 36/70 (51%) | 38/70 (54%) | 41/70 (59%) | 0 |
| L3 | 0/28 (0%) | 72 | 2/72 (3%) | 36/72 (50%) | 37/72 (51%) | 39/72 (54%) | 42/72 (58%) | 0 |
| L3n | 0/1 (0%) | 11 | 1/11 (9%) | 5/11 (45%) | 5/11 (45%) | 9/11 (82%) | 10/11 (91%) | 0 |
| L4p | 0/17 (0%) | 82 | 6/82 (7%) | 45/82 (55%) | 51/82 (62%) | 49/82 (60%) | 55/82 (67%) | 0 |

What the invariants saw in wrong, conforming answers:

- task 181624 (floor-tile, L0): init: [+] robot1 has no color (robot-has)
- task 182415 (floor-tile, L0): goal: [+] tile1 is painted 3 colors
- task 181624 (floor-tile, L1): init: [+] robot1 has no color (robot-has)
- task 182415 (floor-tile, L1): goal: [+] tile1 is painted 3 colors

What the description check saw in wrong, conforming answers:

- task 180842 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 183162 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 180878 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 182446 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
