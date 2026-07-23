#!/usr/bin/env bash
# Extract data/errors.csv from the committed zip. Run once after cloning.
set -euo pipefail
cd "$(dirname "$0")"
unzip -o data/errors.csv.zip -d data/ >/dev/null
echo "errors.csv rows: $(($(wc -l < data/errors.csv) - 1))  (expected 79885)"
