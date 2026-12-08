"""Print every number of database/main-content.md, each line labelled with its part.

Computed numbers come from examples.py. Numbers quoted from a paper are printed with the
transcript line that states them (LI = learned index, BAO, BIRD, SURVEY = Yan et al.,
AI4DB = Li, Zhou and Cao 2021, LLMxDATA = Zhou et al. 2025).
"""
import json
import math
import sqlite3
from pathlib import Path

from examples import *

def out(label, text):
    print(f"[{label}] {text}")

# ---------------- Part 1 computed
a_ls, b_ls = fit_line(KEYS, POS)
e = errors(KEYS, POS, A_HAND, B_HAND)
emin, emax = min(e), max(e)
out("1 keys", f"keys={KEYS} positions={POS}")
out("1 fit", f"least-squares line p = {a_ls:.3f} key + {b_ls:.3f}; hand line p = key/4")
out("1 errors", "p_hat = key/4: " + ", ".join(f"{k}:{predict(k):g}" for k in KEYS))
out("1 errors", "e = p - p_hat per key: " + ", ".join(f"{k}:{x:+.2f}" for k, x in zip(KEYS, e)))
out("1 errors", f"min error {emin:+.2f} (over-prediction), max error {emax:+.2f} (under-prediction)")
e_ls = errors(KEYS, POS, a_ls, b_ls)
out("1 errors", f"least-squares line: min {min(e_ls):+.2f}, max {max(e_ls):+.2f}")
for k in (34, 12, 30):
    lo, hi = window(k, A_HAND, B_HAND, emin, emax)
    pos, steps = binary_search_steps(KEYS, k, lo, hi)
    _, full = binary_search_steps(KEYS, k, 0, N - 1)
    out("1 lookup", f"key {k}: p_hat={predict(k):.2f}, range [{predict(k)+emin:.2f}, {predict(k)+emax:.2f}] "
                    f"-> positions {lo}..{hi} ({hi-lo+1} slots), found at {pos}, "
                    f"{steps} comparisons vs {full} for binary search over all {N}")
lo, hi = window(20, A_HAND, B_HAND, emin, emax)
pos, _ = binary_search_steps(KEYS, 20, lo, hi)
out("1 lookup", f"absent key 20: p_hat={predict(20):.2f}, positions {lo}..{hi}, lower bound at {pos} (key {KEYS[pos]})")
for k in (13, 20):
    lo, hi = window(k, A_HAND, B_HAND, emin, emax)
    lo2, hi2 = lower_bound_window(k, A_HAND, B_HAND, emin, emax)
    lower = sum(1 for key in KEYS if key < k)
    out("1 absent", f"key {k}: p_hat={predict(k):.2f}, stored-key window {lo}..{hi}, lower bound at {lower} "
                    f"(key {KEYS[lower]}), inside stored-key window: {lo <= lower <= hi}; "
                    f"lower-bound window {lo2}..{hi2}, inside: {lo2 <= lower <= hi2}")
misses = [k for k in range(0, 50)
          if not window(k, A_HAND, B_HAND, emin, emax)[0] <= sum(1 for key in KEYS if key < k)
          <= window(k, A_HAND, B_HAND, emin, emax)[1]]
out("1 absent", f"keys 0..49 whose lower bound lies outside the stored-key window: {misses} "
                "(47-49 lie past the last key, lower bound N = 12)")
ex = rmi_experts()
for k in (3, 12, 30, 46):
    out("1 rmi", f"key {k}: stage-1 p_hat={predict(k):.2f}, expert floor(2*p_hat/12) = {route(k)}")
for j, x in ex.items():
    out("1 rmi", f"expert {j}: keys {x['keys']}, line p = {x['a']} key {x['b']:+}, "
                 f"errors [{x['emin']:+.2f}, {x['emax']:+.2f}] width {x['emax']-x['emin']:.2f}")
