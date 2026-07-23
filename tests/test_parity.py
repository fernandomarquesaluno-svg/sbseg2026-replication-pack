"""Golden-constant parity gate for the gov.br replication package.

Every expected value below is a constant reported in the paper.
Exact match, no tolerance.
"""
import csv
import statistics

import rq1
import rq2
import rq3

ERRORS = "data/errors.csv"
CANONICAL_KEY = ("apk", "spec", "class", "method", "source", "error_type", "message")


def _rows():
    with open(ERRORS, newline="") as fh:
        return list(csv.DictReader(fh))


def test_master_sheet_totals():
    rows = _rows()
    assert len(rows) == 79885                                        # raw occurrences
    distinct = {tuple(r[c] for c in CANONICAL_KEY) for r in rows}
    assert len(distinct) == 424                                      # distinct violations
    assert len({r["apk"] for r in rows}) == 30                       # apps with >=1 violation
    # Regime guard: dropping `source` must collapse to the coarse 387.
    coarse = {tuple(r[c] for c in CANONICAL_KEY if c != "source") for r in rows}
    assert len(coarse) == 387


GOLD_SPECS = {
    "MessageDigestSpec": (28, 224, 37260),
    "KeyStoreSpec": (9, 53, 13566),
    "SSLContextSpec": (17, 51, 10671),
    "TrustManagerFactorySpec": (17, 34, 6972),
    "SecureRandomSpec": (19, 25, 5823),
    "CipherSpec": (6, 36, 5581),
    "MacSpec": (1, 1, 12),
}


def test_spec_breakdown_matches_paper():
    table = rq2.spec_table(rq2.load_rows())
    assert set(table) == set(GOLD_SPECS)                # no extra specs
    for spec, (apps, distinct, raw) in GOLD_SPECS.items():
        got = table[spec]
        assert (got["apps"], got["distinct"], got["raw"]) == (apps, distinct, raw)
    assert sum(v["distinct"] for v in table.values()) == 424
    assert sum(v["raw"] for v in table.values()) == 79885


def test_weak_hashing_cell():
    assert rq2.weak_hash(rq2.load_rows()) == (96, 28)


PER_APP = "data/errors_per_app.csv"


def _per_app_rows():
    with open(PER_APP, newline="") as fh:
        return list(csv.DictReader(fh))


def _violations_from_master():
    """apk -> (distinct, total, types_str) recomputed from the master sheet."""
    distinct, total, types = {}, {}, {}
    for r in _rows():
        apk = r["apk"]
        distinct.setdefault(apk, set()).add(tuple(r[c] for c in CANONICAL_KEY))
        total[apk] = total.get(apk, 0) + 1
        types.setdefault(apk, {})
        types[apk][r["error_type"]] = types[apk].get(r["error_type"], 0) + 1
    return {
        apk: (len(distinct[apk]), total[apk],
              ";".join(f"{t}={types[apk][t]}" for t in sorted(types[apk])))
        for apk in distinct
    }


def test_errors_per_app_regenerates_from_master():
    got = _per_app_rows()
    assert len(got) == 33                                            # executed apps
    master = _violations_from_master()
    assert len(master) == 30
    for r in got:
        want = master.get(r["apk"], (0, 0, ""))
        assert (int(r["violations_distinct"]), int(r["violations_total"]),
                r["violation_types"]) == want, r["apk"]


def test_methods_executed_extremes():
    m = sorted(int(r["methods_executed"]) for r in _per_app_rows())
    assert m[0] == 176                                               # min
    assert int(statistics.median(m)) == 4529                         # median


def test_rq1_counts():
    s = rq1.stats(PER_APP, ERRORS)
    assert s["apps_run"] == 33                # executed apps
    assert s["apps_with_misuse"] == 30        # apps with >=1 violation
    assert s["prevalence_pct"] == 90.9        # prevalence
    assert s["methods_min"] == 176            # min
    assert s["methods_median"] == 4529        # median
    assert s["distinct_total"] == 424         # distinct violations
    assert s["raw_total"] == 79885            # raw occurrences


def test_time_to_first_stats():
    t = sorted(rq3.time_to_first(ERRORS))
    n = len(t)
    assert n == 424
    assert t[n // 2 - 1] == 1 and t[n // 2] == 1                     # median 1 s (both middles)
    assert sum(1 for x in t if x <= 1) == 271                        # -> 63.9% (exact-count anchor)
    assert sum(1 for x in t if x <= 600) == 407                      # -> 96.0% (exact-count anchor)
    assert round(100 * 271 / n, 1) == 63.9                           # <=1 s share
    assert round(100 * 407 / n, 1) == 96.0                           # <=10 min share
    assert max(t) == 3274                                            # max, ~55 min


DATASET = "data/dataset.csv"
DATASET_COLS = ["apk", "version_name", "dex_count", "min_sdk",
                "target_sdk", "compile_sdk", "native_abis", "play_source_stamp",
                "split_count", "apk_type", "app_framework", "notes"]


def test_dataset_is_the_33_executed_apps():
    with open(DATASET, newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == DATASET_COLS
        ds = list(reader)
    assert len(ds) == 33
    assert {r["apk"] for r in ds} == {r["apk"] for r in _per_app_rows()}
