## Qwen2.5-3B-Instruct-k4-floor-tile  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  99.0 | ** 32.0** |  56.0 |  24.0 | 181 | 0 | 0 | 0 |     - /  32.0 |
| L1 |  99.0 |  98.0 | ** 33.0** |  56.0 |  25.3 | 192 | 1 | 0 | 12 |  50.0 /  30.7 |
| L2 | 100.0 |  99.0 | ** 30.0** |  52.0 |  22.7 | 182 | 0 | 0 | 10 |  20.0 /  31.1 |
| L3 |  99.0 |  99.0 | ** 30.0** |  56.0 |  21.3 | 194 | 1 | 0 | 14 |  21.4 /  31.4 |
| L3n |   0.0 |   0.0 | **  0.0** |   0.0 |   0.0 | 1024 | 100 | 0 | 100 |   0.0 /     - |
| L4 |  99.0 |  77.0 | ** 11.0** |  20.0 |   8.0 | 337 | 1 | 1 | 15 |   6.7 /  11.8 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  32.0 |     - |
| L1 |     - |  33.0 |     - |
| L2 |     - |  30.0 |     - |
| L3 |     - |  30.0 |     - |
| L3n |     - |   0.0 |     - |
| L4 |     - |  11.0 |     - |

What is wrong with the 68 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 67 | none |
| undeclared_object | 1 | L3 |

Addressable share: 1/68 = 1% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Most frequent mid-answer steers (model wanted -> grammar forced):

- ')\n' -> '\n': 100
- ' )\n' -> ' ': 100
- '1' -> ' ': 100
- ' ))\n' -> ' ': 9
- ')))\n' -> ' ': 8
- '))\n' -> ')\n': 8
- ')))\n' -> ' (': 5
- '3' -> '1': 3

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +3/-2 (p=1), L2 +0/-2 (p=0.5), L3 +0/-2 (p=0.5), L3n +0/-32 (p=4.7e-10), L4 +2/-23 (p=1.9e-05)
