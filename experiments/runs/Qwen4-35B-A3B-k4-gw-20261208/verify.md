## Qwen4-35B-A3B-k4-gw-20261208

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/56 (0%) | 41 | 28/41 (68%) | 28/41 (68%) | 31/41 (76%) | 0/41 (0%) | 31/41 (76%) | 1 |
| L1 | 0/57 (0%) | 42 | 31/42 (74%) | 31/42 (74%) | 33/42 (79%) | 0/42 (0%) | 33/42 (79%) | 1 |
| L2 | 0/55 (0%) | 44 | 33/44 (75%) | 33/44 (75%) | 35/44 (80%) | 0/44 (0%) | 35/44 (80%) | 1 |
| L4 | 0/85 (0%) | 15 | 9/15 (60%) | 8/15 (53%) | 9/15 (60%) | 0/15 (0%) | 9/15 (60%) | 0 |
| L4p | 0/78 (0%) | 21 | 13/21 (62%) | 9/21 (43%) | 13/21 (62%) | 0/21 (0%) | 13/21 (62%) | 0 |

Solvability undecided for 4 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 20072 (blocksworld, L0): goal: two blocks are on b1
- task 20058 (blocksworld, L0): goal: two blocks are on b1
- task 91362 (blocksworld, L0): goal: [+] b5 is in two places at once: (on-table b5) (on b5 b4)
- task 91422 (blocksworld, L0): init: [+] b1 is nowhere: not on the table, on a block, or held
