## Qwen2.5-7B-Instruct-k4-floor-tile-gw-20261214-rep-r2  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  98.0 | ** 29.0** |  40.0 |  25.3 | 175 | 0 | 0 | 0 |     - /  29.0 |
| L1 | 100.0 |  98.0 | ** 29.0** |  40.0 |  25.3 | 176 | 0 | 0 | 0 |     - /  29.0 |
| L2 | 100.0 | 100.0 | ** 30.0** |  40.0 |  26.7 | 176 | 0 | 0 | 0 |     - /  30.0 |
| L3 | 100.0 | 100.0 | ** 28.0** |  36.0 |  25.3 | 177 | 0 | 0 | 0 |     - /  28.0 |
| L3n |  12.0 |  12.0 | **  1.0** |   4.0 |   0.0 | 921 | 88 | 0 | 0 |     - /   1.0 |
| L4p |  99.0 |  99.0 | ** 17.0** |  44.0 |   8.0 | 334 | 1 | 0 | 0 |     - /  17.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  29.0 |     - |
| L1 |     - |  29.0 |     - |
| L2 |     - |  30.0 |     - |
| L3 |     - |  28.0 |     - |
| L3n |     - |   1.0 |     - |
| L4p |     - |  17.0 |     - |

What is wrong with the 71 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 69 | none |
| unknown_predicate | 2 | L2 |

Addressable share: 2/71 = 3% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +0/-0 (p=1), L2 +1/-0 (p=1), L3 +0/-1 (p=1), L3n +0/-28 (p=7.5e-09), L4p +2/-14 (p=0.0042)
