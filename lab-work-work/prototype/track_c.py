"""Track C prototype: text-to-SQL on BIRD (Li et al., 2023).

Runs C1 (EX and VES of the lecture questions), the full evaluation of ChatGPT predictions on three
BIRD dev databases, the choice of the lab sample with its acceptance share over seeds, the checks of
the annotation errors and format-only misses of the sample, and writes the C2 candidates and the
sample file. execution_accuracy and valid_efficiency_score are the references of the student stubs.
The data is the BIRD dev release dev_20240627. The sample comes only from questions that this release
left unchanged from the release of May 2023, on which the published ChatGPT predictions were made.
Entry point: main().
"""
import io
import json
import math
import random
import sqlite3
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "main-content-work" / "checks"))
import examples  # noqa: E402

DOWNLOADS = HERE.parent / "downloads"
BIRD = DOWNLOADS / "bird"               # official dev.zip, release dev_20240627
BIRD_2023 = DOWNLOADS / "bird-2023"     # dev.zip of the Internet Archive capture of 2023-05-18
COMPARED_FIELDS = ["question", "evidence", "SQL", "difficulty"]
DATABASES = ["california_schools", "superhero", "student_club"]
SEPARATOR = "\t----- bird -----\t"
SEEDS_CHECKED = 2000            # seeds 0 to 1999 for the acceptance share of the sample rule
TIME_LIMIT_SECONDS = 30
PROGRESS_STEPS = 10000          # SQLite virtual-machine steps between two time checks
DIFFICULTIES = ["simple", "moderate", "challenging"]
LAB_DATABASE = "student_club"
SAMPLE_QUOTA = {"simple": 10, "moderate": 7, "challenging": 3}
MAX_SAMPLE_SECONDS = 10
MIN_FAILED_WITH_EVIDENCE = 6

output_lines = []


def say(task_id, label, value):
    line = f"{task_id} {label}: {value}"
    print(line)
    output_lines.append(line)


