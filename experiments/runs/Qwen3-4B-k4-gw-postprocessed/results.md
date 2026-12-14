## Qwen3-4B-k4-gw-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  92.0 |  91.0 | ** 35.0** |  66.0 |   4.0 | 257 | 3 | 0 | 0 |     - /  35.0 |
| L2 |  94.0 |  93.0 | ** 35.0** |  66.0 |   4.0 | 282 | 6 | 0 | 0 |     - /  35.0 |
| L3 |  93.0 |  93.0 | ** 35.0** |  66.0 |   4.0 | 291 | 7 | 0 | 0 |     - /  35.0 |
| L4p |  88.0 |  88.0 | ** 40.0** |  76.0 |   4.0 | 515 | 12 | 0 | 0 |     - /  40.0 |
| L4 |  85.0 |  84.0 | ** 29.0** |  46.0 |  12.0 | 4484 | 15 | 0 | 0 |     - /  29.0 |
| PPp | 100.0 |  98.0 | ** 35.0** |  66.0 |   4.0 | 257 | 3 | 0 | 0 |     - /  35.0 |
| PPn | 100.0 |  98.0 | ** 35.0** |  66.0 |   4.0 | 257 | 3 | 0 | 0 |     - /  35.0 |
| PPa | 100.0 |  98.0 | ** 35.0** |  66.0 |   4.0 | 257 | 3 | 0 | 0 |     - /  35.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  38.0 |     - |  32.0 |
| L2 |  38.0 |     - |  32.0 |
| L3 |  38.0 |     - |  32.0 |
| L4p |  48.0 |     - |  32.0 |
| L4 |  18.0 |     - |  40.0 |
| PPp |  38.0 |     - |  32.0 |
| PPn |  38.0 |     - |  32.0 |
| PPa |  38.0 |     - |  32.0 |

What is wrong with the 65 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 56 | none |
| syntax | 5 | L1 |
| truncated | 3 | none |
| undeclared_object | 1 | L3 |

Addressable share: 6/65 = 9% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +0/-0 (p=1), L3 +0/-0 (p=1), L4p +13/-8 (p=0.38), L4 +10/-16 (p=0.33), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
