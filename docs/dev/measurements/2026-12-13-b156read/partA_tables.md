### (a) O-123's 16 SLOWER cells: 12-09 beside tonight

| # | cell | 12-09 ratio | TONIGHT twin med/IQR [min,max] | TONIGHT moved med/IQR [min,max] | tonight ratio | ratio of ratios (tonight / 12-09; larger quick pass) | disjoint | verdict | 12-09 re-read under floor | outcome class |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | lookflip lever reach-dense short | x1.661 | 1,597.6 / 17.0 [1,583.4, 1,608.2] | 1,449.2 / 19.8 [1,428.6, 1,461.4] | x0.907 | x0.546 | no | **faster** | SLOWER | (v) not named |
| 2 | lookflip lever reach-dense large | x1.791 | 7,429,908.0 / 563,501.8 [7,264,110.6, 8,160,716.8] | 2,191,494.2 / 1,742.1 [2,187,824.0, 2,194,233.3] | x0.295 | x0.165 | no | **faster** | SLOWER | (v) not named |
| 3 | lookflip lever grow-nlb-x300 short | x5.216 | 894.5 / 4.3 [890.4, 898.3] | 2,261.6 / 19.9 [2,233.4, 2,286.3] | x2.528 | x0.485 | yes | **SLOWER** | SLOWER | (i) NAMED |
| 4 | lookflip lever grow-nlb-x300 large | x22.627 | 1,121,071.3 / 3,357.0 [1,116,891.9, 1,123,197.4] | 949,764.7 / 2,761.0 [948,226.5, 952,190.4] | x0.847 | x0.037 | no | **faster** | SLOWER | (v) not named |
| 5 | lookflip lever grow-lb-a300 short | x2.035 | 3,447.1 / 5.6 [3,432.9, 3,497.8] | 3,329.2 / 35.6 [3,291.7, 3,340.5] | x0.966 | x0.474 | no | **faster** | SLOWER | (v) not named |
| 6 | lookflip lever grow-lb-alnum36 large | x4.537 | 18,012.1 / 35.3 [17,972.6, 18,085.1] | 18,621.2 / 28.0 [18,575.6, 18,812.2] | x1.034 | x0.228 | yes | **slower<floor** | SLOWER | not SLOWER (<= floor) |
| 7 | lookflip lever grow-lb-alnum36 short | x1.011 | 350.5 / 2.8 [349.3, 352.7] | 396.0 / 1.7 [390.4, 398.7] | x1.130 | x1.117 | yes | **SLOWER** | not slower (x1.011) | (ii)/(iii) REGRESSION |
| 8 | lookflip lever grow-lb-ab64 large | x1.897 | 338,207.3 / 710.7 [334,061.2, 338,974.4] | 326,143.0 / 784.0 [325,482.2, 327,342.4] | x0.964 | x0.508 | no | **faster** | SLOWER | (v) not named |
| 9 | lookflip norev end-lb-c-z large | x1.850 | 333,649.9 / 741.0 [333,208.5, 337,942.8] | 335,107.6 / 1,766.4 [331,831.6, 336,451.9] | x1.004 | x0.543 | no | **slower<floor** | SLOWER | not SLOWER (<= floor) |
| 10 | syntax lever lka-neg match | x1.064 / x1.067 (2 quick passes) | 197.2 / 1.0 [196.0, 199.0] | 203.2 / 0.6 [197.1, 204.5] | x1.030 | x0.966 | no | **slower<floor** | SLOWER | not SLOWER (<= floor) |
| 11 | syntax lever lka-pos large | x1.180 / x1.145 (2 quick passes) | 383,967.1 / 1,447.7 [383,204.7, 385,789.5] | 451,760.8 / 1,468.0 [450,926.0, 456,362.1] | x1.177 | x0.997 | yes | **SLOWER** | SLOWER | (i) NAMED |
| 12 | syntax lever lka-pos match | x1.231 / x1.362 (2 quick passes) | 149.3 / 3.0 [145.3, 150.1] | 120.0 / 0.0 [120.0, 120.1] | x0.804 | x0.590 | no | **faster** | SLOWER | (v) not named |
| 13 | syntax lever lka-nonatomic match | x1.565 / x1.527 (2 quick passes) | 145.1 / 0.4 [145.0, 146.6] | 218.6 / 5.7 [217.1, 227.7] | x1.507 | x0.963 | yes | **SLOWER** | SLOWER | (i) NAMED |
| 14 | syntax lever lkb-neg large | x1.421 / x1.425 (2 quick passes) | 541,778.3 / 986.3 [540,081.7, 543,915.6] | 472,072.2 / 2,077.5 [470,400.5, 474,821.2] | x0.871 | x0.611 | no | **faster** | SLOWER | (v) not named |
| 15 | utf8 lever asr-lb-neg large | x1.438 / x1.416 (2 quick passes) | 41,817.7 / 81.2 [41,729.2, 41,908.6] | 28,916.5 / 221.0 [28,673.9, 29,098.7] | x0.691 | x0.481 | no | **faster** | SLOWER | (v) not named |
| 16 | utf8 lever asr-lb-varwidth large | x21.890 / x21.820 (2 quick passes) | 31,061.4 / 131.3 [30,857.1, 31,181.9] | 20,168.0 / 39.0 [20,051.6, 20,365.9] | x0.649 | x0.030 | no | **faster** | SLOWER | (v) not named |

