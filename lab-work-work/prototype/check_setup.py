"""Check that the lab environment works on this computer.

Run from the root of the lab folder: `uv run python check_setup.py` (or `python check_setup.py`).
It prints one PASS, FALLBACK or FAIL line per component and a summary of the ready tracks.
Exit code 0 when every track can run, possibly through a fallback; 1 otherwise.
"""
import importlib.util
import platform
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
BIRD_DATABASES = ["student_club"]
PACKAGES = ["numpy", "pandas", "matplotlib", "jupyterlab"]
SUPPORTED_PYTHON = ((3, 10), (3, 12))
RECORDED_PLAN_COUNT = 20   # 4 queries times 5 hint sets


def main():
    results = {}   # component -> "PASS" | "FALLBACK" | "FAIL"
    print(f"System: {platform.system()} {platform.machine()}, Python {platform.python_version()}")
    print(f"Lab folder: {ROOT}")

    # Python version: pgserver ships wheels for Python 3.9 to 3.12 only
    version = sys.version_info[:2]
    if SUPPORTED_PYTHON[0] <= version <= SUPPORTED_PYTHON[1]:
        results["python"] = report("PASS", "python", f"{version[0]}.{version[1]}")
    else:
        results["python"] = report("FALLBACK", "python",
                                   f"{version[0]}.{version[1]} is outside 3.10-3.12; run "
                                   "`uv sync` to get Python 3.12, or use the recorded tables "
                                   "for track B")

    for package in PACKAGES:
        if importlib.util.find_spec(package) is None:
            results[package] = report("FAIL", package, "not installed; run `uv sync`")
        else:
            results[package] = report("PASS", package, "installed")

    for database in BIRD_DATABASES:
        path = DATA / "bird" / database / f"{database}.sqlite"
        if not path.is_file():
            results[database] = report("FAIL", database, f"missing file {path.relative_to(ROOT).as_posix()}")
            continue
        connection = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
        tables = connection.execute("SELECT count(*) FROM sqlite_master WHERE type = 'table'").fetchone()[0]
        connection.close()
        results[database] = report("PASS", database, f"{tables} tables, read-only")

    recorded = DATA / "recorded_plans.csv"
    plan_count = len(list((DATA / "plans").glob("q*_H*.json")))
    if recorded.is_file() and plan_count == RECORDED_PLAN_COUNT:
        results["recorded"] = report("PASS", "recorded tables",
                                     f"{recorded.relative_to(ROOT).as_posix()}, {plan_count} plans")
    else:
        results["recorded"] = report("FAIL", "recorded tables",
                                     f"need data/recorded_plans.csv and {RECORDED_PLAN_COUNT} "
                                     f"plans in data/plans (found {plan_count})")

    results["postgres"] = check_postgres()

    ready = {
        "A learned index": all(results[p] == "PASS" for p in ["numpy", "matplotlib"]),
        "B hint steering": results["recorded"] == "PASS" and results["numpy"] == "PASS",
        "B live PostgreSQL": results["postgres"] == "PASS",
        "C text-to-SQL": all(results[d] == "PASS" for d in BIRD_DATABASES),
    }
    print()
    for track, is_ready in ready.items():
        print(f"{'READY' if is_ready else 'NOT READY':9} track {track}")
    core_ready = all(is_ready for track, is_ready in ready.items() if track != "B live PostgreSQL")
    if core_ready and not ready["B live PostgreSQL"]:
        print("Every task can run. Track B uses the recorded tables instead of a live server.")
    sys.exit(0 if core_ready else 1)


def report(status, component, detail):
    print(f"{status:8} {component}: {detail}")
    return status


def check_postgres():
    """Start the bundled PostgreSQL in ./pgdata, run one query with a planner flag, stop it."""
    if importlib.util.find_spec("pgserver") is None or importlib.util.find_spec("psycopg") is None:
        return report("FALLBACK", "postgres", "pgserver not installed; track B uses the "
                      "recorded tables, or start Docker with `docker compose up -d`")
    import pgserver
    import psycopg

    try:
        server = pgserver.get_server(ROOT / "pgdata", cleanup_mode="stop")
        with psycopg.connect(server.get_uri()) as connection:
            connection.execute("SET enable_nestloop = off")
            version = connection.execute("SHOW server_version").fetchone()[0]
            flag = connection.execute("SHOW enable_nestloop").fetchone()[0]
        server.cleanup()
    except Exception as error:   # any start failure means: use a fallback
        return report("FALLBACK", "postgres", f"could not start ({type(error).__name__}: "
                      f"{error}); track B uses the recorded tables")
    return report("PASS", "postgres", f"PostgreSQL {version} started, enable_nestloop = {flag}")


if __name__ == "__main__":
    main()
