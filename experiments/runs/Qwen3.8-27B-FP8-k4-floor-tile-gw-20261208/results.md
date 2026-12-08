## Qwen3.8-27B-FP8-k4-floor-tile-gw-20261208  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 69.0** |  76.0 |  66.7 | 200 | 0 | 0 | 0 |     - /  69.0 |
| L2 | 100.0 | 100.0 | ** 70.0** |  80.0 |  66.7 | 201 | 0 | 0 | 0 |     - /  70.0 |
| L4 | 100.0 | 100.0 | ** 64.0** |  56.0 |  66.7 | 1169 | 0 | 0 | 0 |     - /  64.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  69.0 |     - |
| L2 |     - |  70.0 |     - |
| L4 |     - |  64.0 |     - |

What is wrong with the 31 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 31 | none |

Addressable share: 0/31 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +4/-3 (p=1), L4 +15/-20 (p=0.5)
