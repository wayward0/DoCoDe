## Qwen2.5-3B-Instruct-k4-floor-tile-gw-20261214-gp-r2-postprocessed  (100 tasks)

| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | mean tokens | truncated | outputs the grammar kept in format | outputs the grammar steered mid-answer | equiv with / without steering |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 |  99.0 |  99.0 | ** 31.0** |  56.0 |  22.7 | 181 | 0 | 0 | 0 |     - /  31.0 |
| GP | 100.0 | 100.0 | ** 29.0** |  60.0 |  18.7 | 181 | 0 | 0 | 0 |     - /  29.0 |
| L2 |  99.0 |  98.0 | ** 30.0** |  56.0 |  21.3 | 190 | 1 | 0 | 0 |     - /  30.0 |
| PPp |  99.0 |  99.0 | ** 31.0** |  56.0 |  22.7 | 181 | 0 | 0 | 0 |     - /  31.0 |
| PPn |  99.0 |  99.0 | ** 31.0** |  56.0 |  22.7 | 181 | 0 | 0 | 0 |     - /  31.0 |
| PPa |  99.0 |  99.0 | ** 31.0** |  56.0 |  22.7 | 181 | 0 | 0 | 0 |     - /  31.0 |

Equivalence by domain:

| level | blocksworld | floor-tile | gripper |
|---|---|---|---|
| L0 |     - |  31.0 |     - |
| GP |     - |  29.0 |     - |
| L2 |     - |  30.0 |     - |
| PPp |     - |  31.0 |     - |
| PPn |     - |  31.0 |     - |
| PPa |     - |  31.0 |     - |

What is wrong with the 69 non-equivalent L0 outputs (an output can have several kinds):

| kind | outputs | lowest level that prevents it |
|---|---|---|
| semantic only (reads fine, conforms, wrong meaning) | 68 | none |
| syntax | 1 | L1 |

Addressable share: 1/69 = 1% of L0 failures contain an error that some constraint level rules out (truncated outputs excluded: no level prevents them).

Relative to L0 (tasks fixed / tasks broken, exact McNemar p): GP +4/-6 (p=0.75), L2 +0/-1 (p=1), PPp +0/-0 (p=1), PPn +0/-0 (p=1), PPa +0/-0 (p=1)
