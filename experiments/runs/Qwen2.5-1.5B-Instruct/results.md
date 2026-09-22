## Qwen2.5-1.5B-Instruct  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  87.0 |  78.0 | **  5.0** |   8.0 |   2.0 | 356 | 12 | 0 | 0 |     - /   5.0 |
| L1 |  89.0 |  83.0 | **  3.0** |   6.0 |   0.0 | 335 | 11 | 0 | 1 |   0.0 /   3.0 |
| L2 |  91.0 |  84.0 | **  4.0** |   8.0 |   0.0 | 341 | 9 | 0 | 0 |     - /   4.0 |
| L3 |  88.0 |  85.0 | **  6.0** |   8.0 |   4.0 | 361 | 12 | 0 | 1 |   0.0 /   6.1 |
| L3n |  21.0 |  21.0 | **  2.0** |   4.0 |   0.0 | 865 | 79 | 0 | 0 |     - /   2.0 |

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
| truncated | 12 | none |
| duplicate_object | 5 | none |
| undeclared_object | 3 | L3 |
| syntax | 1 | L1 |
| arity_mismatch | 1 | L2 |

Addressable share: 10/95 = 11% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Most frequent mid-answer steers (model wanted -> grammar forced):

- 'free' -> 'g': 1
- 'carry' -> 'at': 1

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +0/-2 (p=0.5), L2 +1/-2 (p=1), L3 +1/-0 (p=1), L3n +0/-3 (p=0.25)
