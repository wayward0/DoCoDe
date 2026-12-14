## Qwen3-4B-k4-gw-20261214-gp-r1-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  91.0 |  90.0 | ** 34.0** |  64.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  34.0 |
| GP |  88.0 |  88.0 | ** 25.0** |  46.0 |   4.0 | 304 | 9 | 0 | 0 |     - /  25.0 |
| L2 |  93.0 |  92.0 | ** 33.0** |  62.0 |   4.0 | 288 | 7 | 0 | 0 |     - /  33.0 |
| PPp | 100.0 |  99.0 | ** 34.0** |  64.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  34.0 |
| PPn | 100.0 |  99.0 | ** 34.0** |  64.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  34.0 |
| PPa | 100.0 |  99.0 | ** 34.0** |  64.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  34.0 |
| GP+PPp |  98.0 |  94.0 | ** 25.0** |  46.0 |   4.0 | 304 | 9 | 0 | 0 |     - /  25.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  40.0 |     - |  28.0 |
| GP |  44.0 |     - |   6.0 |
| L2 |  38.0 |     - |  28.0 |
| PPp |  40.0 |     - |  28.0 |
| PPn |  40.0 |     - |  28.0 |
| PPa |  40.0 |     - |  28.0 |
| GP+PPp |  44.0 |     - |   6.0 |

What is wrong with the 66 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 56 | none |
| syntax | 6 | L1 |
| truncated | 3 | none |
| undeclared_object | 1 | L3 |

Addressable share: 7/66 = 11% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +2/-11 (p=0.022), L2 +0/-1 (p=1), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1), GP+PPp +2/-11 (p=0.022)
