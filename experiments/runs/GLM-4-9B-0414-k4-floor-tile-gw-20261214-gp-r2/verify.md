## GLM-4-9B-0414-k4-floor-tile-gw-20261214-gp-r2

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/49 (0%) | 51 | 1/51 (2%) | 11/51 (22%) | 11/51 (22%) | 28/51 (55%) | 30/51 (59%) | 0 |
| GP | 0/42 (0%) | 58 | 1/58 (2%) | 14/58 (24%) | 15/58 (26%) | 33/58 (57%) | 35/58 (60%) | 0 |
| L2 | 0/53 (0%) | 47 | 2/47 (4%) | 8/47 (17%) | 9/47 (19%) | 25/47 (53%) | 27/47 (57%) | 0 |
| L4p | 0/17 (0%) | 67 | 3/67 (4%) | 33/67 (49%) | 34/67 (51%) | 43/67 (64%) | 43/67 (64%) | 6 |

What the invariants saw in wrong, conforming answers:

- task 174550 (floor-tile, L0): init: [+] tile4 is the second argument of 2 (right ...) facts
- task 174550 (floor-tile, GP): init: [+] tile4 is the second argument of 2 (right ...) facts
- task 174550 (floor-tile, L2): init: [+] tile4 is the second argument of 2 (right ...) facts
- task 183762 (floor-tile, L2): init: [+] tile2 is the second argument of 2 (up ...) facts

What the description check saw in wrong, conforming answers:

- task 181258 (floor-tile, L0): the description puts robots at row 1 column 1; the problem's grid puts them at row 1 column 5
- task 183162 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 181266 (floor-tile, L0): the tiles are not one connected grid: tile2 is cut off from tile1
- task 181726 (floor-tile, L0): the tiles are not one connected grid: tile3 is cut off from tile1
