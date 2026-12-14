## Qwen3-4B-k4-floor-tile-gw-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  87.0 |  72.0 | ** 44.0** |  36.0 |  46.7 | 184 | 0 | 0 | 0 |     - /  44.0 |
| L2 | 100.0 | 100.0 | ** 52.0** |  40.0 |  56.0 | 184 | 0 | 0 | 0 |     - /  52.0 |
| L3 | 100.0 | 100.0 | ** 50.0** |  40.0 |  53.3 | 185 | 0 | 0 | 0 |     - /  50.0 |
| L4p |  99.0 |  99.0 | ** 42.0** |  44.0 |  41.3 | 364 | 1 | 0 | 0 |     - /  42.0 |
| L4 | 100.0 | 100.0 | ** 58.0** |  56.0 |  58.7 | 5443 | 0 | 0 | 0 |     - /  58.0 |
| PPp | 100.0 |  85.0 | ** 49.0** |  40.0 |  52.0 | 184 | 0 | 0 | 0 |     - /  49.0 |
| PPn | 100.0 | 100.0 | ** 49.0** |  40.0 |  52.0 | 184 | 0 | 0 | 0 |     - /  49.0 |
| PPa | 100.0 | 100.0 | ** 49.0** |  40.0 |  52.0 | 184 | 0 | 0 | 0 |     - /  49.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  44.0 |     - |
| L2 |     - |  52.0 |     - |
| L3 |     - |  50.0 |     - |
| L4p |     - |  42.0 |     - |
| L4 |     - |  58.0 |     - |
| PPp |     - |  49.0 |     - |
| PPn |     - |  49.0 |     - |
| PPa |     - |  49.0 |     - |

What is wrong with the 56 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 28 | none |
| unknown_predicate | 15 | L2 |
| syntax | 13 | L1 |

Addressable share: 28/56 = 50% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +8/-0 (p=0.0078), L3 +6/-0 (p=0.031), L4p +13/-15 (p=0.85), L4 +22/-8 (p=0.016), PPp +5/-0 (p=0.062), PPn +5/-0 (p=0.062), PPa +5/-0 (p=0.062)
