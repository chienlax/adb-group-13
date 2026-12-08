"""Shows when a model over plan features beats per-query Thompson sampling (track B, extension X2).

Entry point: main(). Fits a least-squares model of the log run time on features of the planner's
estimates (counts of the join operators, log total cost, log estimated rows of the top join) on
the 20 recorded plans, then runs both policies on random arrivals of the 20 held-out queries
(data/heldout_plans.csv) with the noise of B3, and writes x2_context-output.txt.
"""
import csv
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bandit import NOISE, choose_thompson  # noqa: E402

DATA = HERE / "data"
OUTPUT_FILE = HERE / "x2_context-output.txt"
SEEDS = 200
ROUNDS = 500
CHECKPOINTS = [20, 50, 100, 200, 500]
JOIN_TYPES = ["Nested Loop", "Hash Join", "Merge Join"]


def main():
    lines = []
    hint_sets = ["H0", "H1", "H2", "H3", "H4"]

    # features and log times of the recorded plans (training) and of the held-out plans
    train_features, train_targets = [], []   # one feature row and one log time per recorded plan
    with (DATA / "recorded_plans.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            plan = json.loads((DATA / "plans" / f"{row['query']}_{row['hint_set']}.json").read_text(encoding="utf-8"))
            train_features.append(plan_features(plan))
            train_targets.append(math.log(float(row["median_seconds"])))
    mean_time, features = {}, {}   # key: (held-out query, hint set)
    with (DATA / "heldout_plans.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = (row["query"], row["hint_set"])
            mean_time[key] = float(row["median_seconds"])
            plan = json.loads((DATA / "heldout_plans" / f"{key[0]}_{key[1]}.json").read_text(encoding="utf-8"))
            features[key] = plan_features(plan)
    queries = sorted({query for query, _ in mean_time})
    best_time = {query: min(mean_time[(query, hint_set)] for hint_set in hint_sets) for query in queries}

    # the model trained on the recorded plans alone, before any held-out run
    weights = np.linalg.lstsq(np.array(train_features), np.array(train_targets), rcond=None)[0]
    first_picks = {query: min(hint_sets, key=lambda hint_set: float(np.dot(features[(query, hint_set)], weights)))
                   for query in queries}
    right = sum(mean_time[(query, first_picks[query])] == best_time[query] for query in queries)
    first_regret = sum(mean_time[(query, first_picks[query])] - best_time[query] for query in queries)
    lines.append(f"X2 model trained on the 20 recorded plans: fastest hint set on {right} of {len(queries)} "
                 f"held-out queries; regret of one run of each held-out query {first_regret:.3f} s")

    # both policies over random arrivals of the held-out queries
    for policy in ["per-query thompson", "plan-feature model"]:
        regret_at = np.zeros((SEEDS, len(CHECKPOINTS)))
        for seed in range(SEEDS):
            rng = random.Random(seed)
            observations = {query: {hint_set: [] for hint_set in hint_sets} for query in queries}   # query -> hint set -> log times
            rows, targets = list(train_features), list(train_targets)
            weights = np.linalg.lstsq(np.array(rows), np.array(targets), rcond=None)[0]
            cumulative = 0.0
            for round_index in range(ROUNDS):
                query = rng.choice(queries)
                untried = [hint_set for hint_set in hint_sets if not observations[query][hint_set]]
                if policy == "plan-feature model":
                    chosen = min(hint_sets, key=lambda hint_set: float(np.dot(features[(query, hint_set)], weights)))
                elif untried:
                    chosen = untried[0]
                else:
                    chosen = choose_thompson(observations[query], hint_sets, NOISE, rng)
                observed = math.log(mean_time[(query, chosen)]) + rng.gauss(0, NOISE)
                observations[query][chosen].append(observed)
                if policy == "plan-feature model":
                    rows.append(features[(query, chosen)])
                    targets.append(observed)
                    weights = np.linalg.lstsq(np.array(rows), np.array(targets), rcond=None)[0]
                cumulative += mean_time[(query, chosen)] - best_time[query]
                if round_index + 1 in CHECKPOINTS:
                    regret_at[seed, CHECKPOINTS.index(round_index + 1)] = cumulative
        lines.append(f"X2 {policy} mean cumulative regret (s) at rounds {CHECKPOINTS}: "
                     + ", ".join(f"{value:.2f}" for value in regret_at.mean(axis=0)))

    print("\n".join(lines))
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def plan_features(plan):
    """Intercept, count of each join operator, log total cost and log estimated rows of the top join."""
    counts = {join_type: 0 for join_type in JOIN_TYPES}
    top_rows = None
    pending = [plan["Plan"]]
    while pending:
        node = pending.pop()
        if node["Node Type"] in counts:
            counts[node["Node Type"]] += 1
            top_rows = node["Plan Rows"] if top_rows is None else top_rows
        pending.extend(reversed(node.get("Plans", [])))
    return [1.0] + [counts[join_type] for join_type in JOIN_TYPES] + [
        math.log(plan["Plan"]["Total Cost"]), math.log(max(top_rows or 1, 1))]


if __name__ == "__main__":
    main()
