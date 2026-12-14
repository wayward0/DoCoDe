## Qwen2.5-3B-Instruct-k4-gw-20261214-gp-r1-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  90.0 | ** 18.0** |  26.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  18.0 |
| GP | 100.0 |  90.0 | ** 16.0** |  22.0 |  10.0 | 233 | 0 | 0 | 0 |     - /  16.0 |
| L2 | 100.0 |  98.0 | ** 18.0** |  26.0 |  10.0 | 242 | 0 | 0 | 0 |     - /  18.0 |
| PPp | 100.0 |  90.0 | ** 18.0** |  26.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  18.0 |
| PPn | 100.0 |  91.0 | ** 18.0** |  26.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  18.0 |
| PPa | 100.0 |  91.0 | ** 18.0** |  26.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  18.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  18.0 |     - |  18.0 |
| GP |  14.0 |     - |  18.0 |
| L2 |  16.0 |     - |  20.0 |
| PPp |  18.0 |     - |  18.0 |
| PPn |  18.0 |     - |  18.0 |
| PPa |  18.0 |     - |  18.0 |

What is wrong with the 82 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 72 | none |
| arity_mismatch | 7 | L2 |
| undeclared_object | 2 | L3 |
| unknown_predicate | 1 | L2 |

Addressable share: 10/82 = 12% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +0/-2 (p=0.5), L2 +1/-1 (p=1), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
