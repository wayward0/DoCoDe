## Qwen2.5-1.5B-Instruct-k4-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  80.0 |  74.0 | **  1.0** |   2.0 |   0.0 | 405 | 20 | 0 | 0 |     - /   1.0 |
| L2 |  80.0 |  78.0 | **  1.0** |   2.0 |   0.0 | 409 | 20 | 0 | 69 |   0.0 /   3.2 |
| L3 |  80.0 |  80.0 | **  1.0** |   2.0 |   0.0 | 417 | 20 | 19 | 81 |   0.0 /   5.3 |
| L3n |  23.0 |  23.0 | **  0.0** |   0.0 |   0.0 | 852 | 77 | 0 | 100 |   0.0 /     - |
| L4 |  88.0 |  63.0 | **  1.0** |   0.0 |   2.0 | 565 | 12 | 1 | 68 |   0.0 /   3.1 |
| L1 |  81.0 |  72.0 | **  1.0** |   2.0 |   0.0 | 404 | 19 | 0 | 68 |   0.0 /   3.1 |
| PPp |  94.0 |  78.0 | **  1.0** |   2.0 |   0.0 | 405 | 20 | 0 | 0 |     - /   1.0 |
| PPn |  94.0 |  78.0 | **  1.0** |   2.0 |   0.0 | 405 | 20 | 0 | 0 |     - /   1.0 |
| PPa |  94.0 |  78.0 | **  1.0** |   2.0 |   0.0 | 405 | 20 | 0 | 0 |     - /   1.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |   0.0 |     - |   2.0 |
| L2 |   0.0 |     - |   2.0 |
| L3 |   0.0 |     - |   2.0 |
| L3n |   0.0 |     - |   0.0 |
| L4 |   0.0 |     - |   2.0 |
| L1 |   0.0 |     - |   2.0 |
| PPp |   0.0 |     - |   2.0 |
| PPn |   0.0 |     - |   2.0 |
| PPa |   0.0 |     - |   2.0 |

What is wrong with the 99 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 73 | none |
| truncated | 20 | none |
| arity_mismatch | 3 | L2 |
| undeclared_object | 3 | L3 |
| unknown_predicate | 1 | L2 |

Addressable share: 6/99 = 6% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Most frequent mid-answer steers (model wanted -> grammar forced):

- ')\n' -> ' room': 106
- '1' -> '2': 56
- '2' -> '1': 47
- ')\n' -> '))\n': 44
- ')\n' -> ' b': 37
- '-table' -> ' b': 33
- '2' -> '3': 25
- '6' -> '3': 23

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +0/-0 (p=1), L3 +0/-0 (p=1), L3n +0/-1 (p=1), L4 +1/-1 (p=1), L1 +0/-0 (p=1), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