def main():
    start = time.perf_counter()

    # C1: the four lecture questions, with the reference functions and the times of lecture table F17
    lecture_connection = examples.make_db()
    lecture_gold = [examples.run(lecture_connection, gold) for _, gold, _, _, _ in examples.TASKS]
    lecture_predicted = [examples.run(lecture_connection, predicted) for _, _, predicted, _, _ in examples.TASKS]
    lecture_ex = execution_accuracy(lecture_gold, lecture_predicted)
    lecture_ves = valid_efficiency_score(lecture_gold, lecture_predicted,
                                         [task[3] for task in examples.TASKS], [task[4] for task in examples.TASKS])
    _, check_ex, check_ves = examples.ex_ves()
    assert abs(lecture_ex - check_ex) < 1e-12 and abs(lecture_ves - check_ves) < 1e-12
    say("C1", "EX of the four lecture questions", f"{lecture_ex:.4f}")
    say("C1", "VES of the four lecture questions", f"{lecture_ves:.4f}")

    # data: questions, predictions, databases
    questions = json.loads((BIRD / "dev_20240627" / "dev.json").read_text(encoding="utf-8"))
    with zipfile.ZipFile(BIRD_2023 / "dev.zip") as archive:
        questions_2023 = json.loads(archive.read("dev/dev.json").decode("utf-8"))   # same order, no ids
        databases_2023 = io.BytesIO(archive.read("dev/dev_databases.zip"))
    predictions_plain = load_predictions(DOWNLOADS / "bird-preds" / "turbo_output" / "predict_dev.json", questions)
    predictions_evidence = load_predictions(DOWNLOADS / "bird-preds" / "turbo_output_kg" / "predict_dev.json", questions)
    extract_databases(BIRD / "dev_20240627" / "dev_databases.zip", BIRD / "dev_databases", DATABASES)
    extract_databases(databases_2023, BIRD_2023 / "dev_databases", [LAB_DATABASE])

    # full evaluation of every question of the three databases
    results = {}   # key: question index -> dict of gold, plain, evidence outcomes
    for database in DATABASES:
        database_path = BIRD / "dev_databases" / database / f"{database}.sqlite"
        connection = sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)
        deadline = [0.0]
        connection.set_progress_handler(lambda: int(time.perf_counter() > deadline[0]), PROGRESS_STEPS)
        database_start = time.perf_counter()
        for index, question in enumerate(questions):
            if question["db_id"] != database:
                continue
            outcomes = {}
            for name, sql in [("gold", question["SQL"]),
                              ("plain", predictions_plain[index]),
                              ("evidence", predictions_evidence[index])]:
                deadline[0] = time.perf_counter() + TIME_LIMIT_SECONDS
                outcomes[name] = run_query(connection, sql)
            results[index] = outcomes
        connection.close()
        indices = [index for index in results if questions[index]["db_id"] == database]
        report_scores("C3", database, questions, results, indices)
        say("C3", f"{database} wall time in s", f"{time.perf_counter() - database_start:.1f}")
    report_scores("C3", "all three databases", questions, results, list(results))
    say("C3", "total wall time of the full evaluation in s", f"{time.perf_counter() - start:.1f}")

    # questions of the lab database that the 2024 release left unchanged from the 2023 release
    database_path = BIRD_2023 / "dev_databases" / LAB_DATABASE / f"{LAB_DATABASE}.sqlite"
    connection = sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)
    unchanged = []
    predictions_differ = 0   # unchanged questions whose predictions give another result on the 2023 database
    for index in results:
        question, question_2023 = questions[index], questions_2023[index]
        if question["db_id"] != LAB_DATABASE or results[index]["gold"][0] != "ok":
            continue
        if any(question[field].strip() != question_2023[field].strip() for field in COMPARED_FIELDS):
            continue
        if run_query(connection, question_2023["SQL"]) != results[index]["gold"]:
            continue
        unchanged.append(index)
        predictions_differ += (run_query(connection, predictions_plain[index]) != results[index]["plain"]
                               or run_query(connection, predictions_evidence[index]) != results[index]["evidence"])
    connection.close()
    say("C1", "unchanged questions of the lab database", f"{len(unchanged)} of "
        f"{sum(questions[index]['db_id'] == LAB_DATABASE for index in results)}; " + ", ".join(
            f"{difficulty} {sum(questions[index]['difficulty'] == difficulty for index in unchanged)}"
            for difficulty in DIFFICULTIES))
    say("C1", "unchanged questions whose predictions give another result on the 2023 database", predictions_differ)
    report_scores("C3", "93 unchanged questions", questions, results, unchanged)

    # sample of 20 unchanged questions of the lab database
    sample_seed, sample = choose_sample(questions, results, unchanged)
    say("C1", "sample rule", f"{LAB_DATABASE}, unchanged questions only (question, evidence, gold SQL, difficulty "
        f"and gold result equal in the releases of 2023 and 2024), seed {sample_seed}, quota {SAMPLE_QUOTA} per "
        "difficulty from random.Random(seed).sample, smallest seed from 0 with at least 3 more hits with evidence, "
        "2 fixed and 6 failed with evidence")
    say("C1", "sample question ids", [questions[index]["question_id"] for index in sample])
    report_scores("C1-C3", "sample", questions, results, sample)
    accepted = sum(meets_sample_rule(results, sample_with_seed(questions, unchanged, seed))
                   for seed in range(SEEDS_CHECKED))
    say("C3", f"seeds 0 to {SEEDS_CHECKED - 1} whose sample meets the sample rule",
        f"{accepted} ({accepted / SEEDS_CHECKED:.1%})")

    hits_plain = {index: is_hit(results[index], "plain") for index in sample}
    hits_evidence = {index: is_hit(results[index], "evidence") for index in sample}
    fixed = [index for index in sample if not hits_plain[index] and hits_evidence[index]]
    broken = [index for index in sample if hits_plain[index] and not hits_evidence[index]]
    still_wrong = [index for index in sample if not hits_plain[index] and not hits_evidence[index]]
    say("C3", "fixed by evidence (question ids)", [questions[index]["question_id"] for index in fixed])
    say("C3", "broken by evidence (question ids)", [questions[index]["question_id"] for index in broken])
    say("C3", "still wrong with evidence (question ids)", [questions[index]["question_id"] for index in still_wrong])
    failed_with_evidence = broken + still_wrong
    failed_with_evidence.sort(key=sample.index)
    say("C2", "failed predictions with evidence in the sample", len(failed_with_evidence))

    # annotation errors and format-only misses among the failures with evidence
    database_path = BIRD / "dev_databases" / LAB_DATABASE / f"{LAB_DATABASE}.sqlite"
    connection = sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)
    by_id = {questions[index]["question_id"]: index for index in sample}
    gold_of = {question_id: results[index]["gold"] for question_id, index in by_id.items()}
    say("C3", "1350 stored expense_date of 'Post Cards, Posters'", run_query(
        connection, "SELECT DISTINCT expense_date FROM expense WHERE expense_description = 'Post Cards, Posters'"))
    fixed_1350 = predictions_evidence[by_id[1350]].replace("'2019-8-20'", "'2019-08-20'")
    say("C3", "1350 prediction with evidence, date in the stored format",
        f"{run_query(connection, fixed_1350)}; equals gold {run_query(connection, fixed_1350) == gold_of[1350]}")
    say("C3", "1391 rows of major named Finance, Physics", run_query(
        connection, "SELECT major_name, COUNT(*) FROM major WHERE major_name IN ('Finance', 'Physics') GROUP BY major_name"))
    say("C3", "1391 members with major Finance or Physics", run_query(
        connection, "SELECT major_name, COUNT(*) FROM member JOIN major ON member.link_to_major = major.major_id "
                    "WHERE major_name IN ('Finance', 'Physics') GROUP BY major_name"))
    for question_id, name, label in [(1449, "evidence", "with"), (1457, "evidence", "with"),
                                     (1457, "plain", "without")]:
        predicted = results[by_id[question_id]][name]
        split = {tuple(row[0].split(" ", 1)) + row[1:] for row in predicted[1]}
        say("C3", f"{question_id} prediction {label} evidence, full name split into first and last name, "
            "equals gold", ("ok", split) == gold_of[question_id])
    say("C3", "1453 AVG(cost) over all expenses, over parking expenses", (
        run_query(connection, "SELECT AVG(cost) FROM expense"),
        run_query(connection, "SELECT AVG(T3.cost) FROM budget AS T2 INNER JOIN expense AS T3 "
                              "ON T2.budget_id = T3.link_to_budget WHERE T2.category = 'Parking'")))
    say("C3", "1453 parking expenses: count, min cost, max cost", run_query(
        connection, "SELECT COUNT(*), MIN(T3.cost), MAX(T3.cost) FROM budget AS T2 INNER JOIN expense AS T3 "
                    "ON T2.budget_id = T3.link_to_budget WHERE T2.category = 'Parking'"))
    say("C3", "1453 query that follows the evidence (parking average)", run_query(
        connection, questions[by_id[1453]]["SQL"].replace(
            "(SELECT AVG(cost) FROM expense)",
            "(SELECT AVG(T3.cost) FROM budget AS T2 INNER JOIN expense AS T3 ON T2.budget_id = T3.link_to_budget "
            "WHERE T2.category = 'Parking')")))
    fixed_1464 = predictions_evidence[by_id[1464]].replace("'9/9/2019'", "'2019-09-09'")
    outcome_1464 = run_query(connection, fixed_1464)
    say("C3", "1464 prediction with evidence, date in the stored format",
        f"{outcome_1464}; equals gold {outcome_1464 == gold_of[1464]}")
    split_1464 = {tuple(row[0].split(" ", 1)) + row[1:] for row in outcome_1464[1]}
    say("C3", "1464 same, full name split into first and last name, equals gold", ("ok", split_1464) == gold_of[1464])
    connection.close()

    # timing of the sample alone, median of 5 runs
    sample_times = []
    for _ in range(5):
        sample_start = time.perf_counter()
        evaluate_sample(questions, predictions_plain, predictions_evidence, sample)
        sample_times.append(time.perf_counter() - sample_start)
    say("C1", "sample run time in s (median of 5)", f"{sorted(sample_times)[2]:.2f}")
    assert sorted(sample_times)[2] < MAX_SAMPLE_SECONDS

    # C2 candidates and the sample file
    write_candidates(questions, results, predictions_evidence, failed_with_evidence)
    sample_records = []
    for index in sample:
        question = questions[index]
        sample_records.append({"question_id": question["question_id"], "db_id": question["db_id"],
                               "difficulty": question["difficulty"], "question": question["question"],
                               "evidence": question["evidence"], "gold_sql": question["SQL"],
                               "predicted_sql_without_evidence": predictions_plain[index],
                               "predicted_sql_with_evidence": predictions_evidence[index]})
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data" / "bird_sample.json").write_text(json.dumps(sample_records, indent=2, ensure_ascii=False) + "\n",
                                                    encoding="utf-8")
    (HERE / "track_c-output.txt").write_text("\n".join(output_lines) + "\n", encoding="utf-8")


