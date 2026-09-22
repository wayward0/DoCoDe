## Qwen3.8-27B-FP8-k4-gw-think  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  95.0 |  95.0 | ** 95.0** | 100.0 |  90.0 | 3203 | 5 | 0 | 0 |     - /  95.0 |
| L2 |  93.0 |  93.0 | ** 92.0** |  98.0 |  86.0 | 3518 | 7 | 0 | 0 |     - /  92.0 |
| L3 |  92.0 |  92.0 | ** 69.0** |  96.0 |  42.0 | 3431 | 8 | 0 | 0 |     - /  69.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 | 100.0 |  90.0 |
| L2 |  96.0 |  88.0 |
| L3 |  54.0 |  84.0 |

What is wrong with the 5 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 0 | none |
| truncated | 5 | none |

Addressable share: 0/5 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +2/-5 (p=0.45), L3 +1/-27 (p=2.2e-07)
