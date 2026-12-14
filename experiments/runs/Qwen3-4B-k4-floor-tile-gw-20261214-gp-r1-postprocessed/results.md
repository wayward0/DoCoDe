## Qwen3-4B-k4-floor-tile-gw-20261214-gp-r1-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  86.0 |  71.0 | ** 45.0** |  36.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  45.0 |
| GP |  75.0 |  62.0 | ** 40.0** |  48.0 |  37.3 | 183 | 0 | 0 | 0 |     - /  40.0 |
| L2 | 100.0 | 100.0 | ** 52.0** |  40.0 |  56.0 | 184 | 0 | 0 | 0 |     - /  52.0 |
| PPp | 100.0 |  85.0 | ** 51.0** |  40.0 |  54.7 | 183 | 0 | 0 | 0 |     - /  51.0 |
| PPn | 100.0 | 100.0 | ** 51.0** |  40.0 |  54.7 | 183 | 0 | 0 | 0 |     - /  51.0 |
| PPa | 100.0 | 100.0 | ** 51.0** |  40.0 |  54.7 | 183 | 0 | 0 | 0 |     - /  51.0 |
| GP+PPp | 100.0 |  85.0 | ** 55.0** |  68.0 |  50.7 | 183 | 0 | 0 | 0 |     - /  55.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  45.0 |     - |
| GP |     - |  40.0 |     - |
| L2 |     - |  52.0 |     - |
| PPp |     - |  51.0 |     - |
| PPn |     - |  51.0 |     - |
| PPa |     - |  51.0 |     - |
| GP+PPp |     - |  55.0 |     - |

What is wrong with the 55 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 26 | none |
| unknown_predicate | 15 | L2 |
| syntax | 14 | L1 |

Addressable share: 29/55 = 53% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +9/-14 (p=0.4), L2 +7/-0 (p=0.016), PPp +6/-0 (p=0.031), PPn +6/-0 (p=0.031), PPa +6/-0 (p=0.031), GP+PPp +15/-5 (p=0.041)
