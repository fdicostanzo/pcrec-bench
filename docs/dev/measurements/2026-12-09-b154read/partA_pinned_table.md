| row | pattern | regime | VM twin (default) median / IQR | LEVER median | lever/twin | verdict | LEVER+no-rev-end median | /twin | verdict | engine/scan: twin -> lever -> norevend |
|---|---|---|---|---|---|---|---|---|---|---|
| 7 | `(?<=ab)c*\z` (end-lb-c-z) | short (48 subj) | 6,652.6 / 62.7 | 187.6 | x0.028 | **FASTER** | 4,091.8 | x0.615 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 7 | `(?<=ab)c*\z` (end-lb-c-z) | large (9 subj) | 328,227.8 / 209.7 | 37.7 | x0.000 | **FASTER** | 607,200.7 | x1.850 | SLOWER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 8 | `(?<!ab)c*\z` (end-nlb-c-z) | short (48 subj) | 64,536.4 / 60.5 | 297.2 | x0.005 | **FASTER** | 9,560.4 | x0.148 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 8 | `(?<!ab)c*\z` (end-nlb-c-z) | large (9 subj) | 12,412,941.0 / 230,913.9 | 54.1 | x0.000 | **FASTER** | 815,750.4 | x0.066 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 9 | `(?<!b\n)c*$` (end-nlb-nl-c-dollar) | short (48 subj) | 67,928.3 / 63.8 | 361.7 | x0.005 | **FASTER** | 4,293.3 | x0.063 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 9 | `(?<!b\n)c*$` (end-nlb-nl-c-dollar) | large (9 subj) | 12,894,695.0 / 402,614.9 | 75.4 | x0.000 | **FASTER** | 370,676.6 | x0.029 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 10 | `[ab]+(?<=ab)$` (end-ab-lb-dollar) | short (48 subj) | 2,164,711.7 / 21,800.6 | 289.3 | x0.000 | **FASTER** | 5,405.1 | x0.002 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 10 | `[ab]+(?<=ab)$` (end-ab-lb-dollar) | large (9 subj) | 4,453,488.6 / 18,443.0 | 337.7 | x0.000 | **FASTER** | 595,828.2 | x0.134 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 11 | `[ab]+(?<!ab)$` (end-ab-nlb-dollar) | short (48 subj) | 334,245.3 / 3,182.8 | 519.0 | x0.002 | **FASTER** | 6,568.0 | x0.020 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 11 | `[ab]+(?<!ab)$` (end-ab-nlb-dollar) | large (9 subj) | 5,941,368.8 / 24,072.3 | 343.2 | x0.000 | **FASTER** | 1,671,817.4 | x0.281 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 12 | `c$\|\Z\w(?<=\nb)$` (end-alt-z-lb) | short (48 subj) | 291.8 / 1.4 | 172.9 | x0.593 | **FASTER** | 267.3 | x0.916 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 12 | `c$\|\Z\w(?<=\nb)$` (end-alt-z-lb) | large (9 subj) | 50.0 / 0.2 | 29.8 | x0.596 | **FASTER** | 47.2 | x0.943 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 13 | `-?(?:(?=)\|)$` (end-empty-alt-dash) | short (48 subj) | 1,058.3 / 3.1 | 275.7 | x0.261 | **FASTER** | 386.2 | x0.365 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 13 | `-?(?:(?=)\|)$` (end-empty-alt-dash) | large (9 subj) | 215.5 / 7.2 | 62.2 | x0.288 | **FASTER** | 90.1 | x0.418 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 14 | `\w{1,2}(?:(?=)\|)$` (end-empty-alt-w) | short (48 subj) | 568.1 / 2.3 | 294.5 | x0.518 | **FASTER** | 417.3 | x0.735 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 14 | `\w{1,2}(?:(?=)\|)$` (end-empty-alt-w) | large (9 subj) | 148.9 / 4.6 | 68.9 | x0.462 | **FASTER** | 105.6 | x0.709 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 15 | `(?<=(?s).{64})x` (reach-dense) | short (48 subj) | 1,566.2 / 31.4 | 2,600.7 | x1.661 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 15 | `(?<=(?s).{64})x` (reach-dense) | large (9 subj) | 7,431,518.7 / 170,330.3 | 13,309,208.6 | x1.791 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16a | `(?<!x{300})c+` (grow-nlb-x300) | short (48 subj) | 888.0 / 5.7 | 4,632.0 | x5.216 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16a | `(?<!x{300})c+` (grow-nlb-x300) | large (9 subj) | 1,101,156.7 / 2,628.9 | 24,916,118.8 | x22.627 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16b | `(?<=a{300})c+` (grow-lb-a300) | short (48 subj) | 3,468.0 / 11.2 | 7,058.8 | x2.035 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16b | `(?<=a{300})c+` (grow-lb-a300) | large (9 subj) | 817,800.8 / 939.3 | 599,041.5 | x0.733 | **FASTER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16c | `(?<=abcdefghijklmnopqrstuvwxyz0123456789)!` (grow-lb-alnum36) | short (48 subj) | 342.3 / 1.9 | 346.2 | x1.011 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16c | `(?<=abcdefghijklmnopqrstuvwxyz0123456789)!` (grow-lb-alnum36) | large (9 subj) | 17,692.5 / 55.7 | 80,267.3 | x4.537 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16d | `(?<=ab{64})b*` (grow-lb-ab64) | short (48 subj) | 5,508.0 / 50.8 | 4,744.6 | x0.861 | **FASTER** | - | - | - | vm/None -> dfa/unanchored -> dfa/unanchored |
| 16d | `(?<=ab{64})b*` (grow-lb-ab64) | large (9 subj) | 331,528.0 / 384.0 | 628,748.8 | x1.897 | **SLOWER** | - | - | - | vm/None -> dfa/unanchored -> dfa/unanchored |
| 16e | `(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})` (layered-k4) | short (48 subj) | 119,331.8 / 1,473.6 | 11,566.6 | x0.097 | **FASTER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16e | `(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})` (layered-k4) | large (9 subj) | 18,948,676.5 / 29,251.3 | 11,917,037.4 | x0.629 | **FASTER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| ctl | `#` (floor) | short (48 subj) | 233.7 / 1.5 | 234.1 | x1.001 | **NOT SLOWER (within IQR)** | - | - | - | dfa/cover -> dfa/cover -> dfa/cover |
| ctl | `#` (floor) | large (9 subj) | 17,085.1 / 239.4 | 17,093.4 | x1.000 | **NOT SLOWER (within IQR)** | - | - | - | dfa/cover -> dfa/cover -> dfa/cover |
