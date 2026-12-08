"""Expected answers of track A (learned index) of the lab.

Entry point: run the script. It prints one line per expected answer and writes the same
lines to track_a-output.txt next to the script. error_bounds, search_window and fit_line are
the references of the student stubs; lower_bound is the given search.
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "main-content-work" / "checks"))
import examples as ex  # noqa: E402

SEED = 5330
N_KEYS = 100_000
EXPERT_COUNTS = [1, 10, 100, 1000, 10000]
BYTES_PER_FLOAT = 8
HAND_SLOPE, HAND_INTERCEPT = 0.25, 0.0   # the lecture line p_hat = key / 4
HIDDEN_KEYS = [13, 47, 2, 50]            # absent keys of the hidden tests
KEYS_PER_PAGE = 128                      # B-tree baseline of A4
BYTES_PER_ENTRY = 16                     # B-tree inner entry: 8-byte key and 8-byte page pointer


def main():
    lines = []   # one "<task id> <label>: <value>" string per answer

    # A1: hand line key/4 on the 12 lecture keys
    keys = ex.KEYS
    positions = list(range(len(keys)))
    n = len(keys)
    error_min, error_max = error_bounds(keys, HAND_SLOPE, HAND_INTERCEPT)
    emit(lines, "A1", "min error, max error", (error_min, error_max))
    for key in [34, 20] + HIDDEN_KEYS:
        task = "A1" if key in (34, 20) else "A1 hidden"
        low, high = search_window(key, HAND_SLOPE, HAND_INTERCEPT, error_min, error_max, n)
        found, window_steps = lower_bound(keys, key, low, high)
        true_position, full_steps = lower_bound(keys, key, 0, n)
        assert found == true_position, (key, low, high, found, true_position)
        emit(lines, task, f"key {key}: prediction", HAND_SLOPE * key + HAND_INTERCEPT)
        emit(lines, task, f"key {key}: window positions", (low, high))
        emit(lines, task, f"key {key}: lower-bound position, key there",
             (found, keys[found] if found < n else "none (position n)"))
        emit(lines, task, f"key {key}: comparisons window vs full", (window_steps, full_steps))
    misses_without_last_position = []   # absent keys whose lower bound lies past floor(p_hat + e_max)
    for key in range(0, 51):
        true_position, _ = lower_bound(keys, key, 0, n)
        low, high = search_window(key, HAND_SLOPE, HAND_INTERCEPT, error_min, error_max, n)
        assert lower_bound(keys, key, low, high)[0] == true_position, key
        if true_position > min(n - 1, math.floor(HAND_SLOPE * key + HAND_INTERCEPT + error_max)):
            misses_without_last_position.append(key)
    emit(lines, "A1", "keys 0 to 50 whose lower bound lies past floor(p_hat + e_max)", misses_without_last_position)

    # A2: least-squares line on the 12 lecture keys
    slope, intercept = fit_line(keys, positions)
    fit_min, fit_max = error_bounds(keys, slope, intercept)
    emit(lines, "A2", "least-squares a, b", (round(slope, 4), round(intercept, 4)))
    emit(lines, "A2", "min error, max error", (round(fit_min, 4), round(fit_max, 4)))
    emit(lines, "A2", "error range width (hand line 3.5)", round(fit_max - fit_min, 4))
    emit(lines, "A2", "key 34: window positions", search_window(34, slope, intercept, fit_min, fit_max, n))

    # A3: one least-squares line on 100,000 keys of three distributions
    datasets = make_datasets(SEED, N_KEYS)
    for name, sorted_keys in datasets.items():
        stats = evaluate_rmi(sorted_keys, 1)
        emit(lines, "A3", f"{name}: min error, max error",
             (round(stats["error_min"], 1), round(stats["error_max"], 1)))
        emit(lines, "A3", f"{name}: mean window width (positions)", round(stats["mean_width"], 1))
        emit(lines, "A3", f"{name}: mean comparisons window vs full binary search",
             (round(stats["mean_steps"], 2), round(stats["mean_full_steps"], 2)))

    # A4: two-stage RMI on the log-normal keys
    for expert_count in EXPERT_COUNTS:
        stats = evaluate_rmi(datasets["lognormal"], expert_count)
        emit(lines, "A4", f"M={expert_count}: mean window width, max window width",
             (round(stats["mean_width"], 1), stats["max_width"]))
        emit(lines, "A4", f"M={expert_count}: mean comparisons", round(stats["mean_steps"], 2))
        emit(lines, "A4", f"M={expert_count}: model size bytes", stats["size_bytes"])
        emit(lines, "A4", f"M={expert_count}: empty experts, keys in largest expert",
             (stats["empty_experts"], stats["largest_expert"]))

    # A4 baseline: B-tree with full pages over the same keys
    sorted_list = datasets["lognormal"].tolist()
    level_keys = [sorted_list]   # level_keys[d]: first key of each node of level d, leaf keys at d = 0
    while len(level_keys[-1]) > KEYS_PER_PAGE:
        level_keys.append(level_keys[-1][::KEYS_PER_PAGE])
    pages_per_level = [math.ceil(len(entries) / KEYS_PER_PAGE) for entries in level_keys]
    inner_entries = sum(len(entries) for entries in level_keys[1:])
    comparisons = 0
    for key in sorted_list:
        start, end = 0, len(level_keys[-1])   # entries of the root
        for depth in range(len(level_keys) - 1, 0, -1):
            entries = level_keys[depth]
            # upper-bound search in the node: last entry whose key is at most the search key
            low, high = start, end
            while low < high:
                middle = (low + high) // 2
                comparisons += 1
                if entries[middle] <= key:
                    low = middle + 1
                else:
                    high = middle
            child = low - 1
            start = child * KEYS_PER_PAGE
            end = min(start + KEYS_PER_PAGE, len(level_keys[depth - 1]))
        _, steps = lower_bound(sorted_list, key, start, end)
        comparisons += steps
    emit(lines, "A4", f"B-tree baseline, {KEYS_PER_PAGE} keys per page: pages per level from the leaves",
         pages_per_level)
    emit(lines, "A4", f"B-tree baseline: inner entries, inner bytes at {BYTES_PER_ENTRY} bytes per entry",
         (inner_entries, inner_entries * BYTES_PER_ENTRY))
    emit(lines, "A4", "B-tree baseline: mean comparisons over all stored keys",
         round(comparisons / len(sorted_list), 2))

    (HERE / "track_a-output.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def emit(lines, task, label, value):
    line = f"{task} {label}: {value}"
    print(line)
    lines.append(line)


def error_bounds(keys, slope, intercept):
    """Minimum and maximum of e = p - p_hat over the stored keys, as (error_min, error_max)."""
    errors = [position - (slope * key + intercept) for position, key in enumerate(keys)]
    return min(errors), max(errors)


def search_window(key, slope, intercept, error_min, error_max, n):
    """First and last position of the search, as (low, high).

    The window ends one past floor(p_hat + e_max), because the lower bound of an absent key can be
    the position after the last stored key that the bounds cover; position n means no key is at least key.
    """
    predicted = slope * key + intercept
    return (min(n, max(0, math.ceil(predicted + error_min))),
            min(n, max(0, math.floor(predicted + error_max) + 1)))


def lower_bound(sorted_keys, key, low, high):
    """First position in low..high whose key is at least key (high itself if none), and the comparisons."""
    steps = 0
    while low < high:
        middle = (low + high) // 2
        steps += 1
        if sorted_keys[middle] < key:
            low = middle + 1
        else:
            high = middle
    return low, steps


def fit_line(keys, positions):
    """Least-squares line through the points (key, position), as (slope, intercept)."""
    count = len(keys)
    mean_key, mean_position = sum(keys) / count, sum(positions) / count
    slope = (sum((key - mean_key) * (position - mean_position) for key, position in zip(keys, positions))
             / sum((key - mean_key) ** 2 for key in keys))
    return slope, mean_position - slope * mean_key


def make_datasets(seed, n_keys):
    """Sorted unique integer keys up to 1e9 for three distributions, as a dict name -> array."""
    rng = np.random.default_rng(seed)
    uniform = rng.choice(1_000_000_000, size=n_keys, replace=False)

    # log-normal mu 0, sigma 2, scaled to integers up to 1e9 (the synthetic set of Kraska et al.)
    draws = rng.lognormal(mean=0.0, sigma=2.0, size=4 * n_keys)
    scaled = np.unique((draws / draws.max() * 1e9).astype(np.int64))
    lognormal = rng.choice(scaled, size=n_keys, replace=False)

    centers = rng.uniform(0, 1e9, size=10)
    clustered_draws = rng.normal(np.repeat(centers, 2 * n_keys // 10), 1e6)
    clustered_unique = np.unique(np.clip(clustered_draws, 0, 1e9).astype(np.int64))
    clustered = rng.choice(clustered_unique, size=n_keys, replace=False)

    return {name: np.sort(values) for name, values in
            [("uniform", uniform), ("lognormal", lognormal), ("clustered", clustered)]}


def evaluate_rmi(sorted_keys, expert_count):
    """Window and comparison statistics of a two-stage RMI with linear models, over all stored keys."""
    n = len(sorted_keys)
    keys = sorted_keys.astype(np.float64)
    positions = np.arange(n, dtype=np.float64)

    top_slope, top_intercept = np.polyfit(keys, positions, 1)
    routed = np.clip(np.floor(expert_count * (top_slope * keys + top_intercept) / n),
                     0, expert_count - 1).astype(np.int64)

    # one line per expert on the keys routed to it, with its own error bounds; window as in search_window
    predictions = np.empty(n)
    window_low = np.empty(n, dtype=np.int64)
    window_high = np.empty(n, dtype=np.int64)
    empty_experts = 0
    for expert in range(expert_count):
        members = np.flatnonzero(routed == expert)
        if len(members) == 0:
            empty_experts += 1
            continue
        if len(members) == 1 or np.ptp(keys[members]) == 0:
            slope, intercept = 0.0, positions[members].mean()
        else:
            slope, intercept = np.polyfit(keys[members], positions[members], 1)
        predicted = slope * keys[members] + intercept
        errors = positions[members] - predicted
        predictions[members] = predicted
        window_low[members] = np.clip(np.ceil(predicted + errors.min()), 0, n)
        window_high[members] = np.clip(np.floor(predicted + errors.max()) + 1, 0, n)

    all_errors = positions - predictions
    widths = window_high - window_low + 1
    key_list = sorted_keys.tolist()
    window_steps = [lower_bound(key_list, key, low, high)[1]
                    for key, low, high in zip(key_list, window_low.tolist(), window_high.tolist())]
    full_steps = [lower_bound(key_list, key, 0, n)[1] for key in key_list]
    return {
        "error_min": float(all_errors.min()),
        "error_max": float(all_errors.max()),
        "mean_width": float(widths.mean()),
        "max_width": int(widths.max()),
        "mean_steps": sum(window_steps) / n,
        "mean_full_steps": sum(full_steps) / n,
        # stage 1: slope and intercept; each expert: slope, intercept, min and max error
        "size_bytes": (2 + 4 * expert_count) * BYTES_PER_FLOAT,
        "empty_experts": empty_experts,
        "largest_expert": int(np.bincount(routed, minlength=expert_count).max()),
    }


if __name__ == "__main__":
    main()
