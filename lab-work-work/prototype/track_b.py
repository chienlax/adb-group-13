"""Records the plans and run times of the lab queries under five hint sets (track B, B1 and B2).

Entry point: main(). Reads queries/*.sql, runs each query under each hint set on the local
PostgreSQL started by make_hint_data.py, and prints the expected answers of B1 and B2.
By default it writes data/measured_plans.csv, data/measured_plans/ (JSON plans) and
track_b-measured-output.txt. With the argument --record it replaces the frozen
data/recorded_plans.csv, data/plans/ and track_b-output.txt,
which the solution key of lab-work.md quotes; then rerun bandit.py and update the key.
"""
import csv
import json
import statistics
import sys
import time
from pathlib import Path

import pgserver
import psycopg

HERE = Path(__file__).resolve().parent
PGDATA = HERE.parent / "downloads" / "pgsql" / "pgdata"
QUERY_DIR = HERE / "queries"
RECORDED_FILE = HERE / "data" / "recorded_plans.csv"
RECORDED_OUTPUT_FILE = HERE / "track_b-output.txt"
MEASURED_FILE = HERE / "data" / "measured_plans.csv"
MEASURED_OUTPUT_FILE = HERE / "track_b-measured-output.txt"
RECORDED_PLAN_DIR = HERE / "data" / "plans"
MEASURED_PLAN_DIR = HERE / "data" / "measured_plans"

HINT_SETS = {   # name -> planner settings turned off
    "H0": [],
    "H1": ["enable_nestloop"],
    "H2": ["enable_hashjoin"],
    "H3": ["enable_mergejoin"],
    "H4": ["enable_nestloop", "enable_hashjoin"],
}
SESSION_SETTINGS = ["max_parallel_workers_per_gather = 0", "jit = off"]
JOIN_NODES = {"Nested Loop": "NestLoop", "Hash Join": "HashJoin", "Merge Join": "MergeJoin"}
WARMUP_RUNS = 1
TIMED_RUNS = 5
CLEAR_RATIO = 1.5   # a change smaller than this ratio counts as no change


def collect_join_nodes(node):
    found = [node] if node["Node Type"] in JOIN_NODES else []   # parent before children
    for child in node.get("Plans", []):
        found.extend(collect_join_nodes(child))
    return found


def main():
    start_total = time.perf_counter()
    lines = []
    replace_recorded = "--record" in sys.argv[1:]
    table_file = RECORDED_FILE if replace_recorded else MEASURED_FILE
    output_file = RECORDED_OUTPUT_FILE if replace_recorded else MEASURED_OUTPUT_FILE
    plan_dir = RECORDED_PLAN_DIR if replace_recorded else MEASURED_PLAN_DIR
    plan_dir.mkdir(parents=True, exist_ok=True)

    # start the server and check that the data is loaded
    start = time.perf_counter()
    server = pgserver.get_server(PGDATA, cleanup_mode="stop")
    connection = psycopg.connect(server.get_uri(), autocommit=True)
    server_seconds = time.perf_counter() - start
    if connection.execute("SELECT to_regclass('order_items')").fetchone()[0] is None:
        raise SystemExit("Tables are missing. Run make_hint_data.py first.")
    for setting in SESSION_SETTINGS:
        connection.execute(f"SET {setting}")

    # run every query under every hint set: warm-up runs, then timed runs
    records = []   # one dict per (query, hint set)
    for query_file in sorted(QUERY_DIR.glob("q*.sql")):
        sql = query_file.read_text(encoding="utf-8")
        for hint_set, flags in HINT_SETS.items():
            for flag in flags:
                connection.execute(f"SET {flag} = off")
            times = []   # execution times in ms of the timed runs
            for run in range(WARMUP_RUNS + TIMED_RUNS):
                plan = connection.execute(
                    "EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + sql).fetchone()[0][0]
                if run >= WARMUP_RUNS:
                    times.append(plan["Execution Time"])
            for flag in flags:
                connection.execute(f"RESET {flag}")
            (plan_dir / f"{query_file.stem}_{hint_set}.json").write_text(
                json.dumps(plan, indent=1), encoding="utf-8")
            join_nodes = collect_join_nodes(plan["Plan"])
            top_join = join_nodes[0]
            records.append({
                "query": query_file.stem,
                "hint_set": hint_set,
                "disabled": " ".join(flags) if flags else "none",
                "median_seconds": round(statistics.median(times) / 1000, 4),
                "join_operators": ">".join(JOIN_NODES[node["Node Type"]] for node in join_nodes),
                "top_join_estimated_rows": top_join["Plan Rows"],
                "top_join_actual_rows": top_join["Actual Rows"] * top_join["Actual Loops"],
            })
    connection.close()
    server.cleanup()

    table_file.parent.mkdir(exist_ok=True)
    with table_file.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)

    # B1 and B2 answers
    cell = {(record["query"], record["hint_set"]): record for record in records}
    queries = sorted({record["query"] for record in records})
    for hint_set in ["H0", "H1"]:
        record = cell[("q1", hint_set)]
        lines.append(f"B1 q1 {hint_set} join operators (top-down): {record['join_operators']}")
        lines.append(f"B1 q1 {hint_set} median time (s): {record['median_seconds']:.3f}")
    for query in queries:
        times = " ".join(f"{hint_set}={cell[(query, hint_set)]['median_seconds']:.3f}"
                         for hint_set in HINT_SETS)
        lines.append(f"B2 {query} median time (s): {times}")
    for query in queries:
        default, steered = cell[(query, "H0")], cell[(query, "H1")]
        ratio = default["median_seconds"] / steered["median_seconds"]
        if ratio >= CLEAR_RATIO:
            effect = f"H1 speeds up {query} by {ratio:.1f}x"
        elif ratio <= 1 / CLEAR_RATIO:
            effect = f"H1 slows down {query} by {1 / ratio:.1f}x"
        else:
            effect = f"H1 leaves {query} unchanged ({ratio:.2f}x)"
        lines.append(f"B2 {query} effect of H1: {effect}; operators H0 {default['join_operators']}"
                     f", H1 {steered['join_operators']}")
    for query in queries:
        record = cell[(query, "H0")]
        estimated, actual = record["top_join_estimated_rows"], record["top_join_actual_rows"]
        lines.append(f"B2 {query} top join rows under H0: estimated {estimated}, actual {actual}"
                     f" (actual/estimated {actual / max(estimated, 1):.1f})")
    for query in queries:
        fastest = min(cell[(query, hint_set)]["median_seconds"] for hint_set in HINT_SETS)
        near_best = [hint_set for hint_set in HINT_SETS
                     if cell[(query, hint_set)]["median_seconds"] <= fastest * 1.1]
        lines.append(f"B2 {query} hint sets within 10% of the fastest: {' '.join(near_best)}")

    lines.append(f"B0 server start seconds: {server_seconds:.1f}")
    lines.append(f"B0 track_b.py wall seconds: {time.perf_counter() - start_total:.1f}")
    print("\n".join(lines))
    output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
