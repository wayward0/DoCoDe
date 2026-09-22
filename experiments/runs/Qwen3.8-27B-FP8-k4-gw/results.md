## Qwen3.8-27B-FP8-k4-gw  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 72.0** |  98.0 |  46.0 | 240 | 0 | 0 | 0 |     - /  72.0 |
| L1 | 100.0 | 100.0 | ** 74.0** | 100.0 |  48.0 | 241 | 0 | 0 | 0 |     - /  74.0 |
| L2 | 100.0 | 100.0 | ** 74.0** | 100.0 |  48.0 | 243 | 0 | 0 | 0 |     - /  74.0 |
| L3 | 100.0 | 100.0 | ** 74.0** | 100.0 |  48.0 | 242 | 0 | 0 | 0 |     - /  74.0 |
| L3n | 100.0 | 100.0 | ** 73.0** |  98.0 |  48.0 | 242 | 0 | 0 | 0 |     - /  73.0 |
| L4 |  97.0 |  97.0 | ** 96.0** | 100.0 |  92.0 | 3744 | 0 | 0 | 0 |     - /  96.0 |
| L4p | 100.0 | 100.0 | ** 88.0** | 100.0 |  76.0 | 641 | 0 | 0 | 0 |     - /  88.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |  50.0 |  94.0 |
| L1 |  54.0 |  94.0 |
| L2 |  54.0 |  94.0 |
| L3 |  54.0 |  94.0 |
| L3n |  52.0 |  94.0 |
| L4 | 100.0 |  92.0 |
| L4p |  84.0 |  92.0 |

What is wrong with the 28 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 28 | none |

Addressable share: 0/28 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +2/-0 (p=0.5), L2 +2/-0 (p=0.5), L3 +2/-0 (p=0.5), L3n +2/-1 (p=1), L4 +25/-1 (p=8e-07), L4p +17/-1 (p=0.00014)
