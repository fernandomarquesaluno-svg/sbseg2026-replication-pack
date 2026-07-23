#!/usr/bin/env python3
"""RQ2 — per-JCA-spec breakdown of the gov.br violations (reproduces Table 1
of the paper). A *distinct* violation is one unique tuple over the canonical
key

    (apk, spec, class, method, source, error_type, message)

-- `source` is part of the key (dropping it under-counts and yields the coarse
387, not the canonical 424). Per spec: raw = row count, distinct = distinct-key
count, apps = distinct `apk` count. The MessageDigestSpec INTERSECT
UnsafeAlgorithm cell is the weak-hashing (SHA-1/MD5) subset: 96 distinct / 28 apps.

Usage: uv run src/rq2.py
"""
from collections import defaultdict

import govdata
from govdata import CANONICAL_KEY

EXPECTED_UNIQUE_VIOLATIONS = 424
EXPECTED_RAW_OCCURRENCES = 79885
EXPECTED_MD_UNSAFE_DISTINCT = 96
EXPECTED_MD_UNSAFE_APPS = 28


def load_rows():
    return govdata.load_errors()


def spec_table(rows):
    """spec -> {"apps": int, "distinct": int, "raw": int}"""
    raw = defaultdict(int)
    distinct = defaultdict(set)
    apps = defaultdict(set)
    for r in rows:
        spec = r["spec"]
        raw[spec] += 1
        distinct[spec].add(tuple(r[c] for c in CANONICAL_KEY))
        apps[spec].add(r["apk"])
    return {s: {"apps": len(apps[s]), "distinct": len(distinct[s]), "raw": raw[s]}
            for s in raw}


def weak_hash(rows):
    """(distinct, apps) for MessageDigestSpec INTERSECT UnsafeAlgorithm."""
    keys, apks = set(), set()
    for r in rows:
        if r["spec"] == "MessageDigestSpec" and r["error_type"] == "UnsafeAlgorithm":
            keys.add(tuple(r[c] for c in CANONICAL_KEY))
            apks.add(r["apk"])
    return len(keys), len(apks)


def main():
    rows = load_rows()
    table = spec_table(rows)
    total_distinct = sum(v["distinct"] for v in table.values())
    total_raw = sum(v["raw"] for v in table.values())

    assert total_distinct == EXPECTED_UNIQUE_VIOLATIONS, total_distinct
    assert total_raw == EXPECTED_RAW_OCCURRENCES, total_raw
    d, a = weak_hash(rows)
    assert d == EXPECTED_MD_UNSAFE_DISTINCT, d
    assert a == EXPECTED_MD_UNSAFE_APPS, a

    print(f"{'spec':<26}{'apps':>6}{'distinct':>10}{'raw':>10}")
    for spec in sorted(table, key=lambda s: -table[s]["raw"]):
        v = table[spec]
        print(f"{spec:<26}{v['apps']:>6}{v['distinct']:>10}{v['raw']:>10}")
    print(f"{'TOTAL':<26}{'':>6}{total_distinct:>10}{total_raw:>10}")
    print(f"\nMessageDigestSpec INTERSECT UnsafeAlgorithm (weak hashing): "
          f"{a} apps / {d} distinct")


if __name__ == "__main__":
    main()
