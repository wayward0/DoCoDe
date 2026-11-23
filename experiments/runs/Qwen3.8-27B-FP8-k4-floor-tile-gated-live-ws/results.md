## Qwen3.8-27B-FP8-k4-floor-tile-gated-live-ws  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 69.0** |  72.0 |  68.0 | 202 | 0 | 0 | 0 |     - /  69.0 |
| gated | 100.0 | 100.0 | ** 72.0** |  72.0 |  72.0 | 246 | 0 | 0 | 0 |     - /  72.0 |
| L4p | 100.0 | 100.0 | ** 18.8** |     - |  18.8 | 482 | 0 | 0 | 0 |     - /  18.8 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  69.0 |     - |
| gated |     - |  72.0 |     - |
| L4p |     - |  18.8 |     - |

What is wrong with the 31 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 31 | none |

Addressable share: 0/31 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): gated +3/-0 (p=0.25), L4p +3/-0 (p=0.25)
