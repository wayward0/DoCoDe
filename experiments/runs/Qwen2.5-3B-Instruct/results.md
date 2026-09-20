## Qwen2.5-3B-Instruct  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs with a heavy intervention | equiv with / without one |
|---|---|---|---|---|---|---|---|---|---|
| L0 |  84.0 |  58.0 | **  4.0** |   6.0 |   2.0 | 234 | 0 | 1 | 100.0 /   3.0 |
| L1 |  94.0 |  65.0 | **  3.0** |   6.0 |   0.0 | 266 | 6 | 1 |   0.0 /   3.0 |
| L2 |  95.0 |  79.0 | **  6.0** |  10.0 |   2.0 | 268 | 5 | 1 | 100.0 /   5.1 |
| L3 |  95.0 |  95.0 | **  6.0** |  10.0 |   2.0 | 274 | 5 | 0 |     - /   6.0 |
| L3n |  50.0 |  50.0 | **  9.0** |  16.0 |   2.0 | 628 | 50 | 0 |     - /   9.0 |

Equivalence by domain:

| level | blocksworld | gripper |
|---|---|---|
| L0 |   4.0 |   4.0 |
| L1 |   4.0 |   2.0 |
| L2 |   4.0 |   8.0 |
| L3 |   4.0 |   8.0 |
| L3n |   4.0 |  14.0 |

What is wrong with the 96 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 54 | none |
| undeclared_object | 17 | L3 |
| syntax | 12 | L1 |
| arity_mismatch | 8 | L2 |
| unsupported_construct | 4 | L1 |
| unknown_predicate | 1 | L2 |

Addressable share: 42/96 = 44% of L0 failures contain an error that some constraint level rules out (checkpoint 1 looks at this number).

Most frequent heavy interventions (model wanted -> grammar forced):

- '9' -> '1': 1
- 'free' -> 'at': 1

Relative to L0 (tasks fixed / tasks broken): L1 +0/-1, L2 +2/-0, L3 +2/-0, L3n +6/-1
