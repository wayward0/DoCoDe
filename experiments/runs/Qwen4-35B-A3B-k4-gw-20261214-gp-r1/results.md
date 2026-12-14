## Qwen4-35B-A3B-k4-gw-20261214-gp-r1  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  98.0 | ** 60.0** |  92.0 |  28.0 | 251 | 0 | 0 | 0 |     - /  60.0 |
| GP | 100.0 | 100.0 | ** 59.0** |  86.0 |  32.0 | 246 | 0 | 0 | 0 |     - /  59.0 |
| L2 | 100.0 |  97.0 | ** 62.0** |  94.0 |  30.0 | 244 | 0 | 0 | 0 |     - /  62.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  50.0 |     - |  70.0 |
| GP |  42.0 |     - |  76.0 |
| L2 |  52.0 |     - |  72.0 |

What is wrong with the 40 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 38 | none |
| unknown_type | 2 | L2 |

Addressable share: 2/40 = 5% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +9/-10 (p=1), L2 +9/-7 (p=0.8)
