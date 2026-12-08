# Lab design: learned and LLM-powered DBMS components

This document is the design of the lab of the team-taught week of COMP5330 Advanced Database Systems on learned and LLM-powered components of a database management system (DBMS). A later session builds the student package from it: the repository, the notebooks, the stub functions, the autograder and the answer sheet. Every expected answer in this document comes from the output file of a seeded prototype script in `lab-work-work/prototype/`. Section 7 names the output file of each value.

The lab follows the lecture backbone (`main-content.md`) and syllabus section 7.3: learning objectives mapped to the course learning objectives (CLOs), tasks of increasing difficulty, one open-ended extension, reproducible starter code and data, a solution key and a rubric.

## 1. Overview

Students do the lab on their own laptops and at their own pace. A walk-through video of about 60 minutes takes the place of a lab session. It shows the setup, the warm-up questions, the core path on demonstration inputs and the submission (section 9.2). Before the tracks, each student installs the environment with the setup instruction of section 3 and runs the setup check.

| Block | Bloom levels | Self-paced minutes | Core minutes | Video minutes | Tasks |
|---|---|---|---|---|---|
| Opening of the video | | | | 3 | Goals of the lab, task list, where to ask for help |
| Setup | | 10 | 10 | 6 | `SETUP.md`, setup check |
| Warm-up | Remember, understand | 10 | 10 | 3 | W1 to W6 |
| Track A, learned index | Apply, analyse, evaluate | 50 | 16 | 11 | A1 to A4 |
| Track B, hint steering | Apply, analyse, evaluate | 45 | 30 | 17 | B1 to B3 |
| Track C, text-to-SQL | Apply, analyse, evaluate | 40 | 25 | 12 | C1 to C3 |
| Closing task | Understand, analyse | 8 | 8 | 4 | D1 |
| Closing of the video | | | | 4 | Submission, public tests, solution key, feedback form |
| Extension | Create | the student's choice | 0 | 0 | X1, X2 or X3 |
| **Total** | | **163** | **99** | **60** | |

The self-paced minutes are estimates for a student who has watched the video segment of the task. They do not include the time of the video. The dry run (section 9.1) and the feedback form (section 9.3) measure them.

The **core path** is the set of tasks that the video demonstrates step by step on demonstration inputs, which are not the graded inputs of the answer sheet: the setup, W1 to W6 (the questions only, because each prediction comes before its measurement), A1, A2, B1, B3, C1, C3 and D1. The other tasks (A3, A4, B2 and C2) are marked "self-guided". The video introduces each self-guided task in at most two minutes without its results. The student does it alone with its instructions and its hint. A student with little time does the core path first. The self-guided tasks are worth 38 of the 100 points (section 8). Because every student does the warm-up and all three tracks, every part of the lecture has at least one task.

Every member presents a part of the video and answers the questions on the discussion board for that part (section 9.3). Each member leads the track of the lecture part that the member presented.

| Member | Lecture part | Segments of the walk-through video | Threads of the discussion board |
|---|---|---|---|
| A | Part 1, learned indexes | Opening, track A | Track A |
| B | Part 2, Bao | Track B | Track B, and setup failures of PostgreSQL |
| C | Part 3, text-to-SQL | Setup, track C | Track C, and the other setup failures |
| D | Parts 4 to 7 | Warm-up, D1, closing | Warm-up, D1 and the extension |

## 2. Learning objectives

Because no Edinburgh slides exist for this topic, the objectives map to the CLOs and to the units of the lecture backbone. The objectives are those of the lecture (unit 0.2), stated as what the student does in the lab.

| ID | After the lab, the student can... | CLO | Lecture units | Tasks |
|---|---|---|---|---|
| LO1 | compute the error bounds and the search window of a learned index and count the comparisons of the search inside the window | CLO2 | 1.2, 1.3 | W1, A1, A2 |
| LO2 | measure how the key distribution and the number of experts of a recursive model index (RMI) change the window size, and choose a model size | CLO1, CLO2 | 1.5 to 1.8 | W2, A3, A4, X1 |
| LO3 | read a PostgreSQL plan under different hint sets, explain a plan change with estimated and actual row counts, and compare bandit policies by their regret | CLO3 | 2.1 to 2.5b, 2.9; 2.6 to 2.8 in X2 | W3, W4, B1, B2, B3, X2 |
| LO4 | compute the execution accuracy (EX) and the valid efficiency score (VES) of LLM-generated SQL, sort failed predictions into the BIRD error types, and measure the effect of evidence | CLO6 | 3.1, 3.4 to 3.6 | W5, W6, C1, C2, C3, X3 |
| LO5 | place each component of the lab on the map of a DBMS (lecture Figure F1), answer the three guiding questions for it, and name the integration strategy of a system | CLO1, CLO6 | 0.3, 0.4, 4.2, 5.1 | D1 |

## 3. Environment and setup

### 3.1 Design of the environment

The environment must work on Windows, macOS and Linux with as few setup steps as possible. These choices follow from that requirement:

- **One tool installs everything.** The tool `uv` installs Python 3.12 and the locked packages in one command (`uv sync`). Because it ignores the Python that the laptop already has, a student with Python 3.13 or no Python at all gets the same environment. The pin matters because the PostgreSQL package of the lab does not install on Python 3.13 or newer (next item). Because every command runs through `uv run`, no student activates a virtual environment and no activation command differs between operating systems.
- **PostgreSQL comes as a Python package.** The package `pgserver` 0.1.4 contains the PostgreSQL 16.2 binaries and starts a private server in the lab folder. It needs no Docker, no administrator rights and no system service. Its wheels exist only for Python 3.9 to 3.12, on Windows x86-64, macOS (Intel and Apple Silicon) and Linux x86-64. On Python 3.13 or newer, `pip install` stops with "No matching distribution found for pgserver==0.1.4". The lab therefore pins Python 3.12. Laptops with Windows or Linux on an ARM processor are not supported.
- **Two fallbacks keep track B open.** On a laptop where the server of `pgserver` does not start, the student starts PostgreSQL 16 with Docker Compose. A student without Docker uses the recorded tables (`data/recorded_plans.csv`) and still finishes every task of track B. The tables contain the plans and run times that the team measured.
- **The text-to-SQL data is a file.** Track C uses one SQLite database of the BIRD development set, read through Python's built-in `sqlite3` module. Because the ChatGPT predictions are the files that the BIRD authors published, no student needs an API key.
- **The code has no operating-system paths.** Every path in the code is built with `pathlib`, relative to the lab folder. The lab has no shell scripts; every step is a Python command or a notebook.

Measured on the Windows test laptop (prototype folder `lab-work-work/downloads/pkgtest/`):

| Step | Result |
|---|---|
| `uv lock` | 129 packages resolved for all platforms in 2.5 s |
| `uv sync` | Python 3.12.10 environment installed in 21 s; 369 MB on disk |
| `uv run python check_setup.py` | PostgreSQL 16.2 started in about 11 s; all components pass |
| PostgreSQL data folder after the setup check | 38 MB |
| PostgreSQL data folder after the data of track B is loaded | 183 MB |

The setup has not yet been tested on macOS or Linux. The dry run of section 9 must include a Mac with Apple Silicon, a Linux laptop and a Mac with an Intel processor if a student of the class has one.

### 3.2 Setup instruction for students (`SETUP.md`)

The text of this section is the file `SETUP.md` of the student package. A student follows it by hand or gives it to a coding agent (section 3.3).

---

**Setup of the lab on learned and LLM-powered DBMS components**

Do this setup before you start the tracks of the lab. It takes about 10 minutes and needs about 1 GB of free disk space: the environment takes about 370 MB and the database of track B about 183 MB. The setup segment of the walk-through video shows each step.

**The lab needs Python 3.12.** Python 3.13 or newer does not work: the PostgreSQL package of the lab (`pgserver`) exists only for Python 3.9 to 3.12 and its installation fails on a newer Python. You do not need to install Python 3.12 yourself or remove the Python you have. The tool uv (step 2) downloads Python 3.12 into its own folder in your user profile and uses it for every command of the lab.

**Step 1. Get the lab folder.** The Canvas page of the lab links to the lab repository on GitHub. Download its ZIP file (button "Code" then "Download ZIP") and extract it, or clone the repository with git. Put the folder at a short path with no spaces and no accented characters, for example `C:\labs\comp5330-lab` on Windows or `~/labs/comp5330-lab` on macOS and Linux.

**Step 2. Install uv.** Open a terminal (on Windows: PowerShell) and run the command for your system.

On Windows:

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

On macOS or Linux:

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

If the command fails, install uv with the package manager of your system: `winget install --id=astral-sh.uv -e` on Windows or `brew install uv` on macOS.

Close the terminal and open a new one. Run `uv --version`. If the terminal prints a version number, uv is installed.

**Step 3. Install the lab environment.** In the terminal, go to the lab folder and install the environment:

```
cd <path of the lab folder>
uv sync
```

The command downloads Python 3.12 into the folder of uv in your user profile and installs the packages of the lab into the folder `.venv` inside the lab folder. Outside the lab folder, only three things change: uv keeps its cache and its Python in your user profile, and the PostgreSQL package writes a small lock file to the temporary runtime folder of your user.

