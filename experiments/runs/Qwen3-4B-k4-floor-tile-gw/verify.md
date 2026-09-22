## Qwen3-4B-k4-floor-tile-gw

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | wrong & not conforming |
|---|---|---|---|---|---|---|
| L0 | 0/44 (0%) | 28 | 1/28 (4%) | 3/28 (11%) | 4/28 (14%) | 15 |
| L2 | 0/52 (0%) | 48 | 6/48 (12%) | 4/48 (8%) | 10/48 (21%) | 0 |
| L3 | 0/50 (0%) | 50 | 6/50 (12%) | 5/50 (10%) | 11/50 (22%) | 0 |
| L4p | 0/42 (0%) | 57 | 2/57 (4%) | 18/57 (32%) | 20/57 (35%) | 0 |
| L4 | 0/58 (0%) | 42 | 6/42 (14%) | 6/42 (14%) | 12/42 (29%) | 0 |

What the invariants saw in wrong, conforming answers:

- task 182415 (floor-tile, L0): goal: [+] tile1 is painted 2 colors
- task 181052 (floor-tile, L2): init: [+] tile2 is the first argument of 2 (right ...) facts
- task 182415 (floor-tile, L2): goal: [+] tile1 is painted 2 colors
- task 180943 (floor-tile, L2): init: [+] tile3 is the first argument of 2 (up ...) facts
