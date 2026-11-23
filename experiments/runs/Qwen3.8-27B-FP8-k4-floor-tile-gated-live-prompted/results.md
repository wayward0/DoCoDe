## Qwen3.8-27B-FP8-k4-floor-tile-gated-live-prompted  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 68.0** |  72.0 |  66.7 | 202 | 0 | 0 | 0 |     - /  68.0 |
| gated | 100.0 | 100.0 | ** 70.0** |  72.0 |  69.3 | 240 | 0 | 0 | 0 |     - /  70.0 |
| L4p | 100.0 | 100.0 | ** 11.8** |     - |  11.8 | 434 | 0 | 0 | 0 |     - /  11.8 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  68.0 |     - |
| gated |     - |  70.0 |     - |
| L4p |     - |  11.8 |     - |

What is wrong with the 32 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 32 | none |

Addressable share: 0/32 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): gated +2/-0 (p=0.5), L4p +2/-0 (p=0.5)
