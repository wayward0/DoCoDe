## Qwen3.8-27B-FP8-k4-floor-tile-gated-live  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 68.0** |  72.0 |  66.7 | 202 | 0 | 0 | 0 |     - /  68.0 |
| gated | 100.0 | 100.0 | ** 85.0** |  72.0 |  89.3 | 1127 | 0 | 0 | 0 |     - /  85.0 |
| L4 | 100.0 | 100.0 | **100.0** |     - | 100.0 | 5648 | 0 | 0 | 0 |     - / 100.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  68.0 |     - |
| gated |     - |  85.0 |     - |
| L4 |     - | 100.0 |     - |

What is wrong with the 32 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 32 | none |

Addressable share: 0/32 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): gated +17/-0 (p=1.5e-05), L4 +17/-0 (p=1.5e-05)
