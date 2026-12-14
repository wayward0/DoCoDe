## Qwen2.5-3B-Instruct-k4-floor-tile-gw-20261214-rep-r1  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 29.0** |  52.0 |  21.3 | 180 | 0 | 0 | 0 |     - /  29.0 |
| L2 |  99.0 |  98.0 | ** 29.0** |  52.0 |  21.3 | 191 | 1 | 0 | 0 |     - /  29.0 |
| L3 |  99.0 |  99.0 | ** 30.0** |  52.0 |  22.7 | 193 | 1 | 0 | 0 |     - /  30.0 |
| L3n |   0.0 |   0.0 | **  0.0** |   0.0 |   0.0 | 1024 | 100 | 0 | 0 |     - /   0.0 |
| L4p | 100.0 |  81.0 | ** 11.0** |  28.0 |   5.3 | 349 | 0 | 0 | 0 |     - /  11.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  29.0 |     - |
| L2 |     - |  29.0 |     - |
| L3 |     - |  30.0 |     - |
| L3n |     - |   0.0 |     - |
| L4p |     - |  11.0 |     - |

What is wrong with the 71 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 71 | none |

Addressable share: 0/71 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +2/-2 (p=1), L3 +2/-1 (p=1), L3n +0/-29 (p=3.7e-09), L4p +3/-21 (p=0.00028)
