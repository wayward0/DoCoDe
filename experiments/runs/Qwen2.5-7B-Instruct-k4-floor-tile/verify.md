## Qwen2.5-7B-Instruct-k4-floor-tile

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | wrong & not conforming |
|---|---|---|---|---|---|---|
| L0 | 0/29 (0%) | 71 | 2/71 (3%) | 36/71 (51%) | 37/71 (52%) | 0 |
| L1 | 0/28 (0%) | 72 | 2/72 (3%) | 36/72 (50%) | 37/72 (51%) | 0 |
| L2 | 0/28 (0%) | 72 | 2/72 (3%) | 36/72 (50%) | 37/72 (51%) | 0 |
| L3 | 0/30 (0%) | 70 | 2/70 (3%) | 35/70 (50%) | 36/70 (51%) | 0 |
| L3n | 0/1 (0%) | 9 | 0/9 (0%) | 3/9 (33%) | 3/9 (33%) | 0 |
| L4 | 0/16 (0%) | 83 | 7/83 (8%) | 43/83 (52%) | 49/83 (59%) | 0 |

What the invariants saw in wrong, conforming answers:

- task 181624 (floor-tile, L0): init: [+] robot1 has no color (robot-has)
- task 182415 (floor-tile, L0): goal: [+] tile1 is painted 3 colors
- task 181624 (floor-tile, L1): init: [+] robot1 has no color (robot-has)
- task 182415 (floor-tile, L1): goal: [+] tile1 is painted 3 colors