### (b) the six D195 mover patterns, every regime (syntax lka-neg/lka-pos/lka-nonatomic/lkb-neg x short/large/match; utf8 asr-lb-neg/asr-lb-varwidth x short/large)

| set | arm | pattern | regime | TWIN median / IQR [min, max] | MOVED median / IQR [min, max] | moved/twin | disjoint | verdict (row 2, floor x1.044) | 12-09 ratio | route twin -> moved |
|---|---|---|---|---|---|---|---|---|---|---|
| syntax | lever | lka-neg | large | 461,432.6 / 7,932.4 [459,168.1, 471,830.2] | 417,844.8 / 428.0 [414,511.9, 419,111.1] | x0.906 | no | **faster** | x0.896 / x0.923 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| syntax | lever | lka-neg | match | 197.2 / 1.0 [196.0, 199.0] | 203.2 / 0.6 [197.1, 204.5] | x1.030 | no | **slower<floor** | x1.064 / x1.067 (2 quick passes) | vm/rev-end -> dfa/cover |
| syntax | lever | lka-neg | short | 352.8 / 0.5 [352.6, 389.1] | 243.9 / 0.8 [243.1, 244.2] | x0.691 | no | **faster** | x0.691 / x0.674 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| syntax | lever | lka-pos | large | 383,967.1 / 1,447.7 [383,204.7, 385,789.5] | 451,760.8 / 1,468.0 [450,926.0, 456,362.1] | x1.177 | yes | **SLOWER** | x1.180 / x1.145 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| syntax | lever | lka-pos | match | 149.3 / 3.0 [145.3, 150.1] | 120.0 / 0.0 [120.0, 120.1] | x0.804 | no | **faster** | x1.231 / x1.362 (2 quick passes) | vm/rev-end -> dfa/empty |
| syntax | lever | lka-pos | short | 202.6 / 1.6 [201.3, 204.6] | 196.5 / 0.5 [195.7, 197.2] | x0.970 | no | **faster** | x0.946 / x0.949 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| syntax | lever | lka-nonatomic | large | 406,087.5 / 493.6 [405,487.8, 406,419.9] | 222,962.4 / 343.3 [221,117.6, 224,331.4] | x0.549 | no | **faster** | x0.539 / x0.533 (2 quick passes) | vm/unanchored -> dfa/cover |
| syntax | lever | lka-nonatomic | match | 145.1 / 0.4 [145.0, 146.6] | 218.6 / 5.7 [217.1, 227.7] | x1.507 | yes | **SLOWER** | x1.565 / x1.527 (2 quick passes) | vm/rev-end -> dfa/rev-end |
| syntax | lever | lka-nonatomic | short | 259.7 / 2.3 [257.9, 261.9] | 177.5 / 2.6 [171.5, 178.1] | x0.683 | no | **faster** | x0.677 / x0.678 (2 quick passes) | vm/unanchored -> dfa/cover |
| syntax | lever | lkb-neg | large | 541,778.3 / 986.3 [540,081.7, 543,915.6] | 472,072.2 / 2,077.5 [470,400.5, 474,821.2] | x0.871 | no | **faster** | x1.421 / x1.425 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| syntax | lever | lkb-neg | match | 283.3 / 2.5 [281.1, 285.8] | 220.6 / 0.1 [218.7, 223.7] | x0.779 | no | **faster** | x0.736 / x0.759 (2 quick passes) | vm/rev-end -> dfa/rev-end |
| syntax | lever | lkb-neg | short | 345.4 / 13.6 [344.2, 360.0] | 253.4 / 1.4 [252.0, 254.4] | x0.734 | no | **faster** | x0.734 / x0.733 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-neg | large | 41,817.7 / 81.2 [41,729.2, 41,908.6] | 28,916.5 / 221.0 [28,673.9, 29,098.7] | x0.691 | no | **faster** | x1.438 / x1.416 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-neg | short | 819.6 / 66.6 [764.7, 845.3] | 464.0 / 5.4 [459.3, 466.3] | x0.566 | no | **faster** | x0.600 / x0.594 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-varwidth | large | 31,061.4 / 131.3 [30,857.1, 31,181.9] | 20,168.0 / 39.0 [20,051.6, 20,365.9] | x0.649 | no | **faster** | x21.890 / x21.820 (2 quick passes) | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-varwidth | short | 747.4 / 4.1 [730.5, 761.4] | 414.9 / 0.2 [414.7, 416.3] | x0.555 | no | **faster** | x0.539 / x0.537 (2 quick passes) | vm/unanchored -> dfa/unanchored |

