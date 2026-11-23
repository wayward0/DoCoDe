## Qwen2.5-1.5B-Instruct-k4

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/1 (0%) | 73 | 58/73 (79%) | 53/73 (73%) | 59/73 (81%) | 0/73 (0%) | 59/73 (81%) | 6 |
| L2 | 0/1 (0%) | 77 | 61/77 (79%) | 56/77 (73%) | 62/77 (81%) | 0/77 (0%) | 62/77 (81%) | 2 |
| L3 | 0/1 (0%) | 79 | 62/79 (78%) | 57/79 (72%) | 62/79 (78%) | 0/79 (0%) | 62/79 (78%) | 0 |
| L3n | - | 23 | 16/23 (70%) | 14/23 (61%) | 16/23 (70%) | 0/23 (0%) | 16/23 (70%) | 0 |
| L4 | 0/1 (0%) | 62 | 55/62 (89%) | 43/62 (69%) | 57/62 (92%) | 0/62 (0%) | 57/62 (92%) | 25 |
| L1 | 0/1 (0%) | 71 | 56/71 (79%) | 50/71 (70%) | 57/71 (80%) | 0/71 (0%) | 57/71 (80%) | 9 |

Solvability undecided for 43 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is in two places at once: (on-table b5) (on b5 b7)
- task 91434 (blocksworld, L0): init: [+] b1 is in two places at once: (on-table b1) (on b1 b2)
- task 91300 (blocksworld, L0): init: [+] (clear b5) but something is on it or it is held
- task 20032 (blocksworld, L0): init: [+] b2 is in two places at once: (on-table b2) (on b2 b1)
