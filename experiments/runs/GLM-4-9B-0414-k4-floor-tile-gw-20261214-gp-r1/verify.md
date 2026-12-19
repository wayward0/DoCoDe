## GLM-4-9B-0414-k4-floor-tile-gw-20261214-gp-r1

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/50 (0%) | 50 | 1/50 (2%) | 12/50 (24%) | 12/50 (24%) | 28/50 (56%) | 30/50 (60%) | 0 |
| GP | 0/42 (0%) | 58 | 2/58 (3%) | 14/58 (24%) | 16/58 (28%) | 33/58 (57%) | 35/58 (60%) | 0 |
| L2 | 0/53 (0%) | 47 | 2/47 (4%) | 8/47 (17%) | 9/47 (19%) | 25/47 (53%) | 27/47 (57%) | 0 |
| L4p | 0/19 (0%) | 63 | 2/63 (3%) | 34/63 (54%) | 34/63 (54%) | 42/63 (67%) | 42/63 (67%) | 6 |

What the invariants saw in wrong, conforming answers:

- task 174550 (floor-tile, L0): init: [+] tile4 is the second argument of 2 (right ...) facts
- task 174550 (floor-tile, GP): init: [+] tile4 is the second argument of 2 (right ...) facts
- task 182589 (floor-tile, GP): init: [+] tile3 is the second argument of 2 (right ...) facts
- task 174550 (floor-tile, L2): init: [+] tile4 is the second argument of 2 (right ...) facts

What the description check saw in wrong, conforming answers:

- task 181258 (floor-tile, L0): the description puts robots at row 1 column 1; the problem's grid puts them at row 1 column 5
- task 183162 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 181266 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 181726 (floor-tile, L0): the description puts robots at row 1 column 1, row 2 column 1; the problem's grid puts them at row 1 column 1, row 1 column 2
