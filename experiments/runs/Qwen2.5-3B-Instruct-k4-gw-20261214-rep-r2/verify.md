## Qwen2.5-3B-Instruct-k4-gw-20261214-rep-r2

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/17 (0%) | 75 | 69/75 (92%) | 53/75 (71%) | 70/75 (93%) | 0/75 (0%) | 70/75 (93%) | 7 |
| L2 | 0/18 (0%) | 80 | 74/80 (92%) | 57/80 (71%) | 75/80 (94%) | 0/80 (0%) | 75/80 (94%) | 2 |
| L3 | 0/18 (0%) | 82 | 76/82 (93%) | 60/82 (73%) | 78/82 (95%) | 0/82 (0%) | 78/82 (95%) | 0 |
| L3n | 0/17 (0%) | 45 | 41/45 (91%) | 28/45 (62%) | 42/45 (93%) | 0/45 (0%) | 42/45 (93%) | 0 |
| L4p | 0/6 (0%) | 85 | 71/85 (84%) | 63/85 (74%) | 74/85 (87%) | 0/85 (0%) | 74/85 (87%) | 8 |

Solvability undecided for 16 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is in two places at once: (on-table b5) (on b5 b6)
- task 91434 (blocksworld, L0): init: [+] b2 is in two places at once: (on-table b2) (on b2 b1)
- task 91300 (blocksworld, L0): init: [+] (clear b6) but something is on it or it is held
- task 91378 (blocksworld, L0): init: [+] b4 is in two places at once: (on-table b4) (on b4 b5)