**Step 4. Check the setup.** Run the setup check:

```
uv run python check_setup.py
```

The check takes about 15 seconds. It first prints your system and the path of the lab folder. A complete setup then prints `PASS` on every line and `READY` for every track:

```
PASS     python: 3.12
PASS     numpy: installed
PASS     pandas: installed
PASS     matplotlib: installed
PASS     jupyterlab: installed
PASS     student_club: 8 tables, read-only
PASS     recorded tables: data/recorded_plans.csv, 20 plans
PASS     postgres: PostgreSQL 16.2 started, enable_nestloop = off

READY     track A learned index
READY     track B hint steering
READY     track B live PostgreSQL
READY     track C text-to-SQL
```

If the line of `postgres` says `FALLBACK`, you can still do every task: the notebook of track B detects that no server runs and uses the recorded tables. If you have Docker, you can start PostgreSQL in Docker instead (step 6). If the line of `python` says `FALLBACK` or any line says `FAIL`, read the troubleshooting table at the end of this file.

**Step 5. Open the notebooks.** Start JupyterLab:

```
uv run jupyter lab
```

Your browser opens JupyterLab. Open `notebooks/00_warmup.ipynb`. To stop JupyterLab, press `Ctrl+C` in the terminal.

**Step 6 (only if the `postgres` line says `FALLBACK` and you have Docker).** Start Docker Desktop (Windows and macOS) or the Docker service (Linux). In the lab folder, run `docker compose up -d`. The notebooks then connect to the PostgreSQL in Docker on port 5432 by themselves. Stop it when you finish the lab with `docker compose down`.

**Without uv.** If you cannot install uv, install Python 3.12 from python.org (3.10 and 3.11 also work; 3.13 or newer fails). In the lab folder, create and activate a virtual environment with that Python then install the packages:

| System | Commands |
|---|---|
| Windows (PowerShell) | `py -3.12 -m venv .venv`, then `.venv\Scripts\Activate.ps1` |
| macOS or Linux | `python3.12 -m venv .venv`, then `source .venv/bin/activate` |

Then run `python -m pip install -r requirements.txt`, `python check_setup.py` and `jupyter lab` in the same terminal.

**Troubleshooting**

| Symptom | Cause | Fix |
|---|---|---|
| `uv: command not found` or "not recognized" | The terminal started before uv was installed | Open a new terminal. On Windows, sign out and in again if a new terminal does not help |
| The install command of uv fails | PowerShell blocks scripts, or a proxy blocks the download | Install uv with `winget install --id=astral-sh.uv -e` (Windows) or `brew install uv` (macOS) |
| `FALLBACK python` after `uv sync` | The check ran outside uv, with the Python of the laptop | Run the check with `uv run python check_setup.py` |
| `pip install` stops with "No matching distribution found for pgserver==0.1.4" | The Python of the environment is 3.13 or newer | Use uv (steps 2 and 3), or create the environment with Python 3.12 |
| `FAIL numpy`, `FAIL pandas`, `FAIL matplotlib` or `FAIL jupyterlab` | `uv sync` did not finish, for example because the connection dropped | Run `uv sync` again in the lab folder |
| `FAIL student_club` or `FAIL recorded tables` | Files of the `data` folder are missing | Download the lab folder again; do not move files out of `data` |
| `FALLBACK postgres`: "not installed" | The environment was not installed with `uv sync` or `requirements.txt` | Run `uv sync` again; otherwise use Docker (step 6) or the recorded tables |
| `FALLBACK postgres`: "could not start" | The server cannot start in the lab folder, for example because of a long path, spaces or accented characters | Move the lab folder to a short path (step 1), delete the folder `pgdata`, and run the check again |
| `docker compose up -d` fails with "Cannot connect to the Docker daemon" | Docker is not running | Start Docker Desktop or the Docker service, then run the command again |
| `docker compose up -d` fails with "port is already allocated" | Another PostgreSQL uses port 5432 | Stop the other server, or use the recorded tables |

---

### 3.3 Prompt for a coding agent

A student who uses a coding agent (for example Claude Code, Cursor or GitHub Copilot) gives it this prompt in the lab folder:

```
Set up this lab environment on my laptop. Follow SETUP.md exactly, step by step.
Rules:
- Do not change any file in lab/, notebooks/ or data/, and do not solve any task.
- Install only what SETUP.md names: uv, and the environment that `uv sync` creates.
- If a command fails, use the troubleshooting table at the end of SETUP.md.
- At the end, run `uv run python check_setup.py` and show me its full output.
- If any line still says FAIL, stop and tell me which line and what you tried.
```

Because the rule "do not solve any task" keeps the agent on the setup, the student does the tasks of the lab.

## 4. Tasks

The tasks are in the order of Bloom's taxonomy: the warm-up asks the student to remember and understand, and each track goes from apply to analyse to evaluate. Every task names its objective, its self-paced minutes, whether it is on the core path or self-guided, the instructions, what the student records on the answer sheet and a hint. The expected answers are in the solution key (section 7).

Each warm-up question asks for a prediction. Since a later task measures the predicted quantity, the student compares the prediction with the measurement.

### 4.1 Warm-up (10 minutes, core)

Before you run a notebook of a track, answer the Canvas quiz of the warm-up with one line per question. Part 2 of the walk-through video opens only after you submit the quiz (section 9.2). The quiz has one attempt. The points of W1 to W6 come from the quiz, not from the answer sheet. A prediction gets its point when it is stated, also when it is wrong, so looking ahead gains no points. The quiz also asks, without points, for your operating system, your processor and the `READY` and `FALLBACK` lines of your setup check.

| ID | Bloom | Objective | Question | Checked in |
|---|---|---|---|---|
| W1 | Remember | LO1 | A learned range index predicts the position of a key in a sorted array. Which function of the key does it learn, and how does the position follow from it? | A1 |
| W2 | Understand | LO2 | Predict: for 100,000 keys from a uniform, a log-normal and a clustered distribution, which distribution gives one straight line the smallest search window, and which the largest? | A3 |
| W3 | Understand | LO3 | The optimizer underestimates the rows of a join input by a factor of thousands and chooses a nested-loop join. Predict: does disabling nested-loop joins make the query faster or slower? | B2 |
| W4 | Understand | LO3 | Predict: on the run times that the team recorded for the four queries of track B, which policy has the lower regret after 500 queries, greedy choice or Thompson sampling? | B3 |
| W5 | Remember | LO4 | EX compares the results of the predicted and the gold query. Predict: is a prediction correct when it returns the right values but joins two columns into one? | C1 |
| W6 | Understand | LO4 | The paper reports that evidence raised the EX of every model on the BIRD test set, by 5.8 to 20 points, and the EX of ChatGPT by 12.5 points. Predict the EX of ChatGPT with and without evidence on the 20 questions of track C. | C3 |

### 4.2 Track A: learned index (50 minutes, core 16)

Notebook `A_learned_index.ipynb`, module `lab/learned_index.py`.

**A1. Search window on the lecture keys.** Bloom: apply. Objective: LO1. Minutes: 10. Core.

1. Take the twelve keys of the lecture (3, 5, 6, 8, 11, 12, 30, 34, 36, 41, 43, 46) at positions 0 to 11 and the model $\hat p = \text{key}/4$.
2. Implement `error_bounds(keys, slope, intercept)`. It returns the minimum and the maximum of the error $e = p - \hat p$ over the stored keys.
3. Implement `search_window(key, slope, intercept, error_min, error_max, n)`. It returns the first and the last position that the search must cover, clipped to 0 and $n$. If the key is absent, as in a range query, the search looks for its lower bound: the first position whose key is at least the search key. Position $n$, one past the last key, means that no stored key is at least the search key.
4. Run the notebook cell for key 34 and for key 20, which is not stored. It calls your two functions and the given `lower_bound(keys, key, low, high)`, a binary search for the first position from `low` to `high` whose key is at least `key`, or `high` if no position before `high` has such a key. It returns that position and the number of comparisons; it counts one comparison per halving step of the range. The search over the full array runs from 0 to $n$.

Record: the two error bounds; for key 34 and for key 20 the prediction, the window, the position found and the comparisons in the window and over the full array.
Hint: the window runs from $\lceil \hat p + e_{\min} \rceil$ to $\lfloor \hat p + e_{\max} \rfloor + 1$. The bounds hold for the stored keys only. For an absent key between the stored keys at positions $i$ and $i+1$, the window needs one more position because a monotonic line guarantees only that $\lfloor \hat p + e_{\max} \rfloor$ reaches position $i$ while the lower bound is $i+1$. Try key 13: where is its lower bound?

**A2. Least-squares line.** Bloom: apply. Objective: LO1. Minutes: 6. Core.

1. Implement `fit_line(keys, positions)`, the least-squares line through the points (key, position).
2. Compute its error bounds and the window of key 34.

Record: slope, intercept, the two error bounds, the width of the error range, the window of key 34.
Hint: the width of the error range of the hand line is 3.5 positions. Compare.

