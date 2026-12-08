"""Shared data of the running examples of main-content.md.

One source for the text, the figures and the check script. Every value here is invented
for teaching unless a comment cites a paper line.
"""
import math
import random
import sqlite3
import time

# ---------------------------------------------------------------- Part 1: learned index
KEYS = [3, 5, 6, 8, 11, 12, 30, 34, 36, 41, 43, 46]   # 12 sorted keys in two clusters
N = len(KEYS)
POS = list(range(N))


def fit_line(xs, ys):
    """Least-squares line y = a x + b."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return a, my - a * mx


# The hand line of the lecture: p_hat = key / 4 (close to the least-squares line).
A_HAND, B_HAND = 0.25, 0.0


def predict(key, a=A_HAND, b=B_HAND):
    return a * key + b


def errors(keys, pos, a, b):
    """e = true position - predicted position, per key."""
    return [p - predict(k, a, b) for k, p in zip(keys, pos)]


def window(key, a, b, emin, emax, lo=0, hi=N - 1):
    """Integer positions that the local search must cover."""
    p = predict(key, a, b)
    return max(lo, math.ceil(p + emin)), min(hi, math.floor(p + emax))


def lower_bound_window(key, a, b, emin, emax):
    """Positions that can hold the lower bound of any key, stored or absent, under a monotonic model.

    One position wider than window(): the lower bound can be floor(p_hat + emax) + 1, and N means past the end.
    """
    p = predict(key, a, b)
    return max(0, math.ceil(p + emin)), min(N, math.floor(p + emax) + 1)


def binary_search_steps(arr, key, lo, hi):
    """Comparisons of a lower-bound binary search on arr[lo..hi]."""
    steps = 0
    while lo < hi:
        mid = (lo + hi) // 2
        steps += 1
        if arr[mid] < key:
            lo = mid + 1
        else:
            hi = mid
    return lo, steps


# Two-stage RMI: stage 0 is the hand line, it routes key x to expert floor(M * p_hat / N).
M_EXPERTS = 2


def route(key):
    return min(M_EXPERTS - 1, max(0, math.floor(M_EXPERTS * predict(key) / N)))


def rmi_experts():
    groups = {j: [] for j in range(M_EXPERTS)}
    for k, p in zip(KEYS, POS):
        groups[route(k)].append((k, p))
    experts = {}
    for j, kp in groups.items():
        ks, ps = [k for k, _ in kp], [p for _, p in kp]
        a, b = fit_line(ks, ps)
        a, b = round(a, 2), round(b, 2)         # rounded so a reader can recompute
        e = errors(ks, ps, a, b)
        experts[j] = dict(keys=ks, pos=ps, a=a, b=b, emin=min(e), emax=max(e))
    return experts


# Hash-model index: slot = the model position rounded to the nearest of M = N slots.
def model_slot(key):
    ex = rmi_experts()[route(key)]
    return min(N - 1, max(0, round(predict(key, ex["a"], ex["b"]))))


def random_slot(key, m=N):
    return ((key * 2654435761) % 2**32) % m   # multiplicative hash


def conflicts(slots):
    """Keys that land in a slot that already holds a key."""
    return len(slots) - len(set(slots))


# ---------------------------------------------------------------- Part 2: Bao
HINT_SETS = {"H0": "no hint (all operators on)",
             "H1": "disable nested-loop join",
             "H2": "disable hash join"}
# True run times in seconds. Invented; the ratios echo Bao line 33 (3x better, ~50x worse).
TRUE_TIME = {"Qa": {"H0": 2.0, "H1": 95.0, "H2": 2.1},     # selective query: loop join is right
             "Qb": {"H0": 30.0, "H1": 10.0, "H2": 33.0}}   # under-estimated query: loop join is wrong
# Predictions of two bootstrap models for Qb (Thompson sampling draws one of them).
PRED_QB = {"theta1": {"H0": 25.0, "H1": 40.0, "H2": 31.0},
           "theta2": {"H0": 26.0, "H1": 12.0, "H2": 30.0}}


def regret(query, chosen):
    best = min(TRUE_TIME[query].values())
    return TRUE_TIME[query][chosen] - best


# Toy bandit of figure F12: one repeated query whose hint sets differ moderately.
# The running example cannot show the lock-in of greedy choice, because its hint sets differ
# so much that one noisy run never reverses their order.
TOY_MEANS = {"H0": 12.0, "H1": 10.0, "H2": 15.0}   # mean run time in seconds
TOY_NOISE = 0.4                                     # std. dev. of log run time between runs
TOY_ROUNDS, TOY_SEEDS = 500, 1000


def simulate(policy, seed, rounds=TOY_ROUNDS, noise=TOY_NOISE):
    """Cumulative regret in seconds. Greedy and Thompson first try each hint set once."""
    rng = random.Random(seed)
    arms = list(TOY_MEANS)
    obs = {a: [] for a in arms}                      # observed log run times
    best = min(TOY_MEANS.values())
    cum, out = 0.0, []
    for _ in range(rounds):
        if policy == "default":
            h = "H0"
        else:
            untried = [a for a in arms if not obs[a]]
            if untried:
                h = untried[0]
            elif policy == "greedy":                 # pick the best mean seen so far
                h = min(arms, key=lambda a: sum(obs[a]) / len(obs[a]))
            else:                                    # Thompson: sample a plausible mean, pick the best sample
                h = min(arms, key=lambda a: rng.gauss(sum(obs[a]) / len(obs[a]),
                                                      noise / math.sqrt(len(obs[a]))))
        obs[h].append(math.log(TOY_MEANS[h]) + rng.gauss(0, noise))
        cum += TOY_MEANS[h] - best
        out.append(cum)
    return out


def simulate_all(policy):
    return [simulate(policy, s) for s in range(TOY_SEEDS)]


# ---------------------------------------------------------------- Part 3: BIRD-style text-to-SQL
SCHEMA = """
CREATE TABLE position(positionID INTEGER PRIMARY KEY, positiontitle TEXT);
CREATE TABLE employee(em_id INTEGER PRIMARY KEY, last_name TEXT, salary TEXT,
                      performance TEXT, positionID INTEGER REFERENCES position);
