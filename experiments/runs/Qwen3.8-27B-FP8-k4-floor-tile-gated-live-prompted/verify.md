## Qwen3.8-27B-FP8-k4-floor-tile-gated-live-prompted

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/68 (0%) | 32 | 0/32 (0%) | 1/32 (3%) | 1/32 (3%) | 17/32 (53%) | 17/32 (53%) | 0 |
| gated | 0/70 (0%) | 30 | 0/30 (0%) | 1/30 (3%) | 1/30 (3%) | 15/30 (50%) | 15/30 (50%) | 0 |
| L4p | 0/2 (0%) | 15 | 0/15 (0%) | 1/15 (7%) | 1/15 (7%) | 15/15 (100%) | 15/15 (100%) | 0 |

What the description check saw in wrong, conforming answers:

- task 183162 (floor-tile, L0): the description puts robots at row 1 column 1, row 1 column 2, row 1 column 3; the problem's grid puts them at row 1 column 3, row 1 column 4, row 1 column 5
- task 183162 (floor-tile, L4p): the description puts robots at row 1 column 1, row 1 column 2, row 1 column 3; the problem's grid puts them at row 1 column 3, row 1 column 4, row 1 column 5
- task 183162 (floor-tile, gated): the description puts robots at row 1 column 1, row 1 column 2, row 1 column 3; the problem's grid puts them at row 1 column 3, row 1 column 4, row 1 column 5
- task 181266 (floor-tile, L0): the description puts robots at row 1 column 1, row 1 column 2, row 1 column 3; the problem's grid puts them at row 1 column 3, row 1 column 4, row 1 column 5
