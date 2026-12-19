# Graph benchmarks: LDBC SNB SF1

This repository compares graph systems using 30 custom queries over the LDBC Social Network Benchmark (SNB) SF1 dataset. The queries explore n-hop traversals with different cardinalities, filters and projections.

## Licensing, provenance and benchmark status

The project is maintained by [HDC Labs](https://github.com/hyperdimensionalcomputingai/graph-benchmark-ldbc) and adopts [Apache License 2.0](LICENSE) for this derivative and future contributions. Inherited MIT-covered code and documentation from pre-change commit [`d7d56b2`](https://github.com/hyperdimensionalcomputingai/graph-benchmark-ldbc/tree/d7d56b29b39fdc4304639aed6bad2d465ba95488) retain their original MIT grant and the complete [MIT licence and copyright notice](LICENSES/MIT.txt).

The software distribution is described by `Apache-2.0 AND MIT`: Apache terms apply to the derivative, and MIT notices must be preserved for inherited portions. This is not a choice of either licence for the whole distribution. Earlier MIT releases remain MIT; this change does not replace earlier contributors' grants or imply that they newly grant Apache's explicit patent rights. The organization transfer does not assign copyright. See [third-party provenance and review gaps](THIRD_PARTY_NOTICES.md) and [contribution guidance](CONTRIBUTING.md).

The SNB dataset and data model originate with the Linked Data Benchmark Council (LDBC), now the Graph Data Council (GDC). Dataset files are downloaded from the [official source](https://ldbcouncil.org/benchmarks/snb/datasets/), rather than distributed in this repository. Their original rights and distribution conditions remain applicable; the repository's code licences do not cover them. The Fair Use Policy is not an artefact-specific dataset licence. The two images under `assets/` also have unresolved provenance and are not represented as Apache- or MIT-licensed by this change; see the specific review questions in the notices.

The 30 queries form a custom workload, not the official LDBC SNB workload. This project has not been audited, approved or endorsed by GDC.

**These are not LDBC Benchmark Results.** See the [GDC Fair Use Policy](https://ldbcouncil.org/benchmarks/fair-use-policies/).

The following systems are compared:
- Neo4j
- Kuzu (now archived)
- Ladybug
- lance-graph
- DuckPGQ (DuckDB with the SQL/PGQ community extension)
- FalkorDB
- lance-csr (a fork of lance-graph with a CSR adjacency index; its own uv project in [`lance_csr/`](lance_csr/README.md))

## Setup

We use [uv](https://docs.astral.sh/uv/getting-started/installation/) to manage the dependencies.

```sh
# Sync the dependencies locally
uv sync --locked
```
All the dependencies are listed in `pyproject.toml`.

## Dataset

Download the SNB Interactive v1 initial SF1 dataset (`CsvBasic`, `StringDateFormatter`) with `download_dataset.py`. Install `curl`, `tar` and either `zstd` or `unzstd` first. The script extracts the archive into `csv/` and skips downloading if that directory already exists. It prints a SHA-256 hash, but no upstream expected checksum is configured; this is not an integrity verification against a published digest.

```bash
uv run download_dataset.py
```

Alternatively, navigate to the [LDBC site](https://ldbcouncil.org/benchmarks/snb/datasets/) and manually download and unzip the dataset from [this URL](https://datasets.ldbcouncil.org/snb-interactive-v1/social_network-sf1-CsvBasic-StringDateFormatter.tar.zst).

The schema of the LDBC SNB graph is shown below. There are 8 node types and 23 relationship types in the graph.

![](assets/ldbc-snb-schema.png)

The individual and total number of nodes and relationships in the graph are shown below.

```
Node counts:
- Comment: 2052169
- Forum: 90492
- Organisation: 7955
- Person: 9892
- Place: 1460
- Post: 1003605
- Tag: 16080
- Tagclass: 71

Relationship counts:
- commentHasCreator: 2052169
- commentHasTag: 2698393
- commentIsLocatedIn: 2052169
- containerOf: 1003605
- forumHasTag: 309766
- hasInterest: 229166
- hasMember: 1611869
- hasModerator: 90492
- hasType: 16080
- isPartOf: 1454
- isSubclassOf: 70
- knows: 180623
- likeComment: 1438418
- likePost: 751677
- organisationIsLocatedIn: 7955
- personIsLocatedIn: 9892
- postHasCreator: 1003605
- postHasTag: 713258
- postIsLocatedIn: 1003605
- replyOfComment: 1040749
- replyOfPost: 1011420
- studyAt: 7949
- workAt: 21654

Totals:
- nodes: 3181724
- relationships: 17256038
```

In total, there are 3.1M nodes and 17M relationships for the SF1 variant of this dataset.

## Ingest the data as a graph

Navigate to the individual directories to see the instructions on how to ingest the data into each graph system.
Once constructed, the graph is well-connected and has rich relationships between nodes of different types.

![](assets/./ldbc-snb-sf1-graph.png)

## Queries

Navigate to each directory and see the `query.py` files for
each of the 30 queries run in the benchmark.

## High-level results

**These are not LDBC Benchmark Results.** These independent, unaudited measurements apply to the configurations below.

Neo4j, Kuzu and lance-graph were measured back to back on **2026-10-24** with `./run_benchmarks.sh`. Ladybug 0.23.1 and DuckPGQ on DuckDB 2.0.1 were rerun on **2026-12-05** with `./run_benchmarks.sh duckpgq ladybugdb`, after a macOS update to 27.2.1, and lance-csr 0.20.0 on **2026-12-19** with `./run_benchmarks.sh lance_csr` ([`results/environment.yml`](results/environment.yml)). FalkorDB results are from the earlier run on **2026-10-16**. All runs used the same machine:

| | |
| --- | --- |
| Machine | Apple M5 MacBook Pro (`Mac17,2`), 10 CPU cores (4 performance + 6 efficiency), 24 GiB unified memory |
| OS | macOS 26.6.2 (25G83); macOS 27.2.1 (26B131) for the 2026-12-05 and 2026-12-19 runs |
| Python | 3.13.14, pytest 9.0.2, pytest-benchmark 5.2.3 |
| Embedded engines | Run natively in-process, with no container VM running |
| Neo4j | Docker Desktop (engine 29.8.1), native arm64 Linux VM with 10 CPUs and 19.3 GiB RAM, using the heap/page-cache settings in `neo4j/docker-compose.yml` |
| FalkorDB | Same Docker VM as Neo4j, using `falkordb/docker-compose.yml` (server-side timeouts off, unlimited result set). The idle Neo4j container was still running |

Engine versions:

- **Neo4j 2026.09.0** Community Edition (previously 2025.12.1)
- **Kuzu 0.11.3** (unchanged)
- **Ladybug 0.23.1** (previously 0.23.0). All 30 queries use plain `conn.execute(query)`; `ANALYZE`, result cleanup and the six ART secondary indexes remain enabled
- **lance-graph 0.5.4** (unchanged)
- **lance-csr 0.20.0** (previously 0.17.0), a fork of lance-graph with a CSR adjacency index, running lance-graph's 30 queries over the same Lance datasets in two modes: tables in memory, and Lance datasets read lazily from disk. See the [lance-csr README](lance_csr/README.md)
- **DuckPGQ** on DuckDB 2.0.1 (extension build `7e300af593`; previously DuckDB 1.5.6), with the six ART indexes that mirror Ladybug's
- **FalkorDB 6.0.2**, new in this run, running Neo4j's 30 Cypher queries unmodified, with ID indexes plus seven secondary range indexes similar to Ladybug's ART indexes

Every graph was rebuilt from the CSVs before timing and verified to contain 3,181,724 nodes and 17,256,038 relationships. Every engine passed all 30 result assertions, with at least five measured rounds per query, except FalkorDB: its Q30 hit the 10-second query limit, and its other 29 queries passed. These runs compare the stated deployment configurations: Neo4j and FalkorDB run as servers inside a VM, while the others run embedded. The resource limits are not equal and caches are not controlled cold.

### Benchmark settings

Run from each engine directory:

```sh
uv run --frozen pytest benchmark_query.py \
  --benchmark-min-rounds=5 \
  --benchmark-min-time=0.000005 \
  --benchmark-max-time=1.0 \
  --benchmark-timer=time.perf_counter \
  --benchmark-calibration-precision=10 \
  --benchmark-warmup=off \
  --benchmark-warmup-iterations=5 \
  --benchmark-disable-gc \
  --benchmark-sort=fullname
```

`./run_benchmarks.sh` runs every engine with these settings, one after another, writes each engine's output to `results/` and records the date, machine and OS in `results/environment.yml`. Pass engine directories to run a subset, for example `./run_benchmarks.sh kuzu lance_csr`.

Five rounds is a minimum, not an exact count. Query result conversion and printing stay inside the timed functions. Calibration is enabled and warmup is disabled.

Every Neo4j, Kuzu, Ladybug, DuckPGQ and FalkorDB query has a 10-second timeout; set `QUERY_TIMEOUT_SECONDS` to change it. A query that takes longer is treated as broken: it fails with `TimeoutError` instead of being timed, so one bad plan cannot stretch a run of at least five rounds into hours, and `results/compare.py` shows it as `timeout` in the table. The slowest query in the table below takes about one second. Neo4j applies the limit as a transaction timeout, Kuzu and Ladybug use `Connection.set_query_timeout`, DuckPGQ cancels the query from a watchdog thread with DuckDB's `interrupt()`, and FalkorDB passes a per-query `timeout` to `GRAPH.RO_QUERY`. lance-graph 0.5.4 can neither time out nor cancel a query, and the lance-csr runner doesn't set lance-csr's `timeout`, so both run without a limit.

### Mean query latency

Times are in milliseconds. The ratio in parentheses is Neo4j mean / engine mean, so a value above 1 means the engine was faster than this Neo4j setup.

| Query | neo4j 2026.09.0 (ms) | kuzu 0.11.3 (ms) | ladybug 0.23.1 (ms) | lance-graph 0.5.4 (ms) | lance-csr 0.20.0-lazy (ms) | lance-csr 0.20.0-memory (ms) | duckpgq 2.0.1 (ms) | falkordb 6.0.2 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| q1 | 1.277 | 1.734 (0.74x) | 0.701 (1.82x) | 1.297 (0.98x) | 1.005 (1.27x) | 0.475 (2.69x) | 1.322 (0.97x) | 0.440 (2.90x) |
| q2 | 3.260 | 1.322 (2.47x) | 0.742 (4.39x) | 2.337 (1.39x) | 1.287 (2.53x) | 0.415 (7.85x) | 3.481 (0.94x) | 4.682 (0.70x) |
| q3 | 0.665 | 1.034 (0.64x) | 0.383 (1.73x) | 1.862 (0.36x) | 0.658 (1.01x) | 0.513 (1.30x) | 1.037 (0.64x) | 4.420 (0.15x) |
| q4 | 2.656 | 0.848 (3.13x) | 0.311 (8.54x) | 2.982 (0.89x) | 0.681 (3.90x) | 0.396 (6.70x) | 1.832 (1.45x) | 0.215 (12.35x) |
| q5 | 2.785 | 3.440 (0.81x) | 3.364 (0.83x) | 2.044 (1.36x) | 1.988 (1.40x) | 0.688 (4.05x) | 2.494 (1.12x) | 1.211 (2.30x) |
| q6 | 2.597 | 0.664 (3.91x) | 0.548 (4.74x) | 0.727 (3.57x) | 0.644 (4.03x) | 0.346 (7.51x) | 0.612 (4.24x) | 0.193 (13.44x) |
| q7 | 0.430 | 27.735 (0.02x) | 6.036 (0.07x) | 15.677 (0.03x) | 0.779 (0.55x) | 0.702 (0.61x) | 2.180 (0.20x) | 0.649 (0.66x) |
| q8 | 7.287 | 2.723 (2.68x) | 0.837 (8.71x) | 1.141 (6.39x) | 1.630 (4.47x) | 0.540 (13.49x) | 2.141 (3.40x) | 1.801 (4.05x) |
| q9 | 0.758 | 1.728 (0.44x) | 1.253 (0.60x) | 1.888 (0.40x) | 1.070 (0.71x) | 0.578 (1.31x) | 1.158 (0.65x) | 0.235 (3.23x) |
| q10 | 3.788 | 1.553 (2.44x) | 1.320 (2.87x) | 26.693 (0.14x) | 0.807 (4.70x) | 0.568 (6.67x) | 2.376 (1.59x) | 0.201 (18.84x) |
| q11 | 10.282 | 7.960 (1.29x) | 1.379 (7.46x) | 3.084 (3.33x) | 1.597 (6.44x) | 1.121 (9.17x) | 2.083 (4.94x) | 6.742 (1.53x) |
| q12 | 2.549 | 17.156 (0.15x) | 1.236 (2.06x) | 18.684 (0.14x) | 6.381 (0.40x) | 0.579 (4.41x) | 3.014 (0.85x) | 1.125 (2.27x) |
| q13 | 6.654 | 42.661 (0.16x) | 1.192 (5.58x) | 9.616 (0.69x) | 0.901 (7.39x) | 0.600 (11.09x) | 2.260 (2.94x) | 2.522 (2.64x) |
| q14 | 0.460 | 1.556 (0.30x) | 0.480 (0.96x) | 2.909 (0.16x) | 0.625 (0.74x) | 0.447 (1.03x) | 0.965 (0.48x) | 0.204 (2.26x) |
| q15 | 2.369 | 2.379 (1.00x) | 0.747 (3.17x) | 3.023 (0.78x) | 0.680 (3.48x) | 0.458 (5.17x) | 0.857 (2.76x) | 0.226 (10.49x) |
| q16 | 1.260 | 1.775 (0.71x) | 0.849 (1.48x) | 4.329 (0.29x) | 0.947 (1.33x) | 0.505 (2.49x) | 4.356 (0.29x) | 4.415 (0.29x) |
| q17 | 3.086 | 2.616 (1.18x) | 1.293 (2.39x) | 2.301 (1.34x) | 1.259 (2.45x) | 0.759 (4.06x) | 1.300 (2.37x) | 1.199 (2.57x) |
| q18 | 3.108 | 1.508 (2.06x) | 0.892 (3.48x) | 1.763 (1.76x) | 0.969 (3.21x) | 0.544 (5.72x) | 1.070 (2.91x) | 0.628 (4.95x) |
| q19 | 4.856 | 11.657 (0.42x) | 1.229 (3.95x) | 19.927 (0.24x) | 1.199 (4.05x) | 0.777 (6.25x) | 4.174 (1.16x) | 2.129 (2.28x) |
| q20 | 421.921 | 13.247 (31.85x) | 0.631 (668.97x) | 3.132 (134.71x) | 7.763 (54.35x) | 0.627 (672.40x) | 3.514 (120.08x) | 0.455 (926.79x) |
| q21 | 0.511 | 0.441 (1.16x) | 0.424 (1.20x) | 1.459 (0.35x) | 0.706 (0.72x) | 0.613 (0.83x) | 0.648 (0.79x) | 0.346 (1.48x) |
| q22 | 2.657 | 23.338 (0.11x) | 1.521 (1.75x) | 13.413 (0.20x) | 0.787 (3.37x) | 0.550 (4.84x) | 2.488 (1.07x) | 0.670 (3.97x) |
| q23 | 3.133 | 1.187 (2.64x) | 0.564 (5.55x) | 2.419 (1.30x) | 1.084 (2.89x) | 0.583 (5.38x) | 1.158 (2.71x) | 0.299 (10.49x) |
| q24 | 0.717 | 1.233 (0.58x) | 0.546 (1.31x) | 1.754 (0.41x) | 0.926 (0.77x) | 0.543 (1.32x) | 0.833 (0.86x) | 0.201 (3.56x) |
| q25 | 2.858 | 1.453 (1.97x) | 0.905 (3.16x) | 1.468 (1.95x) | 1.041 (2.75x) | 0.619 (4.62x) | 0.817 (3.50x) | 0.175 (16.30x) |
| q26 | 0.649 | 3.372 (0.19x) | 0.640 (1.01x) | 2.932 (0.22x) | 0.953 (0.68x) | 0.592 (1.10x) | 1.319 (0.49x) | 0.299 (2.17x) |
| q27 | 2.219 | 17.960 (0.12x) | 1.841 (1.21x) | 24.840 (0.09x) | 1.219 (1.82x) | 0.627 (3.54x) | 2.673 (0.83x) | 0.767 (2.89x) |
| q28 | 2.369 | 1.513 (1.57x) | 1.332 (1.78x) | 2.498 (0.95x) | 1.613 (1.47x) | 0.943 (2.51x) | 1.129 (2.10x) | 4.895 (0.48x) |
| q29 | 2.621 | 1.022 (2.56x) | 0.534 (4.91x) | 2.963 (0.88x) | 1.095 (2.39x) | 0.567 (4.62x) | 1.240 (2.11x) | 4.379 (0.60x) |
| q30 | 1,359.978 | 146.520 (9.28x) | 38.414 (35.40x) | 34.313 (39.63x) | 24.840 (54.75x) | 13.866 (98.08x) | 24.702 (55.06x) | timeout |
| **geomean vs Neo4j** | 1.00x | 0.90x | 2.90x | 0.79x | 2.39x | 4.69x | 1.70x | 3.11x\* |

The last row is the geometric mean of each engine's 30 speedup ratios over Neo4j, as one summary across all queries. \*FalkorDB's figure covers the 29 queries it finished; counting Q30 at the 10-second limit, which flatters it, would lower it to 2.80x. `results/compare.py` prints this whole table, summary row included, from the files in `results/`.

> [!NOTE]
> **Why a geometric mean?** Speedups are ratios, and the geometric mean treats them symmetrically: an engine that is 2x faster on one query and 2x slower on another averages to 1.00x, where the arithmetic mean would report 1.25x. The arithmetic mean is also dominated by the few queries where Neo4j is very slow. Q20 and Q30 lift Kuzu's arithmetic mean from 1.27x to 2.55x, even though Kuzu is slower than Neo4j on half the queries; its geometric mean is 0.90x.

![](results/benchmark_heatmap.png)

FalkorDB's Q30 shows as `timeout` because it exceeds the 10-second limit. Without the limit it averaged 61.9 s over five rounds on the same M5 ([CLI output](results/archived/falkordb-6.0.2-q30-no-limit.txt)): the current planner pairs every person's comments with all of their posts (about 447M candidate pairs) before checking `replyOfPost`. See the [FalkorDB README](falkordb/README.md#results).
