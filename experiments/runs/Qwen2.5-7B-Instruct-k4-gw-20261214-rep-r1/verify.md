## Qwen2.5-7B-Instruct-k4-gw-20261214-rep-r1

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/13 (0%) | 87 | 62/87 (71%) | 44/87 (51%) | 62/87 (71%) | 0/87 (0%) | 62/87 (71%) | 0 |
| L1 | 0/13 (0%) | 86 | 63/86 (73%) | 45/86 (52%) | 63/86 (73%) | 0/86 (0%) | 63/86 (73%) | 0 |
| L2 | 0/13 (0%) | 86 | 62/86 (72%) | 44/86 (51%) | 62/86 (72%) | 0/86 (0%) | 62/86 (72%) | 0 |
| L3 | 0/13 (0%) | 86 | 62/86 (72%) | 44/86 (51%) | 62/86 (72%) | 0/86 (0%) | 62/86 (72%) | 0 |
| L3n | 0/10 (0%) | 46 | 34/46 (74%) | 24/46 (52%) | 34/46 (74%) | 0/46 (0%) | 34/46 (74%) | 0 |
| L4p | 0/13 (0%) | 85 | 79/85 (93%) | 59/85 (69%) | 81/85 (95%) | 0/85 (0%) | 81/85 (95%) | 1 |

Solvability undecided for 42 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is nowhere: not on the table, on a block, or held
- task 91434 (blocksworld, L0): init: [+] b10 is in two places at once: (on b10 b8) (on b10 b9)
- task 20072 (blocksworld, L0): goal: [+] (clear b1) but something is on it or it is held
- task 91300 (blocksworld, L0): init: [+] (clear b6) but something is on it or it is held
