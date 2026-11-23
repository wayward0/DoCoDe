## Qwen3.8-27B-FP8-k4-floor-tile-gw

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/77 (0%) | 23 | 0/23 (0%) | 1/23 (4%) | 1/23 (4%) | 10/23 (43%) | 10/23 (43%) | 0 |
| L1 | 0/78 (0%) | 22 | 0/22 (0%) | 1/22 (5%) | 1/22 (5%) | 8/22 (36%) | 8/22 (36%) | 0 |
| L2 | 0/73 (0%) | 27 | 0/27 (0%) | 1/27 (4%) | 1/27 (4%) | 13/27 (48%) | 13/27 (48%) | 0 |
| L3 | 0/75 (0%) | 25 | 0/25 (0%) | 0/25 (0%) | 0/25 (0%) | 10/25 (40%) | 10/25 (40%) | 0 |
| L3n | 0/78 (0%) | 22 | 0/22 (0%) | 0/22 (0%) | 0/22 (0%) | 9/22 (41%) | 9/22 (41%) | 0 |
| L4p | 0/55 (0%) | 45 | 0/45 (0%) | 0/45 (0%) | 0/45 (0%) | 19/45 (42%) | 19/45 (42%) | 0 |
| L4 | 0/80 (0%) | 20 | 0/20 (0%) | 0/20 (0%) | 0/20 (0%) | 2/20 (10%) | 2/20 (10%) | 0 |

What the description check saw in wrong, conforming answers:

- task 181726 (floor-tile, L0): neighbouring tiles without (up tile2 tile4)
- task 180946 (floor-tile, L0): neighbouring tiles without (up tile2 tile4)
- task 183762 (floor-tile, L0): the up / right facts put tile2 in two places
- task 182618 (floor-tile, L0): the up / right facts put tile2 in two places
