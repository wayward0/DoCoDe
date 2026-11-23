## Qwen2.5-3B-Instruct-k4

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/17 (0%) | 71 | 66/71 (93%) | 53/71 (75%) | 68/71 (96%) | 0/71 (0%) | 68/71 (96%) | 12 |
| L1 | 0/17 (0%) | 73 | 67/73 (92%) | 54/73 (74%) | 69/73 (95%) | 0/73 (0%) | 69/73 (95%) | 9 |
| L2 | 0/16 (0%) | 79 | 73/79 (92%) | 60/79 (76%) | 75/79 (95%) | 0/79 (0%) | 75/79 (95%) | 5 |
| L3 | 0/17 (0%) | 83 | 77/83 (93%) | 64/83 (77%) | 80/83 (96%) | 0/83 (0%) | 80/83 (96%) | 0 |
| L3n | 0/14 (0%) | 48 | 43/48 (90%) | 31/48 (65%) | 45/48 (94%) | 0/48 (0%) | 45/48 (94%) | 0 |
| L4 | 0/8 (0%) | 82 | 68/82 (83%) | 67/82 (82%) | 75/82 (91%) | 0/82 (0%) | 75/82 (91%) | 10 |

Solvability undecided for 26 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is in two places at once: (on-table b5) (on b5 b6)
- task 91434 (blocksworld, L0): init: [+] b3 is in two places at once: (on b3 b2) (on b3 b1)
- task 91300 (blocksworld, L0): init: [+] (clear b6) but something is on it or it is held
- task 91378 (blocksworld, L0): init: [+] b4 is in two places at once: (on-table b4) (on b4 b5)