k = 34; x = ex[route(k)]
p = predict(k, x['a'], x['b'])
out("1 rmi", f"key 34 via expert {route(k)}: p_hat={p:.2f}, range [{p+x['emin']:.2f}, {p+x['emax']:.2f}], positions {math.ceil(p+x['emin'])}..{math.floor(p+x['emax'])}")
out("1 rmi", f"one line error width {emax-emin:.2f} vs RMI widths {ex[0]['emax']-ex[0]['emin']:.2f}, {ex[1]['emax']-ex[1]['emin']:.2f}")
ms = [model_slot(k) for k in KEYS]; rs = [random_slot(k) for k in KEYS]
out("1 hash", f"model slots {ms}: {conflicts(ms)} conflicts; random slots {rs}: {conflicts(rs)} conflicts")
out("1 hash", f"expected share of keys in conflict, random hash, n = m = 12: 1 - (1 - (1-1/m)^n) m/n = {1-(1-(1-1/N)**N):.3f}; for large n = m: 1/e = {1/math.e:.3f}")
out("1 btree", f"B-tree 100M records, page 100: levels log_100(1e8) = {math.log(1e8, 100):.0f}; 100M -> 1M -> 10k -> 100 -> 1")
out("1 btree", f"precision gain per page 1/100; 50 cycles x 8 SIMD ops = {50*8} operations (LI line 76)")
out("1 results", f"Map data: B-tree page 128 lookup 265 ns vs RMI 100k 82 ns: speed-up {265/82:.2f}x (paper prints 3.21x), time saved {1-82/265:.0%} (LI lines 30, 193)")
out("1 results", f"Map size 13.11 MB vs 1.53 MB: {13.11/1.53:.1f}x smaller (LI line 193)")
p_star = 0.01
out("1 bloom", f"FPR_O with FPR_tau = FPR_B = p*/2, p* = 1%: {p_star/2 + (1-p_star/2)*p_star/2:.5f} <= {p_star}")
out("1 bloom", f"2.04 MB -> 1.31 MB: {1-1.31/2.04:.1%} smaller (paper: 36%); 3.06 -> 2.59 MB: {1-2.59/3.06:.1%} (paper: 15%) (LI line 327)")

out("1 results", "paper reading: '70% faster' in the abstract matches 69% less lookup time, which is a 3.2x speed-up")
# ---------------- Part 1 quoted
for t in ["70% faster, an order of magnitude less memory (LI 30)",
          "naive NN 1250 predictions/s, 80,000 ns; B-tree 300 ns; binary search 900 ns (LI 102)",
          "200M web-server log records, 2 layers x 32 neurons (LI 100)",
          "LIF model execution about 30 ns (LI 116)",
          "RMI 10k to 200k second-stage models; 1.5-3x faster, up to two orders of magnitude smaller (LI 217)",
          "Fig 4 Map: B-tree p128 13.11 MB 265 ns; RMI 10k 0.15 MB 98 ns; 100k 1.53 MB 82 ns (LI 193)",
          "Fig 4 Web: B-tree p128 12.98 MB 260 ns; RMI 200k 3.05 MB 126 ns (LI 193)",
          "Fig 4 Log-normal: B-tree p128 12.46 MB 263 ns; RMI 200k 3.05 MB 146 ns (LI 193)",
          "random hash 100M keys in 100M slots: about 33% conflicts (LI 255)",
          "Fig 8 conflicts: Map 35.3% -> 7.9% (77.5%); Web 35.3% -> 24.7% (30.0%); Log-normal 35.4% -> 25.9% (26.7%) (LI 279)",
          "model hash 25-40 ns (LI 275)",
          "Bloom 1B records 1.76 GB; 0.01% FPR 2.23 GB (LI 289)",
          "phishing 1.7M URLs; Bloom 1% FPR 2.04 MB; GRU 0.0259 MB; tau for 0.5%, FNR 55%; total 1.31 MB, 36%; 0.1%: 3.06 -> 2.59 MB, 15% (LI 325-327)",
          "string keys: 1102 ns biased binary vs 658 ns quaternary (LI 251)",
          "average position error grows as O(sqrt N) (LI 549)"]:
    out("1 quoted", t)

# ---------------- Part 2 computed
out("2 example", f"true times {TRUE_TIME}")
for q in TRUE_TIME:
    out("2 example", f"{q}: best {min(TRUE_TIME[q], key=TRUE_TIME[q].get)}; regret per hint set " +
        ", ".join(f"{h}:{regret(q, h):.1f}s" for h in HINT_SETS))
