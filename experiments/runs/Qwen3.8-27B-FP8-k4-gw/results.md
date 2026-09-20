## Qwen3.8-27B-FP8-k4-gw  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 74.0** | 100.0 |  48.0 | 242 | 0 | 0 | 0 |     - /  74.0 |
| L1 | 100.0 | 100.0 | ** 74.0** | 100.0 |  48.0 | 243 | 0 | 0 | 0 |     - /  74.0 |
| L2 | 100.0 | 100.0 | ** 74.0** | 100.0 |  48.0 | 241 | 0 | 0 | 0 |     - /  74.0 |
| L3 | 100.0 | 100.0 | ** 72.0** |  98.0 |  46.0 | 244 | 0 | 0 | 0 |     - /  72.0 |
| L3n | 100.0 | 100.0 | ** 73.0** |  98.0 |  48.0 | 243 | 0 | 0 | 0 |     - /  73.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |  54.0 |  94.0 |
| L1 |  54.0 |  94.0 |
| L2 |  54.0 |  94.0 |
| L3 |  52.0 |  92.0 |
| L3n |  52.0 |  94.0 |

What is wrong with the 26 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 26 | none |

Addressable share: 0/26 = 0% of L0 failures contain an error that some constraint level rules out (checkpoint 1 looks at this number).

Relative to L0 (tasks fixed / tasks broken): L1 +0/-0, L2 +0/-0, L3 +0/-2, L3n +0/-1
