## Qwen3.8-27B-FP8-k4-gw-20261208  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  98.0 |  97.0 | ** 56.0** |  88.0 |  24.0 | 267 | 2 | 0 | 0 |     - /  56.0 |
| L1 | 100.0 |  99.0 | ** 57.0** |  90.0 |  24.0 | 244 | 0 | 0 | 0 |     - /  57.0 |
| L2 | 100.0 |  99.0 | ** 55.0** |  88.0 |  22.0 | 246 | 0 | 0 | 0 |     - /  55.0 |
| L4 | 100.0 | 100.0 | ** 85.0** |  94.0 |  76.0 | 976 | 0 | 0 | 0 |     - /  85.0 |
| L4p |  99.0 |  99.0 | ** 78.0** |  92.0 |  64.0 | 712 | 1 | 0 | 0 |     - /  78.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  42.0 |     - |  70.0 |
| L1 |  44.0 |     - |  70.0 |
| L2 |  40.0 |     - |  70.0 |
| L4 |  74.0 |     - |  96.0 |
| L4p |  78.0 |     - |  78.0 |

What is wrong with the 44 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 41 | none |
| truncated | 2 | none |
| undeclared_object | 1 | L3 |

Addressable share: 1/44 = 2% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +5/-4 (p=1), L2 +5/-6 (p=1), L4 +33/-4 (p=1.1e-06), L4p +26/-4 (p=5.9e-05)
