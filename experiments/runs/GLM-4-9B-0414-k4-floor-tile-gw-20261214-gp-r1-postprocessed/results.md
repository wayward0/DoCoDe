## GLM-4-9B-0414-k4-floor-tile-gw-20261214-gp-r1-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 50.0** |  56.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  50.0 |
| GP | 100.0 | 100.0 | ** 42.0** |  44.0 |  41.3 | 182 | 0 | 0 | 0 |     - /  42.0 |
| L2 | 100.0 | 100.0 | ** 53.0** |  52.0 |  53.3 | 182 | 0 | 0 | 0 |     - /  53.0 |
| L4p |  88.0 |  82.0 | ** 19.0** |  24.0 |  17.3 | 459 | 12 | 0 | 0 |     - /  19.0 |
| PPp | 100.0 | 100.0 | ** 50.0** |  56.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  50.0 |
| PPn | 100.0 | 100.0 | ** 50.0** |  56.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  50.0 |
| PPa | 100.0 | 100.0 | ** 50.0** |  56.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  50.0 |
| GP+PPp | 100.0 | 100.0 | ** 42.0** |  44.0 |  41.3 | 182 | 0 | 0 | 0 |     - /  42.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  50.0 |     - |
| GP |     - |  42.0 |     - |
| L2 |     - |  53.0 |     - |
| L4p |     - |  19.0 |     - |
| PPp |     - |  50.0 |     - |
| PPn |     - |  50.0 |     - |
| PPa |     - |  50.0 |     - |
| GP+PPp |     - |  42.0 |     - |

What is wrong with the 50 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 50 | none |

Addressable share: 0/50 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +1/-9 (p=0.021), L2 +4/-1 (p=0.38), L4p +1/-32 (p=7.9e-09), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1), GP+PPp +1/-9 (p=0.021)
