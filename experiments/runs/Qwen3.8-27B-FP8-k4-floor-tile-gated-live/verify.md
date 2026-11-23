## Qwen3.8-27B-FP8-k4-floor-tile-gated-live

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/68 (0%) | 32 | 0/32 (0%) | 0/32 (0%) | 0/32 (0%) | 17/32 (53%) | 17/32 (53%) | 0 |
| gated | 0/85 (0%) | 15 | 0/15 (0%) | 0/15 (0%) | 0/15 (0%) | 0/15 (0%) | 0/15 (0%) | 0 |
| L4 | 0/17 (0%) | 0 | - | - | - | - | - | 0 |

What the description check saw in wrong, conforming answers:

- task 183162 (floor-tile, L0): the description puts robots at row 1 column 1, row 1 column 2, row 1 column 3; the problem's grid puts them at row 1 column 3, row 1 column 4, row 1 column 5
- task 181726 (floor-tile, L0): the description puts robots at row 1 column 1, row 2 column 1; the problem's grid puts them at row 1 column 2, row 2 column 2
- task 180946 (floor-tile, L0): neighbouring tiles without (up tile2 tile4)
- task 183762 (floor-tile, L0): the up / right facts put tile2 in two places
