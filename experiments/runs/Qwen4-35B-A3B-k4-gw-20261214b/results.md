## Qwen4-35B-A3B-k4-gw-20261214b  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  97.0 |  94.0 | ** 57.0** |  86.0 |  28.0 | 279 | 3 | 0 | 0 |     - /  57.0 |
| L1 | 100.0 |  98.0 | ** 60.0** |  92.0 |  28.0 | 243 | 0 | 0 | 0 |     - /  60.0 |
| L2 | 100.0 |  99.0 | ** 59.0** |  94.0 |  24.0 | 246 | 0 | 0 | 0 |     - /  59.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  50.0 |     - |  64.0 |
| L1 |  48.0 |     - |  72.0 |
| L2 |  50.0 |     - |  68.0 |

What is wrong with the 43 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 37 | none |
| truncated | 3 | none |
| unknown_type | 2 | L2 |
| undeclared_object | 1 | L3 |

Addressable share: 3/43 = 7% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +10/-7 (p=0.63), L2 +11/-9 (p=0.82)
