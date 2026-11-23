## Qwen3-4B-k4-gw

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/35 (0%) | 56 | 43/56 (77%) | 31/56 (55%) | 45/56 (80%) | 0/56 (0%) | 45/56 (80%) | 1 |
| L2 | 0/35 (0%) | 58 | 45/58 (78%) | 31/58 (53%) | 47/58 (81%) | 0/58 (0%) | 47/58 (81%) | 1 |
| L3 | 0/35 (0%) | 58 | 44/58 (76%) | 31/58 (53%) | 46/58 (79%) | 0/58 (0%) | 46/58 (79%) | 0 |
| L4p | 0/40 (0%) | 48 | 36/48 (75%) | 22/48 (46%) | 38/48 (79%) | 0/48 (0%) | 38/48 (79%) | 0 |
| L4 | 0/29 (0%) | 55 | 51/55 (93%) | 43/55 (78%) | 52/55 (95%) | 0/55 (0%) | 52/55 (95%) | 1 |

Solvability undecided for 15 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is nowhere: not on the table, on a block, or held
- task 91300 (blocksworld, L0): init: [+] (clear b6) but something is on it or it is held
- task 91416 (blocksworld, L0): goal: two blocks are on b1
- task 91388 (blocksworld, L0): init: [+] b5 is nowhere: not on the table, on a block, or held
