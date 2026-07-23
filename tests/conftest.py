"""Ensure the master sheet is extracted before any parity test opens it, so
the suite runs even if `bash unzip.sh` hasn't been executed yet (self-extract
from the committed data/errors.csv.zip). Uses the same helper as the scripts.
"""
import govdata
import pytest


@pytest.fixture(autouse=True, scope="session")
def _extract_master():
    govdata.ensure_csv()