def execution_accuracy(gold_results, predicted_results):
    """Share of questions whose predicted result set equals the gold result set; None is wrong."""
    hits = [predicted is not None and predicted == gold for gold, predicted in zip(gold_results, predicted_results)]
    return sum(hits) / len(hits)


def valid_efficiency_score(gold_results, predicted_results, gold_times, predicted_times):
    """Mean over the questions of sqrt(gold time / predicted time) for a hit, 0 for a miss."""
    scores = [math.sqrt(gold_time / predicted_time) if predicted is not None and predicted == gold else 0.0
              for gold, predicted, gold_time, predicted_time
              in zip(gold_results, predicted_results, gold_times, predicted_times)]
    return sum(scores) / len(scores)


def load_predictions(path, questions):
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert len(raw) == len(questions)
    predictions = []
    for index, question in enumerate(questions):
        value = raw[str(index)]
        if value == 0:   # the published file holds 0 where the model gave no prediction
            predictions.append("")
            continue
        sql, database = value.split(SEPARATOR)
        assert database == question["db_id"], (path, index)
        predictions.append(sql)
    return predictions


def extract_databases(archive_source, target, databases):
    with zipfile.ZipFile(archive_source) as archive:
        for member in archive.namelist():
            parts = member.split("/")
            if len(parts) < 3 or parts[0] != "dev_databases" or parts[1] not in databases or not parts[-1]:
                continue
            destination = target.joinpath(*parts[1:])
            if destination.exists():
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.read(member))


