## Qwen2.5-3B-Instruct-k4-gw-20261214-rep-r1

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/17 (0%) | 73 | 67/73 (92%) | 52/73 (71%) | 68/73 (93%) | 0/73 (0%) | 68/73 (93%) | 10 |
| L2 | 0/17 (0%) | 81 | 75/81 (93%) | 57/81 (70%) | 76/81 (94%) | 0/81 (0%) | 76/81 (94%) | 2 |
| L3 | 0/18 (0%) | 82 | 76/82 (93%) | 57/82 (70%) | 78/82 (95%) | 0/82 (0%) | 78/82 (95%) | 0 |
| L3n | 0/17 (0%) | 45 | 41/45 (91%) | 29/45 (64%) | 42/45 (93%) | 0/45 (0%) | 42/45 (93%) | 0 |
| L4p | 0/8 (0%) | 83 | 73/83 (88%) | 60/83 (72%) | 76/83 (92%) | 0/83 (0%) | 76/83 (92%) | 7 |

Solvability undecided for 14 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is in two places at once: (on-table b5) (on b5 b6)
- task 91434 (blocksworld, L0): init: [+] b2 is in two places at once: (on-table b2) (on b2 b1)
- task 91300 (blocksworld, L0): init: [+] (clear b6) but something is on it or it is held
- task 91378 (blocksworld, L0): init: [+] b4 is in two places at once: (on-table b4) (on b4 b5)
