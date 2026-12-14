## Qwen2.5-3B-Instruct-k4-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  88.0 | ** 17.0** |  24.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  17.0 |
| L1 |  99.0 |  90.0 | ** 17.0** |  24.0 |  10.0 | 245 | 1 | 1 | 17 |   0.0 /  20.5 |
| L2 | 100.0 |  95.0 | ** 16.0** |  22.0 |  10.0 | 243 | 0 | 1 | 18 |   0.0 /  19.5 |
| L3 | 100.0 | 100.0 | ** 17.0** |  24.0 |  10.0 | 246 | 0 | 1 | 99 |  17.2 /   0.0 |
| L3n |  62.0 |  62.0 | ** 14.0** |  22.0 |   6.0 | 529 | 38 | 0 | 100 |  14.0 /     - |
| L4 | 100.0 |  90.0 | **  8.0** |   8.0 |   8.0 | 423 | 0 | 0 | 21 |   4.8 /   8.9 |
| PPp | 100.0 |  88.0 | ** 17.0** |  24.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  17.0 |
| PPn | 100.0 |  88.0 | ** 17.0** |  24.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  17.0 |
| PPa | 100.0 |  88.0 | ** 17.0** |  24.0 |  10.0 | 240 | 0 | 0 | 0 |     - /  17.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  16.0 |     - |  18.0 |
| L1 |  16.0 |     - |  18.0 |
| L2 |  16.0 |     - |  16.0 |
| L3 |  14.0 |     - |  20.0 |
| L3n |  14.0 |     - |  14.0 |
| L4 |   6.0 |     - |  10.0 |
| PPp |  16.0 |     - |  18.0 |
| PPn |  16.0 |     - |  18.0 |
| PPa |  16.0 |     - |  18.0 |

What is wrong with the 83 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 71 | none |
| arity_mismatch | 6 | L2 |
| undeclared_object | 6 | L3 |

Addressable share: 12/83 = 14% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Most frequent mid-answer steers (model wanted -> grammar forced):

- ')\n' -> '))\n': 95
- ')\n' -> ' b': 79
- ')\n' -> ')': 62
- ')\n' -> ' room': 27
- '-table' -> ' b': 13
- ' b' -> ')\n': 12
- 'on' -> 'clear': 9
- 'clear' -> 'on': 8

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +1/-1 (p=1), L2 +0/-1 (p=1), L3 +1/-1 (p=1), L3n +1/-4 (p=0.38), L4 +0/-9 (p=0.0039), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
