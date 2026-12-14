## Qwen2.5-3B-Instruct-k4-floor-tile-gw-20261214-rep-r1

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/29 (0%) | 71 | 22/71 (31%) | 33/71 (46%) | 50/71 (70%) | 39/71 (55%) | 58/71 (82%) | 0 |
| L2 | 0/29 (0%) | 69 | 22/69 (32%) | 29/69 (42%) | 45/69 (65%) | 35/69 (51%) | 53/69 (77%) | 1 |
| L3 | 0/30 (0%) | 69 | 22/69 (32%) | 30/69 (43%) | 46/69 (67%) | 36/69 (52%) | 55/69 (80%) | 0 |
| L4p | 0/11 (0%) | 70 | 12/70 (17%) | 14/70 (20%) | 25/70 (36%) | 39/70 (56%) | 49/70 (70%) | 19 |

What the invariants saw in wrong, conforming answers:

- task 183760 (floor-tile, L0): init: [+] tile3 is the first argument of 2 (up ...) facts
- task 174560 (floor-tile, L0): init: [+] robot2 has no color (robot-has)
- task 180960 (floor-tile, L0): init: [+] tile2 is the second argument of 2 (up ...) facts
- task 183768 (floor-tile, L0): init: [+] tile3 is the first argument of 2 (up ...) facts

What the description check saw in wrong, conforming answers:

- task 181258 (floor-tile, L0): the tiles are not one connected grid: tile3 is cut off from tile1
- task 183162 (floor-tile, L0): the tiles are not one connected grid: tile4 is cut off from tile1
- task 180878 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 182538 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