out("2 example", f"Qb H1 vs H0: {TRUE_TIME['Qb']['H0']/TRUE_TIME['Qb']['H1']:.0f}x faster; Qa H1 vs H0: {TRUE_TIME['Qa']['H1']/TRUE_TIME['Qa']['H0']:.1f}x slower")
out("2 example", f"paper regret (squared) Qb choosing H0: {(TRUE_TIME['Qb']['H0']-TRUE_TIME['Qb']['H1'])**2:.0f} s^2")
for th, pr in PRED_QB.items():
    out("2 thompson", f"{th} predicts {pr} -> picks {min(pr, key=pr.get)}")
mean_pred = {h: (PRED_QB['theta1'][h] + PRED_QB['theta2'][h]) / 2 for h in HINT_SETS}
out("2 thompson", f"mean of the two models {mean_pred} -> picks {min(mean_pred, key=mean_pred.get)}")
out("2 action", f"k = 48 hint sets, n = 5 relations: O(k) = 48 choices vs k*2^n = {48*2**5} (BAO 75, 253)")
res = {p: simulate_all(p) for p in ("default", "greedy", "thompson")}
for p, runs in res.items():
    fin = sorted(r[-1] for r in runs)
    stuck = sum(1 for r in runs if r[-1] - r[-101] > 150) / len(runs)
    out("2 toy", f"{p}: mean cumulative regret after {TOY_ROUNDS} runs {sum(fin)/len(fin):.0f} s, "
                 f"95th percentile {fin[int(.95*len(fin))]:.0f} s, share still losing >1.5 s/run in last 100 runs {stuck:.1%}")
out("2 toy", f"toy means {TOY_MEANS}, noise sd of log time {TOY_NOISE}, {TOY_SEEDS} seeds")
out("2 results", f"N1-16 cost $4.60 -> $2.20: {1-2.20/4.60:.0%} lower (BAO 259)")
out("2 results", f"Q-error example: predict 30 s, true 10 s -> {max(30/10, 10/30)-1:.1f}")

for t in ["16b 3x faster without loop joins; 24b almost 50x slower (BAO 33)",
          "earlier RL optimizers need days of training; 100x tail regressions (BAO 19, 27)",
          "Bao: about 1 hour of training (BAO 29)",
          "48 hint sets over {hash, merge, loop} x {sequential, index, index only}; k = 2000, n = 100 (BAO 253)",
          "workloads: IMDb 7.2 GB 5000 queries; Stack 100 GB 5000; Corp 1 TB 2000 (BAO 201)",
          "N1-16: $4.60 -> $2.20, over six hours -> just over three hours (BAO 259)",
          "vs commercial system: about 20% reduction on N1-16 (BAO 267)",
          "N1-8 99th percentile: 130 s -> under 20 s (BAO 273)",
          "match PostgreSQL within 1 hour, beat within 2 hours; commercial: 90 min, 3 hours (BAO 275)",
          "Q-error = max(x/y, y/x) - 1; peak misprediction 300% (BAO 282, 299)",
          "random forest and linear regression fail to match PostgreSQL (BAO 307)",
          "best single hint set (disable loop joins) is worse than PostgreSQL (BAO 311)",
          "bad hint set CJ (100x worse) chosen once, 1/49 (BAO 323)",
          "planning time max: PostgreSQL 140 ms, commercial 165 ms, Bao 210 ms (BAO 337-341)",
          "convergence: Neo 24 hours, Bao 1 hour (BAO 329)",
          "113 JOB queries: 3 regressions under 3 s, 10 gains over 20 s (BAO 365)",
          "tail regret: PostgreSQL over 720 CPU s, Bao no more than 30 (BAO 361)"]:
    out("2 quoted", t)

# ---------------- Part 3 computed
rows, EX, VES = ex_ves()
for i, r in enumerate(rows, 1):
    out("3 example", f"Q{i}: gold {r['gold']} pred {r['pred']} hit {r['hit']} R {r['R']:.2f}")