count: {'faster': 13, 'slower<floor': 1, 'SLOWER': 2} of 16; disjoint-slower (I-185 reading): 2

### (c) lookflip, lever vs default: rev-end movers (items 2), reach-dense R=64 (3), growers (4), layered k=4 (5), floor control

| set | arm | pattern | regime | TWIN median / IQR [min, max] | MOVED median / IQR [min, max] | moved/twin | disjoint | verdict (row 2, floor x1.044) | 12-09 ratio | route twin -> moved |
|---|---|---|---|---|---|---|---|---|---|---|
| lookflip | lever | end-ab-lb-dollar | large | 4,524,510.8 / 89,952.4 [4,431,311.4, 13,328,760.4] | 345.0 / 2.5 [342.9, 347.1] | x0.000 | no | **faster** | x0.000 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-ab-lb-dollar | short | 2,178,791.0 / 23,434.1 [2,166,721.0, 2,201,255.7] | 273.8 / 8.2 [272.6, 284.4] | x0.000 | no | **faster** | x0.000 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-ab-nlb-dollar | large | 5,993,661.0 / 60,049.3 [5,943,363.5, 6,064,733.3] | 349.6 / 0.4 [349.4, 352.9] | x0.000 | no | **faster** | x0.000 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-ab-nlb-dollar | short | 337,179.6 / 8,904.6 [333,828.2, 345,661.4] | 524.5 / 9.9 [519.0, 532.4] | x0.002 | no | **faster** | x0.002 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-alt-z-lb | large | 50.2 / 0.1 [50.1, 50.4] | 30.7 / 0.1 [30.5, 30.8] | x0.612 | no | **faster** | x0.596 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-alt-z-lb | short | 296.7 / 2.3 [290.3, 297.3] | 182.6 / 1.0 [180.6, 182.8] | x0.616 | no | **faster** | x0.593 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-empty-alt-dash | large | 231.2 / 9.7 [222.3, 235.2] | 60.8 / 0.0 [60.8, 60.9] | x0.263 | no | **faster** | x0.288 | vm/None -> dfa/rev-end |
| lookflip | lever | end-empty-alt-dash | short | 1,100.2 / 57.8 [1,098.2, 1,156.8] | 273.0 / 0.4 [272.8, 273.9] | x0.248 | no | **faster** | x0.261 | vm/None -> dfa/rev-end |
| lookflip | lever | end-empty-alt-w | large | 146.3 / 2.4 [145.9, 157.8] | 72.7 / 0.0 [72.7, 73.1] | x0.497 | no | **faster** | x0.462 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-empty-alt-w | short | 583.6 / 8.4 [575.0, 590.6] | 273.9 / 26.6 [273.1, 301.2] | x0.469 | no | **faster** | x0.518 | vm/rev-end -> dfa/rev-end |
| lookflip | lever | end-lb-c-z | large | 333,649.9 / 741.0 [333,208.5, 337,942.8] | 38.5 / 0.1 [38.4, 39.0] | x0.000 | no | **faster** | x0.000 | vm/None -> dfa/rev-end |
| lookflip | lever | end-lb-c-z | short | 6,780.0 / 101.4 [6,693.8, 6,938.8] | 196.7 / 8.0 [188.5, 197.0] | x0.029 | no | **faster** | x0.028 | vm/None -> dfa/rev-end |
| lookflip | lever | end-nlb-c-z | large | 12,350,773.8 / 127,527.4 [12,244,206.6, 12,587,913.6] | 53.3 / 0.0 [53.3, 53.4] | x0.000 | no | **faster** | x0.000 | vm/None -> dfa/rev-end |
| lookflip | lever | end-nlb-c-z | short | 64,786.3 / 187.0 [64,683.9, 65,627.8] | 295.2 / 0.8 [295.1, 297.0] | x0.005 | no | **faster** | x0.005 | vm/None -> dfa/rev-end |
| lookflip | lever | end-nlb-nl-c-dollar | large | 12,408,868.4 / 5,595.0 [12,401,416.4, 12,799,563.9] | 78.5 / 0.5 [78.1, 79.3] | x0.000 | no | **faster** | x0.000 | vm/None -> dfa/rev-end |
| lookflip | lever | end-nlb-nl-c-dollar | short | 67,569.6 / 190.9 [67,492.8, 70,357.8] | 370.1 / 3.3 [366.0, 372.8] | x0.005 | no | **faster** | x0.005 | vm/None -> dfa/rev-end |
| lookflip | lever | floor | large | 16,991.9 / 4.4 [16,975.5, 17,099.3] | 17,133.7 / 40.9 [17,087.1, 17,252.1] | x1.008 | no | **slower<floor** (same program: control) | x1.000 | dfa/cover -> dfa/cover |
| lookflip | lever | floor | short | 241.5 / 0.2 [240.8, 243.0] | 241.2 / 2.5 [241.0, 244.9] | x0.999 | no | **null** (same program: control) | x1.001 | dfa/cover -> dfa/cover |
| lookflip | lever | grow-lb-a300 | large | 816,554.3 / 4,804.1 [808,100.2, 827,378.6] | 449,479.1 / 751.6 [448,797.9, 456,733.9] | x0.550 | no | **faster** | x0.733 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | grow-lb-a300 | short | 3,447.1 / 5.6 [3,432.9, 3,497.8] | 3,329.2 / 35.6 [3,291.7, 3,340.5] | x0.966 | no | **faster** | x2.035 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | grow-lb-ab64 | large | 338,207.3 / 710.7 [334,061.2, 338,974.4] | 326,143.0 / 784.0 [325,482.2, 327,342.4] | x0.964 | no | **faster** | x1.897 | vm/None -> dfa/unanchored |
| lookflip | lever | grow-lb-ab64 | short | 5,580.1 / 61.3 [5,495.1, 5,592.4] | 4,242.1 / 33.0 [4,224.2, 4,268.9] | x0.760 | no | **faster** | x0.861 | vm/None -> dfa/unanchored |
| lookflip | lever | grow-lb-alnum36 | large | 18,012.1 / 35.3 [17,972.6, 18,085.1] | 18,621.2 / 28.0 [18,575.6, 18,812.2] | x1.034 | yes | **slower<floor** | x4.537 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | grow-lb-alnum36 | short | 350.5 / 2.8 [349.3, 352.7] | 396.0 / 1.7 [390.4, 398.7] | x1.130 | yes | **SLOWER** | x1.011 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | grow-nlb-x300 | large | 1,121,071.3 / 3,357.0 [1,116,891.9, 1,123,197.4] | 949,764.7 / 2,761.0 [948,226.5, 952,190.4] | x0.847 | no | **faster** | x22.627 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | grow-nlb-x300 | short | 894.5 / 4.3 [890.4, 898.3] | 2,261.6 / 19.9 [2,233.4, 2,286.3] | x2.528 | yes | **SLOWER** | x5.216 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | layered-k4 | large | 19,055,188.6 / 143,547.5 [19,001,946.9, 20,018,050.9] | 12,346,339.0 / 56,566.1 [12,310,703.6, 12,483,807.2] | x0.648 | no | **faster** | x0.629 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | layered-k4 | short | 119,825.2 / 393.0 [118,543.2, 120,115.4] | 11,455.6 / 135.6 [11,440.2, 11,606.9] | x0.096 | no | **faster** | x0.097 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | reach-dense | large | 7,429,908.0 / 563,501.8 [7,264,110.6, 8,160,716.8] | 2,191,494.2 / 1,742.1 [2,187,824.0, 2,194,233.3] | x0.295 | no | **faster** | x1.791 | vm/unanchored -> dfa/unanchored |
| lookflip | lever | reach-dense | short | 1,597.6 / 17.0 [1,583.4, 1,608.2] | 1,449.2 / 19.8 [1,428.6, 1,461.4] | x0.907 | no | **faster** | x1.661 | vm/unanchored -> dfa/unanchored |

