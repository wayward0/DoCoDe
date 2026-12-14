## Qwen2.5-3B-Instruct-k4-floor-tile-gw-20261214-gp-r1-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 100.0 |  99.0 | ** 26.0** |  48.0 |  18.7 | 181 | 0 | 0 | 0 |     - /  26.0 |
| GP | 100.0 | 100.0 | ** 30.0** |  60.0 |  20.0 | 181 | 0 | 0 | 0 |     - /  30.0 |
| L2 |  99.0 |  98.0 | ** 29.0** |  52.0 |  21.3 | 190 | 1 | 0 | 0 |     - /  29.0 |
| PPp | 100.0 |  99.0 | ** 26.0** |  48.0 |  18.7 | 181 | 0 | 0 | 0 |     - /  26.0 |
| PPn | 100.0 | 100.0 | ** 26.0** |  48.0 |  18.7 | 181 | 0 | 0 | 0 |     - /  26.0 |
| PPa | 100.0 | 100.0 | ** 26.0** |  48.0 |  18.7 | 181 | 0 | 0 | 0 |     - /  26.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  26.0 |     - |
| GP |     - |  30.0 |     - |
| L2 |     - |  29.0 |     - |
| PPp |     - |  26.0 |     - |
| PPn |     - |  26.0 |     - |
| PPa |     - |  26.0 |     - |

What is wrong with the 74 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 73 | none |
| unknown_predicate | 1 | L2 |

Addressable share: 1/74 = 1% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +7/-3 (p=0.34), L2 +3/-0 (p=0.25), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