**A3. One line on three distributions.** Bloom: analyse. Objective: LO2. Minutes: 14. Self-guided.

1. Generate the three key sets with `make_datasets(seed=5330, n_keys=100_000)` (given): uniform, log-normal ($\mu = 0$, $\sigma = 2$, scaled to integers up to $10^9$, as in Kraska et al.) and clustered (10 clusters).
2. For each set, fit one least-squares line and compute the error bounds, the mean window width over all stored keys (the window of A1, including its last position) and the mean comparisons of the search in the window and of a binary search over all keys.

Record: a table with one row per distribution. Compare it with your prediction W2 and explain the order of the three rows with the shape of each cumulative distribution function (CDF).
Hint: plot the CDF of each set (cell given). Where the CDF bends, a line is far from it.

**A4. Number of experts of a two-stage RMI.** Bloom: evaluate. Objective: LO2. Minutes: 20. Self-guided.

1. Read the given `build_rmi(keys, expert_count)`. Stage 1 is the least-squares line over all $N$ keys (here $N = 100{,}000$). It sends key $x$ to expert $\lfloor M \hat p_1(x) / N \rfloor$, clipped to 0 and $M-1$, where $M$ is the number of experts. Each expert fits a least-squares line from its keys to their positions in the whole array and stores its own error bounds. An expert with one key predicts that key's position.
2. On the log-normal keys, run the given evaluation for $M$ = 1, 10, 100, 1,000 and 10,000 experts: mean and maximum window width, mean comparisons, model size in bytes (8 bytes per number: 2 for stage 1, 4 per expert), the number of empty experts and the keys in the largest expert.
3. Run the given B-tree baseline on the same keys: a B-tree with full pages of 128 keys. The cell prints the pages per level, the size of the inner levels at 16 bytes per entry (an 8-byte key and an 8-byte page pointer) and the mean comparisons of a lookup, counted as in A1.

Record: the table with the B-tree as its last row and a choice of $M$ for an index of 100,000 keys of 8 bytes each (800 KB of keys) together with two sentences that justify it against the B-tree.
Hint: look at the keys in the largest expert. Why does going from 10 to 100 experts change the window so little?

### 4.3 Track B: hint steering (45 minutes, core 30)

Notebook `B_hint_steering.ipynb`, modules `lab/hints.py`, `lab/bandit.py` and `lab/pg.py`. The function `pg.connect()` (given) starts the PostgreSQL server of `pgserver` or connects to PostgreSQL in Docker. When neither works, the first cell sets `USE_RECORDED = True` by itself and says so. Every task then reads the recorded data: the median times in `data/recorded_plans.csv` and one JSON plan per query and hint set in `data/plans/`.

The data is a generated sales schema with four tables: `customers` (50,000 rows), `products` (20,000), `orders` (300,000) and `order_items` (1,075,893). Five columns of `orders` (warehouse, country, carrier, zone, depot) all follow from the warehouse. The planner assumes that the five filters are independent and multiplies their selectivities and so underestimates the orders of one warehouse by a factor of thousands. The correlation is deliberate: it copies the pattern of the Join Order Benchmark queries 16b and 24b of lecture unit 2.1 at a size that fits a laptop, which makes the track a controlled experiment. The four queries are in `data/queries/`.

Because the data loader sets the statistics target of every filter and join column to 10,000 before `ANALYZE`, `ANALYZE` reads every row and every load of the data gives the same estimates and the same plans. A run time in this track is the `Execution Time` of `EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON)`: the server runs the query in full and counts the rows of each plan node but does not time each node, which leaves the time with no per-node timing overhead. Every session runs with `max_parallel_workers_per_gather = 0` and `jit = off`, which leaves a plan with no parallel workers and no compilation step.

A setting turned off does not forbid its operator: it adds a large penalty to the estimated cost, so the planner uses the operator only when no other plan exists (lecture unit 2.3).

| Hint set | Planner settings turned off |
|---|---|
| H0 | none (the default) |
| H1 | `enable_nestloop` |
| H2 | `enable_hashjoin` |
| H3 | `enable_mergejoin` |
| H4 | `enable_nestloop` and `enable_hashjoin`; the planner avoids nested-loop and hash joins, and every recorded plan of H4 uses merge joins |

**B1. One query under two hint sets.** Bloom: apply. Objective: LO3. Minutes: 15. Core.

1. Run the first cell. It starts PostgreSQL, generates the data and loads it (about 9 seconds).
2. Read the printed sample plan of q1 under H0 (handout page and the second cell). It shows the JSON tree with its two join nodes marked and the four fields that `parse_plan` reads.
3. Implement `parse_plan(plan)`. Its input is one plan of `EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON)` as a Python dict. It returns a dict with three keys: `join_operators` (the `Node Type` of every join node, "Nested Loop", "Hash Join" or "Merge Join", in depth-first order with a parent before its children and the children in the order of their `Plans` list), `top_join_estimated_rows` (the `Plan Rows` of the first join node) and `top_join_actual_rows` (its `Actual Rows` times its `Actual Loops`). A plan without a join node gives an empty list and `None` for both row counts.
4. Run the given `explain_analyze(connection, sql, hint_set)` on q1 under H0 and under H1. It turns off the settings of the hint set for the current transaction and runs the query once to warm the cache and five more times. It then applies your `parse_plan` to the plan of the last run and adds `median_seconds`, the median `Execution Time` of the five timed runs. With `USE_RECORDED = True`, the cell applies your `parse_plan` to `data/plans/q1_H0.json` and `q1_H1.json` (the plans of the last timed run of the recording) and reads the median times of the same recording from `data/recorded_plans.csv`.

Record: under each hint set, the join operators, the estimated and the actual rows of the top join and the median time; and the speed-up factor of H1, which is the time under H0 divided by the time under H1.
Hint: the JSON plan is a tree. The node `plan["Plan"]` is the root and the key `Plans` of a node contains its child nodes.

**B2. Four queries under five hint sets.** Bloom: analyse. Objective: LO3. Minutes: 15. Self-guided.

1. Run the cell that calls `explain_analyze` for each of the four queries under each of the five hint sets (about 40 seconds; with `USE_RECORDED = True` it reads the recorded data at once).
2. Find the query that H1 makes clearly faster and the query that H1 makes clearly slower. H1 makes a query faster by the factor (time under H0) / (time under H1) and slower by the factor (time under H1) / (time under H0). A change is clear when its factor is above 1.5.
3. Compare the estimated and the actual rows of the top join under H0 for these two queries.

Record: the table of median times (4 queries by 5 hint sets) and the fastest hint set of each query; the two queries with their factors and their join operators under H0 and H1; two sentences that explain each result with the row counts and the join operators. Compare with your prediction W3.
Hint: a nested loop runs its inner side once per row of its outer side. What happens when the planner expects 82 rows and hundreds of thousands arrive?

**B3. Bandit policies on the recorded table.** Bloom: evaluate. Objective: LO3. Minutes: 15. Core.

This task always uses the recorded table (`data/recorded_plans.csv`) and so every student gets the same numbers. Its median times are the true mean run times of the simulation. The first cell prints the table.

The given simulation keeps, for each query, a dict `observations` that maps each hint set name ("H0" to "H4") to the list of the logarithms of the run times observed so far. It runs each hint set of a query once before it calls your function and so every list has at least one value.

1. Implement `choose_greedy(observations, hint_sets)`: return the hint set with the lowest mean of its list. On a tie, return the first in the order of `hint_sets`.
2. Implement `choose_thompson(observations, hint_sets, noise, rng)`: for each hint set in the order of `hint_sets`, draw one value with `rng.gauss(mean, noise / sqrt(n))` and then return the hint set with the lowest draw. Here `mean` is the mean of its list, `n` its length and `rng` a `random.Random`. This is the rule of lecture unit 2.5a. Draw in the given order, so that your results match the solution key.
3. Run the given simulation: 500 queries drawn at random from q1 to q4, run times with noise on the log scale (standard deviation 0.4), 1,000 seeds. The regret of one query is its run time minus the run time of its fastest hint set. The simulation compares four policies: always H0, the best single hint set for all queries, greedy and Thompson sampling.

Record: the mean cumulative regret per policy after 500 queries and the 5th and 95th percentile; for greedy and Thompson sampling, the mean regret per query after 500 queries and the lock-in share per query. The lock-in share of a query is the share of seeds in which more than 90% of the policy's choices for that query in the last 100 queries are not its fastest hint set. Then say which policy you would use in a DBMS and why. Use both experiments of lecture unit 2.5b in the answer. Compare with your prediction W4.
Hint: for each query, look at the gap between its two fastest hint sets in the recorded table and at what one run of the wrong one costs. Which query is like the running example of the lecture and which queries are near-ties?

### 4.4 Track C: text-to-SQL (40 minutes, core 25)

