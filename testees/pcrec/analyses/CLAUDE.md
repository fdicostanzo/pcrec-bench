# testees/pcrec/analyses/ -- the committed fixed byte-rate tables ([B160], inbox I-192)

The six fixed UTF-8 byte-rate tables of pcrec's [UTF8-RATE] u8bench lane, COPIED byte for byte from pcrec main
`d3746e4c4` (`docs/dev/lanes/u8bench_evidence/analyses/<name>.rxt`, produced there by `mkanalyses.py`). They are read by
`-e utf8` pcrec configs that declare `analysis = "<name>"` in `../configs.toml`, via the fixed protocol token
`-I <this dir>` plus `--analysis <name>` (adapter `config_analysis` / `analysis_dir_args`), NEVER from ~/pcrec at run time.

| file | what |
|---|---|
| `MANIFEST.tsv` | per table: sha256 + bytes of the committed file, the digest pcrec stamps (`RX_FINDINGS byte-rate=<name>:<digest>`, from pcrec's u8bench report), the pcrec source path and commit. `adapter.verify_analysis` checks every file against it before any compile; `tools/check_b160.py` also compares with `git show <commit>:<source>` where a pcrec checkout is beside |
| `u8g2s2` `u8g2s10` `u8g2s30` `u8g2s50` | rule G1+G2 at 2/10/30/50 % non-ASCII share (u8g2s30 = pcrec's chosen default) |
| `u8t1s10` | rule G1 alone, 10 % |
| `u8t0` | the control: the shipped ASCII prior served under utf8 (digest = the built-in `default` table's), "any rate, no UTF-8 mass" |

Never edit a table here: a change is a re-copy from a named pcrec commit with MANIFEST.tsv updated in the same commit.
A `-e byte` compile of any of these names reads the default table, so the key is refused by name on a byte config.
