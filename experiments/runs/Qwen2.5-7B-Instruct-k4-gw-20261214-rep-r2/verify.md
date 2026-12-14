## Qwen2.5-7B-Instruct-k4-gw-20261214-rep-r2

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/13 (0%) | 86 | 62/86 (72%) | 44/86 (51%) | 62/86 (72%) | 0/86 (0%) | 62/86 (72%) | 0 |
| L1 | 0/13 (0%) | 86 | 64/86 (74%) | 46/86 (53%) | 64/86 (74%) | 0/86 (0%) | 64/86 (74%) | 0 |
| L2 | 0/13 (0%) | 86 | 64/86 (74%) | 46/86 (53%) | 64/86 (74%) | 0/86 (0%) | 64/86 (74%) | 0 |
| L3 | 0/13 (0%) | 86 | 64/86 (74%) | 45/86 (52%) | 64/86 (74%) | 0/86 (0%) | 64/86 (74%) | 0 |
| L3n | 0/11 (0%) | 45 | 34/45 (76%) | 23/45 (51%) | 34/45 (76%) | 0/45 (0%) | 34/45 (76%) | 0 |
| L4p | 0/12 (0%) | 87 | 79/87 (91%) | 62/87 (71%) | 80/87 (92%) | 0/87 (0%) | 80/87 (92%) | 1 |

Solvability undecided for 41 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is nowhere: not on the table, on a block, or held
- task 91434 (blocksworld, L0): init: [+] b10 is in two places at once: (on b10 b9) (on b10 b8)
- task 20072 (blocksworld, L0): goal: [+] (clear b1) but something is on it or it is held
- task 91300 (blocksworld, L0): init: [+] (clear b6) but something is on it or it is held
