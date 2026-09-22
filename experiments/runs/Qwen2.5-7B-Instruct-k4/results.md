## Qwen2.5-7B-Instruct-k4  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 | 100.0 | ** 13.0** |  24.0 |   2.0 | 240 | 0 | 0 | 0 |     - /  13.0 |
| L2 |  98.0 |  98.0 | ** 13.0** |  24.0 |   2.0 | 254 | 2 | 0 | 20 |  10.0 /  13.8 |
| L3 |  98.0 |  98.0 | ** 12.0** |  22.0 |   2.0 | 257 | 2 | 0 | 24 |   4.2 /  14.5 |
| L3n |  55.0 |  55.0 | **  9.0** |  18.0 |   0.0 | 595 | 45 | 0 | 100 |   9.0 /     - |
| L4 | 100.0 |  96.0 | **  7.0** |  12.0 |   2.0 | 412 | 0 | 0 | 17 |   5.9 /   7.2 |
| L1 |  99.0 |  97.0 | ** 13.0** |  24.0 |   2.0 | 248 | 1 | 0 | 30 |   3.3 /  17.1 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |   6.0 |  20.0 |
| L2 |   6.0 |  20.0 |
| L3 |   4.0 |  20.0 |
| L3n |   4.0 |  14.0 |
| L4 |  12.0 |   2.0 |
| L1 |   6.0 |  20.0 |

What is wrong with the 87 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 87 | none |

Addressable share: 0/87 = 0% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Most frequent mid-answer steers (model wanted -> grammar forced):

- ')\n' -> ' b': 66
- ')\n' -> ')': 56
- ' (' -> '(and': 54
- ')\n' -> ' room': 49
- '))))\n' -> ')))\n': 20
- '))))\n' -> ')\n': 14
- ')))))\n' -> '))': 11
- ')\n' -> '_': 8

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +0/-0 (p=1), L3 +0/-1 (p=1), L3n +0/-4 (p=0.12), L4 +4/-10 (p=0.18), L1 +0/-0 (p=1)
