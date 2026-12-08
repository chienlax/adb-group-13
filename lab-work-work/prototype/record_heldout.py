"""Records the held-out workload of extension X2 and the plans of the hidden parse_plan tests (track B).

Entry point: main(). Builds 20 held-out queries from the templates queries/q1.sql to q4.sql with
other parameter values, runs each under the five hint sets on the local PostgreSQL loaded by
make_hint_data.py (one warm-up run, then the median of five EXPLAIN (ANALYZE, TIMING OFF) runs),
and writes data/heldout_plans.csv, data/heldout_plans/ and data/hidden_plans/ (a plan without a
join and a bushy plan under every hint set), and record_heldout-output.txt.
"""
import csv
import json
import statistics
from pathlib import Path

import pgserver
import psycopg

HERE = Path(__file__).resolve().parent
PGDATA = HERE.parent / "downloads" / "pgsql" / "pgdata"
QUERY_DIR = HERE / "queries"
HELDOUT_FILE = HERE / "data" / "heldout_plans.csv"
HELDOUT_PLAN_DIR = HERE / "data" / "heldout_plans"
HIDDEN_PLAN_DIR = HERE / "data" / "hidden_plans"
OUTPUT_FILE = HERE / "record_heldout-output.txt"

HINT_SETS = {   # name -> planner settings turned off
    "H0": [],
    "H1": ["enable_nestloop"],
    "H2": ["enable_hashjoin"],
    "H3": ["enable_mergejoin"],
    "H4": ["enable_nestloop", "enable_hashjoin"],
}
SESSION_SETTINGS = ["max_parallel_workers_per_gather = 0", "jit = off"]
WARMUP_RUNS = 1
TIMED_RUNS = 5
HELDOUT_VALUES = {   # template -> (name suffix, [(text in the template, replacement)])
    "q1": [(f"wh{warehouse}", [(f"'{column}0'", f"'{column}{warehouse}'") for column in
                               ["wh", "country", "carrier", "zone", "depot"]])
           for warehouse in range(1, 8)],
    "q2": [(city, [("'city010'", f"'{city}'")])
           for city in ["city000", "city001", "city003", "city030", "city120"]],
    "q3": [(subcategory, [("'cat0-sub0'", f"'{subcategory}'"), ("'cat0'", f"'{subcategory[:4]}'")])
           for subcategory in ["cat1-sub0", "cat2-sub2", "cat4-sub1", "cat8-sub5"]],
    "q4": [(f"y{year}", [(">= 2024", f">= {year}")]) for year in [2021, 2022, 2023, 2025]],
}
HIDDEN_QUERIES = {   # name -> SQL of a plan shape that the 20 public plans do not contain
    "nojoin": "SELECT count(*) FROM orders WHERE warehouse = 'wh0' AND status = 'returned'",
    "bushy": ("SELECT count(*) FROM (SELECT o.order_id FROM orders o JOIN customers c "
              "ON c.customer_id = o.customer_id WHERE c.segment = 'vip' OFFSET 0) co "
              "JOIN (SELECT i.order_id FROM order_items i JOIN products p ON p.product_id = i.product_id "
              "WHERE p.subcategory = 'cat0-sub0' OFFSET 0) ip ON ip.order_id = co.order_id"),
}


def main():
    lines = []
    server = pgserver.get_server(PGDATA, cleanup_mode="stop")
    connection = psycopg.connect(server.get_uri(), autocommit=True)
    if connection.execute("SELECT to_regclass('order_items')").fetchone()[0] is None:
        raise SystemExit("Tables are missing. Run make_hint_data.py first.")
    for setting in SESSION_SETTINGS:
        connection.execute(f"SET {setting}")

    # build the held-out queries from the templates
    workload = {}   # query name -> (template, SQL)
    for template, variants in HELDOUT_VALUES.items():
        template_sql = (QUERY_DIR / f"{template}.sql").read_text(encoding="utf-8")
        for suffix, replacements in variants:
            sql = template_sql
            for old, new in replacements:
                assert old in sql, (template, old)
                sql = sql.replace(old, new)
            workload[f"{template}_{suffix}"] = (template, sql)

    # run every held-out query under every hint set; keep the plan of the last timed run
    HELDOUT_PLAN_DIR.mkdir(parents=True, exist_ok=True)
    records = []   # one dict per (query, hint set)
    for name, (template, sql) in workload.items():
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
            (HELDOUT_PLAN_DIR / f"{name}_{hint_set}.json").write_text(json.dumps(plan, indent=1),
                                                                     encoding="utf-8")
            records.append({"query": name, "template": template, "hint_set": hint_set,
                            "median_seconds": round(statistics.median(times) / 1000, 4)})

    # plans of the hidden tests: one EXPLAIN ANALYZE per hint set
    HIDDEN_PLAN_DIR.mkdir(parents=True, exist_ok=True)
    for name, sql in HIDDEN_QUERIES.items():
        for hint_set, flags in HINT_SETS.items():
            for flag in flags:
                connection.execute(f"SET {flag} = off")
            plan = connection.execute(
                "EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + sql).fetchone()[0][0]
            for flag in flags:
                connection.execute(f"RESET {flag}")
            (HIDDEN_PLAN_DIR / f"{name}_{hint_set}.json").write_text(json.dumps(plan, indent=1),
                                                                    encoding="utf-8")
    connection.close()
    server.cleanup()

    with HELDOUT_FILE.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    cell = {(record["query"], record["hint_set"]): record["median_seconds"] for record in records}
    for name in workload:
        times = " ".join(f"{hint_set}={cell[(name, hint_set)]:.4f}" for hint_set in HINT_SETS)
        fastest = min(HINT_SETS, key=lambda hint_set: cell[(name, hint_set)])
        lines.append(f"X2 held-out {name} median time (s): {times}; fastest {fastest}")
    lines.append(f"X2 held-out queries: {len(workload)}; hidden test plans: "
                 f"{len(list(HIDDEN_PLAN_DIR.glob('*.json')))}")
    print("\n".join(lines))
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
