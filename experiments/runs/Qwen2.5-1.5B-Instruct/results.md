## Qwen2.5-1.5B-Instruct  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs with a heavy intervention | equiv with / without one |
|---|---|---|---|---|---|---|---|---|---|
| L0 |  87.0 |  78.0 | **  5.0** |   8.0 |   2.0 | 356 | 12 | 0 |     - /   5.0 |
| L1 |  89.0 |  83.0 | **  3.0** |   6.0 |   0.0 | 335 | 11 | 1 |   0.0 /   3.0 |
| L2 |  91.0 |  84.0 | **  4.0** |   8.0 |   0.0 | 341 | 9 | 0 |     - /   4.0 |
| L3 |  88.0 |  85.0 | **  6.0** |   8.0 |   4.0 | 361 | 12 | 1 |   0.0 /   6.1 |
| L3n |  21.0 |  21.0 | **  2.0** |   4.0 |   0.0 | 865 | 79 | 0 |     - /   2.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |   8.0 |   2.0 |
| L1 |   6.0 |   0.0 |
| L2 |   8.0 |   0.0 |
| L3 |   8.0 |   4.0 |
| L3n |   4.0 |   0.0 |

What is wrong with the 95 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 73 | none |
| syntax | 13 | L1 |
| duplicate_object | 5 | none |
| undeclared_object | 3 | L3 |
| arity_mismatch | 1 | L2 |

Addressable share: 22/95 = 23% of L0 failures contain an error that some constraint level rules out (checkpoint 1 looks at this number).

Most frequent heavy interventions (model wanted -> grammar forced):

- 'free' -> 'g': 1
- 'carry' -> 'at': 1

Relative to L0 (tasks fixed / tasks broken): L1 +0/-2, L2 +1/-2, L3 +1/-0, L3n +0/-3
