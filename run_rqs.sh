#!/usr/bin/env bash
# Runs the three RQ scripts and populates outputs/:
#   outputs/rq1.txt                 - RQ1: prevalence + methods-executed stats
#   outputs/rq2.txt                 - RQ2: per-spec table (Table 1) + weak-hashing cell
#   outputs/time_to_first_ecdf.png  - RQ3: time-to-first ECDF (Figure 2)
set -euo pipefail
cd "$(dirname "$0")"

[ -f data/errors.csv ] || bash unzip.sh

uv run src/rq1.py | tee outputs/rq1.txt
uv run src/rq2.py | tee outputs/rq2.txt
uv run src/rq3.py

echo
echo "outputs/ populated:"
ls -l outputs/