Notebook `C_text_to_sql.ipynb`, module `lab/text_to_sql.py`. The data is the BIRD development database `student_club` (8 tables, 2.6 MB) and a sample of 20 of its questions: 10 simple, 7 moderate and 3 challenging. Both come from the BIRD release `dev_20240627`. The sample contains only questions that this release left unchanged from the release of May 2023, on which the published ChatGPT predictions were made. Each prediction therefore answers the question that the student sees. For each question the sample contains the question, the evidence, the gold SQL and the two predictions of ChatGPT that the BIRD authors published, one without and one with evidence.

**C1. EX and VES.** Bloom: apply. Objective: LO4. Minutes: 12. Core.

The given function `run_query(connection, sql, timeout_s)` runs one query and returns its result as a set of rows and its run time in seconds. It returns `None` for the result when the query ends with an error or runs longer than `timeout_s`.

1. Implement `execution_accuracy(gold_results, predicted_results)` and `valid_efficiency_score(gold_results, predicted_results, gold_times, predicted_times)` by the formulas of lecture unit 3.4. The arguments are lists with one entry per question. A prediction whose result is `None` is wrong.
2. Check both functions on the four questions of the lecture (cell given). The cell passes the run times that the lecture assumes (Table 2 of lecture unit 3.4).
3. Compute the EX of the predictions without evidence on the 20 questions.

Record: EX and VES of the four lecture questions; EX without evidence on the sample, in total and per difficulty; the number of predictions that end with an error; whether the prediction without evidence of question 1457 counts as correct and why.
Hint: compare results as sets, so that row order and duplicate rows do not count. Look at question 1457: is its prediction without evidence wrong?

**C2. Error types.** Bloom: analyse. Objective: LO4. Minutes: 15. Self-guided.

The notebook shows six predictions with evidence that are wrong: questions 1321, 1403, 1442, 1444, 1453 and 1464. For each, it shows the question, the evidence, the gold SQL, the predicted SQL and both results or the error message.

1. Find the difference between the predicted and the gold query. Check the gold query against the evidence too: a gold query of BIRD can contain an error, in which case you say so.
2. Sort the failure into one of the three BIRD error types of lecture unit 3.6: wrong schema linking, misunderstood database content, misunderstood evidence.

Record: for each question the error type and one sentence that names the wrong part of the predicted SQL.
Hint: run `PRAGMA table_info(<table>)` to see the columns of a table and `SELECT DISTINCT <column> FROM <table>` to see its stored values.

**C3. Effect of evidence.** Bloom: evaluate. Objective: LO4. Minutes: 13. Core.

1. Compute the EX of the predictions with evidence on the 20 questions.
2. List the questions that evidence fixed, the ones it broke and the ones that stay wrong.
3. Compare the two predictions of question 1377 and find what the evidence changed.

Record: EX with evidence, in total and per difficulty; the three lists; one sentence on question 1377; and an answer to the question: does the gain on this sample agree with the gain that the paper reports for ChatGPT on the test set (26.77% to 39.30%)? Name one reason why a sample of 20 questions can differ. As an optional step, check whether each question that stays wrong is an error of the model: run the predicted SQL with one small change, such as the stored date format or the name in two columns.
Hint: SQLite compares text with `=` case-sensitively.

### 4.5 Closing task D1 (8 minutes, core)

Bloom: understand, analyse. Objective: LO5.

1. Fill the rows of the hint selector that you built in B3 and of ChatGPT as the text-to-SQL model of track C. The row of the learned index is an example.

| Component | Place on the DBMS map | T1. What does the model predict? | T2. What limits the damage of a wrong prediction? | T3. Where does the training signal come from? |
|---|---|---|---|---|
| Learned index (track A) | Access methods | The position of a key in the sorted array | The stored error bounds and the search in the window | The stored keys: each key's position is its label |
| Hint selector of B3 (track B) | | | | |
| ChatGPT text-to-SQL (track C) | | | | |

2. A company puts a text-to-SQL front end on its PostgreSQL database: the user types a question, an LLM writes the SQL, and the DBMS runs it. Which integration strategy of the survey (lecture unit 4.2) is this?

Record: the table and the strategy with one sentence of reason.

## 5. Extension challenge

Choose one option. Submit a notebook with code, a table or plot and half a page of discussion by day R + 5 (section 9.1). The extension is graded by hand (section 8).

| ID | Option | Bloom | What to deliver |
|---|---|---|---|
| X1 | **Hybrid RMI.** Extend `build_rmi` with Algorithm 1 of Kraska et al.: replace each expert whose maximum absolute error is above a threshold with a binary search over its keys (the B-tree stand-in). Vary the threshold. | Create | Mean comparisons and model size against the threshold on the log-normal and the clustered keys; the threshold you choose and why |
| X2 | **A plan model on new queries.** Bao predicts the run time of a plan from its plan tree (lecture units 2.6 to 2.8), so it can choose a hint set for a query that it has never run. Build a simple version: a least-squares model of the log run time on features of the planner's estimates in each plan (the count of each join operator, the log of the total cost, the log of the estimated rows of the top join), trained on the 20 recorded plans. Run it on the held-out workload (`data/heldout_plans.csv` and `data/heldout_plans/`: 20 new queries from the templates of q1 to q4 with other parameter values, recorded under the five hint sets) with the noise of B3, and refit the model after each run. Compare it with the per-query Thompson sampling of B3, which starts each new query with no observations. | Create | Cumulative regret of both policies after 20, 50, 100, 200 and 500 queries of the held-out workload; when the model helps, and what limits it |
| X3 | **Repair loop for text-to-SQL.** For each prediction with evidence that ends with an error, send the error message back to an LLM of your choice and ask for a corrected query, at most twice. A local model or any API works. | Create | EX before and after the repair loop on the 20 questions; which error types the loop fixes and which it cannot |

## 6. Starter code and data specification

The later build session creates the package from this section. All names follow the prototype scripts.

### 6.1 Layout of the lab folder

The package has two repositories. The students get the public lab repository. The team keeps the solution repository private and the Canvas submission contains the link to the public repository and a ZIP file of the solution repository.

```
comp5330-lab/              public repository for the students
  README.md                overview, task list, how to submit
  SETUP.md                 the setup instruction of section 3.2
  .gitattributes           "*.csv text eol=lf" and "*.json text eol=lf", so a Windows clone keeps LF line endings
  pyproject.toml           dependencies (prototype: lab-work-work/prototype/pyproject.toml)
  uv.lock                  locked versions for all platforms
  .python-version          3.12
  requirements.txt         the exact locked versions for pip, made with "uv export --format requirements-txt"
  docker-compose.yml       postgres:16, port 5432, password "lab", data in a named volume
  check_setup.py           the setup check (prototype: lab-work-work/prototype/check_setup.py)
  grade.py                 the autograder with the public tests (section 8)
  answer_sheet.md          the answer sheet template (section 6.5)
  notebooks/               00_warmup, A_learned_index, B_hint_steering, C_text_to_sql, D_closing
  lab/                     learned_index.py, pg.py, hints.py, bandit.py, text_to_sql.py, with the stubs empty
  data/                    make_hint_data.py, queries/, recorded_plans.csv, plans/, heldout_plans.csv, heldout_plans/
  data/bird/               student_club.sqlite, bird_sample.json, LICENSE-BIRD.txt, NOTICE
  pgdata/                  created by pgserver at the first start; not in the repository
comp5330-lab-solution/     private repository of the team
  lab/                     the reference implementation of every stub (section 6.3)
  notebooks/               the five notebooks and an X2 notebook, executed, with every value of the key
  answer_sheet_key.md      the answer sheet filled with the solution key of section 7
  tests_hidden/            the hidden tests of grade.py and their inputs (section 8)
```

The file `LICENSE-BIRD.txt` gives the attribution of the BIRD database and the CC BY-SA 4.0 notice, which also covers `bird_sample.json`. The file `NOTICE` contains the MIT licence text of the ChatGPT predictions of the BIRD authors.

### 6.2 Dependencies

The dependencies are `numpy`, `pandas`, `matplotlib`, `jupyterlab`, `psycopg[binary]` and `pgserver==0.1.4`. The project requires Python 3.10 to 3.12 (`requires-python = ">=3.10,<3.13"`) because `pgserver` has no wheel for Python 3.13 or newer. The file `.python-version` pins 3.12 for uv. The supported platforms are Windows x86-64, macOS (Intel and Apple Silicon) and Linux x86-64.

### 6.3 Stub functions

Students implement the functions in this table. Every other function of `lab/` is given, among them `lower_bound`, `build_rmi` and `make_datasets`. The given functions also include the B-tree baseline, `explain_analyze`, the bandit simulation and `run_query`. The function `explain_analyze` sets `max_parallel_workers_per_gather = 0` and `jit = off` for its session and times with `EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON)`. The reference implementation of each stub is a function of the same name in a prototype script: `error_bounds`, `search_window`, `fit_line` and the given `lower_bound` in `track_a.py`; `parse_plan` in `parse_plans.py`; `choose_greedy` and `choose_thompson` in `bandit.py`; `execution_accuracy` and `valid_efficiency_score` in `track_c.py`.

