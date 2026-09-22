## Qwen2.5-7B-Instruct-k4-repair  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 13.0** |  24.0 |   2.0 | 240 | 0 | 0 | 0 |     - /  13.0 |
| repair | 100.0 | 100.0 | ** 13.0** |  24.0 |   2.0 | 240 | 0 | 0 | 0 |     - /  13.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |   6.0 |  20.0 |
| repair |   6.0 |  20.0 |

What is wrong with the 87 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 87 | none |

Addressable share: 0/87 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): repair +0/-0 (p=1)