"""
ROWS_POSITION = [(1, "Manager"), (2, "Trainee"), (3, "Analyst")]
ROWS_EMPLOYEE = [(1, "Milgrom", "US$57,500.00", "Average", 1),     # salary format after BIRD Fig 1
                 (2, "Adams", "US$19,500.00", "Poor", 2),
                 (3, "Wood", "US$69,000.00", "Excellent", 1),
                 (4, "Tran", "US$42,000.00", "Poor", 3),
                 (5, "Nguyen", "US$75,000.00", "Excellent", 3)]
EVIDENCE = "Eligible for a bonus refers to performance = 'Excellent'."

# question, gold SQL, predicted SQL, assumed run time gold (s), assumed run time predicted (s)
TASKS = [
    ("How many employees are managers?",
     "SELECT COUNT(*) FROM employee e JOIN position p ON e.positionID = p.positionID "
     "WHERE p.positiontitle = 'Manager'",
     "SELECT COUNT(*) FROM employee e JOIN position p ON e.positionID = p.positionID "
     "WHERE p.positiontitle = 'Manager'",
     0.04, 0.04),
    ("What is the average salary of employees whose performance is poor?",
     "SELECT AVG(CAST(REPLACE(SUBSTR(salary, 4), ',', '') AS REAL)) FROM employee "
     "WHERE performance = 'Poor'",
     "SELECT AVG(salary) FROM employee WHERE performance = 'Poor'",
     0.05, 0.05),
    ("List the last names of employees who are eligible for a bonus.",
     "SELECT last_name FROM employee WHERE performance = 'Excellent'",
     "SELECT last_name FROM employee WHERE performance <> 'Poor'",
     0.03, 0.03),
    ("Which analysts earn more than the average salary of all employees?",
     "SELECT last_name FROM employee e WHERE positionID = 3 AND "
     "CAST(REPLACE(SUBSTR(salary, 4), ',', '') AS REAL) > "
     "(SELECT AVG(CAST(REPLACE(SUBSTR(salary, 4), ',', '') AS REAL)) FROM employee)",
     "SELECT e.last_name FROM employee e JOIN position p ON e.positionID = p.positionID "
     "WHERE p.positiontitle = 'Analyst' AND "
     "CAST(REPLACE(SUBSTR(e.salary, 4), ',', '') AS REAL) > "
     "(SELECT AVG(CAST(REPLACE(SUBSTR(salary, 4), ',', '') AS REAL)) FROM employee)",
     0.90, 3.60),
]


def make_db():
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO position VALUES (?, ?)", ROWS_POSITION)
    con.executemany("INSERT INTO employee VALUES (?, ?, ?, ?, ?)", ROWS_EMPLOYEE)
    return con


def run(con, sql):
    return set(con.execute(sql).fetchall())   # BIRD compares result sets (appendix B.7, line 608)


def ex_ves():
    con = make_db()
    rows = []
    for q, gold, pred, tg, tp in TASKS:
        vg, vp = run(con, gold), run(con, pred)
        hit = int(vg == vp)
        r = math.sqrt(tg / tp) if hit else 0.0
        rows.append(dict(q=q, gold=sorted(vg), pred=sorted(vp), hit=hit, R=r))
    n = len(rows)
    return rows, sum(r["hit"] for r in rows) / n, sum(r["hit"] * r["R"] for r in rows) / n


def simulate_running(policy, seed, rounds=TOY_ROUNDS, noise=TOY_NOISE):
    """Same three policies on the running example (Qa and Qb alternate at random).

    Here one hint set is far better per query, so one noisy run rarely reverses the order.
    """
    rng = random.Random(seed)
    arms = list(HINT_SETS)
    obs = {(q, a): [] for q in TRUE_TIME for a in arms}
    cum, out = 0.0, []
    for _ in range(rounds):
        q = rng.choice(["Qa", "Qb"])
        if policy == "default":
            h = "H0"
        else:
            untried = [a for a in arms if not obs[(q, a)]]
            if untried:
                h = untried[0]
            elif policy == "greedy":
                h = min(arms, key=lambda a: sum(obs[(q, a)]) / len(obs[(q, a)]))
            else:
                h = min(arms, key=lambda a: rng.gauss(sum(obs[(q, a)]) / len(obs[(q, a)]),
                                                      noise / math.sqrt(len(obs[(q, a)]))))
        obs[(q, h)].append(math.log(TRUE_TIME[q][h]) + rng.gauss(0, noise))
        cum += regret(q, h)
        out.append(cum)
    return out
