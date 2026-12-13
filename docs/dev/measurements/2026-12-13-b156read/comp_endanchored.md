| pattern | regime | tonight: best 3rd-party (pcrec/engine, interval) | per-engine pcrec/engine | 12-09 best (pcrec@6a59f8296/engine) |
|---|---|---|---|---|
| base10num-near-miss | large | pcre2-jit x1.361 [1.188,1.704] LOSS | pcre2-jit:1.36 re2:0.567 rust:0.288 vs-som:1.35 | rust x0.255 |
| base10num-near-miss | short | rust x0.314 [0.289,0.320] win | pcre2-jit:0.225 re2:0.212 rust:0.314 vs-som:0.201 | vs-nosom x0.312 |
| bracket-array-define | large | pcre2-jit x0.554 [0.506,0.564] win | pcre2-jit:0.554 ({'re2': 'absent', 'rust': 'absent', 'vs-som': 'absent'}) | oniguruma x0.777 |
| bracket-array-define | short | pcre2-jit x0.502 [0.363,0.568] win | pcre2-jit:0.502 ({'re2': 'absent', 'rust': 'absent', 'vs-som': 'absent'}) | oniguruma x0.641 |
| date-nested-plus | large | none comparable ({'pcre2-jit': 'PCREC-FAIL', 're2': 'PCREC-FAIL', 'rust': 'PCREC-FAIL', 'vs-som': 'PCREC-FAIL'}) | - | ('rust', 0.4591013538120595, 0.3530050639243298, 0.4786934475384252, 11, 19, 57.86202891037687, 126.0332352103314) |
| date-nested-plus | short | rust x0.505 [0.487,0.513] win | pcre2-jit:0.245 re2:0.107 rust:0.505 vs-som:0.238 | vs-nosom x0.548 |
| evil-alt-nested | large | rust x0.138 [0.128,0.156] win | re2:0.0179 rust:0.138 ({'pcre2-jit': 'gave-up/failed', 'vs-som': 'absent'}) | vs-nosom x1.872 |
| evil-alt-nested | short | rust x0.340 [0.333,0.346] win | re2:0.0703 rust:0.34 ({'pcre2-jit': 'gave-up/failed', 'vs-som': 'absent'}) | vs-nosom x0.673 |
| ipv4-near-miss | large | rust x0.682 [0.679,0.684] win | pcre2-jit:0.0111 re2:0.0742 rust:0.682 vs-som:0.405 | rust x0.689 |
| ipv4-near-miss | short | vs-som x0.369 [0.349,0.375] win | pcre2-jit:0.157 re2:0.101 rust:0.357 vs-som:0.369 | vs-nosom x0.560 |
| letters-bounded-tail-z | large | rust x0.100 [0.099,0.101] win | pcre2-jit:4.8e-06 rust:0.0997 ({'re2': 'absent', 'vs-som': 'absent'}) | vs-nosom x3.716 |
| letters-bounded-tail-z | short | rust x0.100 [0.099,0.101] win | pcre2-jit:0.0912 rust:0.1 ({'re2': 'absent', 'vs-som': 'absent'}) | vs-nosom x0.650 |
| logparse-atomic | large | pcre2-jit x1.968 [1.904,2.013] LOSS | pcre2-jit:1.97 ({'re2': 'absent', 'rust': 'absent', 'vs-som': 'absent'}) | oniguruma x0.404 |
| logparse-atomic | short | pcre2-jit x0.287 [0.251,0.293] win | pcre2-jit:0.287 ({'re2': 'absent', 'rust': 'absent', 'vs-som': 'absent'}) | pcre2-jit x0.284 |
| logparse-atomic-removed | large | vs-som x18.701 [14.984,19.568] LOSS | pcre2-jit:1.94 re2:0.0379 rust:0.271 vs-som:18.7 | rust x0.592 |
| logparse-atomic-removed | short | rust x0.543 [0.518,0.546] win | pcre2-jit:0.267 re2:0.13 rust:0.543 vs-som:0.325 | vs-nosom x0.809 |
| numeric-id-nested-plus | large | vs-som x1.227 [1.178,1.253] LOSS | pcre2-jit:1.2 re2:0.108 rust:0.0923 vs-som:1.23 | rust x0.480 |
| numeric-id-nested-plus | short | rust x0.398 [0.361,0.430] win | pcre2-jit:0.000423 re2:0.132 rust:0.398 vs-som:0.296 | vs-nosom x0.615 |
| phone-list-nested-plus | large | vs-som x1.836 [1.703,2.311] LOSS | pcre2-jit:1.78 re2:0.163 rust:0.142 vs-som:1.84 | rust x0.479 |
| phone-list-nested-plus | short | rust x0.371 [0.347,0.409] win | pcre2-jit:0.000319 re2:0.129 rust:0.371 vs-som:0.304 | vs-nosom x0.654 |
| pwd-strength-chain | large | pcre2-jit x3.336 [3.246,3.385] LOSS | pcre2-jit:3.34 ({'re2': 'absent', 'rust': 'absent', 'vs-som': 'absent'}) | pcre2-jit x3.360 |
| pwd-strength-chain | short | pcre2-jit x1.932 [1.909,1.968] LOSS | pcre2-jit:1.93 ({'re2': 'absent', 'rust': 'absent', 'vs-som': 'absent'}) | pcre2-jit x1.959 |
| tail-digits-eol | large | pcre2-jit x0.000 [0.000,0.000] win | pcre2-jit:0.000208 vs-som:0.000154 ({'re2': 'wrong', 'rust': 'wrong'}) | vs-nosom x0.137 |
| tail-digits-eol | short | rust x0.176 [0.173,0.178] win | pcre2-jit:0.141 re2:0.0979 rust:0.176 vs-som:0.0815 | vs-nosom x0.209 |
| tail-dotstar-txt | large | rust x0.243 [0.239,0.247] win | pcre2-jit:2.21e-05 re2:0.0959 rust:0.243 vs-som:2.45e-05 | rust x0.202 |
| tail-dotstar-txt | short | rust x0.261 [0.256,0.263] win | pcre2-jit:0.124 re2:0.0867 rust:0.261 vs-som:0.081 | rust x0.261 |
| tail-ext-lower-txt | large | rust x0.234 [0.192,0.250] win | pcre2-jit:8.62e-06 re2:0.0918 rust:0.234 vs-som:4.41e-06 | rust x0.226 |
| tail-ext-lower-txt | short | rust x0.295 [0.290,0.313] win | pcre2-jit:0.133 re2:0.0864 rust:0.295 vs-som:0.0663 | rust x0.292 |
| tail-space-eol | large | rust x0.063 [0.062,0.064] win | pcre2-jit:0.0025 rust:0.0629 vs-som:0.00116 ({'re2': 'wrong'}) | vs-nosom x30.406 |
| tail-space-eol | short | rust x0.262 [0.262,0.278] win | pcre2-jit:0.13 re2:0.0839 rust:0.262 vs-som:0.0718 | rust x0.260 |
| tail-word-eoz | large | re2 x0.185 [0.184,0.187] win | pcre2-jit:0.00215 re2:0.185 rust:0.0641 vs-som:0.000825 | vs-nosom x71.296 |
| tail-word-eoz | short | pcre2-jit x0.231 [0.227,0.242] win | pcre2-jit:0.231 re2:0.127 vs-som:0.0955 ({'rust': 'wrong'}) | vs-nosom x0.395 |
| trim-nested-star | large | rust x0.135 [0.128,0.238] win | rust:0.135 ({'pcre2-jit': 'gave-up/failed', 're2': 'wrong', 'vs-som': 'absent'}) | vs-nosom x4.239 |
| trim-nested-star | short | rust x0.442 [0.434,0.445] win | pcre2-jit:0.00032 re2:0.112 rust:0.442 ({'vs-som': 'absent'}) | vs-nosom x0.513 |
| uuid-near-miss | large | rust x0.745 [0.725,0.749] win | pcre2-jit:0.131 re2:0.0763 rust:0.745 vs-som:0.425 | rust x0.700 |
| uuid-near-miss | short | vs-som x0.931 [0.895,0.992] win | pcre2-jit:0.205 re2:0.192 rust:0.76 vs-som:0.931 | vs-nosom x1.004 |
| wild-datetime-moment-iso8601 | large | re2 x35.692 [33.257,36.312] LOSS | pcre2-jit:3.72 re2:35.7 rust:0.474 vs-som:0.402 | re2 x64.434 |
| wild-datetime-moment-iso8601 | short | rust x0.473 [0.458,0.499] win | pcre2-jit:0.273 re2:0.113 rust:0.473 vs-som:0.292 | vs-nosom x0.593 |
| wild-semdiv-dollar-trailing-newline-pcre2 | large | rust x0.299 [0.286,0.312] win | pcre2-jit:0.000413 re2:0.0866 rust:0.299 vs-som:0.114 | rust x0.292 |
| wild-semdiv-dollar-trailing-newline-pcre2 | short | rust x0.334 [0.314,0.338] win | pcre2-jit:0.131 re2:0.0895 rust:0.334 vs-som:0.0603 | rust x0.317 |
| wild-validator-email-owasp | large | vs-som x16.104 [11.709,16.407] LOSS | pcre2-jit:6.63 re2:0.378 rust:0.337 vs-som:16.1 | vs-nosom x18.718 |
| wild-validator-email-owasp | short | rust x0.448 [0.366,0.465] win | pcre2-jit:0.32 re2:0.167 rust:0.448 vs-som:0.342 | vs-nosom x0.541 |
| wild-validator-ipv4-owasp | large | rust x1.275 [1.270,1.280] LOSS | pcre2-jit:0.02 re2:0.0902 rust:1.28 vs-som:0.736 | rust x1.319 |
| wild-validator-ipv4-owasp | short | rust x0.619 [0.608,0.648] win | pcre2-jit:0.243 re2:0.111 rust:0.619 vs-som:0.545 | vs-nosom x0.904 |
| wild-validator-us-zip-owasp | large | rust x1.294 [1.286,1.302] LOSS | pcre2-jit:0.244 re2:0.183 rust:1.29 vs-som:0.711 | rust x1.304 |
| wild-validator-us-zip-owasp | short | vs-som x0.543 [0.469,0.553] win | pcre2-jit:0.265 re2:0.414 rust:0.499 vs-som:0.543 | vs-nosom x0.845 |
| winpath-near-miss | large | rust x0.279 [0.275,0.284] win | pcre2-jit:0.163 re2:0.0914 rust:0.279 vs-som:0.162 | rust x0.308 |
| winpath-near-miss | short | rust x0.311 [0.306,0.319] win | pcre2-jit:0.183 re2:0.103 rust:0.311 vs-som:0.176 | vs-nosom x0.435 |
cells 48 vs fastest engine: LOSS 11 win 36
