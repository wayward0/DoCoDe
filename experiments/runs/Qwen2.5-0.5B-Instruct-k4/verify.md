## Qwen2.5-0.5B-Instruct-k4

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | - | 55 | 42/55 (76%) | 41/55 (75%) | 42/55 (76%) | 0/55 (0%) | 42/55 (76%) | 17 |
| L2 | - | 57 | 51/57 (89%) | 49/57 (86%) | 51/57 (89%) | 0/57 (0%) | 51/57 (89%) | 5 |
| L3 | - | 69 | 62/69 (90%) | 58/69 (84%) | 63/69 (91%) | 0/69 (0%) | 63/69 (91%) | 0 |
| L3n | - | 7 | 5/7 (71%) | 5/7 (71%) | 5/7 (71%) | 0/7 (0%) | 5/7 (71%) | 0 |
| L4 | 0/2 (0%) | 60 | 36/60 (60%) | 34/60 (57%) | 36/60 (60%) | 0/60 (0%) | 36/60 (60%) | 6 |
| L1 | - | 54 | 48/54 (89%) | 45/54 (83%) | 48/54 (89%) | 0/54 (0%) | 48/54 (89%) | 12 |

Solvability undecided for 43 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b1 is in two places at once: (on-table b1) (on b1 b7)
- task 91434 (blocksworld, L0): init: blocks stacked in a loop: b4 -> b6
- task 91300 (blocksworld, L0): init: [+] b1 is in two places at once: (on-table b1) (on b1 b2)
- task 20058 (blocksworld, L0): init: [+] b1 is in two places at once: (on-table b1) (on b1 b2)