| Module | Function | Task | Returns |
|---|---|---|---|
| `learned_index.py` | `error_bounds(keys, slope, intercept)` | A1 | `(error_min, error_max)` |
| `learned_index.py` | `search_window(key, slope, intercept, error_min, error_max, n)` | A1 | `(low, high)`: $\lceil \hat p + e_{\min} \rceil$ and $\lfloor \hat p + e_{\max} \rfloor + 1$, clipped to 0 and $n$ |
| `learned_index.py` | `fit_line(keys, positions)` | A2 | `(slope, intercept)` |
| `hints.py` | `parse_plan(plan)` | B1 | dict with the keys `join_operators` (list of `Node Type` strings in depth-first order, children in the order of `Plans`), `top_join_estimated_rows`, `top_join_actual_rows`; for a plan without a join, `[]`, `None`, `None` |
| `bandit.py` | `choose_greedy(observations, hint_sets)` | B3 | name of the hint set with the lowest mean log run time; the first in order on a tie |
| `bandit.py` | `choose_thompson(observations, hint_sets, noise, rng)` | B3 | name of the hint set with the lowest draw; one `rng.gauss` draw per hint set, in order |
| `text_to_sql.py` | `execution_accuracy(gold_results, predicted_results)` | C1 | float |
| `text_to_sql.py` | `valid_efficiency_score(gold_results, predicted_results, gold_times, predicted_times)` | C1 | float |

### 6.4 Data

| Data | Source | Size | Seed or version |
|---|---|---|---|
| Twelve lecture keys | `main-content-work/checks/examples.py` | 12 keys | fixed |
| Uniform, log-normal and clustered keys | `make_datasets` in `prototype/track_a.py`, generated in the notebook | 100,000 keys each | seed 5330 |
| Hint-steering schema | `prototype/make_hint_data.py`, generated and loaded in the notebook in about 9 seconds, with a statistics target of 10,000 on the filter and join columns | 4 tables, 1,445,893 rows; about 134 MB in the database, 183 MB in `pgdata` | seed 20261207 |
| Hint-steering queries | `prototype/queries/q1.sql` to `q4.sql` | 4 queries | fixed |
| Recorded run times (frozen) | `prototype/data/recorded_plans.csv`, measured by the team with `prototype/track_b.py --record`: median `Execution Time` of five runs of `EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON)` after one warm-up run | 20 rows, one per query and hint set | SHA-256 with Unix line endings (LF) `c89f1893011c7298d79c3852a32c48acd8dd8a64c136086200171f757bc46374` |
| Recorded plans (frozen) | `prototype/data/plans/<query>_<hint set>.json`, the plan of the last timed run of the same recording | 20 files, 66 KB | the same recording as the run times |
| Held-out workload of X2 (frozen) | `prototype/record_heldout.py`: 20 queries from the templates of q1 to q4 with other parameter values, timed as the recorded run times; `data/heldout_plans.csv` and `data/heldout_plans/` | 100 rows and 100 plans, 326 KB | the same data load as the recorded run times |
| Plans of the hidden tests | `prototype/record_heldout.py`, `data/hidden_plans/`: a plan without a join and a bushy plan, each under the five hint sets | 10 plans, 31 KB | in the solution repository only |
| BIRD database `student_club` | BIRD development set, official `dev.zip` (346,207,293 bytes) | 2.6 MB | release `dev_20240627`; CC BY-SA 4.0 |
| 20 sampled questions | `prototype/data/bird_sample.json`; rule in `prototype/track_c.py`, which compares each question with the release of May 2023 (`dev.zip` of the Internet Archive capture of 2023-05-18, 307,423,841 bytes) | 20 of the 93 unchanged questions | seed 0, quotas 10, 7, 3 by difficulty |
| ChatGPT predictions | BIRD authors, repository `AlibabaResearch/DAMO-ConvAI`, `bird/llm/exp_result/turbo_output/` and `turbo_output_kg/` | 2 files of 1,534 predictions | MIT licence |

The package contains only the 20 sampled questions and their predictions, not the full files.

### 6.5 Answer sheet

The answer sheet is the Markdown file `answer_sheet.md` of the lab folder. Each student fills it in and submits it as `answers_<student ID>.md` with the files of `lab/`.

- The sheet has one heading per task from A1 to D1. The warm-up answers go to the Canvas quiz (section 4.1), not to the sheet.
- Under each heading the template lists the quantities of the "Record" line of the task, each on its own line in the form `- <quantity>: <value>`.
- A table of a task (A3, A4, B2, B3, D1) is a Markdown table with the rows and columns already filled in by the template and so the student writes only the values.
- A written answer follows its quantity line as one paragraph of at most three sentences.
- The team grades the sheet by hand against `answer_sheet_key.md` of the solution repository, the same template filled with the values of section 7.

## 7. Solution key

Each value comes from the output file of a prototype script in `lab-work-work/prototype/`. The Source column of 7.1 and the first sentence of 7.2, 7.3, 7.4 and 7.6 name the file, and 7.5 takes its numbers from the key of track C. Each line of an output file starts with the label of its task, for example `A1 key 34: window positions`.

### 7.1 Warm-up

| ID | Expected answer | Source |
|---|---|---|
| W1 | The cumulative distribution function $F$ of the keys; the position is $p = F(\text{key}) \cdot N$. W1 is graded on correctness. | Lecture unit 1.2 |
| W2 | Uniform gives the smallest window and log-normal the largest; clustered lies between. Any prediction is accepted; the student compares it with A3. | `track_a-output.txt`, A3 |
| W3 | Faster, when the underestimated input is large: the nested loop then repeats its inner side far more often than the optimizer expected. Any prediction is accepted; B2 measures it. | `track_b-output.txt`, B2 |
| W4 | Greedy, by a small margin (4.7 s against 5.7 s). The table has two kinds of query. On q1 the fastest hint set is far ahead (0.2846 s for H1 against 0.7842 s for H4), so one run finds it. On q2 to q4 the two fastest hint sets almost tie (gaps of 0.0001 to 0.0004 s), so greedy often stays with the second-fastest set, but each such run costs less than a millisecond. Any prediction is accepted; B3 measures it. | `bandit-output.txt`, B3 |
| W5 | No. The result sets differ, so EX counts the prediction as wrong (question 1457 in C1). | Lecture unit 3.4 |
| W6 | Without evidence 0.30, with evidence 0.50 (6 and 10 of 20). Any prediction is accepted. | `track_c-output.txt`, C1-C3 |

### 7.2 Track A

All values: `track_a-output.txt`.

| Task | Quantity | Expected value |
|---|---|---|
| A1 | Error bounds of $\hat p = \text{key}/4$ | $-1.5$ and $+2.0$ |
| A1 | Key 34 | prediction 8.5; window positions 7 to 11; found at position 7; 3 comparisons in the window against 4 over the full array (positions 0 to 12) |
| A1 | Key 20 (not stored) | prediction 5.0; window positions 4 to 8; lower bound at position 6, key 30; 2 comparisons against 3 |
| A1 | Hidden tests, absent keys | key 13: window 2 to 6, lower bound 6 (key 30); key 47: window 11 to 12, lower bound 12, which means no stored key is at least 47. Without the last position of the window, the search misses the lower bound of keys 13, 14, 15 and 47 to 50 |
| A2 | Least-squares line | slope 0.2079, intercept 0.7351 |
| A2 | Error bounds | $-1.3589$ and $+1.7698$; width 3.1287 against 3.5 for the hand line |
| A2 | Window of key 34 | positions 7 to 10 |
| A3 | Uniform | error bounds $-168.5$ and $+169.2$; mean window 338.4 positions; 8.49 comparisons against 16.69 |
| A3 | Log-normal | error bounds $-1{,}166{,}828.8$ and $+42{,}699.2$; mean window 92,462.7 positions; 16.58 comparisons against 16.69 |
| A3 | Clustered | error bounds $-11{,}830.7$ and $+9{,}931.8$; mean window 20,801.6 positions; 14.41 comparisons against 16.69 |

The window width counts the positions from the first to the last position of the window, both included. The last position can be $n$ = 100,000 and so the largest width is 100,001.

| A4: $M$ | Mean window | Max window | Mean comparisons | Model bytes | Empty experts | Keys in largest expert |
|---|---|---|---|---|---|---|
| 1 | 92,462.7 | 100,001 | 16.58 | 48 | 0 | 100,000 |
| 10 | 31,631.0 | 38,270 | 14.80 | 336 | 4 | 81,882 |
| 100 | 29,912.1 | 38,270 | 13.97 | 3,216 | 49 | 81,882 |
| 1,000 | 858.5 | 1,767 | 8.60 | 32,016 | 619 | 28,031 |
| 10,000 | 33.5 | 105 | 4.79 | 320,016 | 8,139 | 3,578 |
| B-tree, 128 keys per page | | | 16.97 | 12,624 (inner levels) | | |

The B-tree has 782 leaf pages, 7 pages on the inner level and 1 root page, and so its inner levels hold 789 entries of 16 bytes.

Expected reasoning for A3: since the uniform CDF is close to a straight line, one line fits it within a few hundred positions. Because the log-normal CDF rises steeply near zero and is almost flat for large keys, the line misses by more than the whole array and the window covers almost all keys: the search is no better than binary search. The clustered CDF has ten steep steps and so a line misses each step by thousands of positions.

