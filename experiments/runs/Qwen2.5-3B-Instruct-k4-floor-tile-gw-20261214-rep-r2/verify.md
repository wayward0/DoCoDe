## Qwen2.5-3B-Instruct-k4-floor-tile-gw-20261214-rep-r2

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/30 (0%) | 69 | 15/69 (22%) | 28/69 (41%) | 41/69 (59%) | 38/69 (55%) | 51/69 (74%) | 0 |
| L2 | 0/28 (0%) | 70 | 23/70 (33%) | 32/70 (46%) | 49/70 (70%) | 37/70 (53%) | 57/70 (81%) | 1 |
| L3 | 0/30 (0%) | 69 | 23/69 (33%) | 32/69 (46%) | 48/69 (70%) | 37/69 (54%) | 56/69 (81%) | 0 |
| L4p | 0/13 (0%) | 67 | 15/67 (22%) | 14/67 (21%) | 27/67 (40%) | 39/67 (58%) | 49/67 (73%) | 19 |

What the invariants saw in wrong, conforming answers:

- task 183760 (floor-tile, L0): init: [+] tile3 is the first argument of 2 (up ...) facts
- task 183768 (floor-tile, L0): init: [+] tile3 is the first argument of 2 (up ...) facts
- task 182432 (floor-tile, L0): init: [+] robot2 has no tile (robot-at)
- task 182615 (floor-tile, L0): init: [+] tile5 is the first argument of 2 (up ...) facts

What the description check saw in wrong, conforming answers:

- task 181258 (floor-tile, L0): the tiles are not one connected grid: tile3 is cut off from tile1
- task 183162 (floor-tile, L0): the tiles are not one connected grid: tile4 is cut off from tile1
- task 180878 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 182538 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
