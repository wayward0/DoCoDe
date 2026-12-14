## Qwen4-35B-A3B-k4-floor-tile-gw-20261214-gp-r2  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  99.0 |  99.0 | ** 67.0** |  64.0 |  68.0 | 201 | 0 | 0 | 0 |     - /  67.0 |
| GP | 100.0 | 100.0 | ** 78.0** |  72.0 |  80.0 | 199 | 0 | 0 | 0 |     - /  78.0 |
| L2 | 100.0 | 100.0 | ** 69.0** |  72.0 |  68.0 | 202 | 0 | 0 | 0 |     - /  69.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  67.0 |     - |
| GP |     - |  78.0 |     - |
| L2 |     - |  69.0 |     - |

What is wrong with the 33 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 32 | none |
| unsupported_construct | 1 | L1 |

Addressable share: 1/33 = 3% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +14/-3 (p=0.013), L2 +7/-5 (p=0.77)