Expected reasoning for A4: because the stage-1 line routes keys by its own prediction, which is poor on log-normal keys, most keys reach a few experts (81,882 keys in one expert for both $M$ = 10 and $M$ = 100). Only when the experts become narrow enough that even this skewed routing splits the dense region does the window fall: to 858.5 positions at 1,000 experts and 33.5 at 10,000.

The choice of $M$ is judged against the B-tree, which needs 12,624 bytes of inner levels and 16.97 comparisons. $M$ = 10 and $M$ = 100 are smaller than the B-tree (336 and 3,216 bytes) and need a few fewer comparisons (14.80 and 13.97), but their windows still cover about a third of the keys. $M$ = 1,000 halves the comparisons (8.60) at 2.5 times the size of the B-tree (32,016 bytes). Although $M$ = 10,000 needs only 4.79 comparisons, its model is 25 times the size of the B-tree (320,016 bytes, 40% of the 800 KB of keys), which defeats the purpose of a learned index: the lecture's result is an index that is smaller than the B-tree. A good answer chooses $M$ = 100 or $M$ = 1,000 and states the trade-off between size and comparisons against the B-tree. A choice of 10,000 gets the points only when the answer states that the model is 25 times larger than the B-tree and gives a reason to accept that. A choice of 1 is no improvement on binary search (16.58 against 16.69 comparisons). A strong answer names the fix of the paper: a better stage-1 model or the hybrid fallback (X1).

### 7.3 Track B

Times of B1 and B2: `track_b-output.txt`. Operators and row counts: `parse_plans-output.txt`. Values of B3: `bandit-output.txt`. The times, the plans and the B3 table come from one recording (`track_b.py --record`). Because run times depend on the laptop, B1 and B2 are graded by the trend and by the accepted range in the last column. The estimated rows and the operators do not depend on the data load: the loader reads every row for the statistics. Two fresh loads of the data confirm this: they gave identical estimated rows and operators for all 20 plans. The actual rows follow from the seeded data.

Because PostgreSQL in Docker can be another minor version of PostgreSQL 16, its estimates can differ a little. The prototype output abbreviates the operators (NestLoop, HashJoin, MergeJoin); `parse_plan` returns the full `Node Type` names.

| Task | Quantity | Measured on the team laptop | Accepted |
|---|---|---|---|
| B1 | q1 under H0 | Nested Loop, Nested Loop; top join 82 rows estimated, 718,663 actual; 1.170 s | the same operators and rows (with Docker, an estimate within 25%); any time |
| B1 | q1 under H1 | Hash Join, Hash Join; top join 82 rows estimated, 718,663 actual; 0.285 s | the same operators and rows (with Docker, an estimate within 25%); any time |
| B1 | Speed-up factor of H1 on q1 | 4.1 | above 2 |

Median times of B2, in seconds:

| Query | H0 | H1 | H2 | H3 | H4 | Top join under H0: estimated, actual rows |
|---|---|---|---|---|---|---|
| q1 | 1.170 | 0.285 | 1.164 | 1.154 | 0.784 | 82, 718,663 |
| q2 | 0.003 | 0.063 | 0.003 | 0.002 | 0.432 | 129, 224 |
| q3 | 0.103 | 0.099 | 0.128 | 0.099 | 0.420 | 4,599, 9,901 |
| q4 | 0.039 | 0.040 | 0.076 | 0.038 | 0.074 | 96,452, 96,739 |

| Task | Quantity | Expected answer | Accepted |
|---|---|---|---|
| B2 | Fastest hint set per query (within 10% of the fastest) | q1: H1; q2: H2, H3; q3: H0, H1, H3; q4: H0, H1, H3 | for q1 the same set; for q2 any of H0, H2 and H3, the three nested-loop plans, because q2 runs in about 3 ms and their order changes between runs (a second run on the team laptop gave H0 alone); for q3 and q4 any hint set within a factor of 1.5 of the fastest time |
| B2 | Query that H1 speeds up | q1, by a factor of 4.1; Nested Loop under H0, Hash Join under H1 | q1, factor above 2 |
| B2 | Query that H1 slows down | q2, by a factor of 23.4; Nested Loop under H0, Hash Join under H1 | q2, factor above 5; q2 runs in a few milliseconds, so its factor changes between runs |
| B2 | q3 and q4 under H1 | unchanged (speed-up factors 1.05 and 0.97), with the same operators | factor below 1.5 in both directions |
| B2 | Explanation of q1 | The planner expects 82 rows at the top join, because it multiplies the selectivities of five filters that all follow from the warehouse; 718,663 rows arrive. A nested loop runs its inner side once per outer row, which is cheap for the expected few dozen rows; the outer side delivers hundreds of thousands. A hash join reads each input once, so it wins. | the underestimate and the repeated inner side |
| B2 | Explanation of q2 | The estimate is close (129 against 224 rows), so the planner's nested loop over the indexes is right: it reads only the few matching rows. H1 forces hash joins, which read whole tables to build their hash tables. | the correct estimate and the cost of reading whole tables |

| Policy (B3) | Mean regret after 500 queries (s) | 5th to 95th percentile (s) |
|---|---|---|
| Always H0 | 111.4 | 97.2 to 125.5 |
| Best single hint set (H1) | 7.8 | 6.8 to 8.7 |
| Greedy | 4.7 | 4.1 to 5.1 |
| Thompson sampling | 5.7 | 4.5 to 7.2 |

| Query | Fastest and second-fastest hint set (s) | Greedy: regret (s), lock-in share | Thompson sampling: regret (s), lock-in share |
|---|---|---|---|
| q1 | H1 0.2846, H4 0.7842 | 3.44, 0.4% | 4.19, 0.0% |
| q2 | H3 0.0024, H2 0.0025 | 0.50, 52.0% | 0.50, 11.3% |
| q3 | H3 0.0987, H1 0.0988 | 0.60, 64.4% | 0.75, 23.7% |
| q4 | H3 0.0385, H0 0.0389 | 0.15, 58.6% | 0.26, 18.8% |

The regret of a query is its share of the mean cumulative regret after 500 queries. The lock-in share of a query is the share of the 1,000 seeds in which more than 90% of the policy's choices for that query in the last 100 queries are not its fastest hint set. The B3 values hold for the frozen recorded table only; `bandit-output.txt` prints its SHA-256, which must equal the value in section 6.4. A student whose functions follow the draw order of the task gets these values exactly. Accepted: each value within 15% of the key and the order of the four policies as in the key.

Expected reasoning for B3: per-query choice beats every fixed hint set. The table contains the two kinds of query of lecture unit 2.5b. On q1 the fastest hint set is far ahead (a log gap of 1.014 against the noise of 0.4), as in the running example of the lecture. Hence one noisy run seldom reverses the order and greedy locks in on 0.4% of the seeds. Because the two fastest hint sets almost tie on q2 to q4 (log gaps of 0.001 to 0.041, a tenth of the noise or less), greedy locks onto a hint set that is not the fastest in 52.0% to 64.4% of the seeds, against 11.3% to 23.7% for Thompson sampling. On this table such a lock-in costs at most 0.0004 s per run and so greedy keeps the lower total regret (4.7 s against 5.7 s). The extra regret of Thompson sampling comes mostly from q1 (4.19 s against 3.44 s), where it still tries a slow hint set now and then. Figure F13 of the lecture (unit 2.5b) shows the other case: hint sets that are close but not tied (10 s against 12 s), where a lock-in costs 2 s per run. There greedy was still losing more than 1.5 s per run over the last 100 runs in 24.5% of the simulations, against 0.3% for Thompson sampling. That lecture figure is a share of simulations with a high regret per run, whereas the lock-in share of B3 is a share of seeds with wrong choices. Since the two percentages measure different things, the answer does not compare them as numbers.

A DBMS does not know in advance whether a near-tie is cheap, as here, or costly, as in Figure F13. A good answer therefore chooses Thompson sampling: it locks in less often on every query and accepts about 1.0 s more regret on this table to avoid the large loss of a costly lock-in. An answer that chooses greedy also gets the points when it argues from the low cost of each lock-in on this table and names the case of Figure F13 as its risk. A strong answer also notes that the best single hint set (H1) is far better than the default here, unlike in the Bao paper, because q1 dominates this small workload; it still has more regret than the per-query policies (7.8 s against 4.7 s and 5.7 s).

### 7.4 Track C

All values: `track_c-output.txt`.

