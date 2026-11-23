## Qwen3.8-27B-FP8-k4-floor-tile-gated-live-ws

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/69 (0%) | 31 | 0/31 (0%) | 1/31 (3%) | 1/31 (3%) | 16/31 (52%) | 16/31 (52%) | 0 |
| gated | 0/72 (0%) | 28 | 0/28 (0%) | 0/28 (0%) | 0/28 (0%) | 13/28 (46%) | 13/28 (46%) | 0 |
| L4p | 0/3 (0%) | 13 | 0/13 (0%) | 0/13 (0%) | 0/13 (0%) | 13/13 (100%) | 13/13 (100%) | 0 |

What the description check saw in wrong, conforming answers:

- task 181258 (floor-tile, L0): the description puts robots at row 1 column 1; the problem's grid puts them at row 1 column 5
- task 183162 (floor-tile, L0): the description puts robots at row 1 column 1, row 1 column 2, row 1 column 3; the problem's grid puts them at row 1 column 3, row 1 column 4, row 1 column 5
- task 181726 (floor-tile, L0): neighbouring tiles without (up tile2 tile4)
- task 181726 (floor-tile, L4p): the description puts robots at row 1 column 1, row 2 column 1; the problem's grid puts them at row 1 column 2, row 2 column 2