out("3 example", f"EX = {EX:.3f}, VES = {VES:.3f}")
out("3 example", f"Q4 R = sqrt(0.90/3.60) = {math.sqrt(0.90/3.60):.2f}; a predicted query twice as fast: sqrt(2) = {math.sqrt(2):.3f}")
out("3 example", f"SQLite AVG over text 'US$...' returns {make_db().execute(TASKS[1][2]).fetchone()[0]}")
for t in ["12,751 pairs, 95 databases, 33.4 GB, 37 domains (BIRD 17)",
          "69 train, 11 dev, 15 test databases; Kaggle 32%, CTU Prague 48%, built 20% (BIRD 91)",
          "GPT-4 54.89% EX test vs human 92.96% (BIRD 17, 169)",
          "Spider top EX rose from 53.5% to 85.3% in three years (BIRD 21, 59)",
          "Table 1 rows/DB: WikiSQL 17, Spider 2K, KaggleDBQA 280K, BIRD 549K; tables/DB 1, 5.1, 2.3, 7.3 (BIRD 115)",
          "value illustration needed by 70.1% of questions (BIRD 113)",
          "Table 2 test EX w/o -> w/ knowledge: T5-3B 11.17 -> 24.05; ChatGPT 26.77 -> 39.30; Claude-2 34.60 -> 49.02; GPT-4 34.88 -> 54.89; GPT-4+DIN-SQL 55.90; human 72.37 -> 92.96 (BIRD 169)",
          "Table 3 test VES with knowledge: GPT-4 60.77; human 90.27 (BIRD 177)",
          "error types ChatGPT: schema linking 41.6%, database content 40.8%, evidence 17.6% (BIRD 213)",
          "two-stage optimisation saves 77.75% time on 10 examples; indexes 87.3% (BIRD 193, 195)",
          "each SQL run 100 times; outliers beyond 3 std dropped (BIRD 163, 663-669)",
          "difficulty simple 30%, moderate 60%, challenging 10% (BIRD 475)",
          "ChatGPT EX dev by level w/o KG: 31.08, 13.29, 12.08 (BIRD 487)",
          "Fig 1 coach query: 22.4 s vs 4.0 s (BIRD 51-53)"]:
    out("3 quoted", t)
out("3 computed", f"Fig 1 coach query ratio 22.4/4.0 = {22.4/4.0:.1f}x; R for the slow query = sqrt(4.0/22.4) = {math.sqrt(4.0/22.4):.2f}")
out("3 computed", f"GPT-4 gain from evidence (test): {54.89-34.88:.2f} points; gap to human {92.96-54.89:.2f} points")

# ---------------- Part 4 quoted
for t in ["five strategies: DB-first, LLM-first, middle layer, pipe-connected, platform-based (SURVEY 81, 93)",
          "Table 3 ratings (SURVEY 179)"]:
    out("4 quoted", t)

# ---------------- Check questions and quiz
k = 41; x = ex[route(k)]; p = predict(k, x['a'], x['b'])
out("Q2", f"key 41: stage-1 p_hat={predict(k):.2f}, 2*p_hat/12={2*predict(k)/12:.3f}, expert {route(k)}, "
          f"expert p_hat={p:.2f}, range [{p+x['emin']:.2f}, {p+x['emax']:.2f}] -> positions {math.ceil(p+x['emin'])}..{math.floor(p+x['emax'])}, true {KEYS.index(41)}")
k = 43; lo, hi = window(k, A_HAND, B_HAND, emin, emax)
out("Quiz 2", f"key 43: p_hat={predict(k):.2f}, range [{predict(k)+emin:.2f}, {predict(k)+emax:.2f}] -> positions {lo}..{hi}, true {KEYS.index(43)}")
sampled = {"H0": 2.5, "H1": 1.8, "H2": 2.4}
pick = min(sampled, key=sampled.get)
out("Quiz 5", f"sampled model on Qa {sampled} -> picks {pick}, regret {regret('Qa', pick):.1f} s")
hits = [1, 1, 0, 1, 0]; times = [(1.0, 1.0), (2.0, 0.5), None, (4.0, 16.0), None]
Rs = [math.sqrt(g/p) if h else 0.0 for h, t in zip(hits, times) for g, p in ([t] if t else [(1, 1)])]
out("Quiz 6", f"hits {hits}, R {[round(r, 2) for r in Rs]}, EX {sum(hits)/5:.2f}, VES {sum(h*r for h, r in zip(hits, Rs))/5:.2f}")
out("Q4", f"Q-error: predict 8 s, true 2 s -> {max(8/2, 2/8)-1:.1f}; predict 2 s, true 8 s -> {max(2/8, 8/2)-1:.1f}; common definition without -1: {max(2/8, 8/2):.1f}")
for p in ("default", "greedy", "thompson"):
    runs = [simulate_running(p, s) for s in range(TOY_SEEDS)]
    fin = sorted(r[-1] for r in runs)
    first = sum(r[5] for r in runs) / len(runs)
    stuck = sum(1 for r in runs if r[-1] - r[-101] > 150) / len(runs)
    out("2 running-sim", f"{p}: mean cumulative regret after {TOY_ROUNDS} runs {sum(fin)/len(fin):.0f} s, "
                         f"still losing >1.5 s/run at the end {stuck:.1%}")
