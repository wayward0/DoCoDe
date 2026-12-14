## Qwen4-35B-A3B-k4-gw-20261214  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  95.0 |  91.0 | ** 56.0** |  90.0 |  22.0 | 278 | 3 | 0 | 0 |     - /  56.0 |
| L1 | 100.0 |  98.0 | ** 62.0** |  96.0 |  28.0 | 245 | 0 | 0 | 0 |     - /  62.0 |
| L2 | 100.0 |  99.0 | ** 63.0** |  96.0 |  30.0 | 244 | 0 | 0 | 0 |     - /  63.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |  48.0 |     - |  64.0 |
| L1 |  50.0 |     - |  74.0 |
| L2 |  52.0 |     - |  74.0 |

What is wrong with the 44 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 35 | none |
| truncated | 3 | none |
| undeclared_object | 3 | L3 |
| no_pddl | 1 | L1 |
| unsupported_construct | 1 | L1 |
| unknown_type | 1 | L2 |

Addressable share: 6/44 = 14% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): L1 +8/-2 (p=0.11), L2 +8/-1 (p=0.039)
