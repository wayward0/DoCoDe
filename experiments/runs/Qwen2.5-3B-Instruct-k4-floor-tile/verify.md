## Qwen2.5-3B-Instruct-k4-floor-tile

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | wrong & not conforming |
|---|---|---|---|---|---|---|
| L0 | 0/32 (0%) | 67 | 19/67 (28%) | 30/67 (45%) | 45/67 (67%) | 1 |
| L1 | 0/33 (0%) | 65 | 21/65 (32%) | 30/65 (46%) | 45/65 (69%) | 1 |
| L2 | 0/30 (0%) | 69 | 21/69 (30%) | 32/69 (46%) | 47/69 (68%) | 1 |
| L3 | 0/30 (0%) | 69 | 24/69 (35%) | 32/69 (46%) | 48/69 (70%) | 0 |
| L4 | 0/11 (0%) | 66 | 10/66 (15%) | 22/66 (33%) | 29/66 (44%) | 22 |

What the invariants saw in wrong, conforming answers:

- task 183760 (floor-tile, L0): init: [+] tile3 is the first argument of 2 (up ...) facts
- task 174560 (floor-tile, L0): init: [+] robot2 has no color (robot-has)
- task 180952 (floor-tile, L0): init: [+] robot3 has no color (robot-has)
- task 182432 (floor-tile, L0): init: [+] robot2 has no tile (robot-at)
