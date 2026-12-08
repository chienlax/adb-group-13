"""Simulates hint-set selection policies over the recorded plan times (track B, B3).

Entry point: main(). Reads data/recorded_plans.csv as the true mean run times, runs the
policies default, best single hint set, greedy and Thompson sampling over random query
arrivals, prints the regret statistics and the per-query lock-in shares, and writes
bandit-output.txt. choose_greedy and choose_thompson are the references of the student stubs.
"""
import csv
import hashlib
import math
import random
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV_FILE = HERE / "data" / "recorded_plans.csv"
OUTPUT_FILE = HERE / "bandit-output.txt"

ROUNDS = 500
SEEDS = 1000
NOISE = 0.4                  # std. dev. of the log run time between runs
LAST_ROUNDS = 100
LOCK_IN_SHARE = 0.9          # share of a query's choices in the last rounds that are not its fastest hint set
POLICIES = ["default", "best_single", "greedy", "thompson"]


def main():
    lines = []

    # read the true mean times of every (query, hint set)
    with CSV_FILE.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    # fingerprint of the table; the solution key states it, so a changed table shows
    table_hash = hashlib.sha256(CSV_FILE.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    lines.append(f"B3 SHA-256 of data/recorded_plans.csv (LF line endings): {table_hash}")
    mean_time = {(row["query"], row["hint_set"]): float(row["median_seconds"]) for row in rows}
    queries = sorted({row["query"] for row in rows})
    hint_sets = sorted({row["hint_set"] for row in rows})
    totals = {hint_set: sum(mean_time[(query, hint_set)] for query in queries) for hint_set in hint_sets}
    single_hint_set = min(hint_sets, key=lambda hint_set: totals[hint_set])
    lines.append(f"B3 best single hint set: {single_hint_set} (total over the queries "
                 f"{totals[single_hint_set]:.3f} s, H0 {totals['H0']:.3f} s)")
    fastest = {}   # query -> name of its fastest hint set
    for query in queries:
        ranked = sorted(hint_sets, key=lambda hint_set: mean_time[(query, hint_set)])
        fastest[query] = ranked[0]
        best, second = mean_time[(query, ranked[0])], mean_time[(query, ranked[1])]
        lines.append(f"B3 {query} fastest {ranked[0]} {best:.4f} s, second {ranked[1]} {second:.4f} s, "
                     f"gap {second - best:.4f} s, log gap {math.log(second / best):.3f}")

    # simulate every policy over all seeds
    for policy in POLICIES:
        histories = np.zeros((SEEDS, ROUNDS))   # cumulative regret after each round
        query_regret = {query: np.zeros(SEEDS) for query in queries}   # query -> regret per seed
        locked = {query: 0 for query in queries}   # query -> seeds locked onto a non-fastest set
        for seed in range(SEEDS):
            histories[seed], regret_by_query, last_choices = simulate(
                policy, seed, mean_time, queries, hint_sets, single_hint_set)
            for query in queries:
                query_regret[query][seed] = regret_by_query[query]
                chosen = [hint_set for arrived, hint_set in last_choices if arrived == query]
                wrong = sum(hint_set != fastest[query] for hint_set in chosen)
                locked[query] += bool(chosen) and wrong > LOCK_IN_SHARE * len(chosen)
        final = histories[:, -1]
        lines.append(f"B3 {policy} mean cumulative regret at round {ROUNDS} (s): {final.mean():.1f}")
        lines.append(f"B3 {policy} 5th and 95th percentile (s): "
                     f"{np.percentile(final, 5):.1f} and {np.percentile(final, 95):.1f}")
        lines.append(f"B3 {policy} mean regret per query at round {ROUNDS} (s): " + ", ".join(
            f"{query} {query_regret[query].mean():.2f}" for query in queries))
        if policy in ("greedy", "thompson"):
            lines.append(f"B3 {policy} share of seeds locked in (more than {LOCK_IN_SHARE:.0%} of the "
                         f"query's choices in the last {LAST_ROUNDS} rounds not its fastest hint set): "
                         + ", ".join(f"{query} {locked[query] / SEEDS:.1%}" for query in queries))

    print("\n".join(lines))
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def simulate(policy, seed, mean_time, queries, hint_sets, single_hint_set):
    """Run one seed of a policy over ROUNDS random query arrivals.

    Returns (cumulative regret after each round, shape (ROUNDS,); regret per query, a dict;
    the (query, hint set) choices of the last LAST_ROUNDS rounds, a list).
    """
    rng = random.Random(seed)
    observations = {query: {hint_set: [] for hint_set in hint_sets} for query in queries}   # query -> hint set -> log times
    cumulative = 0.0
    history = np.zeros(ROUNDS)
    regret_by_query = {query: 0.0 for query in queries}
    last_choices = []
    for round_index in range(ROUNDS):
        query = rng.choice(queries)
        untried = [hint_set for hint_set in hint_sets if not observations[query][hint_set]]
        if policy == "default":
            chosen = "H0"
        elif policy == "best_single":
            chosen = single_hint_set
        elif untried:
            chosen = untried[0]
        elif policy == "greedy":
            chosen = choose_greedy(observations[query], hint_sets)
        else:
            chosen = choose_thompson(observations[query], hint_sets, NOISE, rng)
        observations[query][chosen].append(math.log(mean_time[(query, chosen)]) + rng.gauss(0, NOISE))
        regret = mean_time[(query, chosen)] - min(mean_time[(query, other)] for other in hint_sets)
        cumulative += regret
        regret_by_query[query] += regret
        history[round_index] = cumulative
        if round_index >= ROUNDS - LAST_ROUNDS:
            last_choices.append((query, chosen))
    return history, regret_by_query, last_choices


def choose_greedy(observations, hint_sets):
    """Name of the hint set with the lowest mean log run time; the first in order on a tie."""
    return min(hint_sets, key=lambda hint_set: sum(observations[hint_set]) / len(observations[hint_set]))


def choose_thompson(observations, hint_sets, noise, rng):
    """Name of the hint set with the lowest draw; one rng.gauss draw per hint set, in order."""
    return min(hint_sets, key=lambda hint_set: rng.gauss(
        sum(observations[hint_set]) / len(observations[hint_set]),
        noise / math.sqrt(len(observations[hint_set]))))


if __name__ == "__main__":
    main()