def run_query(connection, sql):
    """Return (status, rows or message); status is ok, error or timeout. Rows are a set."""
    if not sql.strip():
        return "error", "no prediction"
    try:
        return "ok", set(connection.execute(sql).fetchall())
    except sqlite3.OperationalError as error:
        if "interrupted" in str(error):
            return "timeout", "interrupted after the time limit"
        return "error", str(error)
    except (sqlite3.Error, ValueError) as error:
        return "error", str(error)


def is_hit(outcomes, name):
    gold, predicted = outcomes["gold"], outcomes[name]
    return gold[0] == "ok" and predicted[0] == "ok" and gold[1] == predicted[1]


def report_scores(task_id, scope, questions, results, indices):
    for name, label in [("plain", "without evidence"), ("evidence", "with evidence")]:
        hits = sum(is_hit(results[index], name) for index in indices)
        failures = [results[index][name][0] for index in indices]
        say(task_id, f"{scope} EX {label}", f"{hits / len(indices):.4f} ({hits}/{len(indices)}), "
            f"errors {failures.count('error')}, timeouts {failures.count('timeout')}")
        for difficulty in DIFFICULTIES:
            in_difficulty = [index for index in indices if questions[index]["difficulty"] == difficulty]
            if in_difficulty:
                hits = sum(is_hit(results[index], name) for index in in_difficulty)
                say(task_id, f"{scope} EX {label}, {difficulty}",
                    f"{hits / len(in_difficulty):.4f} ({hits}/{len(in_difficulty)})")
    gold_failures = [results[index]["gold"][0] for index in indices]
    say(task_id, f"{scope} gold queries that failed", len(gold_failures) - gold_failures.count("ok"))