con = make_db()
fixed = [1 if i != 2 else int(run(con, TASKS[2][1]) == run(con, TASKS[2][2])) for i in range(4)]
fixed[1] = 1   # Q2 repaired to the gold SQL, same run time
Rf = [1.0, 1.0, 0.0, math.sqrt(0.90 / 3.60)]
out("Q5", f"Q2 repaired: hits {fixed}, EX {sum(fixed)/4:.3f}, VES {sum(h*r for h, r in zip(fixed, Rf))/4:.3f}")
out("Q5", f"Q4 predicted in 0.45 s instead of 3.60 s: R = sqrt(0.90/0.45) = {math.sqrt(0.90/0.45):.3f}")
out("1 results", f"Map RMI 10k experts 0.15 MB vs 13.11 MB: {13.11/0.15:.0f}x smaller, 98 ns (LI 193)")
out("1 hash", f"expected keys in a taken slot, 12 keys, 12 slots: {N*(1-(1-(1-1/N)**N)):.1f}")
gains = {"T5-3B": 24.05-11.17, "ChatGPT": 39.30-26.77, "Claude-2": 49.02-34.60, "GPT-4": 54.89-34.88}
out("3 results", "evidence gains (test EX, points): " + ", ".join(f"{m} {g:.2f}" for m, g in gains.items()))
out("3 quoted", "Spider vs BIRD dev EX, same prompts: ChatGPT 72.1 vs 37.2; DIN-SQL 82.8 vs 50.7 (BIRD Figure 6, image p8_1, line 183-185)")
out("2 quoted", "Neo overtakes PostgreSQL after 24 h and Bao after 65 h on a stable workload (BAO 351)")

# ---------------- Check Q6: one wrong prediction per BIRD error group
con = make_db()
q6_cases = [
    ("a", "SELECT COUNT(*) FROM employee e JOIN position p ON e.positionID = p.positionID WHERE p.positiontitle = 'Manager'",
     "SELECT COUNT(*) FROM employee WHERE positiontitle = 'Manager'"),
    ("b", "SELECT last_name FROM employee WHERE performance = 'Poor'",
     "SELECT last_name FROM employee WHERE salary = 'Poor'"),
    ("c", TASKS[2][1], TASKS[2][2]),
]
for case, gold_sql, predicted_sql in q6_cases:
    gold_result = sorted(run(con, gold_sql))
    try:
        predicted_result = sorted(run(con, predicted_sql))
    except sqlite3.OperationalError as error:
        predicted_result = f"error: {error}"
    out("Q6", f"({case}) gold {gold_result}; predicted {predicted_result}")

# ---------------- Part 2: hint-set combinations and the EXPLAIN ANALYZE figure
out("2 action", f"non-empty join subsets x non-empty scan subsets = {(2**3 - 1) * (2**3 - 1)}; paper uses 48 (BAO 253)")
plan_dir = Path(__file__).resolve().parents[2] / "lab-work-work" / "prototype" / "data" / "plans"
for hint_set in ("H0", "H1"):
    explain = json.loads((plan_dir / f"q1_{hint_set}.json").read_text(encoding="utf-8"))
    node = explain["Plan"]
    while node["Node Type"] not in ("Nested Loop", "Hash Join", "Merge Join"):
        node = node["Plans"][0]
    actual = node["Actual Rows"] * node["Actual Loops"]
    out("2 explain", f"q1 {hint_set}: top join {node['Node Type']}, estimated {node['Plan Rows']}, actual {actual}, "
                     f"ratio {actual / node['Plan Rows']:.0f}; execution {explain['Execution Time']:.0f} ms (read from the lab plan files)")

