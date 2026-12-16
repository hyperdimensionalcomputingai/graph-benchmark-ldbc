#!/usr/bin/env python3
from __future__ import annotations

import math
import re
from pathlib import Path

HEADER_RE = re.compile(r"Name \(time in (?P<unit>[^)]+)\)")
TIMEOUT_RE = re.compile(r"^FAILED \S+::(?P<name>\S+) - TimeoutError")
UNIT_TO_MS = {
    "s": 1000.0,
    "ms": 1.0,
    "us": 0.001,
    "µs": 0.001,
    "ns": 0.000001,
}
ROUND_MS_DECIMALS = 3
SPEEDUP_DECIMALS = 2
# Column order for tables and plots; unlisted engines go last, alphabetically.
ENGINE_ORDER = ["neo4j", "kuzu", "ladybug", "lance-graph", "lance-csr", "duckpgq", "falkordb"]


def engine_sort_key(path: Path) -> tuple[int, str]:
    stem = path.stem.lower()
    for idx, engine in enumerate(ENGINE_ORDER):
        if stem.startswith(engine):
            return (idx, stem)
    return (len(ENGINE_ORDER), stem)


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_benchmark_file(path: Path) -> dict[str, float]:
    unit: str | None = None
    unit_scale: float | None = None
    means_ms: dict[str, float] = {}
    for line in path.read_text().splitlines():
        if unit_scale is None:
            match = HEADER_RE.search(line)
            if match:
                unit = match.group("unit").strip()
                unit_scale = UNIT_TO_MS.get(unit)
                if unit_scale is None:
                    raise ValueError(f"Unsupported time unit '{unit}' in {path.name}")
                continue
        if not line.startswith("test_"):
            continue
        if unit_scale is None:
            raise ValueError(f"Missing header with time unit in {path.name}")
        columns = re.split(r"\s{2,}", line.strip())
        if len(columns) < 4:
            continue
        name = columns[0]
        mean_token = columns[3].split()[0].replace(",", "")
        mean_value = float(mean_token)
        means_ms[name] = mean_value * unit_scale
    if unit_scale is None:
        raise ValueError(f"Missing header with time unit in {path.name}")
    return means_ms


def parse_timeouts(path: Path) -> set[str]:
    matches = (TIMEOUT_RE.match(line) for line in path.read_text().splitlines())
    return {match["name"] for match in matches if match}


def sort_query_key(name: str) -> tuple[int, int | str]:
    match = re.search(r"query(\d+)", name)
    if match:
        return (0, int(match.group(1)))
    return (1, name)


def to_markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| --- | " + " | ".join("---:" for _ in headers[1:]) + " |")
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def resolve_color(system: str, color_map: dict[str, str]) -> str | None:
    normalized_system = normalize_name(system)
    normalized_map = {normalize_name(key): value for key, value in color_map.items()}
    for key in sorted(normalized_map, key=len, reverse=True):
        if key in normalized_system:
            return normalized_map[key]
    return None


def plot_results(
    systems: list[str],
    queries: list[str],
    values: list[list[float | None]],
    output_path: Path,
) -> None:
    try:
        import matplotlib.pyplot as plt
        import numpy as np
    except ImportError as exc:
        raise SystemExit(
            "matplotlib (and numpy) are required for plotting. "
            "Install them and retry."
        ) from exc

    color_map = {
        "ladybug": "#d62728",
        "lance-graph": "#7f3fbf",
        "neo4j": "#1f77b4",
        "kuzu": "#ff7f0e",
    }
    x = np.arange(len(queries))
    bar_width = 0.8 / max(len(systems), 1)
    for idx, system in enumerate(systems):
        offsets = x + (idx - (len(systems) - 1) / 2) * bar_width
        series = []
        for row in values:
            value = row[idx]
            series.append(float("nan") if value is None else value)
        plt.bar(
            offsets,
            series,
            width=bar_width,
            label=system,
            color=resolve_color(system, color_map),
        )

    plt.xticks(x, queries, rotation=45, ha="right")
    plt.ylabel("Time (ms, log scale)")
    plt.yscale("log")
    plt.title("Graph Benchmark Timing (Lower is Better)")
    plt.legend(loc="best")
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    print(f"Wrote plot to {output_path}")


def main() -> None:
    results_dir = Path(__file__).resolve().parent
    files = sorted(results_dir.glob("*.txt"), key=engine_sort_key)
    if not files:
        raise SystemExit("No .txt files found in results directory.")

    neo4j_system: str | None = next(
        (path.stem for path in files if "neo4j" in path.stem), None
    )

    systems = [path.stem for path in files]
    system_results = {path.stem: parse_benchmark_file(path) for path in files}
    system_timeouts = {path.stem: parse_timeouts(path) for path in files}
    all_queries = sorted(
        {query for results in system_results.values() for query in results}
        | {query for timeouts in system_timeouts.values() for query in timeouts},
        key=sort_query_key,
    )

    # A space before the version lets narrow columns wrap instead of overflowing.
    headers = ["Query"] + [re.sub(r"-(?=\d)", " ", system) + " (ms)" for system in systems]
    rows = []
    speedups: dict[str, list[float]] = {system: [] for system in systems}
    plot_queries: list[str] = []
    plot_values: list[list[float | None]] = []
    for query in all_queries:
        display_query = query.replace("test_benchmark_query", "q")
        row = [display_query]
        neo4j_value = (
            system_results.get(neo4j_system, {}).get(query)
            if neo4j_system
            else None
        )
        series: list[float | None] = []
        for system in systems:
            value = system_results[system].get(query)
            series.append(value)
            if value is None:
                row.append("timeout" if query in system_timeouts[system] else "n/a")
                continue
            value_text = f"{value:,.{ROUND_MS_DECIMALS}f}"
            if (
                neo4j_system
                and system != neo4j_system
                and neo4j_value is not None
                and neo4j_value > 0
                and value > 0
            ):
                speedup = neo4j_value / value
                speedups[system].append(speedup)
                value_text = f"{value_text} ({speedup:.{SPEEDUP_DECIMALS}f}x)"
            row.append(value_text)
        rows.append(row)
        plot_queries.append(display_query)
        plot_values.append(series)

    if neo4j_system:
        # Geometric, not arithmetic: an arithmetic mean of ratios is dominated by a few very slow Neo4j queries.
        summary = ["**geomean vs Neo4j**"]
        for system in systems:
            ratios = [1.0] * len(all_queries) if system == neo4j_system else speedups[system]
            partial = "\\*" if len(ratios) < len(all_queries) else ""
            summary.append(
                f"{math.exp(sum(map(math.log, ratios)) / len(ratios)):.2f}x{partial}" if ratios else "n/a"
            )
        rows.append(summary)

    print(to_markdown_table(headers, rows))
    # plot_results(
    #     systems,
    #     plot_queries,
    #     plot_values,
    #     results_dir / "benchmark_plot.png",
    # )


if __name__ == "__main__":
    main()
