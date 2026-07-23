# sbseg2026-replication-package

Replication package for the gov.br JCA study of the SBSEG 2026 RV4Android
tool paper. It reproduces every gov.br number, table, and figure in the
paper directly from the master sheet of raw JCA misuse-detection events
(`data/errors.csv`) — self-contained: no dependency on the RV4Android
tool, no raw logcats, matplotlib as the only runtime dependency.

**Anonymity.** The 33 studied apps are shipped under neutral labels
`app1.apk`…`app33.apk`. Each real APK maps to a token via a fixed random
permutation (decoupled from any alphabetical order), applied identically
across all three sheets, and identifying metadata columns were dropped or
coarsened — none of the reproduced numbers change. The study population
is still named ("gov.br"); no individual app is identifiable. See
`data/dataset.md` for the per-column detail.

## What this reproduces

**Totals:** 424 distinct violations, 79,885 raw occurrences, 30 of the
33 executed apps (90.9%) with at least one violation. A distinct
violation is a unique tuple over
(apk, spec, class, method, source, error_type, message).

**Methods executed per app** (n=33): min 176, median 4,529.

**Per-JCA-spec breakdown** (Table 1 in the paper — apps affected,
distinct, raw):

| spec | apps | distinct | raw |
|---|---|---|---|
| MessageDigestSpec | 28 | 224 | 37,260 |
| KeyStoreSpec | 9 | 53 | 13,566 |
| SSLContextSpec | 17 | 51 | 10,671 |
| TrustManagerFactorySpec | 17 | 34 | 6,972 |
| SecureRandomSpec | 19 | 25 | 5,823 |
| CipherSpec | 6 | 36 | 5,581 |
| MacSpec | 1 | 1 | 12 |

Invariants: Σdistinct = **424**, Σraw = **79,885**.

**Weak hashing** (MessageDigestSpec ∩ UnsafeAlgorithm, i.e. SHA-1/MD5):
**96** distinct violations across **28** apps — the same 28 apps as the
MessageDigestSpec row above.

**Time-to-first-detection** (Figure 2 in the paper; n = 424 distinct
violations across 30 apps): median **1 s**; **63.9%** (271/424) detected
within 1 s; **96.0%** (407/424) within 10 min; max **3,274 s** (≈55 min),
still inside the one-hour per-app budget.

## Setup

```bash
uv sync && bash unzip.sh
```

`unzip.sh` extracts `data/errors.csv` (79,885 rows) from the
committed `data/errors.csv.zip`.

## Reproduce

```bash
uv run pytest -v
```

Runs the full parity gate: every paper number above is asserted exactly
against the shipped data — no tolerances. If a computed value diverges,
that is a bug to report, not a discrepancy to average over.

```bash
bash run_rqs.sh
```

Runs the three RQ scripts and populates `outputs/` (`rq1.txt`, `rq2.txt`,
`time_to_first_ecdf.png`). They can also be run individually:

```bash
uv run src/rq1.py   # RQ1: prevalence (33/30/90.9%) + methods-executed range (176/4,529)
uv run src/rq2.py   # RQ2: per-spec table (Table 1) + weak-hashing cell (96 distinct / 28 apps)
uv run src/rq3.py   # RQ3: time-to-first ECDF (Figure 2) -> outputs/time_to_first_ecdf.png
```

## Layout

```
sbseg2026-replication-package/
├── README.md
├── LICENSE
├── pyproject.toml
├── unzip.sh
├── run_rqs.sh              # runs the three RQ scripts, populating outputs/
├── data/
│   ├── errors.csv.zip      # master sheet; unzips to errors.csv (79,885 rows)
│   ├── errors_per_app.csv  # 33 apps, 5 columns
│   ├── dataset.csv         # 33 apps, 12 columns (anonymized/coarsened metadata)
│   └── dataset.md          # data dictionary — see this for column-level detail
├── src/
│   ├── govdata.py          # shared data access: canonical key + zip auto-extract
│   ├── rq1.py              # RQ1: prevalence + methods executed
│   ├── rq2.py              # RQ2: per-spec table + weak hashing
│   └── rq3.py              # RQ3: time-to-first ECDF figure
├── outputs/                # generated figure
└── tests/
    ├── conftest.py         # extracts the master sheet before the parity gate runs
    └── test_parity.py      # golden-constant parity gate
```

See `data/dataset.md` for the full data dictionary (column names, types,
and meanings for all three sheets).

The tool itself (RV4Android running against these apps) lives in its own
repository — this package reproduces the study's numbers, table, and
figure from the shipped data.

## License and citation

Licensed under the MIT License — see `LICENSE`.

If you use this package, please cite the RV4Android SBSEG 2026 tool paper.
