## Qwen3.8-27B-FP8-k4-gw-think  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  72.0 |  72.0 | ** 70.0** |  94.0 |  46.0 | 2707 | 28 | 0 | 0 |     - /  70.0 |
| L2 |  73.0 |  73.0 | ** 72.0** |  90.0 |  54.0 | 2697 | 27 | 0 | 0 |     - /  72.0 |
| L3 |   0.0 |   0.0 | **  0.0** |   0.0 |   0.0 | 2793 | 32 | 0 | 0 |     - /   0.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |  80.0 |  60.0 |
| L2 |  86.0 |  58.0 |
| L3 |   0.0 |   0.0 |

What is wrong with the 30 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 2 | none |
| no_pddl | 25 | L1 |
| syntax | 3 | L1 |

Addressable share: 28/30 = 93% of L0 failures contain an error that some constraint level rules out (checkpoint 1 looks at this number).

Relative to L0 (tasks fixed / tasks broken): L2 +12/-10, L3 +0/-70
