## Qwen4-35B-A3B-k4-gw-20261214-gp-r2  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  99.0 | ** 59.0** |  94.0 |  24.0 | 247 | 0 | 0 | 0 |     - /  59.0 |
| GP | 100.0 |  99.0 | ** 59.0** |  90.0 |  28.0 | 243 | 0 | 0 | 0 |     - /  59.0 |
| L2 | 100.0 | 100.0 | ** 62.0** |  92.0 |  32.0 | 246 | 0 | 0 | 0 |     - /  62.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  50.0 |     - |  68.0 |
| GP |  46.0 |     - |  72.0 |
| L2 |  50.0 |     - |  74.0 |

What is wrong with the 41 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 40 | none |
| undeclared_object | 1 | L3 |

Addressable share: 1/41 = 2% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +6/-6 (p=1), L2 +7/-4 (p=0.55)