| Task | Quantity | Expected value |
|---|---|---|
| C1 | Four lecture questions | EX 0.5000; VES 0.3750 |
| C1 | Question 1457 without evidence | Wrong for EX, right in meaning. The prediction returns the right three members and phone numbers, but joins first and last name into one column (`first_name \|\| ' ' \|\| last_name`). Its rows have two values and the gold rows three, so the result sets differ; with the name split into two columns the result equals the gold result. This is a false negative of EX: a correct answer in another format counts as wrong. The 2 points go to either answer, wrong or right in meaning, when it explains the difference of the result sets |
| C1 | Sample, without evidence | EX 0.30 (6 of 20); simple 0.50 (5 of 10), moderate 0.1429 (1 of 7), challenging 0.00 (0 of 3); 3 predictions end with an error |
| C3 | Sample, with evidence | EX 0.50 (10 of 20); simple 0.70 (7 of 10), moderate 0.2857 (2 of 7), challenging 0.3333 (1 of 3); 4 predictions end with an error |
| C3 | Fixed by evidence | 1335, 1377, 1401, 1417, 1429 |
| C3 | Broken by evidence | 1321. The evidence writes the year condition as `YEAR(event_date) = 2019`, and the prediction with evidence copies it into a query over `attendance`, which has no column `event_date`; the prediction without evidence joins `event` and is correct (C2 key) |
| C3 | Still wrong with evidence | 1350, 1391, 1403, 1442, 1444, 1449, 1453, 1457, 1464 |
| C3 | Still wrong for reasons outside the model | 1350: the evidence writes the date as `'2019-8-20'`, but the stored value is `'2019-08-20'`; the prediction follows the evidence, and with the stored format it returns `'Closed'`, the gold result (a BIRD annotation error). 1391: the gold SQL counts the rows of `major` (Finance 1, Physics 1, ratio 1), but the question asks about students, and no member has either major (a BIRD annotation error). 1449 and 1457: the prediction returns the right people with the full name in one column; with the name split into two columns it equals the gold result (format-only misses, false negatives of EX). 1453 has a gold query that does not follow its evidence (C2 key) |
| C3 | Question 1377 | Without evidence the prediction filters on `position = 'president'`, which matches no row, because the stored value is `'President'` and `=` compares case-sensitively; it counts 0 members instead of 1. The evidence states the stored value, and the prediction with evidence uses it. |
| C3 | Agreement with the paper | The gain on the sample (+20 points) is larger than the gain on the test set (+12.53 points). Reasons: 20 questions give a large sampling error (one question is 5 points); the sample comes from one database; the development set differs from the test set; the sample contains only the 93 questions that the 2024 cleanup left unchanged; 4 of the 10 failures with evidence are not errors of the model but BIRD annotation errors (1350, 1391) or format-only misses (1449, 1457), and each of the four is an accepted reason. The sample rule (a gain of at least 3 questions, at least 2 fixed, at least 6 failures with evidence) selects little: 86.7% of the seeds 0 to 1999 meet it, and seed 0, the first seed tried, met it. On all 93 unchanged questions, EX rises from 0.3441 (32 of 93) to 0.5914 (55 of 93), a gain of about 25 points, larger than the gain on the sample. On all 158 questions of `student_club` in the 2024 release, which include the 65 changed questions, EX rises from 0.2848 to 0.4747. |

C2 key. Because the classification of each prediction is a judgment, the key gives the expected type and the accepted alternative. A student gets the points for the expected type or for an accepted alternative with a reason that names the right part of the SQL.

| Question | Wrong part of the prediction | Expected type | Accepted alternative |
|---|---|---|---|
| 1321 | Copies `YEAR(event_date) = 2019` from the evidence into a query over `attendance` alone, which has no column `event_date` (the date is in `event`), and compares `link_to_member` with the name `'Sacha Harrison'` instead of a member id. SQLite has no function `YEAR` either | Misunderstood evidence | Misunderstood database content (`event_date` is not a column of `attendance`) |
| 1403 | Selects `event_name` from `budget`, which has no such column; the name is in `event`, which needs a join on `link_to_event` | Misunderstood database content | Wrong schema linking |
| 1442 | Copies the evidence formula `DIVIDE(SUM(remaining < 0), COUNT(event_id))` into the SQL. SQLite has no function `DIVIDE`, and `budget` has no column `event_id`; SQLite reports the missing column first | Misunderstood evidence | none |
| 1444 | Selects every column with `SELECT *` instead of `expense_description`, the column that the evidence names. The grouping and the filter are right, but the six extra columns make the result set differ | Wrong schema linking | Misunderstood evidence |
| 1453 | Filters `event` on `category = 'Parking'` and averages `cost` over `event`; both columns belong to other tables (`budget.category`, `expense.cost`), which need joins. The gold SQL itself does not follow the evidence: the evidence sets the threshold at the average parking cost (6.0), but the gold SQL compares with the average over all expenses (65.19). All three parking expenses cost 6.0, so a query that follows the evidence returns no row, while the gold query returns three events. A student who reports this conflict gets the point with either type | Misunderstood database content | Wrong schema linking |
| 1464 | Two errors. Filters on `date_received = '9/9/2019'`, the format of the question; the stored format is `'2019-09-09'`, so no row matches. With the stored date the result still differs, because the prediction joins first and last name into one column (`first_name \|\| ' ' \|\| last_name`), while the evidence defines the full name as the two columns `first_name, last_name` | Misunderstood database content | Misunderstood evidence, when the reason cites the full-name rule of the evidence |

### 7.5 Closing task D1

| Component | Place on the DBMS map | T1 | T2 | T3 |
|---|---|---|---|---|
| Learned index (track A, given as an example) | Access methods | The position of a key in the sorted array | The stored error bounds and the search in the window | The stored keys: each key's position is its label |
| Hint selector of B3 (track B) | Optimizer | The mean log run time of each hint set for this query, from the past runs of the same query; it predicts nothing for a query that it has not run | The optimizer builds every candidate plan, so every plan is correct; Thompson sampling stops trying a hint set that is clearly slow | The measured run times of executed queries |
| ChatGPT text-to-SQL (track C) | Interface | The SQL query of a question | Little: the DBMS rejects invalid SQL (4 of the 10 failures with evidence end with an error), but a valid wrong query returns a wrong result without a warning. Evidence and a human check reduce the risk | Pretraining of the LLM; at run time, the schema and the evidence in the prompt |

The T1 answer of the B3 selector differs from that of Bao, whose model predicts the run time of each candidate plan from its plan tree and so also covers new queries (lecture unit 2.6; extension X2). An answer that gives Bao's T1 for the row of B3 gets half of the row's points.

Strategy: DB-first. The DBMS stays in control and runs the SQL while the LLM is a front-end component; the survey names text-to-SQL front ends as an example of DB-first (lecture unit 4.2). Also accepted: Middle layer when the reason names a component outside the DBMS that takes the question, calls the LLM and passes the SQL and its results between the user and the DBMS, as the survey's tools that turn user intent into SQL do.

### 7.6 Extension X2

The extension is open-ended and graded by the rubric of section 8; the prototype `x2_context.py` shows that X2 has an answer (all values: `x2_context-output.txt`). Trained on the 20 recorded plans alone, the plan model picks the fastest hint set for 12 of the 20 held-out queries. With these picks, one run of each held-out query costs 0.088 s of regret in total. Over random arrivals of the held-out queries, 200 seeds:

| Policy | Regret after 20 queries (s) | 50 | 100 | 200 | 500 |
|---|---|---|---|---|---|
| Per-query Thompson sampling | 0.58 | 1.92 | 5.50 | 9.01 | 11.39 |
| Plan-feature model, refit after each run | 0.09 | 0.23 | 0.44 | 0.90 | 2.22 |

Expected discussion: the model helps when queries are new or rare because per-query Thompson sampling must try every hint set of each new query, H4 included, while the model transfers what it learned on similar plans. A good answer also names a limit: because the model sees only the planner's estimates, it fails where the estimate is wrong in a way that the training plans do not show. Without exploration, the model can also stay with a wrong pick. A strong answer measures how the gap between the two policies changes as each query arrives more often.

## 8. Rubric and autograder design

The lab has 100 points. The autograder `grade.py` tests the stub functions with public tests (run by the students) and hidden tests (run only by the team). The hidden tests and their inputs are in `tests_hidden/` of the solution repository: the absent keys 13, 47, 2 and 50 for A1, other point sets for A2, the 10 plans of `data/hidden_plans/` for B1 (a plan without a join and a bushy plan, each under the five hint sets), other fixed observations and seeds for B3 and other result lists for C1. Written answers are graded by hand from the answer sheet with the solution key; the warm-up is graded from the Canvas quiz. The core tasks are worth 62 points and the self-guided tasks 38. Students submit the answer sheet and the files of `lab/` by day R + 5 (section 9.1).