# ---------------- Part 3: range of evidence gains in Table 2 (test set)
table2_test_gains = {"T5-Base": 5.83, "T5-Large": 10.56, "T5-3B": 12.88, "Palm-2": 8.33, "Codex": 11.61,
                     "ChatGPT": 12.53, "ChatGPT + COT": 11.24, "Claude-2": 14.42, "GPT-4": 20.01}   # BIRD 169
out("3 results", f"evidence gains on the test set across the models of Table 2: min {min(table2_test_gains.values())} "
                 f"({min(table2_test_gains, key=table2_test_gains.get)}), max {max(table2_test_gains.values())} "
                 f"({max(table2_test_gains, key=table2_test_gains.get)}) (BIRD 169)")
out("3 quoted", "DIN-SQL: reasoning prompt with value sampling, few-shot demonstrations and self-correction (BIRD 175)")
out("3 quoted", "content errors: wrong structure recall (rtype not in satscores), fake schema items, values predicted incorrectly (BIRD 213)")

# ---------------- Part 0: overview sources (AI4DB = Li, Zhou, Cao 2021; LLMxDATA = Zhou et al. 2025)
for t in ["five AI4DB groups: configuration, optimization, design, monitoring, security (AI4DB 9, 43-49, 79-121)",
          "configuration: knob tuning, index advisor, view advisor, SQL rewriter, partition (AI4DB 79-89)",
          "optimization: cardinality/cost estimation, join order, end-to-end optimizer (AI4DB 91-97)",
          "design: learned indexes (cites Kraska et al.), learned data structures, transaction management (AI4DB 99-105)",
          "monitoring: health, activity, performance prediction (AI4DB 107-113); security: sensitive data, access control, SQL injection (AI4DB 115-121)",
          "hundreds of knobs (memory allocation, I/O control, logging); millions of cloud database instances (AI4DB 81)",
          "empirical techniques cannot meet the high-performance requirement ... especially on the cloud (AI4DB 35)",
          "explore larger design space than humans (AI4DB 77)",
          "open problems: model validation (163), training data (167), adaptability (169) (AI4DB)",
          "DB4AI is the reverse direction (AI4DB 9, 125-153)"]:
    out("0 quoted", t)
for t in ["LLM4DATA groups: data manipulation, data analysis, system optimization (LLMxDATA 7, 33-39, 87-119)",
          "data manipulation prepares data for downstream non-LLM tasks (LLMxDATA 921)",
          "NL2SQL is the relational natural-language interface task (LLMxDATA 1023)",
          "system optimization: configuration tuning, query optimization, anomaly diagnosis (LLMxDATA 1137)",
          "LLMSteer: LLM embeddings train a hint classifier; LLMOpt: fine-tuned hint generator and selector (LLMxDATA 1199)",
          "LLM-based query optimizers need minutes per query vs milliseconds (LLMxDATA 1261)",
          "arXiv preprint (PDF metadata creator 'arXiv GenPDF')"]:
    out("0 quoted", t)

# ---------------- Part 4: survey of Yan et al.
for t in ["three dimensions: purpose, system layer or endpoint, degree of coupling (SURVEY 91)",
          "categories are non-orthogonal; DB-first operators plus Flink pipes as hybrid (SURVEY 95)",
          "LLM-as-optimizer: rewriting, join order, plan selection; LLM-PM suggests hints such as join strategies (SURVEY 109)",
          "LLM-as-executor: UDF or native operator; FlockMTL in DuckDB (SURVEY 111)",
          "middle-layer tools turn user intent into SQL and return results (SURVEY 127)",
          "choice factors: real-time -> DB-first, pipe-connected or platform-based; multi-modal -> DB-first; "
          "LLM functionality -> LLM-first; cloud-native -> platform-based; hybrids (SURVEY 151-161)",
          "Table 3: DB-first strong on coupling, real-time, security, weak on extensibility; extensibility strong for the other four (SURVEY 179)"]:
    out("4 quoted", t)
