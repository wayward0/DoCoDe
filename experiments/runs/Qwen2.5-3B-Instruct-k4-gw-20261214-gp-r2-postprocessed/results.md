## Qwen2.5-3B-Instruct-k4-gw-20261214-gp-r2-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  99.0 |  90.0 | ** 17.0** |  24.0 |  10.0 | 241 | 0 | 0 | 0 |     - /  17.0 |
| GP | 100.0 |  89.0 | ** 16.0** |  22.0 |  10.0 | 235 | 0 | 0 | 0 |     - /  16.0 |
| L2 | 100.0 |  98.0 | ** 18.0** |  26.0 |  10.0 | 241 | 0 | 0 | 0 |     - /  18.0 |
| PPp |  99.0 |  90.0 | ** 17.0** |  24.0 |  10.0 | 241 | 0 | 0 | 0 |     - /  17.0 |
| PPn |  99.0 |  91.0 | ** 17.0** |  24.0 |  10.0 | 241 | 0 | 0 | 0 |     - /  17.0 |
| PPa |  99.0 |  91.0 | ** 17.0** |  24.0 |  10.0 | 241 | 0 | 0 | 0 |     - /  17.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  16.0 |     - |  18.0 |
| GP |  14.0 |     - |  18.0 |
| L2 |  16.0 |     - |  20.0 |
| PPp |  16.0 |     - |  18.0 |
| PPn |  16.0 |     - |  18.0 |
| PPa |  16.0 |     - |  18.0 |

What is wrong with the 83 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 73 | none |
| arity_mismatch | 6 | L2 |
| undeclared_object | 2 | L3 |
| unknown_predicate | 1 | L2 |
| unsupported_construct | 1 | L1 |

Addressable share: 10/83 = 12% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +0/-1 (p=1), L2 +1/-0 (p=1), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
