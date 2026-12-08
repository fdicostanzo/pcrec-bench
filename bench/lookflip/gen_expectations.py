#!/usr/bin/env python3
"""gen_expectations.py -- `expectations.tsv` for the lookflip sub-bench,
from the libpcre2 oracle (method `libpcre2-differential`, requirements 5).

The derivation itself is `pcrecbench/expectations.py` -- the sub-bench
contract's chain, shared, not copied (see that module's header). This script
is the entry point and the place the sub-bench's own directory is named.

    python3 bench/lookflip/gen_expectations.py            # write
    python3 bench/lookflip/gen_expectations.py --check     # re-derive + diff

15 patterns x (48 search_short + 9 throughput) = 855 rows.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from pcrecbench.expectations import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(HERE, doc=__doc__.splitlines()[0]))
