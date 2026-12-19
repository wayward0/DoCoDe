## Qwen4-35B-A3B-k4-floor-tile-gw-20261208

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/69 (0%) | 31 | 1/31 (3%) | 0/31 (0%) | 1/31 (3%) | 16/31 (52%) | 17/31 (55%) | 0 |
| L2 | 0/70 (0%) | 30 | 1/30 (3%) | 0/30 (0%) | 1/30 (3%) | 14/30 (47%) | 15/30 (50%) | 0 |
| L4 | 0/64 (0%) | 36 | 1/36 (3%) | 0/36 (0%) | 1/36 (3%) | 11/36 (31%) | 12/36 (33%) | 0 |

What the invariants saw in wrong, conforming answers:

- task 183743 (floor-tile, L0): init: [+] (up tile1 tile3) and (up tile3 tile1) together
- task 181727 (floor-tile, L2): init: [+] (up tile1 tile3) and (up tile3 tile1) together
- task 182971 (floor-tile, L4): goal: [+] tile2 is painted 3 colors

What the description check saw in wrong, conforming answers:

- task 181258 (floor-tile, L0): the description puts robots at row 1 column 1; the problem's grid puts them at row 1 column 5
- task 181726 (floor-tile, L0): neighbouring tiles without (up tile2 tile4)
- task 181038 (floor-tile, L0): the description puts robots at row 1 column 1; the problem's grid puts them at row 1 column 3
- task 180946 (floor-tile, L0): neighbouring tiles without (up tile2 tile4)
