## Qwen2.5-3B-Instruct-k4-repair  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  88.0 | ** 17.0** |  24.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  17.0 |
| repair | 100.0 |  99.0 | ** 17.0** |  24.0 |  10.0 | 272 | 0 | 0 | 0 |     - /  17.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |  16.0 |  18.0 |
| repair |  16.0 |  18.0 |

What is wrong with the 83 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 71 | none |
| arity_mismatch | 6 | L2 |
| undeclared_object | 6 | L3 |

Addressable share: 12/83 = 14% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): repair +0/-0 (p=1)
