"""Reference of the student function parse_plan over the frozen JSON plans (track B, B1).

Entry point: main(). Reads data/plans/<query>_<hint set>.json and the plans of the hidden tests
in data/hidden_plans/, prints the join operators and the estimated and actual rows of the top
join of each plan, and writes parse_plans-output.txt. Needs no PostgreSQL server.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_DIRS = {"B1": HERE / "data" / "plans", "HIDDEN": HERE / "data" / "hidden_plans"}
OUTPUT_FILE = HERE / "parse_plans-output.txt"
JOIN_TYPES = {"Nested Loop", "Hash Join", "Merge Join"}


def main():
    lines = []
    for label, plan_dir in PLAN_DIRS.items():
        for plan_file in sorted(plan_dir.glob("*.json")):
            result = parse_plan(json.loads(plan_file.read_text(encoding="utf-8")))
            lines.append(f"{label} {plan_file.stem}: join_operators {result['join_operators']}, "
                         f"top_join_estimated_rows {result['top_join_estimated_rows']}, "
                         f"top_join_actual_rows {result['top_join_actual_rows']}")
    print("\n".join(lines))
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_plan(plan):
    """Join operators in depth-first order (children in the order of Plans) and the rows of the top join.

    Returns a dict with the keys join_operators (list of str), top_join_estimated_rows and
    top_join_actual_rows (actual rows times loops); a plan without a join gives [], None, None.
    """
    join_nodes = []   # join nodes in depth-first order, top first
    pending = [plan["Plan"]]
    while pending:
        node = pending.pop()
        if node["Node Type"] in JOIN_TYPES:
            join_nodes.append(node)
        pending.extend(reversed(node.get("Plans", [])))
    if not join_nodes:
        return {"join_operators": [], "top_join_estimated_rows": None, "top_join_actual_rows": None}
    top_join = join_nodes[0]
    return {
        "join_operators": [node["Node Type"] for node in join_nodes],
        "top_join_estimated_rows": top_join["Plan Rows"],
        "top_join_actual_rows": top_join["Actual Rows"] * top_join["Actual Loops"],
    }


if __name__ == "__main__":
    main()