def sample_with_seed(questions, pool, seed):
    rng = random.Random(seed)
    sample = []
    for difficulty in DIFFICULTIES:
        candidates = [index for index in pool if questions[index]["difficulty"] == difficulty]
        sample += rng.sample(candidates, SAMPLE_QUOTA[difficulty])
    return sorted(sample)


def choose_sample(questions, results, pool):
    for seed in range(10000):
        sample = sample_with_seed(questions, pool, seed)
        if meets_sample_rule(results, sample):
            return seed, sample
    raise RuntimeError("no seed meets the sample requirements")


def meets_sample_rule(results, sample):
    """At least 3 more hits with evidence, at least 2 fixed and at least 6 failed with evidence."""
    hits_plain = [is_hit(results[index], "plain") for index in sample]
    hits_evidence = [is_hit(results[index], "evidence") for index in sample]
    fixed = sum(1 for plain, evidence in zip(hits_plain, hits_evidence) if evidence and not plain)
    failed_with_evidence = len(sample) - sum(hits_evidence)
    return (sum(hits_evidence) - sum(hits_plain) >= 3 and fixed >= 2
            and failed_with_evidence >= MIN_FAILED_WITH_EVIDENCE)


def evaluate_sample(questions, predictions_plain, predictions_evidence, sample):
    database_path = BIRD / "dev_databases" / LAB_DATABASE / f"{LAB_DATABASE}.sqlite"
    connection = sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)
    deadline = [time.perf_counter() + MAX_SAMPLE_SECONDS]
    connection.set_progress_handler(lambda: int(time.perf_counter() > deadline[0]), PROGRESS_STEPS)
    hits = []
    for index in sample:
        gold = run_query(connection, questions[index]["SQL"])
        hits.append((gold == run_query(connection, predictions_plain[index]),
                     gold == run_query(connection, predictions_evidence[index])))
    connection.close()
    return hits


def format_rows(outcome):
    status, payload = outcome
    if status != "ok":
        return f"{status}: {payload}"
    rows = sorted(payload, key=repr)[:5]
    return f"{len(payload)} rows; first 5: {rows}"


def write_candidates(questions, results, predictions_evidence, failed_with_evidence):
    lines = ["# C2 candidates: failed predictions with evidence", "",
             f"Database {LAB_DATABASE}. {len(failed_with_evidence)} failed predictions of ChatGPT with evidence. "
             "Rows are sorted by their text; a result is compared as a set.", ""]
    for index in failed_with_evidence:
        question = questions[index]
        outcomes = results[index]
        lines += [f"## Question {question['question_id']} ({question['difficulty']})", "",
                  f"- Question: {question['question']}",
                  f"- Evidence: {question['evidence'] or '(none)'}", "",
                  "Gold SQL:", "", "```sql", question["SQL"], "```", "",
                  "Predicted SQL with evidence:", "", "```sql", predictions_evidence[index], "```", "",
                  f"- Gold result: {format_rows(outcomes['gold'])}",
                  f"- Predicted result: {format_rows(outcomes['evidence'])}", ""]
    (HERE / "c2_candidates.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
