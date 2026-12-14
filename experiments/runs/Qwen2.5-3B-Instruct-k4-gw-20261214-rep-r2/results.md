## Qwen2.5-3B-Instruct-k4-gw-20261214-rep-r2  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  99.0 |  92.0 | ** 17.0** |  24.0 |  10.0 | 241 | 0 | 0 | 0 |     - /  17.0 |
| L2 | 100.0 |  98.0 | ** 18.0** |  26.0 |  10.0 | 243 | 0 | 0 | 0 |     - /  18.0 |
| L3 | 100.0 | 100.0 | ** 18.0** |  26.0 |  10.0 | 247 | 0 | 0 | 0 |     - /  18.0 |
| L3n |  62.0 |  62.0 | ** 17.0** |  28.0 |   6.0 | 530 | 38 | 0 | 0 |     - /  17.0 |
| L4p |  99.0 |  91.0 | **  6.0** |   6.0 |   6.0 | 424 | 1 | 0 | 0 |     - /   6.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  16.0 |     - |  18.0 |
| L2 |  16.0 |     - |  20.0 |
| L3 |  18.0 |     - |  18.0 |
| L3n |  16.0 |     - |  18.0 |
| L4p |   6.0 |     - |   6.0 |

What is wrong with the 83 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 75 | none |
| arity_mismatch | 4 | L2 |
| undeclared_object | 2 | L3 |
| unknown_predicate | 1 | L2 |
| unsupported_construct | 1 | L1 |

Addressable share: 8/83 = 10% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +1/-0 (p=1), L3 +1/-0 (p=1), L3n +3/-3 (p=1), L4p +1/-12 (p=0.0034)