count: {'faster': 25, 'slower<floor': 2, 'null': 1, 'SLOWER': 2} of 30; disjoint-slower (I-185 reading): 3

### (c2) lookflip, lever + -fno-rev-end vs default (the eight end-* patterns)

| set | arm | pattern | regime | TWIN median / IQR [min, max] | MOVED median / IQR [min, max] | moved/twin | disjoint | verdict (row 2, floor x1.044) | 12-09 ratio | route twin -> moved |
|---|---|---|---|---|---|---|---|---|---|---|
| lookflip | norev | end-ab-lb-dollar | large | 4,524,510.8 / 89,952.4 [4,431,311.4, 13,328,760.4] | 602,736.5 / 2,407.5 [602,102.7, 609,120.8] | x0.133 | no | **faster** | x0.134 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-ab-lb-dollar | short | 2,178,791.0 / 23,434.1 [2,166,721.0, 2,201,255.7] | 5,418.1 / 5.2 [5,404.3, 5,426.2] | x0.002 | no | **faster** | x0.002 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-ab-nlb-dollar | large | 5,993,661.0 / 60,049.3 [5,943,363.5, 6,064,733.3] | 1,757,264.1 / 20,152.1 [1,723,714.6, 1,801,568.6] | x0.293 | no | **faster** | x0.281 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-ab-nlb-dollar | short | 337,179.6 / 8,904.6 [333,828.2, 345,661.4] | 6,561.1 / 88.3 [6,486.4, 6,693.9] | x0.019 | no | **faster** | x0.020 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-alt-z-lb | large | 50.2 / 0.1 [50.1, 50.4] | 54.2 / 0.2 [54.0, 54.4] | x1.079 | yes | **SLOWER** | x0.943 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-alt-z-lb | short | 296.7 / 2.3 [290.3, 297.3] | 305.2 / 0.6 [304.5, 307.7] | x1.029 | yes | **slower<floor** | x0.916 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-empty-alt-dash | large | 231.2 / 9.7 [222.3, 235.2] | 91.2 / 0.8 [90.5, 93.7] | x0.395 | no | **faster** | x0.418 | vm/None -> dfa/unanchored |
| lookflip | norev | end-empty-alt-dash | short | 1,100.2 / 57.8 [1,098.2, 1,156.8] | 383.1 / 1.0 [382.0, 388.6] | x0.348 | no | **faster** | x0.365 | vm/None -> dfa/unanchored |
| lookflip | norev | end-empty-alt-w | large | 146.3 / 2.4 [145.9, 157.8] | 106.7 / 3.8 [106.1, 110.7] | x0.729 | no | **faster** | x0.709 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-empty-alt-w | short | 583.6 / 8.4 [575.0, 590.6] | 419.4 / 2.6 [417.1, 447.4] | x0.719 | no | **faster** | x0.735 | vm/rev-end -> dfa/unanchored |
| lookflip | norev | end-lb-c-z | large | 333,649.9 / 741.0 [333,208.5, 337,942.8] | 335,107.6 / 1,766.4 [331,831.6, 336,451.9] | x1.004 | no | **slower<floor** | x1.850 | vm/None -> dfa/unanchored |
| lookflip | norev | end-lb-c-z | short | 6,780.0 / 101.4 [6,693.8, 6,938.8] | 5,409.9 / 13.0 [5,359.8, 5,468.1] | x0.798 | no | **faster** | x0.615 | vm/None -> dfa/unanchored |
| lookflip | norev | end-nlb-c-z | large | 12,350,773.8 / 127,527.4 [12,244,206.6, 12,587,913.6] | 670,522.1 / 6,803.5 [670,009.4, 681,018.8] | x0.054 | no | **faster** | x0.066 | vm/None -> dfa/unanchored |
| lookflip | norev | end-nlb-c-z | short | 64,786.3 / 187.0 [64,683.9, 65,627.8] | 7,251.6 / 94.7 [7,157.5, 7,321.5] | x0.112 | no | **faster** | x0.148 | vm/None -> dfa/unanchored |
| lookflip | norev | end-nlb-nl-c-dollar | large | 12,408,868.4 / 5,595.0 [12,401,416.4, 12,799,563.9] | 364,009.9 / 2,109.6 [362,005.2, 366,792.8] | x0.029 | no | **faster** | x0.029 | vm/None -> dfa/unanchored |
| lookflip | norev | end-nlb-nl-c-dollar | short | 67,569.6 / 190.9 [67,492.8, 70,357.8] | 4,271.1 / 61.4 [4,216.9, 4,288.8] | x0.063 | no | **faster** | x0.063 | vm/None -> dfa/unanchored |

