## Qwen2.5-7B-Instruct-k4-gw-20261214-rep-r2  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  99.0 |  99.0 | ** 13.0** |  24.0 |   2.0 | 246 | 0 | 0 | 0 |     - /  13.0 |
| L1 |  99.0 |  99.0 | ** 13.0** |  24.0 |   2.0 | 251 | 1 | 0 | 0 |     - /  13.0 |
| L2 |  99.0 |  99.0 | ** 13.0** |  24.0 |   2.0 | 250 | 1 | 0 | 0 |     - /  13.0 |
| L3 |  99.0 |  99.0 | ** 13.0** |  24.0 |   2.0 | 250 | 1 | 0 | 0 |     - /  13.0 |
| L3n |  56.0 |  56.0 | ** 11.0** |  22.0 |   0.0 | 589 | 44 | 0 | 0 |     - /  11.0 |
| L4p | 100.0 |  99.0 | ** 12.0** |  20.0 |   4.0 | 412 | 0 | 0 | 0 |     - /  12.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |   6.0 |     - |  20.0 |
| L1 |   6.0 |     - |  20.0 |
| L2 |   6.0 |     - |  20.0 |
| L3 |   6.0 |     - |  20.0 |
| L3n |   6.0 |     - |  16.0 |
| L4p |  20.0 |     - |   4.0 |

What is wrong with the 87 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 86 | none |
| syntax | 1 | L1 |

Addressable share: 1/87 = 1% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +0/-0 (p=1), L2 +0/-0 (p=1), L3 +0/-0 (p=1), L3n +0/-2 (p=0.5), L4p +9/-10 (p=1)
