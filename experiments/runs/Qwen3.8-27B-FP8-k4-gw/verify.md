## Qwen3.8-27B-FP8-k4-gw

| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |
|---|---|---|---|---|---|---|---|---|
| L0 | 0/72 (0%) | 28 | 24/28 (86%) | 23/28 (82%) | 24/28 (86%) | 0/28 (0%) | 24/28 (86%) | 0 |
| L1 | 0/74 (0%) | 26 | 23/26 (88%) | 22/26 (85%) | 23/26 (88%) | 0/26 (0%) | 23/26 (88%) | 0 |
| L2 | 0/74 (0%) | 26 | 23/26 (88%) | 23/26 (88%) | 23/26 (88%) | 0/26 (0%) | 23/26 (88%) | 0 |
| L3 | 0/74 (0%) | 26 | 23/26 (88%) | 22/26 (85%) | 23/26 (88%) | 0/26 (0%) | 23/26 (88%) | 0 |
| L3n | 0/73 (0%) | 27 | 24/27 (89%) | 23/27 (85%) | 24/27 (89%) | 0/27 (0%) | 24/27 (89%) | 0 |
| L4 | 0/96 (0%) | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 |
| L4p | 0/88 (0%) | 12 | 6/12 (50%) | 4/12 (33%) | 6/12 (50%) | 0/12 (0%) | 6/12 (50%) | 0 |

Solvability undecided for 1 outputs (counted as not caught).

What the invariants saw in wrong, conforming answers:

- task 91362 (blocksworld, L0): init: [+] b4 is in two places at once: (on-table b4) (on b4 b1)
- task 91391 (blocksworld, L0): goal: [+] (clear b7) but something is on it or it is held
- task 91455 (blocksworld, L0): init: [+] b10 is nowhere: not on the table, on a block, or held
- task 91403 (blocksworld, L0): init: [+] b3 is in two places at once: (on-table b3) (on b3 b2)
