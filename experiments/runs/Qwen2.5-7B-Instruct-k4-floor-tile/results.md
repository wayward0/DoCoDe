## Qwen2.5-7B-Instruct-k4-floor-tile  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 29.0** |  40.0 |  25.3 | 176 | 0 | 0 | 0 |     - /  29.0 |
| L1 | 100.0 | 100.0 | ** 28.0** |  36.0 |  25.3 | 176 | 0 | 0 | 2 |  50.0 /  27.6 |
| L2 | 100.0 | 100.0 | ** 28.0** |  36.0 |  25.3 | 176 | 0 | 0 | 6 |  16.7 /  28.7 |
| L3 | 100.0 | 100.0 | ** 30.0** |  40.0 |  26.7 | 177 | 0 | 0 | 5 |  40.0 /  29.5 |
| L3n |  10.0 |  10.0 | **  1.0** |   4.0 |   0.0 | 939 | 90 | 0 | 100 |   1.0 /     - |
| L4 |  99.0 |  99.0 | ** 16.0** |  40.0 |   8.0 | 339 | 1 | 0 | 9 |  11.1 /  16.5 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  29.0 |     - |
| L1 |     - |  28.0 |     - |
| L2 |     - |  28.0 |     - |
| L3 |     - |  30.0 |     - |
| L3n |     - |   1.0 |     - |
| L4 |     - |  16.0 |     - |

What is wrong with the 71 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 71 | none |

Addressable share: 0/71 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Most frequent mid-answer steers (model wanted -> grammar forced):

- ')\n' -> '\n': 111
- ' )\n' -> ' ': 78
- '）\n' -> ' ': 77
- ' )\n' -> ' tile': 14
- ')\n' -> ')': 10
- ' )\n' -> ' color': 6
- '4' -> '2': 3
- ' ?' -> ' color': 3

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +0/-1 (p=1), L2 +0/-1 (p=1), L3 +1/-0 (p=1), L3n +0/-28 (p=7.5e-09), L4 +2/-15 (p=0.0023)
