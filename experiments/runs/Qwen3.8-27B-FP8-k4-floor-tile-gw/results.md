## Qwen3.8-27B-FP8-k4-floor-tile-gw  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 77.0** |  76.0 |  77.3 | 202 | 0 | 0 | 0 |     - /  77.0 |
| L1 | 100.0 | 100.0 | ** 78.0** |  76.0 |  78.7 | 202 | 0 | 0 | 0 |     - /  78.0 |
| L2 | 100.0 | 100.0 | ** 73.0** |  76.0 |  72.0 | 202 | 0 | 0 | 0 |     - /  73.0 |
| L3 | 100.0 | 100.0 | ** 75.0** |  72.0 |  76.0 | 203 | 0 | 0 | 0 |     - /  75.0 |
| L3n | 100.0 | 100.0 | ** 78.0** |  76.0 |  78.7 | 203 | 0 | 0 | 0 |     - /  78.0 |
| L4p | 100.0 | 100.0 | ** 55.0** |  52.0 |  56.0 | 457 | 0 | 0 | 0 |     - /  55.0 |
| L4 | 100.0 | 100.0 | ** 80.0** |  64.0 |  85.3 | 6289 | 0 | 0 | 0 |     - /  80.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  77.0 |     - |
| L1 |     - |  78.0 |     - |
| L2 |     - |  73.0 |     - |
| L3 |     - |  75.0 |     - |
| L3n |     - |  78.0 |     - |
| L4p |     - |  55.0 |     - |
| L4 |     - |  80.0 |     - |

What is wrong with the 23 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 23 | none |

Addressable share: 0/23 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +3/-2 (p=1), L2 +0/-4 (p=0.12), L3 +1/-3 (p=0.62), L3n +2/-1 (p=1), L4p +5/-27 (p=0.00011), L4 +15/-12 (p=0.7)