count: {'faster': 13, 'SLOWER': 1, 'slower<floor': 2} of 16; disjoint-slower (I-185 reading): 2

### (d) every OTHER moved syntax/utf8 lever cell (program differs from the twin; outside the acceptance's six named patterns)

| set | arm | pattern | regime | TWIN median / IQR [min, max] | MOVED median / IQR [min, max] | moved/twin | disjoint | verdict (row 2, floor x1.044) | 12-09 ratio | route twin -> moved |
|---|---|---|---|---|---|---|---|---|---|---|
| syntax | lever | lka-verb | large | 388,582.2 / 808.1 [387,967.2, 391,289.7] | 452,233.1 / 2,404.2 [450,502.1, 456,188.0] | x1.164 | yes | **SLOWER** | - | vm/unanchored -> dfa/unanchored |
| syntax | lever | lka-verb | match | 144.0 / 1.7 [142.9, 150.1] | 121.7 / 2.7 [120.1, 123.8] | x0.845 | no | **faster** | - | vm/rev-end -> dfa/empty |
| syntax | lever | lka-verb | short | 209.0 / 3.3 [207.2, 214.2] | 196.8 / 1.3 [194.9, 197.0] | x0.942 | no | **faster** | - | vm/unanchored -> dfa/unanchored |
| syntax | lever | lkb-pos | large | 492,652.4 / 296.8 [491,527.4, 497,702.5] | 567,230.9 / 884.1 [566,476.1, 568,793.7] | x1.151 | yes | **SLOWER** | - | vm/unanchored -> dfa/unanchored |
| syntax | lever | lkb-pos | match | 126.9 / 5.6 [121.8, 128.3] | 162.5 / 2.2 [160.6, 165.7] | x1.280 | yes | **SLOWER** | - | vm/rev-end -> dfa/rev-end |
| syntax | lever | lkb-pos | short | 274.8 / 8.3 [267.2, 285.4] | 246.9 / 2.4 [244.3, 252.6] | x0.898 | no | **faster** | - | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-class | large | 2,641,048.7 / 5,650.7 [2,625,085.8, 2,646,144.9] | 1,408,768.4 / 4,211.8 [1,401,256.6, 1,414,591.3] | x0.533 | no | **faster** | - | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-class | short | 623.6 / 11.4 [620.8, 634.0] | 572.3 / 5.5 [566.6, 573.2] | x0.918 | no | **faster** | - | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-fixed | large | 28,077.0 / 132.3 [28,014.3, 28,228.5] | 115,562.3 / 103.5 [115,312.5, 117,372.5] | x4.116 | yes | **SLOWER** | - | vm/unanchored -> dfa/unanchored |
| utf8 | lever | asr-lb-fixed | short | 553.2 / 5.9 [546.1, 557.8] | 415.3 / 4.3 [408.7, 419.2] | x0.751 | no | **faster** | - | vm/unanchored -> dfa/unanchored |

Same-program syntax/utf8 lever-vs-default cells (the cross-RECORD null: lever and twin ran in different records, 07:33 vs 08:17 for syntax): n=360, median ratio x1.0013, p95 |d| 2.5%, max 13.3%; cells over the floor x1.044: [('syn', 'cls-range', 'short', 1.065)]
