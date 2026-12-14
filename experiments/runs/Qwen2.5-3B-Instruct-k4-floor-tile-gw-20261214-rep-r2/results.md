## Qwen2.5-3B-Instruct-k4-floor-tile-gw-20261214-rep-r2  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  99.0 |  99.0 | ** 30.0** |  56.0 |  21.3 | 181 | 0 | 0 | 0 |     - /  30.0 |
| L2 |  99.0 |  98.0 | ** 28.0** |  56.0 |  18.7 | 190 | 1 | 0 | 0 |     - /  28.0 |
| L3 |  99.0 |  99.0 | ** 30.0** |  56.0 |  21.3 | 192 | 1 | 0 | 0 |     - /  30.0 |
| L3n |   0.0 |   0.0 | **  0.0** |   0.0 |   0.0 | 1024 | 100 | 0 | 0 |     - /   0.0 |
| L4p |  99.0 |  80.0 | ** 13.0** |  28.0 |   8.0 | 356 | 1 | 0 | 0 |     - /  13.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  30.0 |     - |
| L2 |     - |  28.0 |     - |
| L3 |     - |  30.0 |     - |
| L3n |     - |   0.0 |     - |
| L4p |     - |  13.0 |     - |

What is wrong with the 70 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 69 | none |
| syntax | 1 | L1 |

Addressable share: 1/70 = 1% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +1/-3 (p=0.62), L3 +2/-2 (p=1), L3n +0/-30 (p=1.9e-09), L4p +6/-23 (p=0.0023)
