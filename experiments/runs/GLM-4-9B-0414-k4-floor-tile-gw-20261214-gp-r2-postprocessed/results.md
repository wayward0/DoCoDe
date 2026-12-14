## GLM-4-9B-0414-k4-floor-tile-gw-20261214-gp-r2-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 49.0** |  52.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  49.0 |
| GP | 100.0 | 100.0 | ** 42.0** |  44.0 |  41.3 | 182 | 0 | 0 | 0 |     - /  42.0 |
| L2 | 100.0 | 100.0 | ** 53.0** |  52.0 |  53.3 | 182 | 0 | 0 | 0 |     - /  53.0 |
| L4p |  90.0 |  84.0 | ** 17.0** |  24.0 |  14.7 | 445 | 10 | 0 | 0 |     - /  17.0 |
| PPp | 100.0 | 100.0 | ** 49.0** |  52.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  49.0 |
| PPn | 100.0 | 100.0 | ** 49.0** |  52.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  49.0 |
| PPa | 100.0 | 100.0 | ** 49.0** |  52.0 |  48.0 | 183 | 0 | 0 | 0 |     - /  49.0 |
| GP+PPp | 100.0 | 100.0 | ** 42.0** |  44.0 |  41.3 | 182 | 0 | 0 | 0 |     - /  42.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  49.0 |     - |
| GP |     - |  42.0 |     - |
| L2 |     - |  53.0 |     - |
| L4p |     - |  17.0 |     - |
| PPp |     - |  49.0 |     - |
| PPn |     - |  49.0 |     - |
| PPa |     - |  49.0 |     - |
| GP+PPp |     - |  42.0 |     - |

What is wrong with the 51 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 51 | none |

Addressable share: 0/51 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +1/-8 (p=0.039), L2 +4/-0 (p=0.12), L4p +0/-32 (p=4.7e-10), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1), GP+PPp +1/-8 (p=0.039)
