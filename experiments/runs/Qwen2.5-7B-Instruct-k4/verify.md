## Qwen2.5-7B-Instruct-k4

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/13 (0%) | 87 | 64/87 (74%) | 46/87 (53%) | 64/87 (74%) | 0/87 (0%) | 64/87 (74%) | 0 |
| L2 | 0/13 (0%) | 85 | 62/85 (73%) | 42/85 (49%) | 62/85 (73%) | 0/85 (0%) | 62/85 (73%) | 0 |
| L3 | 0/12 (0%) | 86 | 65/86 (76%) | 46/86 (53%) | 65/86 (76%) | 0/86 (0%) | 65/86 (76%) | 0 |
| L3n | 0/9 (0%) | 46 | 35/46 (76%) | 25/46 (54%) | 35/46 (76%) | 0/46 (0%) | 35/46 (76%) | 0 |
| L4 | 0/7 (0%) | 89 | 79/89 (89%) | 65/89 (73%) | 80/89 (90%) | 0/89 (0%) | 80/89 (90%) | 4 |
| L1 | 0/13 (0%) | 84 | 63/84 (75%) | 44/84 (52%) | 63/84 (75%) | 0/84 (0%) | 63/84 (75%) | 2 |

Solvability undecided for 31 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91350 (blocksworld, L0): init: [+] b5 is nowhere: not on the table, on a block, or held
- task 91434 (blocksworld, L0): goal: [+] b8 is in two places at once: (on-table b8) (on b8 b9)
- task 20072 (blocksworld, L0): goal: [+] (clear b1) but something is on it or it is held
- task 91300 (blocksworld, L0): init: [+] (clear b6) but something is on it or it is held
