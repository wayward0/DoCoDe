## Qwen4-35B-A3B-k4-floor-tile-gw-20261214-gp-r1  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 73.0** |  80.0 |  70.7 | 201 | 0 | 0 | 0 |     - /  73.0 |
| GP |  99.0 |  99.0 | ** 73.0** |  60.0 |  77.3 | 199 | 0 | 0 | 0 |     - /  73.0 |
| L2 | 100.0 | 100.0 | ** 72.0** |  72.0 |  72.0 | 202 | 0 | 0 | 0 |     - /  72.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  73.0 |     - |
| GP |     - |  73.0 |     - |
| L2 |     - |  72.0 |     - |

What is wrong with the 27 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 27 | none |

Addressable share: 0/27 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +11/-11 (p=1), L2 +5/-6 (p=1)