| Task | Points | Automatic (autograder) | By hand (answer sheet) |
|---|---|---|---|
| W1 to W6 | 6 | | 1 point per answer in the Canvas quiz; W1 is graded on correctness; a prediction (W2 to W6) gets the point when it is stated, also when it is wrong |
| A1 | 10 | 6: `error_bounds` and `search_window` on the lecture keys and on the hidden absent keys | 4: 1 for the error bounds, 1.5 for each of the two keys |
| A2 | 6 | 3: `fit_line` | 3: values and the comparison with the hand line |
| A3 | 10 | | 4: the table; 4: the reasoning with the CDF shapes; 2: the comparison with W2 |
| A4 | 12 | | 4: the table; 4: the explanation of the skewed routing (keys in the largest expert); 4: the choice of $M$ and its justification |
| B1 | 8 | 4: `parse_plan` on the 20 recorded plans and on the 10 hidden plans | 4: operators and rows (2), times and the speed-up factor (2) |
| B2 | 10 | | 2: the table complete; 2: the fastest hint sets; 3 for each of the two explanations |
| B3 | 12 | 4: `choose_greedy` and `choose_thompson` on fixed observations and a fixed seed | 4: the values within the accepted range, with the lock-in shares per query; 4: the choice of policy with both experiments of unit 2.5b |
| C1 | 10 | 6: `execution_accuracy` and `valid_efficiency_score` | 2: the recorded values; 2: the answer on question 1457 |
| C2 | 6 | | 1 point per question |
| C3 | 6 | | 2: EX with evidence (0.50); 1: the three lists; 1: question 1377; 2: the comparison with the paper and one reason |
| D1 | 4 | | 3: 1.5 for each of the two rows; 1: the strategy with its reason |
| **Total** | **100** | | |
| Extension | up to 10 bonus | | 4: working code; 3: table or plot; 3: discussion |

Rules of the autograder:

- Because run times depend on the laptop, no test checks a time value. The given function `explain_analyze` has no test. Written answers about run times are graded by the trend: which hint set is faster and by roughly what factor.
- No test needs a PostgreSQL server. The function `parse_plan` is tested on the recorded and the hidden JSON plans; the bandit functions are tested on fixed observations.
- Before it grades B3, the autograder reads `data/recorded_plans.csv` and replaces each Windows line ending (CRLF) with a Unix line ending (LF). It then computes the SHA-256 and stops with an error when it differs from the value in section 6.4, and so a changed table cannot silently change the grades. The normalisation makes the check pass on a Windows clone; `.gitattributes` keeps LF in the clone as well.
- The recorded table and the recorded plans are frozen. The prototype `track_b.py` writes new measurements to `data/measured_plans.csv` and never to the frozen files, unless it runs with the argument `--record`. Before a new recording, reload the data with `make_hint_data.py`. After it, run `record_heldout.py` on the same data load and rerun `bandit.py`, `parse_plans.py` and `x2_context.py`. Then update sections 6.4, 7.1 (W3, W4), 7.3, section 4.3 (the hint of B2) and the rubric from their output.
- Each test prints the expected and the actual value when it fails.

## 9. Walk-through video, timeline and support

### 9.1 Timeline

Day R is the first day of the team's week in the course schedule. The dates follow from it, and the week is not yet known.

| Day | Step |
|---|---|
| R − 7 | The complete draft package and the walk-through video go to the instructor. One or more persons outside the team follow the video and run the setup and the core path end to end on at least one Windows laptop, one Mac with Apple Silicon, one Mac with an Intel processor if a student of the class has one, and one Linux laptop. The team records each problem, its fix and the minutes per task. |
| R | The team opens the Canvas module of the lab: the two parts of the video, the warm-up quiz, the link to the repository, the discussion board and the feedback form. |
| R to R + 5 | Students work through the lab. The team answers the discussion board within one working day. |
| R + 5 | Students submit the answer sheet, the files of `lab/` and the extension. The warm-up quiz and the feedback form close. |
| R + 6 | The team runs the hidden tests, grades the answer sheets and releases the solution key on Canvas. |
| R + 7 | The team submits the revised final package and the one-page reflection (section 10). |

### 9.2 Walk-through video

The submission contains one video of about 60 minutes. On Canvas, the team puts it in two parts in the module of the lab. Part 1 (minutes 0 to 12) is open from day R. Part 2 (minutes 12 to 60) opens only after the student submits the warm-up quiz, because a module prerequisite of Canvas requires the quiz first. Each segment shows the screen of the presenter with the terminal or the notebook at a size that is readable in the video.

| Minutes | Presenter | Segment | What the video shows |
|---|---|---|---|
| 0 to 3 | A | Opening | The goals of the lab, the task list with the core path and the self-guided tasks, the self-paced minutes, the discussion board and the deadline |
| 3 to 9 | C | Setup | The installation of uv, `uv sync`, the setup check with `READY` for every track, and one `FALLBACK` case of `postgres` that continues with the recorded tables |
| 9 to 12 | D | Warm-up | The six questions without answers, then the instruction to stop the video, to answer the warm-up quiz and to submit it |
| 12 to 19 | A | A1 | The twelve lecture keys, the calls of `error_bounds` and `search_window`, and the windows, positions and comparisons of the lecture keys 34 and 41; key 20 of the answer sheet is left to the student |
| 19 to 21 | A | A2 | The fitted line, its error bounds and the window of key 34 |
| 21 to 23 | A | A3 and A4 | The given cells and the hints, without results |
| 23 to 31 | B | B1 | The sample plan with its join nodes, `parse_plan` on q1, and the operators, row counts and speed-up factor under H0 and H1 |
| 31 to 32 | B | B2 | The task and its cell, without results |
| 32 to 40 | B | B3 | The two policy functions and a demonstration run of the simulation with 10 seeds, which shows the shape of the regret and lock-in tables; the graded run with 1,000 seeds and the choice of policy are left to the student |
| 40 to 46 | C | C1 | The EX and VES functions on the four lecture questions (EX 0.5000, VES 0.3750); the EX of the sample is left to the student |
| 46 to 47 | C | C2 | The task and one error type of lecture unit 3.6 on the running example of the lecture, without the six answers |
| 47 to 52 | C | C3 | The cell that computes the EX with evidence and sorts the questions into the three lists, run on the four lecture questions; the sample values, the lists and the comparison with the paper are left to the student |
| 52 to 56 | D | D1 | The row of the learned index as the example and the method to fill the other two rows, without their answers |
| 56 to 60 | D | Closing | The public tests (`uv run python grade.py`), the answer sheet and its submission, the extension options, the use of the solution key and the feedback form |

The solution key (`answer_sheet_key.md` and the executed notebooks of section 6.1) opens on Canvas on day R + 6, after the deadline. The closing segment shows how to use it. The student compares each line of the answer sheet with the same line of the key. For a run time, the student compares the trend and the rough factor, not the exact value. Before the deadline, the public tests of `grade.py` and the demonstration outputs of the video are the checks that a student has.

### 9.3 Help and feedback

- **Questions.** The Canvas discussion board of the lab has one thread for the setup, one for the warm-up and one for each track. From day R to day R + 5, the member who presents a segment answers the questions of its thread within one working day (section 1). When an answer changes an instruction, the team also changes the `README.md` of the repository.
- **Setup failures.** A student whose setup check shows `FALLBACK` for PostgreSQL continues with the recorded tables. A student with `FAIL` posts the full output of the check in the setup thread.
- **Pace.** The task list of `README.md` gives the self-paced minutes of each task, and the opening segment of the video tells students to do the core path first.
- **Feedback.** The classmate feedback form is linked from the closing segment of the video and from the module of the lab. The form stays open until day R + 5. It has four questions: what helped, what blocked, what to change and how many minutes the core path and all tasks took.

## 10. Reflection template

The team submits one page with these headings on day R + 7:

1. **What worked.** The tasks that most students finished and what made them work. The share of submitted answer sheets with full points on each task measures this (autograder results and hand grading).
2. **What did not work.** The tasks where students got stuck and the cause of each (setup, instructions, difficulty, time), from the threads of the discussion board and from the tasks left empty on the answer sheets.
3. **Time per task.** The minutes that students report in the feedback form, against the self-paced minutes of section 1.
4. **Feedback of the classmates.** The three most frequent comments of the feedback form (section 9.3).
5. **Changes in the final package.** Each change, the problem it fixes and the evidence for the problem.
6. **Setup on the three operating systems.** The setup failures and their fixes by operating system and processor, from the setup answers of the warm-up quiz and from the setup thread.

## Sources and licences

- Kraska, T., Beutel, A., Chi, E. H., Dean, J. and Polyzotis, N. (2018). The case for learned index structures. SIGMOD 2018.
- Marcus, R., Negi, P., Mao, H., Tatbul, N., Alizadeh, M. and Kraska, T. (2021). Bao: making learned query optimization practical. SIGMOD 2021. The course file is the preprint "Bao: learning to steer query optimizers" (2020).
- Li, J., Hui, B., Qu, G. et al. (2023). Can LLM already serve as a database interface? A big bench for large-scale database grounded text-to-SQLs. NeurIPS 2023 Datasets and Benchmarks. Data: BIRD development set, CC BY-SA 4.0, https://bird-bench.github.io/ (release `dev_20240627`: https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip; release of May 2023, used to find the unchanged questions: https://web.archive.org/web/20230518070512id_/https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip). ChatGPT predictions: https://github.com/AlibabaResearch/DAMO-ConvAI (MIT licence).
- Yan, Z., Yuan, G., Guo, Q. and Lu, J. (2025). DBMS-LLM integration strategies in industrial and business applications: current status and future challenges. VLDB 2025 workshop GUIDE-AI.
- PostgreSQL documentation, section "Planner Method Configuration" (the `enable_*` settings).
- `pgserver` 0.1.4, https://github.com/orm011/pgserver (Apache 2.0 licence).
- `uv`, https://docs.astral.sh/uv/.
