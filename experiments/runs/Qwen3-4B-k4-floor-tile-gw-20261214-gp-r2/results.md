## Qwen3-4B-k4-floor-tile-gw-20261214-gp-r2  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  85.0 |  70.0 | ** 46.0** |  36.0 |  49.3 | 184 | 0 | 0 | 0 |     - /  46.0 |
| GP |  76.0 |  62.0 | ** 38.0** |  48.0 |  34.7 | 183 | 0 | 0 | 0 |     - /  38.0 |
| L2 | 100.0 | 100.0 | ** 52.0** |  40.0 |  56.0 | 184 | 0 | 0 | 0 |     - /  52.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  46.0 |     - |
| GP |     - |  38.0 |     - |
| L2 |     - |  52.0 |     - |

What is wrong with the 54 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 24 | none |
| syntax | 15 | L1 |
| unknown_predicate | 15 | L2 |

Addressable share: 30/54 = 56% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +6/-14 (p=0.12), L2 +6/-0 (p=0.031)
