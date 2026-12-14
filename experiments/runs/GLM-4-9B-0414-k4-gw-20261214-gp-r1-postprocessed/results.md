## GLM-4-9B-0414-k4-gw-20261214-gp-r1-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  97.0 | ** 38.0** |  64.0 |  12.0 | 237 | 0 | 0 | 0 |     - /  38.0 |
| GP | 100.0 |  97.0 | ** 36.0** |  58.0 |  14.0 | 233 | 0 | 0 | 0 |     - /  36.0 |
| L2 |  96.0 |  94.0 | ** 38.0** |  64.0 |  12.0 | 269 | 4 | 0 | 0 |     - /  38.0 |
| L4p |  94.0 |  88.0 | ** 26.0** |  44.0 |   8.0 | 515 | 6 | 0 | 0 |     - /  26.0 |
| PPp | 100.0 |  97.0 | ** 38.0** |  64.0 |  12.0 | 237 | 0 | 0 | 0 |     - /  38.0 |
| PPn | 100.0 |  97.0 | ** 38.0** |  64.0 |  12.0 | 237 | 0 | 0 | 0 |     - /  38.0 |
| PPa | 100.0 |  97.0 | ** 38.0** |  64.0 |  12.0 | 237 | 0 | 0 | 0 |     - /  38.0 |
| GP+PPp | 100.0 |  97.0 | ** 36.0** |  58.0 |  14.0 | 233 | 0 | 0 | 0 |     - /  36.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  22.0 |     - |  54.0 |
| GP |  22.0 |     - |  50.0 |
| L2 |  20.0 |     - |  56.0 |
| L4p |  26.0 |     - |  26.0 |
| PPp |  22.0 |     - |  54.0 |
| PPn |  22.0 |     - |  54.0 |
| PPa |  22.0 |     - |  54.0 |
| GP+PPp |  22.0 |     - |  50.0 |

What is wrong with the 62 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 59 | none |
| undeclared_object | 3 | L3 |

Addressable share: 3/62 = 5% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +2/-4 (p=0.69), L2 +2/-2 (p=1), L4p +5/-17 (p=0.017), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1), GP+PPp +2/-4 (p=0.69)
