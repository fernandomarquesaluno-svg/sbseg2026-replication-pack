# Data dictionary

The three sheets shipped in `data/` and how they relate. Every number
below matches the paper exactly; `tests/test_parity.py` asserts all of
them with no tolerance. See the repository root `README.md` for how to
reproduce.

## Overview

The package ships three sheets, nested by scope:

- `data/dataset.csv` — the **33 executed apps** (descriptive metadata).
- `data/errors_per_app.csv` — the same **33 executed apps**, with
  per-app violation counts and the frozen `methods_executed` column.
- `data/errors.csv` (the master sheet) — every raw JCA violation event,
  covering the **30 apps** (of the 33 executed) that produced at least one
  violation.

So: apks(`dataset.csv`) = apks(`errors_per_app.csv`) = 33 apps ⊇ apks with
violations in `errors.csv` = 30 apps. Three apps ran with zero violations —
`app12.apk` (the `methods_executed`
min, 176), `app18.apk`, and
`app3.apk` — which is why 30 < 33.

## `errors.csv` (master sheet)

The canonical master sheet: one row per raw JCA misuse-detection event.

| column | type | meaning |
|---|---|---|
| `apk` | string | the executed APK's file name |
| `spec` | string | the JCA MOP specification that fired (e.g. `MessageDigestSpec`) |
| `class` | string | the Java/Android class of the misuse site |
| `method` | string | the method of the misuse site |
| `source` | string | file:line of the misuse site |
| `error_type` | string | the specific violation kind (e.g. `UnsafeAlgorithm`) |
| `message` | string | the monitor's error message text |
| `time` | integer | seconds since the app's **first error** (see below) |

**Canonical distinct key.** A distinct violation is a unique tuple over
`(apk, spec, class, method, source, error_type, message)` — `source` is
part of the key. Dropping `source` collapses the count to 387, a
different (coarser) aggregation that must never be mixed with the
canonical **424**; the test suite guards this boundary.

**Totals:** 79,885 raw rows; 424 distinct violations (canonical key); 30
distinct apps.

**`time` semantics.** `time` is the number of seconds since the app's
**first error** — t0 is the earliest error timestamp for that app, not
wall-clock zero. Parsed from the execution logs; values are rounded and
floored: `max(0, round(delta_seconds))`.

**Row order** is non-deterministic — do not rely on row order for
anything.

## `errors_per_app.csv`

One row per executed app (33 rows), aggregating `errors.csv` plus one
frozen column.

| column | type | meaning |
|---|---|---|
| `apk` | string | the executed APK's file name |
| `violations_distinct` | integer | distinct violations for this app (canonical key) |
| `violations_total` | integer | raw violation events for this app |
| `methods_executed` | integer | frozen count of distinct executed methods (see below) |
| `violation_types` | string | `;`-joined `error_type=raw_count`, sorted by type name; empty for zero-violation apps |

`violations_distinct`, `violations_total`, and `violation_types` are all
regenerable from `errors.csv` — the pytest gate (`tests/test_parity.py`)
proves this by recomputing them from the master sheet and asserting
equality.

`methods_executed` is a **frozen raw count of distinct executed methods**,
collected by the coverage instrumentation during execution — it is **not
a coverage ratio**. It is not re-derivable from the shipped data (the
master sheet has no coverage events); it is carried frozen from the
original per-app source. For one app, `app19.apk`, the
value (2,555) comes from an earlier, fuller run of the same app — the
final run's log is truncated (~3.6 min span); its 22 violation rows in
the master sheet are unaffected. Across the 33 apps: min 176, median
4,529.

## `dataset.csv`

One row per executed app (33 rows), descriptive metadata, English
values. Identifying metadata has been removed or coarsened for
anonymity (see note below the table).

| column | type | meaning |
|---|---|---|
| `apk` | string | the executed APK's anonymized file name (`appN.apk`) |
| `version_name` | string | app version name, coarsened to the major component only (e.g. `3.x`); single-component or empty values are kept verbatim |
| `dex_count` | integer | number of DEX files in the APK |
| `min_sdk` | integer | manifest `minSdkVersion` |
| `target_sdk` | integer | manifest `targetSdkVersion` |
| `compile_sdk` | integer | manifest `compileSdkVersion` |
| `native_abis` | string | native ABIs bundled in the APK |
| `play_source_stamp` | string | Play Store source stamp |
| `split_count` | integer | number of APK splits |
| `apk_type` | string | `genuine` or `merged` |
| `app_framework` | string | app development framework |
| `notes` | string | free-text notes, in English |

**Anonymity note.** Each real APK is mapped to a neutral token `appN.apk`
by a fixed random permutation (decoupled from any alphabetical order), and
the same mapping is applied identically across all three sheets. Columns
that identify the individual app — `manifest_package`, `main_activity`,
`play_store_url`, `version_code`, `apk_size_mb`, and the (always-empty)
`max_sdk` — have been dropped, and `version_name` coarsened, so that none
of the paper's reproduced numbers change.
