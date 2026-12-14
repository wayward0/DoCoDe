## Qwen3-4B-k4-gw-20261214-gp-r2-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  93.0 |  92.0 | ** 33.0** |  62.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  33.0 |
| GP |  87.0 |  87.0 | ** 25.0** |  46.0 |   4.0 | 311 | 10 | 0 | 0 |     - /  25.0 |
| L2 |  92.0 |  92.0 | ** 33.0** |  62.0 |   4.0 | 293 | 8 | 0 | 0 |     - /  33.0 |
| PPp | 100.0 |  98.0 | ** 33.0** |  62.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  33.0 |
| PPn | 100.0 |  98.0 | ** 33.0** |  62.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  33.0 |
| PPa | 100.0 |  98.0 | ** 33.0** |  62.0 |   4.0 | 256 | 3 | 0 | 0 |     - /  33.0 |
| GP+PPp |  98.0 |  94.0 | ** 25.0** |  46.0 |   4.0 | 311 | 10 | 0 | 0 |     - /  25.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  38.0 |     - |  28.0 |
| GP |  44.0 |     - |   6.0 |
| L2 |  38.0 |     - |  28.0 |
| PPp |  38.0 |     - |  28.0 |
| PPn |  38.0 |     - |  28.0 |
| PPa |  38.0 |     - |  28.0 |
| GP+PPp |  44.0 |     - |   6.0 |

What is wrong with the 67 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 59 | none |
| syntax | 4 | L1 |
| truncated | 3 | none |
| undeclared_object | 1 | L3 |

Addressable share: 5/67 = 7% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +3/-11 (p=0.057), L2 +0/-0 (p=1), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1), GP+PPp +3/-11 (p=0.057)
