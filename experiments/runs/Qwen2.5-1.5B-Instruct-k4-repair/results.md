## Qwen2.5-1.5B-Instruct-k4-repair  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  80.0 |  74.0 | **  1.0** |   2.0 |   0.0 | 405 | 20 | 0 | 0 |     - /   1.0 |
| repair |  81.0 |  76.0 | **  1.0** |   2.0 |   0.0 | 824 | 20 | 0 | 0 |     - /   1.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |   0.0 |   2.0 |
| repair |   0.0 |   2.0 |

What is wrong with the 99 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 73 | none |
| truncated | 20 | none |
| arity_mismatch | 3 | L2 |
| undeclared_object | 3 | L3 |
| unknown_predicate | 1 | L2 |

Addressable share: 6/99 = 6% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): repair +0/-0 (p=1)
