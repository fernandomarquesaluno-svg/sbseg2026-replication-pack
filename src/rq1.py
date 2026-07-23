#!/usr/bin/env python3
"""RQ1 — prevalence + methods-executed range for the gov.br study.

Reproduces: 33 apps run, 30 with >=1 JCA MOP violation (90.9%), methods
executed per app from 176 (min) to a median of 4,529; 424 distinct / 79,885
raw. Reads only the two shipped sheets; stdlib only.

Usage: uv run src/rq1.py
"""
import csv
import statistics

import govdata


def stats(per_app_csv, errors_csv):
    govdata.ensure_csv()
    with open(per_app_csv, newline="") as fh:
        pa = list(csv.DictReader(fh))
    with open(errors_csv, newline="") as fh:
        err = list(csv.DictReader(fh))
    apps_run = len(pa)
    apps_with_misuse = len({r["apk"] for r in err})
    methods = sorted(int(r["methods_executed"]) for r in pa)
    return {
        "apps_run": apps_run,
        "apps_with_misuse": apps_with_misuse,
        "prevalence_pct": round(100.0 * apps_with_misuse / apps_run, 1),
        "methods_min": methods[0],
        "methods_median": int(statistics.median(methods)),
        "distinct_total": len({tuple(r[c] for c in govdata.CANONICAL_KEY) for r in err}),
        "raw_total": len(err),
    }


def main():
    s = stats("data/errors_per_app.csv", "data/errors.csv")
    for k, v in s.items():
        print(f"{k:<18} {v}")
    print("\nexpected: apps_run=33 apps_with_misuse=30 prevalence_pct=90.9 "
          "methods_min=176 methods_median=4529 distinct_total=424 raw_total=79885")


if __name__ == "__main__":
    main()
