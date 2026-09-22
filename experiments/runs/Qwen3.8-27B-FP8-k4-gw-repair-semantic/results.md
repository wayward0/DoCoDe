## Qwen3.8-27B-FP8-k4-gw-repair-semantic  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 72.0** |  98.0 |  46.0 | 240 | 0 | 0 | 0 |     - /  72.0 |
| repair | 100.0 | 100.0 | ** 75.0** |  98.0 |  52.0 | 345 | 0 | 0 | 0 |     - /  75.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  50.0 |     - |  94.0 |
| repair |  56.0 |     - |  94.0 |

What is wrong with the 28 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 28 | none |

Addressable share: 0/28 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): repair +3/-0 (p=0.25)
