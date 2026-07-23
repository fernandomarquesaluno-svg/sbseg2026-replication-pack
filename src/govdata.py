#!/usr/bin/env python3
"""Shared data access for the gov.br replication package.

Centralizes the canonical distinct key and the master-sheet loader so every
entry point (rq1/rq2/rq3 and the parity gate) extracts data/errors.csv from
the committed zip identically -- running any of them before `bash unzip.sh`
still works. Paths are resolved from this file, so callers work from any CWD.
Stdlib only.

The distinct key INCLUDES `source` (file:line): dropping it under-counts and
yields the coarse 387, not the canonical 424 (see data/dataset.md).
"""
import csv
import os
import zipfile

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
DATA = os.path.join(_ROOT, "data")
ERRORS_CSV = os.path.join(DATA, "errors.csv")
ERRORS_ZIP = os.path.join(DATA, "errors.csv.zip")

CANONICAL_KEY = ("apk", "spec", "class", "method", "source", "error_type", "message")


def ensure_csv():
    """Extract data/errors.csv from the committed zip if not already present."""
    if not os.path.exists(ERRORS_CSV):
        with zipfile.ZipFile(ERRORS_ZIP) as z:
            z.extract("errors.csv", DATA)


def load_errors():
    """Return the master sheet as a list of dict rows (extracting the zip if needed)."""
    ensure_csv()
    with open(ERRORS_CSV, newline="") as f:
        return list(csv.DictReader(f))
