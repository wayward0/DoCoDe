## GLM-4-9B-0414-k4-gw-20261214-gp-r2-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  97.0 | ** 40.0** |  64.0 |  16.0 | 239 | 0 | 0 | 0 |     - /  40.0 |
| GP | 100.0 |  98.0 | ** 37.0** |  60.0 |  14.0 | 235 | 0 | 0 | 0 |     - /  37.0 |
| L2 |  96.0 |  94.0 | ** 37.0** |  64.0 |  10.0 | 275 | 4 | 0 | 0 |     - /  37.0 |
| L4p |  95.0 |  90.0 | ** 27.0** |  46.0 |   8.0 | 509 | 5 | 0 | 0 |     - /  27.0 |
| PPp | 100.0 |  97.0 | ** 40.0** |  64.0 |  16.0 | 239 | 0 | 0 | 0 |     - /  40.0 |
| PPn | 100.0 |  97.0 | ** 40.0** |  64.0 |  16.0 | 239 | 0 | 0 | 0 |     - /  40.0 |
| PPa | 100.0 |  97.0 | ** 40.0** |  64.0 |  16.0 | 239 | 0 | 0 | 0 |     - /  40.0 |
| GP+PPp | 100.0 |  98.0 | ** 37.0** |  60.0 |  14.0 | 235 | 0 | 0 | 0 |     - /  37.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  22.0 |     - |  58.0 |
| GP |  22.0 |     - |  52.0 |
| L2 |  20.0 |     - |  54.0 |
| L4p |  28.0 |     - |  26.0 |
| PPp |  22.0 |     - |  58.0 |
| PPn |  22.0 |     - |  58.0 |
| PPa |  22.0 |     - |  58.0 |
| GP+PPp |  22.0 |     - |  52.0 |

What is wrong with the 60 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 57 | none |
| undeclared_object | 3 | L3 |

Addressable share: 3/60 = 5% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +1/-4 (p=0.38), L2 +1/-4 (p=0.38), L4p +5/-18 (p=0.011), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1), GP+PPp +1/-4 (p=0.38)
