## Qwen2.5-0.5B-Instruct-k4-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  72.0 |  55.0 | **  0.0** |   0.0 |   0.0 | 464 | 26 | 0 | 0 |     - /   0.0 |
| L2 |  62.0 |  57.0 | **  0.0** |   0.0 |   0.0 | 547 | 38 | 0 | 37 |   0.0 /   0.0 |
| L3 |  69.0 |  69.0 | **  0.0** |   0.0 |   0.0 | 511 | 31 | 0 | 38 |   0.0 /   0.0 |
| L3n |   7.0 |   7.0 | **  0.0** |   0.0 |   0.0 | 975 | 93 | 0 | 100 |   0.0 /     - |
| L4 |  68.0 |  62.0 | **  2.0** |   2.0 |   2.0 | 1285 | 32 | 0 | 31 |   3.2 /   1.4 |
| L1 |  66.0 |  54.0 | **  0.0** |   0.0 |   0.0 | 515 | 34 | 1 | 15 |   0.0 /   0.0 |
| PPp |  92.0 |  59.0 | **  0.0** |   0.0 |   0.0 | 464 | 26 | 0 | 0 |     - /   0.0 |
| PPn |  92.0 |  68.0 | **  0.0** |   0.0 |   0.0 | 464 | 26 | 0 | 0 |     - /   0.0 |
| PPa |  92.0 |  68.0 | **  0.0** |   0.0 |   0.0 | 464 | 26 | 0 | 0 |     - /   0.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |   0.0 |     - |   0.0 |
| L2 |   0.0 |     - |   0.0 |
| L3 |   0.0 |     - |   0.0 |
| L3n |   0.0 |     - |   0.0 |
| L4 |   4.0 |     - |   0.0 |
| L1 |   0.0 |     - |   0.0 |
| PPp |   0.0 |     - |   0.0 |
| PPn |   0.0 |     - |   0.0 |
| PPa |   0.0 |     - |   0.0 |

What is wrong with the 100 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 55 | none |
| truncated | 26 | none |
| unknown_predicate | 9 | L2 |
| undeclared_object | 5 | L3 |
| arity_mismatch | 4 | L2 |
| syntax | 2 | L1 |

Addressable share: 19/100 = 19% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Most frequent mid-answer steers (model wanted -> grammar forced):

- ')\n' -> ' b': 103
- ')\n' -> ' room': 85
- ')\n' -> '\n': 34
- ' b' -> ')\n': 21
- ' )\n' -> ' ': 13
- '2' -> '1': 11
- ' ball' -> '-': 11
- ' room' -> ')\n': 8

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L2 +0/-0 (p=1), L3 +0/-0 (p=1), L3n +0/-0 (p=1), L4 +2/-0 (p=0.5), L1 +0/-0 (p=1), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
