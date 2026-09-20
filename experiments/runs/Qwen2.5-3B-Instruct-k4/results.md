## Qwen2.5-3B-Instruct-k4  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs with a heavy intervention | equiv with / without one |
|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  88.0 | ** 17.0** |  24.0 |  10.0 | 240 | 0 | 0 |     - /  17.0 |
| L1 |  99.0 |  90.0 | ** 17.0** |  24.0 |  10.0 | 245 | 1 | 18 |   0.0 /  20.7 |
| L2 | 100.0 |  95.0 | ** 16.0** |  22.0 |  10.0 | 243 | 0 | 19 |   0.0 /  19.8 |
| L3 | 100.0 | 100.0 | ** 17.0** |  24.0 |  10.0 | 246 | 0 | 100 |  17.0 /     - |
| L3n |  62.0 |  62.0 | ** 14.0** |  22.0 |   6.0 | 529 | 38 | 100 |  14.0 /     - |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |  16.0 |  18.0 |
| L1 |  16.0 |  18.0 |
| L2 |  16.0 |  16.0 |
| L3 |  14.0 |  20.0 |
| L3n |  14.0 |  14.0 |

What is wrong with the 83 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 71 | none |
| arity_mismatch | 6 | L2 |
| undeclared_object | 6 | L3 |

Addressable share: 12/83 = 14% of L0 failures contain an error that some constraint level rules out (checkpoint 1 looks at this number).

Most frequent heavy interventions (model wanted -> grammar forced):

- '\n' -> '<|endoftext|>': 100
- ')\n' -> '))\n': 91
- ')\n' -> ' b': 78
- ')\n' -> ')': 62
- '  \n' -> '<|endoftext|>': 49
- ')\n' -> ' room': 27
- '<|im_start|>' -> ' ': 16
- '  \n' -> '<|im_end|>': 13

Relative to L0 (tasks fixed / tasks broken): L1 +1/-1, L2 +0/-1, L3 +1/-1, L3n +1/-4
