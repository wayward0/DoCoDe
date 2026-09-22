## Qwen3-4B-k4-gw-think  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  79.0 |  79.0 | ** 29.0** |  46.0 |  12.0 | 3963 | 15 | 0 | 0 |     - /  29.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |  22.0 |  36.0 |

What is wrong with the 71 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 50 | none |
| truncated | 15 | none |
| syntax | 6 | L1 |

Addressable share: 6/71 = 8% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).
