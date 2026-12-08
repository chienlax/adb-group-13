# Slide content of the lecture deck

This file lists every slide of the lecture deck in deck order. The agent that builds the PowerPoint deck reads it with two other files and needs all three:

| File | Content |
|---|---|
| [`slide-build-brief.md`](slide-build-brief.md) | The style, the fonts and how to embed Inter, the figure rules, the file names and the checklist before hand-off. Read it in full before you build a slide |
| [`main-content.md`](main-content.md) | The lecture backbone: the narration, which becomes the speaker notes, and the full text of every figure, table and check |
| This file | What each slide shows, in deck order |

Build the slides in the order of this file, one block per slide. Where this file and the brief state the same thing, this file is more specific and applies.

## Deck summary

| Section | Slides | Count | Video min |
|---|---|---|---|
| Video section | 1 to 77 | 77 | 60.8 |
| Read after the video | 78 to 98 | 21 | 0.0 |
| Glossary, figure credits and references | 99 to 103 | 5 | 0.0 |
| Backup: questions for the discussion board | 104 to 107 | 4 | 0.0 |
| Foundations appendix | 108 to 118 | 11 | 0.0 |
| Total | 1 to 118 | 118 | 60.8 |

The video shows the slides from the title slide to the closing slide. The slides after the closing slide are in the slide PDF but not in the video. The video minutes come from the timing table of the backbone (140 spoken words per minute). A rehearsal with a stopwatch sets the final pace.

## Fields of a slide block

| Field | Content |
|---|---|
| Heading | Slide number, slide ID and layout. The ID is the unit number of the backbone (`1.3`), with `-2` for the second slide of a unit; `D` is a divider, `Q` and `A` a check question and its answer, `QZ` and `QZA` the quiz and its answers, `R-` a slide of the section "Read after the video", `B` a backup slide, `AP` an appendix slide |
| Title | The exact slide title. On a content slide it is the takeaway line of the unit, shortened |
| Body | The exact text on the slide, at most four bullets |
| Figure | The image file (Portable Network Graphics, PNG), its place on the slide and its credit line, which goes at the bottom right |
| Table | A native PowerPoint table, reproduced here or named by its place in the backbone |
| Notes | The text of the backbone that goes into the speaker notes, given by section and by its first and last words. Copy that text unchanged. "None (not narrated)" means an empty notes field |
| Video min | The minutes that the slide is on screen in the video |
| Presenter | The presenter (A, B, C or D) of the part that the slide belongs to |
| Build note | An instruction for the layout, an inset or an animation, where one is needed |

## Rules for the build

- Take every number on a slide exactly as this file gives it. Because this file takes its numbers from the backbone, the two must agree. If they differ, the backbone is correct.
- Enter each equation, written here in LaTeX between `$` signs, with the PowerPoint equation editor.
- Leave each placeholder in angle brackets (`<session date>`, `<feedback form link>`) as it is. The team fills it in before the export.
- Put the speaker notes of a slide in the notes field of that slide. The notes are the script of the video.
- Start the notes of a unit's first slide with its full takeaway line and then add the range from the Notes field. Do not repeat the takeaway when the range already starts with it. The presenter speaks the takeaway, and the timing counts it.
- Leave out of the notes every block marked **Read after the video** and the text of each figure block. These go on the slides of the section "Read after the video" and on the slide itself.

## Video section

From the title slide to the closing slide. The video shows these slides.

### Slide 01 · T · Title

- **Title:** Learned and LLM-powered DBMS components
- **Body:** COMP5330 Advanced Database Systems; <presenter names>; <session date>; Team 13, Week 13
- **Notes:** None (silent title slide; its 0.1 min is taken from unit 0.1)
- **Video min:** 0.1
- **Presenter:** C

### Slide 02 · O · Outline

- **Title:** Outline
- **Body:** Table: parts and video minutes (below)
- **Table:**

| Part | Video (min) |
|---|---|
| 0. Opening and map | 6.5 |
| 1. Learned indexes | 15.1 |
| 2. Bao: learned steering of a query optimizer | 17.8 |
| 3. LLMs as database interfaces | 10.0 |
| 4. DBMS-LLM integration strategies | 3.3 |
| 5. Synthesis | 2.5 |
| 6. Final quiz | 4.9 |
| 7. Closing | 0.7 |

- **Notes:** None (silent outline slide; its 0.1 min is taken from unit 0.1)
- **Video min:** 0.1
- **Presenter:** C

### Slide 03 · 0.1 · Bullets

- **Title:** A learned component adapts to your data; it can be faster but can also be wrong
- **Body:**
  - Keys 1 to 100 million: key 1,000,009 is at position 1,000,008.
  - A B-tree with 100 keys per page still walks four levels.
  - Known distribution: lookup cost goes from $O(\log n)$ to $O(1)$.
  - Real keys follow patterns that machine learning can find.
- **Notes:** §0.1 narration, from "Suppose your table" to "We draw the map first."
- **Video min:** 1.3
- **Presenter:** C

### Slide 04 · 0.2 · Table

- **Title:** Place components on the DBMS map, compute a search window, trace Bao, score text-to-SQL
- **Body:** Table: learning objectives (below)
- **Table:**

| After this lecture you can... | Course learning objective (CLO) | Part |
|---|---|---|
| explain why a range index is a model of the cumulative distribution of the keys, and compute the search window of a learned index from its error bounds | CLO2 | 1 |
| describe how a recursive model index and a hybrid index bound the lookup cost, and compare learned and traditional indexes on speed, size and updates | CLO1, CLO2 | 1 |
| explain how Bao steers a cost-based optimizer with hint sets, and trace one round of Thompson sampling on a table of run times | CLO3 | 2 |
| compute the execution accuracy (EX) and the valid efficiency score (VES) of predicted SQL, and sort text-to-SQL failures into the BIRD error types | CLO6 | 3 |
| place a learned or LLM component on the map of a DBMS, and compare the five DBMS-LLM integration strategies | CLO1, CLO6 | 0, 4, 5 |

- **Notes:** §0.2 narration, from "Each objective belongs" to "first slide to the last."
- **Video min:** 0.5
- **Presenter:** C
- **Build note:** The table is the slide body; keep all five rows at 14 pt.

### Slide 05 · 0.3 · Figure + bullets

- **Title:** Machine learning enters a DBMS in five groups: configuration, optimization, design, monitoring and security
- **Body:**
  - Learned configuration: tunes knobs, advises indexes and materialized views.
  - Learned optimization: cardinalities, costs, join orders or the whole optimizer.
  - Learned design: learned indexes, data structures, transaction scheduling.
  - Learned monitoring and security: performance, slow queries, sensitive data, SQL injection.
- **Figure:** `main-content-work/figures/F1_dbms_map.png`, figure left 60% (full size, left column highlighted), bullets right · Credit: "Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2."
- **Notes:** §0.3 narration (not the Read after the video block), from "Open any relational DBMS" to "the hardware changes."
- **Video min:** 2.1
- **Presenter:** C

### Slide 06 · 0.4 · Bullets

- **Title:** LLMs enter the map at the interface, optimizer, executor and configuration
- **Body:**
  - LLM for data (LLM4DATA): data manipulation, data analysis (NL2SQL), system optimization.
  - Yan et al. add the executor: an LLM runs inside a query.
  - LLM-based optimizers can need minutes per query; traditional ones need milliseconds.
  - The four papers map to storage (learned index), the optimizer (Bao), the interface (BIRD) and the whole system (Yan et al.).
- **Notes:** §0.4 narration, first part, from "Large language models (LLMs) enter" to "then the whole system."
- **Video min:** 1.6
- **Presenter:** C
- **Build note:** No figure on this slide; Figure F1 is on slide 0.3 and the narration refers to it. Split of unit 0.4: this slide takes the two paragraphs before the guiding questions.

### Slide 07 · 0.4-2 · Table

- **Title:** At each component we ask three guiding questions
- **Body:** Table: guiding questions T1 to T3 (below)
- **Table:**

| Question | What it asks |
|---|---|
| T1. What does the model predict? | The output of the learned part, and its input |
| T2. What limits the damage of a wrong prediction? | The mechanism that keeps the system correct or fast when the model is wrong |
| T3. Where does the training signal come from? | The data the model learns from, and what that data costs |

- **Notes:** §0.4 narration, second part, from "At each of the three components" to "We start there."
- **Video min:** 0.8
- **Presenter:** C

### Slide 08 · D1 · Divider

- **Title:** Part 1. Learned indexes
- **Body:** Storage and access methods, the design group of AI for DB (AI4DB). Source: Kraska et al. (2018).
- **Figure:** `main-content-work/figures/F1_dbms_map.png`, small inset, box "storage and access methods" highlighted · Credit: "Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2."
- **Notes:** Opening sentences of Part 1, from "On the map, Part 1" to "design group of AI4DB."
- **Video min:** 0.1
- **Presenter:** A

### Slide 09 · 1.1 · Figure + bullets

- **Title:** A B-tree maps a key to a page: a position prediction with an error of at most one page
- **Body:**
  - A B-tree maps a key to a page, inside which a local search finds the exact position.
  - Regression model: minimum error 0, maximum error the page size.
  - Any model with a similar error guarantee can replace the B-tree.
  - Setting: read-only, in-memory sorted array of fixed-size records.
- **Figure:** `main-content-work/figures/F2_btree_vs_model.png`, figure left 60%, bullets right · Credit: "Adapted from Kraska et al. (2018), Figure 1."
- **Notes:** §1.1 narration, from "You know how a B+ tree" to "the end of Part 1."
- **Video min:** 1.8
- **Presenter:** A

### Slide 10 · Q1 · Question

- **Title:** Check Q1
- **Body:** A B-tree indexes 100 million sorted records with 100 keys per page. In the language of a regression model, what are its minimum and maximum error, and how many levels does a lookup visit? Pause the video and answer
- **Notes:** The question of Check Q1, read aloud, then "Pause the video and answer"
- **Video min:** 0.2
- **Presenter:** A

### Slide 11 · A1 · Answer

- **Title:** Answer to check Q1
- **Body:** The minimum error is 0 and the maximum error is the page size, 100 positions: the tree says "the key is in this page". A lookup visits $\log_{100}(10^8) = 4$ levels: 100 million, 1 million, 10,000 and 100 before reaching the record.
- **Notes:** The answer to Q1 from "Answers to the checks of Part 1", from "The minimum error is 0" to "then the record."
- **Video min:** 0.4
- **Presenter:** A

### Slide 12 · 1.2 · Equation + bullets

- **Title:** A key's position equals N times the fraction of keys below it; an index therefore models the CDF
- **Body:**
  - $p = F(\text{key}) \cdot N$, where $F$ is the empirical CDF and $N$ is the number of keys.
  - The position of key 34 is 7: seven keys are smaller.
- **Table:**

| Position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Key | 3 | 5 | 6 | 8 | 11 | 12 | 30 | 34 | 36 | 41 | 43 | 46 |

- **Notes:** §1.2 narration, first part, from "What exactly must a model learn" to "fitting a straight line."
- **Video min:** 0.9
- **Presenter:** A
- **Build note:** Table full width on top, equation and bullets below.

### Slide 13 · 1.2-2 · Figure + bullets

- **Title:** One straight line fits the twelve keys only roughly because the keys form two clusters
- **Body:**
  - Model line $\hat p = \text{key}/4$ lies close to the least-squares line.
  - Least squares: $\hat p = 0.208 \cdot \text{key} + 0.735$.
  - Because the keys form two clusters (3 to 12 and 30 to 46), no single line fits all points.
- **Figure:** `main-content-work/figures/F3_cdf_line.png`, figure left 60%, bullets right · Credit: "Made for this lecture."
- **Notes:** §1.2 narration, second part, from "For the twelve keys, a least-squares" to "shrinks that gap."
- **Video min:** 0.8
- **Presenter:** A

### Slide 14 · 1.3 · Table + bullets

- **Title:** A learned index stores its largest over- and under-prediction and searches only that window
- **Body:**
  - Error $e = p - \hat p$: $e_{\min} = -1.5$, $e_{\max} = +2$.
  - Every stored key lies between $\hat p - 1.5$ and $\hat p + 2$.
  - For key 34, $\hat p = 8.5$ gives search positions 7 to 10.
  - Binary search: 2 comparisons, against 4 over all twelve keys.
- **Table:**

| Key | 3 | 5 | 6 | 8 | 11 | 12 | 30 | 34 | 36 | 41 | 43 | 46 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $\hat p = \text{key}/4$ | 0.75 | 1.25 | 1.5 | 2 | 2.75 | 3 | 7.5 | 8.5 | 9 | 10.25 | 10.75 | 11.5 |
| $e = p - \hat p$ | −0.75 | −0.25 | +0.5 | +1 | +1.25 | +2 | −1.5 | −1.5 | −1 | −1.25 | −0.75 | −0.5 |

- **Notes:** §1.3 narration, first part, from "A model that predicts position 8.5" to "and $\hat p + 2$."
- **Video min:** 1.2
- **Presenter:** A
- **Build note:** Table full width on top, bullets below.

### Slide 15 · 1.3-2 · Figure + bullets

- **Title:** The window also works for an absent key after one extra position because the line is monotonic
- **Body:**
  - Key 34: prediction 8.5, search positions 7 to 10, true position 7.
  - Absent key 13: its lower bound (first key at least 13) is key 30 at position 6, outside window 2 to 5.
  - Adding one extra position to the upper end repairs absent keys, giving positions 2 to 6.
  - This repair holds because the model line is monotonic: a larger key never gets a smaller prediction.
- **Figure:** `main-content-work/figures/F4_error_window.png`, figure left 60%, bullets right · Credit: "Made for this lecture."
- **Notes:** §1.3 narration, second part, from "Look up key 34." to "the repairs that the paper suggests."
- **Video min:** 1.3
- **Presenter:** A

### Slide 16 · 1.5 · Figure + bullets

- **Title:** A single neural network learns the overall CDF shape but is slow and misses the last positions
- **Body:**
  - 200 million log records, two layers of 32 neurons: about 80,000 ns per prediction.
  - A B-tree lookup took about 300 ns; binary search over the array about 900.
  - The slowdown comes from TensorFlow call overhead, the irregular last mile and multiplying every weight on each lookup.
  - Zoomed to 40 keys, the CDF becomes a staircase of irregular steps.
- **Figure:** `main-content-work/figures/F5_cdf_zoom.png`, figure full width, bullets below · Credit: "Adapted from Kraska et al. (2018), Figure 2. Synthetic data."
- **Notes:** §1.5 narration (not the Read after the video block), from "The authors first tried" to "need a different design."
- **Video min:** 2.3
- **Presenter:** A

### Slide 17 · 1.6 · Figure + bullets

- **Title:** A recursive model index uses a top model to pick one simple expert model, and the expert predicts the position
- **Body:**
  - $j = \left\lfloor \frac{M \cdot \hat p_1}{N} \right\rfloor$ picks the expert of the next stage.
  - Stage 1 uses $\hat p_1 = \text{key}/4$ and routes keys to $M = 2$ experts.
  - Key 3 goes to expert 0 ($j = 0$); key 30 goes to expert 1 ($j = 1$).
  - Keys below 24 go to expert 0, keys above to expert 1.
- **Figure:** `main-content-work/figures/F6_rmi.png`, figure left 60%, bullets right · Credit: "Adapted from Kraska et al. (2018), Figure 3."
- **Notes:** §1.6 narration, first part, from "Narrowing 100 million positions" to "so that you can recompute it:"
- **Video min:** 1.2
- **Presenter:** A
- **Build note:** Show the equation first, then the figure.

### Slide 18 · 1.6-2 · Figure + bullets

- **Title:** Two experts cut the error range from 3.5 positions to below one position
- **Body:**
  - The single line had an error range of 3.5 positions, whereas each expert stays below one position.
  - Key 34: expert 1 predicts 7.20, window $[6.83, 7.38]$, one position checked.
- **Figure:** `main-content-work/figures/F7_line_vs_rmi.png`, figure full width at top, then the table below, bullets at the bottom · Credit: "Made for this lecture."
- **Table:**

| Expert | Keys it receives | Its rounded line | Error range of the rounded line | Width |
|---|---|---|---|---|
| 0 | 3, 5, 6, 8, 11, 12 | $\hat p = 0.53 \cdot \text{key} - 1.46$ | $[-0.37, +0.28]$ | 0.65 |
| 1 | 30, 34, 36, 41, 43, 46 | $\hat p = 0.31 \cdot \text{key} - 3.34$ | $[-0.37, +0.18]$ | 0.55 |

- **Notes:** §1.6 narration, second part, from "The single line had an error range" to "address of the next model."
- **Video min:** 1.1
- **Presenter:** A
- **Build note:** Table at 14 pt; if the slide is too full, put the figure left 50% and the table right.

### Slide 19 · Q2 · Question

- **Title:** Check Q2
- **Body:** Look up key 41 in the two-stage RMI. Which expert does stage 1 choose, what does the expert predict, and which positions must the search check? Pause the video and answer
- **Notes:** The question of Check Q2, read aloud, then "Pause the video and answer"
- **Video min:** 0.2
- **Presenter:** A

### Slide 20 · A2 · Answer

- **Title:** Answer to check Q2
- **Body:** Stage 1 predicts $41/4 = 10.25$ and computes $\lfloor 2 \cdot 10.25 / 12 \rfloor = \lfloor 1.708 \rfloor = 1$; expert 1 therefore handles the key. Expert 1 predicts $0.31 \cdot 41 - 3.34 = 9.37$ with window $[9.00, 9.55]$, and the search checks only position 9 (key 41).
- **Notes:** The answer to Q2 from "Answers to the checks of Part 1", from "Stage 1 predicts" to "where key 41 is."
- **Video min:** 0.5
- **Presenter:** A

### Slide 21 · 1.7 · Bullets

- **Title:** A small B-tree replaces any expert with a large worst error; the index is therefore never much worse than a B-tree
- **Body:**
  - Train stage 1 on all keys and then train each expert on its routed keys.
  - Last-stage model with maximum absolute error above a threshold becomes a B-tree.
  - In the worst case, every expert becomes a B-tree and the hybrid behaves almost like a standard B-tree.
- **Notes:** §1.7 narration (not the Read after the video block), from "What happens if one region" to "almost exactly a B-tree."
- **Video min:** 0.9
- **Presenter:** A

### Slide 22 · 1.8 · Figure + bullets

- **Title:** A two-stage RMI was up to about 3 times faster than a tuned B-tree and up to two orders of magnitude smaller
- **Body:**
  - Map: lookup 265 to 82 ns, about 3.2 times faster; index 8.6 times smaller.
  - 10,000 experts: 0.15 MB, 87 times smaller, 98 ns per lookup.
  - Web timestamps follow class schedules, weekends and holidays, which shrinks the gain.
- **Figure:** `main-content-work/figures/F8_li_vs_btree.png`, figure right 55%, table left 45%, bullets below · Credit: "Data from Kraska et al. (2018), Figure 4."
- **Table:**

| Dataset | B-tree size (MB) | B-tree lookup (ns) | RMI size (MB) | RMI lookup (ns) |
|---|---|---|---|---|
| Map | 13.11 | 265 | 1.53 | 82 |
| Web | 12.98 | 260 | 1.53 | 144 |
| Log-normal | 12.46 | 263 | 1.53 | 152 |

- **Notes:** §1.8 narration (not the Read after the video block), first part, from "The main experiment compares" to "the gain shrinks."
- **Video min:** 1.0
- **Presenter:** A

### Slide 23 · 1.8-2 · Bullets

- **Title:** The gains hold for read-only data; inserts remain an open problem
- **Body:**
  - Gains hold for read-only, in-memory, sorted integer keys.
  - Kraska et al. did not test inserts because an insert can shift many positions and change the key distribution.
  - Data spread over disk pages breaks the assumption of one contiguous array.
  - Kraska et al. present learned indexes as "an entirely new research direction".
- **Notes:** §1.8 narration, second part, from "These gains hold" to "an entirely new research direction\"."
- **Video min:** 0.7
- **Presenter:** A

### Slide 24 · 1.11 · Table

- **Title:** Guiding questions for learned indexes
- **Body:** Table: guiding questions T1 to T3 for learned indexes (below)
- **Table:**

| Question | Learned index |
|---|---|
| T1. What does the model predict? | The position of a key in a sorted array, which is the CDF times N |
| T2. What limits the damage? | The stored minimum and maximum error and a local search; a B-tree replaces any expert whose error is too large; for learned Bloom filters (read after the video), an overflow Bloom filter |
| T3. Where does the signal come from? | The stored keys themselves: each key's position is its label, so training data costs nothing. The learned Bloom filter also needs non-keys, taken from past queries |

- **Notes:** Closing bridge paragraph of Part 1, from "The sorted keys supply training labels" to "one box up on the map." Unit 1.11 has no takeaway or narration; the answers to the checks and the discussion-board questions are on slides A1, A2 and B1.
- **Video min:** 0.5
- **Presenter:** A

### Slide 25 · D2 · Divider

- **Title:** Part 2. Bao: learned steering of a query optimizer
- **Body:** Optimizer. Source: Marcus et al. (2021).
- **Figure:** `main-content-work/figures/F1_dbms_map.png`, inset on the divider, optimizer box highlighted · Credit: "Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2."
- **Notes:** §2 opening paragraph (after the source line), from 'On the map, Part 2' to 'optimization group of AI4DB.'
- **Video min:** 0.1
- **Presenter:** B
- **Build note:** Figure F1 as a small inset at the right; highlight the optimizer box (ochre outline) and name it in the subtitle. The inset is not the full-size use of F1.

### Slide 26 · 2.1 · Figure + bullets

- **Title:** A cost-based optimizer picks a plan from estimated row counts
- **Body:**
  - PostgreSQL `EXPLAIN ANALYZE` prints the estimated and the actual rows of each node
  - The cost model runs on estimated rows, the cardinalities
  - In lab query q1, five filters on orders follow from one warehouse yet PostgreSQL multiplies them as if independent
  - `SET enable_nestloop = off` leads to hash joins, which run faster for this query
- **Figure:** `main-content-work/figures/F11_explain_analyze.png`, figure full width, bullets below · Credit: "Made for this lecture from the PostgreSQL plans of the lab."
- **Notes:** §2.1 narration, first two paragraphs, from 'You have seen `EXPLAIN` in PostgreSQL' to 'the figure prints both execution times.'
- **Video min:** 1.4
- **Presenter:** B
- **Build note:** Unit 2.1 takes two slides (2.1 and 2.1-2). The second slide has its own title (the second half of the takeaway), so no "(continued)" is added. The connection to a real system (PostgreSQL) stays in the first bullet.

### Slide 27 · 2.1-2 · Figure + bullets

- **Title:** The same switch makes one query 3 times faster and another almost 50 times slower
- **Body:**
  - Bao's Figure 1: JOB, 113 queries over the IMDb movie database
  - The table below compares three hint sets on two invented queries (run times in seconds)
  - Qb: H1 is 3 times faster; Qa: 47.5 times slower
  - Because no single hint set is best, the choice depends on the query
- **Figure:** `main-content-work/figures/F12_loop_join_hint.png`, figure top, table below, bullets right of the table · Credit: "Data from Marcus et al. (2021), Section 1."
- **Table:**

  | Query | H0: no hint (all operators on) | H1: disable nested-loop join | H2: disable hash join |
  |---|---|---|---|
  | Qa (selective; the loop join is right) | 2.0 | 95.0 | 2.1 |
  | Qb (rows under-estimated; the loop join is wrong) | 30.0 | 10.0 | 33.0 |

  (native PowerPoint table, reproduced exactly)
- **Notes:** §2.1 narration, remaining paragraphs, from 'Is switching nested loops off a general fix?' to 'the choice has to depend on the query.' (the sentence that introduces the table is included)
- **Video min:** 1.1
- **Presenter:** B
- **Build note:** Place F12 in the upper half at reduced height, the table below it; keep the table text at 14 pt or more.

### Slide 28 · 2.2 · Bullets

- **Title:** Earlier learned optimizers needed days of training, broke on change and picked plans 100 times slower
- **Body:**
  - Earlier systems replaced the cardinality estimator or the whole optimizer
  - Because each system replaced the optimizer, it had to relearn everything the traditional optimizer already knew
- **Notes:** §2.2 narration, from 'Earlier systems trained models' to 'everything the optimizer already knew.' (the Read after the video block is not included)
- **Video min:** 0.5
- **Presenter:** B

### Slide 29 · 2.3 · Bullets

- **Title:** Bao picks a hint set per query; every plan it runs is one the optimizer built
- **Body:**
  - A hint is a boolean flag, such as "disable nested-loop joins"
  - In PostgreSQL, hints are planner settings such as `enable_nestloop`
  - A hint set is a valid combination of flags; Bao's experiments use 48
  - Selecting one hint set keeps the choice to 48 plans, whereas mixing plan pieces across 5 relations gives on the order of $48 \cdot 2^5 = 1{,}536$ options
- **Notes:** §2.3 narration, from 'Bao takes the opposite position.' to 'options for a query over 5 relations.' (the Read after the video block is not included)
- **Video min:** 2.0
- **Presenter:** B

### Slide 30 · 2.4 · Bullets

- **Title:** Bao treats each hint set as a bandit arm and tries to keep its regret small
- **Body:**
  - Each hint set is an arm; each query is one round
  - Context: the plans the optimizer produces, one per hint set
  - Payout: the measured run time of the executed plan
  - Regret: how much slower the chosen plan was than the best
- **Notes:** §2.4 narration, from 'Picture a row of slot machines' to 'running Qa with H2 only 0.1 seconds.' (the Read after the video block is not included)
- **Video min:** 1.5
- **Presenter:** B

### Slide 31 · Q3 · Question

- **Title:** Check Q3
- **Body:** Without any model, what is the regret of always choosing H0, on Qa and on Qb? Which single hint set has the smallest total regret over one run of Qa and one run of Qb? Pause the video and answer
- **Notes:** The question of Check Q3 (§2.4), read aloud, then "Pause the video and answer"
- **Video min:** 0.3
- **Presenter:** B

### Slide 32 · A3 · Answer

- **Title:** Answer to check Q3
- **Body:** Always H0: regret 0 on Qa (H0 is best there) and 20 seconds on Qb, total 20. H1: 93 on Qa and 0 on Qb, total 93. H2: 0.1 on Qa and 23 on Qb, total 23.1. H0 has the smallest total yet still loses 20 seconds on every run of Qb. Choosing per query (H0 for Qa and H1 for Qb) gives regret 0.
- **Notes:** "Answers to the checks of Part 2", Q3 answer, from 'Always H0: regret 0 on Qa' to 'has regret 0.' (read aloud)
- **Video min:** 0.5
- **Presenter:** B
- **Build note:** The body is the answer verbatim, so its sentences exceed 12 words. Keep it at 18 pt or more in one text box.

### Slide 33 · 2.5a · Table + bullets

- **Title:** Thompson sampling draws a model at random, trying hint sets that might be best while dropping clearly bad ones
- **Body:**
  - Exploitation: run the plan that looks fastest so far
  - Exploration: sometimes run another plan, since the experience may be wrong
  - Thompson sampling draws model weights $\theta$ at random, given the experience $E$
  - Bootstrap: train on $|E|$ examples drawn with replacement
- **Table:**

  | Model of Qb's run times (s) | H0 | H1 | H2 | Picks |
  |---|---|---|---|---|
  | $\theta_1$ | 25.0 | 40.0 | 31.0 | H0 |
  | $\theta_2$ | 26.0 | 12.0 | 30.0 | H1 |
  | Average of the two | 25.5 | 26.0 | 30.5 | H0 |

  (native PowerPoint table, Qb run times under two models; the $\theta$ headers as equations)
- **Notes:** §2.5a narration, from 'Bao needs a rule that balances two goals.' to 'reflects how uncertain the data leaves the model.' (the sentence that introduces the table is included)
- **Video min:** 2.3
- **Presenter:** B
- **Build note:** Table left, bullets right. The unit has 2.4 minutes in the timing table; 0.1 is taken here so that the part sums to 17.8.

### Slide 34 · 2.5b · Figure + bullets

- **Title:** Exploring costs little when one hint set leads and saves much when sets are close and noisy
- **Body:**
  - Mean regret in seconds: H0 1,000, greedy 297, Thompson sampling 103
  - Greedy locked onto a worse hint set in 24.5% of simulations
  - Thompson sampling left only 0.3% of simulations still losing at the end
  - A toy simulation with invented run times shows the mechanism; Bao's benchmark results follow later
- **Figure:** `main-content-work/figures/F13_bandit_regret.png`, figure left 60%, bullets right · Credit: "Made for this lecture (simulation)."
- **Notes:** §2.5b narration, from 'Does exploration always pay?' through the end of the paragraph that begins 'Always running the default costs 2 seconds on every run' (the Read after the video block is not included)
- **Video min:** 1.9
- **Presenter:** B

### Slide 35 · 2.6 · Figure + bullets

- **Title:** Bao encodes each plan as a binary tree of short vectors without table or column names
- **Body:**
  - Binarization: each one-child node gets an empty null right child
  - Vectorization: operator one-hot plus the optimizer's cardinality and cost estimates
  - Because the vectors leave out table and column names, a schema change does not invalidate the model
- **Figure:** `main-content-work/figures/F14_plan_vectors.png`, figure full width, bullets below · Credit: "Adapted from Marcus et al. (2021), Figures 3 and 4."
- **Notes:** §2.6 narration, from 'To predict the run time of a plan' to 'the estimates change with it.' (the Read after the video block is not included)
- **Video min:** 1.2
- **Presenter:** B

### Slide 36 · 2.7 · Figure + bullets

- **Title:** Tree convolution slides filters over each parent and its two children to predict one run time
- **Body:**
  - A filter looks at a node and its two children
  - $\text{ReLU}(W_p x_{\text{parent}} + W_l x_{\text{left}} + W_r x_{\text{right}} + b)$
  - Three stacked convolution layers feed into dynamic pooling
  - Two fully connected layers output the predicted run time
- **Figure:** `main-content-work/figures/F15_tree_conv.png`, figure left 60%, bullets right · Credit: "Adapted from the description in Marcus et al. (2021), Section 3.1.2 and Figure 5."
- **Notes:** §2.7 narration, from 'An experienced engineer reads a plan' to 'to output the predicted run time.' (the Read after the video block is not included)
- **Video min:** 1.7
- **Presenter:** B
- **Build note:** The second bullet is an equation for the PowerPoint equation editor.

### Slide 37 · 2.8 · Figure + bullets

- **Title:** Bao plans once per hint set, runs a Thompson-sampled plan, retrains every n queries
- **Body:**
  - Retrain every $n = 100$ queries on the last $k = 2000$ results
  - Between retrainings Bao keeps the same sampled model; a bad choice can therefore repeat
- **Figure:** `main-content-work/figures/F16_bao_loop.png`, figure full width, bullets below · Credit: "Adapted from Marcus et al. (2021), Figure 2."
- **Notes:** §2.8 narration, from 'Classical Thompson sampling draws a new model' to 'until the next retraining.' (the Read after the video block is not included)
- **Video min:** 0.7
- **Presenter:** B

### Slide 38 · 2.9 · Figure + bullets

- **Title:** Bao halved cloud cost and cut 99th-percentile latency from 130 s to under 20 s
- **Body:**
  - On IMDb (N1-16 machine), cloud cost fell from $4.60 to $2.20, 52% lower including the GPU
  - From a cold start, Bao matched PostgreSQL within an hour and beat it within two
  - Q-error $\max(x/y, y/x) - 1$ (prediction $x$, true time $y$) peaked at 300% with no catastrophic plans
  - Bao needs many queries to learn from, a GPU for training and a cost-based optimizer that accepts hints
- **Figure:** `main-content-work/figures/F17_bao_results.png`, figure left 60%, bullets right · Credit: "Data from Marcus et al. (2021), Section 5.2 and Table 2."
- **Notes:** §2.9 narration, all paragraphs, from 'The experiments run three workloads' to 'a cost-based optimizer that accepts hints.' (the Read after the video block is not included)
- **Video min:** 1.4
- **Presenter:** B
- **Build note:** The check Q4 sits in the middle of the narration in the backbone; here the whole narration is on this slide and Q4 and A4 follow it.

### Slide 39 · Q4 · Question

- **Title:** Check Q4
- **Body:** Bao predicts 2 seconds for a plan that takes 8. What is its Q-error? Why does the Q-error treat over- and under-estimates the same way, while the plain ratio $x/y$ does not? Pause the video and answer
- **Notes:** The question of Check Q4 (§2.9), read aloud, then "Pause the video and answer"
- **Video min:** 0.3
- **Presenter:** B

### Slide 40 · A4 · Answer

- **Title:** Answer to check Q4
- **Body:** $\max(2/8, 8/2) - 1 = 4 - 1 = 3$, a Q-error of 300%, the same as predicting 8 for a plan that takes 2. The plain ratio would give 0.25 for one error and 4 for the other, as if under-estimating were a smaller mistake; Q-error measures both as "off by a factor of 4". Under the common definition without $-1$, both errors score 4.
- **Notes:** "Answers to the checks of Part 2", Q4 answer, from 'max(2/8, 8/2)' to 'both errors score 4.' (read aloud)
- **Video min:** 0.5
- **Presenter:** B
- **Build note:** The body is the answer verbatim, so its sentences exceed 12 words. Keep it at 18 pt or more in one text box.

### Slide 41 · 2.10 · Table

- **Title:** Guiding questions for Bao
- **Body:** None
- **Table:**

  | Question | Bao |
  |---|---|
  | T1. What does the model predict? | The run time of the plan that each hint set produces |
  | T2. What limits the damage? | The traditional optimizer still builds every candidate plan, so every choice is a valid plan; Thompson sampling stops choosing hint sets that are clearly bad |
  | T3. Where does the signal come from? | The measured run time of each executed query: one label per query, obtained by running it |

  (native PowerPoint table, reproduced exactly)
- **Notes:** Closing bridge paragraph of Part 2, from 'The index model and Bao both predict a number' to 'That is the setting of text-to-SQL.'
- **Video min:** 0.4
- **Presenter:** B
- **Build note:** Table full width. The unit has no takeaway line, so the title is the unit heading.

### Slide 42 · D3 · Divider

- **Title:** Part 3. LLMs as database interfaces
- **Body:** Interface. Source: Li et al. (2023), the BIRD benchmark.
- **Figure:** `main-content-work/figures/F1_dbms_map.png`, inset at the right, box "Interface" highlighted · Credit: "Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2."
- **Notes:** §3 opening, the paragraph after the source line, from "On the map, Part 3" to "LLM tasks of data analysis."
- **Video min:** 0.1
- **Presenter:** C
- **Build note:** Inset of Figure F1 (small, right); highlight only the interface box.

### Slide 43 · 3.1 · Equation + bullets

- **Title:** Text-to-SQL turns a question, the schema and extra knowledge into SQL for people who cannot write SQL
- **Body:**
  - $$Y = f(Q, D, K \mid \theta)$$
  - $Q$ question, $D$ database, $K$ external knowledge evidence, $Y$ SQL query, $\theta$ model parameters
  - Example: "What is the average salary of employees whose performance is poor?"
  - A text-to-SQL system writes the query; LLMs such as GPT-4 write SQL accurately enough for product features
- **Notes:** §3.1 Takeaway and narration, from "Text-to-SQL turns a question" to "the parameters of the model $f$." (the paragraph "A manager asks" and the paragraph "Li et al. state the task as a function" with its equation and "where" sentence).
- **Video min:** 0.8
- **Presenter:** C
- **Build note:** Equation centred with the PowerPoint equation editor; the four bullets below it.

### Slide 44 · 3.1-2 · Table + bullets

- **Title:** The example database of Part 3 has two tables and a salary column stored as text
- **Body:**
  - `salary` is stored as text, in the form `US$57,500.00`
  - Production databases often store numeric values in formatted text like this
- **Table:** Two tables, reproduced in full (native PowerPoint tables, the schema table above the employee table):

  | Table | Columns |
  |---|---|
  | `position` | `positionID`, `positiontitle` (Manager, Trainee, Analyst) |
  | `employee` | `em_id`, `last_name`, `salary`, `performance`, `positionID` |

  | em_id | last_name | salary | performance | positionID |
  |---|---|---|---|---|
  | 1 | Milgrom | US$57,500.00 | Average | 1 (Manager) |
  | 2 | Adams | US$19,500.00 | Poor | 2 (Trainee) |
  | 3 | Wood | US$69,000.00 | Excellent | 1 (Manager) |
  | 4 | Tran | US$42,000.00 | Poor | 3 (Analyst) |
  | 5 | Nguyen | US$75,000.00 | Excellent | 3 (Analyst) |

- **Notes:** §3.1 narration, from "Our running example for Part 3" to "formatted text like this."
- **Video min:** 0.7
- **Presenter:** C
- **Build note:** Table full width, bullets below. Table text at 14 pt.

### Slide 45 · 3.2 · Table + bullets

- **Title:** Spider accuracy rose from 53.5% to 85.3%, but BIRD adds dirty values, outside knowledge and efficiency
- **Body:**
  - Spider is the most widely used earlier text-to-SQL benchmark; those scores show its best execution accuracy three years apart
  - Spider databases average about 2,000 rows each; BIRD's average 549,000
- **Table:** Table 1 of main-content.md §3.2, reproduced in full (native PowerPoint table), label "Table 1." Credit: "Adapted from Li et al. (2023), Figure 1."

  | Challenge | Example question | What the correct SQL needs |
  |---|---|---|
  | Dirty values | "What is the average salary of the worst performing managers?" | Salaries are text such as `US$57,500.00`; the SQL must strip `US$` and the commas and convert the rest to a number before `AVG` |
  | External knowledge | "How many accounts are eligible for loans in New York City?" | A fact from outside the schema: only accounts of type `OWNER` are eligible |
  | Efficiency | "Among the coaches who have served more than 2 NBA teams, ..." | Two correct queries return the same rows; one runs in 22.4 s, the other, written with `EXISTS`, in 4.0 s |

- **Notes:** §3.2 Takeaway and first narration paragraph, from "On the Spider benchmark" (the Takeaway) to "one example of each."
- **Video min:** 0.7
- **Presenter:** C
- **Build note:** Table full width, bullets below; the table label and credit line under the table.

### Slide 46 · 3.2-2 · Bullets

- **Title:** A wrong query can run without an error and return 0.0 where the answer is 30,750
- **Body:**
  - `AVG(salary)` on the text column answers 0.0, without an error
  - SQLite reads the text `US$19,500.00` as the number 0
  - `AVG(CAST(REPLACE(SUBSTR(salary, 4), ',', '') AS REAL))` answers 30,750
  - A user who does not read the SQL has no sign that it is wrong
- **Notes:** §3.2 narration, the last paragraph, from "Our running example reproduces the first problem." to "no sign that it is wrong."
- **Video min:** 0.8
- **Presenter:** C
- **Build note:** Show the two queries in a monospaced box if the builder allows it; otherwise as inline code in the bullets (the brief allows Inter only, so keep Inter).

### Slide 47 · 3.3 · Bullets

- **Title:** BIRD has 12,751 question-SQL pairs over 95 real databases, each SQL written twice and expert-checked
- **Body:**
  - The databases hold 33.4 GB in 37 domains
  - Kaggle 32%, CTU Prague Relational Learning Repository 48%, open tables 20%
  - 69 databases for training, 11 for development, 15 for a hidden test set
  - A description file per database explains abbreviated columns and coded values
- **Notes:** §3.3 Takeaway and narration, from "BIRD has 12,751 question-SQL pairs" to "explains coded values." (the block "Read after the video" is not in the notes).
- **Video min:** 0.7
- **Presenter:** C

### Slide 48 · 3.4 · Equation + bullets

- **Title:** Execution accuracy (EX) counts predictions whose result equals the gold result; VES scales credit by speed
- **Body:**
  - $$\text{EX} = \frac{1}{N} \sum_{n=1}^{N} \mathbb{1}(V_n = \hat V_n)$$
  - $V_n$ gold result, $\hat V_n$ predicted result, $N$ questions; $\mathbb{1}$ is 1 when the results are equal, else 0
  - Gold query: the reference SQL written by the annotators
  - Results are compared as sets: row order and duplicate rows do not count
- **Notes:** §3.4 Takeaway and first narration paragraph, from "Execution accuracy (EX) counts" to "duplicate rows do not count."
- **Video min:** 0.5
- **Presenter:** C
- **Build note:** Equation with the PowerPoint equation editor, centred. This unit is the first of three slides (3.4, 3.4-2, 3.4-3) plus check Q5 and its answer.

### Slide 49 · 3.4-2 · Equation + bullets

- **Title:** VES rewards speed: a correct prediction can score above 1, a slow one below 1
- **Body:**
  - $$\text{VES} = \frac{1}{N} \sum_{n=1}^{N} \mathbb{1}(V_n = \hat V_n) \cdot \sqrt{\frac{T(Y_n)}{T(\hat Y_n)}}$$
  - $T(\cdot)$ is the measured run time; $Y_n$ is the gold query, $\hat Y_n$ the predicted one
  - A prediction scores only if it is correct, by the square root of its speed ratio
  - As fast as gold scores 1; twice as fast scores $\sqrt 2 = 1.414$; four times slower scores 0.5
- **Notes:** §3.4 narration, from "The valid efficiency score adds speed." to "four times slower scores 0.5." (the block "Read after the video" is not in the notes).
- **Video min:** 0.6
- **Presenter:** C
- **Build note:** Equation with the PowerPoint equation editor, centred.

### Slide 50 · 3.4-3 · Table + bullets

- **Title:** A slow correct prediction lowers VES but not EX: on four predictions, EX is 0.5 and VES is 0.375
- **Body:**
  - Because two of four predictions are correct, $\text{EX} = 2/4 = 0.5$
  - $\text{VES} = (1 + 0.5)/4 = 0.375$
  - Question 4 is right but four times slower: VES takes half its credit away
- **Table:** Table 2 of main-content.md §3.4, reproduced in full (native PowerPoint table), label "Table 2. Four predicted queries on the employee database." Credit: "Made for this lecture."

  | # | Question | Predicted SQL | Result vs gold | Gold time | Predicted time | Hit | $\sqrt{T(Y)/T(\hat Y)}$ |
  |---|---|---|---|---|---|---|---|
  | 1 | How many employees are managers? | Same as gold (`COUNT(*)` with a join on `position`) | 2 = 2 | 0.04 s | 0.04 s | 1 | 1.00 |
  | 2 | Average salary of employees with poor performance? | `AVG(salary)` on the text column | 0.0 ≠ 30,750 | 0.05 s | 0.05 s | 0 | (not counted) |
  | 3 | Last names of employees eligible for a bonus? (evidence: eligible means `performance = 'Excellent'`) | `WHERE performance <> 'Poor'` | Milgrom, Nguyen, Wood ≠ Nguyen, Wood | 0.03 s | 0.03 s | 0 | (not counted) |
  | 4 | Which analysts earn more than the average salary? | A join on `position` by title, with the correct salary conversion | Nguyen = Nguyen | 0.90 s | 3.60 s | 1 | 0.50 |

- **Notes:** §3.4 narration, from "Here are four questions on our running database" to "takes half its credit away." (the table caption is not in the notes).
- **Video min:** 0.6
- **Presenter:** C
- **Build note:** Table full width, bullets below; table text at 14 pt, the eight columns in one table. Checks Q5 and Q6 use this table.

### Slide 51 · Q5 · Question

- **Title:** Check Q5
- **Body:**
  - Suppose the model fixes question 2 with the correct salary conversion at the same run time as the gold query. What are the new EX and VES? What would the reward of question 4 be if its predicted query ran in 0.45 s instead of 3.60 s?
  - Pause the video and answer
- **Notes:** §3.4 Check Q5, from "Suppose the model fixes question 2" to "instead of 3.60 s?"
- **Video min:** 0.2
- **Presenter:** C
- **Build note:** Check Q5 uses rows 2 and 4 of Table 2 (slide 3.4-3). Show those two rows with the header row of Table 2 as a native table below the question, at 14 pt.

### Slide 52 · A5 · Answer

- **Title:** Answer to check Q5
- **Body:**
  - Because three of four predictions are correct, $\text{EX} = 3/4 = 0.75$.
  - The VES is $(1 + 1 + 0 + 0.5)/4 = 0.625$.
  - At 0.45 s, question 4 scores $\sqrt{0.90/0.45} = \sqrt 2 = 1.414$ (above 1) because it beats the gold query.
- **Notes:** "Answers to the checks of Part 3", Q5, from "Three of four are correct" to "beats the gold query."
- **Video min:** 0.4
- **Presenter:** C
- **Build note:** Equations with the PowerPoint equation editor.

### Slide 53 · 3.5 · Figure + bullets

- **Title:** GPT-4 with evidence reached 54.89% execution accuracy against 92.96% for humans on BIRD's test set
- **Body:**
  - Evidence helps every model, from 5.83 to 20.01 points
  - GPT-4's VES was 60.77 against 90.27 for humans
- **Figure:** `main-content-work/figures/F18_bird_ex.png`, left 60% · Credit: "Data from Li et al. (2023), Table 2."
- **Notes:** §3.5 Takeaway and narration, from "On BIRD's test set, GPT-4 with evidence" to "the gap that the paper measured." (the Figure F18 block text and the block "Read after the video" are not in the notes).
- **Video min:** 1.4
- **Presenter:** C
- **Build note:** Figure left 60%, bullets right.

### Slide 54 · 3.6 · Figure + bullets

- **Title:** In 500 sampled ChatGPT errors, 41.6% were wrong schema linking, 40.8% misread content, 17.6% misused evidence
- **Body:**
  - Wrong schema linking: a question word tied to the wrong column or table
  - Misunderstood database content: a column placed in a table that lacks it
  - Misunderstood evidence: the model received the right hint and applied it wrongly
- **Figure:** `main-content-work/figures/F19_bird_errors.png`, left 60% · Credit: "Data from Li et al. (2023), Section 6.6."
- **Notes:** §3.6 Takeaway and narration, from "In 500 sampled ChatGPT errors" to "ranking or arithmetic."
- **Video min:** 1.5
- **Presenter:** C
- **Build note:** Figure left 60%, bullets right.

### Slide 55 · Q6 · Question

- **Title:** Check Q6
- **Body:**
  - On the example database of Part 3, sort each wrong prediction into one of the three error groups.
  - (a) "How many employees are managers?" predicted as `SELECT COUNT(*) FROM employee WHERE positiontitle = 'Manager'`.
  - (b) "Which employees have poor performance?" predicted as `SELECT last_name FROM employee WHERE salary = 'Poor'`.
  - (c) Question 3 of Table 2, with the evidence "eligible means `performance = 'Excellent'`", predicted as `WHERE performance <> 'Poor'`.
  - Pause the video and answer
- **Notes:** §3.6 Check Q6, from "On the example database of Part 3, sort each wrong prediction" to "predicted as `WHERE performance <> 'Poor'`."
- **Video min:** 0.3
- **Presenter:** C
- **Build note:** Check Q6 uses Table 2 (slide 3.4-3), part (c) refers to its question 3. Show the header row and row 3 of Table 2 as a native table below the question, at 14 pt.

### Slide 56 · A6 · Answer

- **Title:** Answer to check Q6
- **Body:**
  - (a) Misunderstood database content: because `positiontitle` belongs to `position` and `employee` has no such column, the model recalled the structure wrongly (like the paper's example of a column in the wrong table).
  - (b) Wrong schema linking: the columns exist, but the model tied the word "performance" to `salary` instead of `performance`.
  - (c) Misunderstood evidence: the evidence said "eligible means Excellent", and the query used "not Poor".
- **Notes:** "Answers to the checks of Part 3", Q6, from "(a) Misunderstood database content" to "the query used "not Poor"."
- **Video min:** 0.5
- **Presenter:** C
- **Build note:** Verbatim text, three paragraphs; if it does not fit at 18 pt, split after (a) into slide A6-2 with the same title and "(continued)", dividing the 0.5 min as 0.3 and 0.2.

### Slide 57 · 3.8 · Table

- **Title:** Guiding questions for text-to-SQL
- **Body:** Table: see Table field
- **Table:** The table of main-content.md §3.8, reproduced in full (native PowerPoint table):

  | Question | LLM text-to-SQL (BIRD) |
  |---|---|
  | T1. What does the model predict? | A whole SQL query, from the question, the schema and the evidence |
  | T2. What limits the damage? | The weakest of the three: the query either stops with an error or returns a result that the DBMS does not check against user intent; specialist evidence reduces errors. GPT-4 reaches 54.89% against 92.96% for humans |
  | T3. Where does the signal come from? | Pretraining on text and code, examples in the prompt, or fine-tuning on question-SQL pairs written by people, which are expensive |

- **Notes:** §3.8 has no Takeaway; the slide uses the closing bridge paragraph of Part 3, from "The three papers placed models at three boxes" to "the survey of Yan et al. (2025) maps them."
- **Video min:** 0.2
- **Presenter:** C
- **Build note:** Table full width. The title is the unit heading because §3.8 has no Takeaway line.

### Slide 58 · D4 · Divider

- **Title:** Part 4. DBMS-LLM integration strategies
- **Body:** Whole system. Source: Yan et al. (2025).
- **Figure:** `main-content-work/figures/F1_dbms_map.png`, inset at the right, the frame around the whole system highlighted · Credit: "Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2."
- **Notes:** §4 opening, the paragraph after the source line, from "On the map, Part 4" to "the frame around the whole system."
- **Video min:** 0.1
- **Presenter:** D
- **Build note:** Inset of Figure F1 (small, right); highlight the whole-system frame, not a single box.

### Slide 59 · 4.1 · Bullets

- **Title:** DBMS and LLM are complementary: exact, fast plans against language skills; products combine them
- **Body:**
  - A DBMS gives exact answers, transactions and fast plans over structured data
  - An LLM reads and writes language and unstructured data
  - An LLM is slow, opaque and can be wrong
  - Yan et al. expect companies to run both as "dual infrastructures"
- **Notes:** §4.1 Takeaway and narration, from "A DBMS gives exact answers" to "natural-language understanding." (the block "Read after the video" is not in the notes).
- **Video min:** 0.4
- **Presenter:** D

### Slide 60 · 4.2 · Bullets

- **Title:** Inside a DBMS an LLM can enter as interface, optimizer or executor; whole systems fall into five strategies
- **Body:**
  - LLM as interface: text-to-SQL, Part 3
  - LLM as optimizer: rewrites queries, enumerates join orders or chooses plans
  - LLM as executor: a user-defined function (UDF) inside SQL or a native operator of the plan
  - FlockMTL adds LLM functions to the DuckDB engine
- **Notes:** §4.2 Takeaway and first narration paragraph, from "Inside a DBMS an LLM can enter" to "inside an ordinary `SELECT`."
- **Video min:** 0.5
- **Presenter:** D

### Slide 61 · 4.2-2 · Figure + bullets

- **Title:** The five strategies differ in which side drives the work and how tightly the two are coupled
- **Body:**
  - A design has three dimensions: purpose, system layer or endpoint, degree of coupling
  - Five strategies: DB-first, LLM-first, middle layer, pipe-connected, platform-based
- **Figure:** `main-content-work/figures/F20_integration_map.png`, full width · Credit: "Adapted from Yan et al. (2025), Figure 1 and Table 3."
- **Notes:** §4.2 narration, the second paragraph, from "Across whole systems, the survey describes a design" to "the survey's definition of each strategy." (the Figure F20 block text is not in the notes).
- **Video min:** 0.6
- **Presenter:** D
- **Build note:** Figure full width, bullets below.

### Slide 62 · 4.2-3 · Table + bullets

- **Title:** Each integration strategy sets which side controls execution and has different weaknesses
- **Body:**
  - The survey calls its categories non-orthogonal: a real system often mixes two
- **Table:** The strategy table of main-content.md §4.2, reproduced in full (native PowerPoint table). The second column is our summary of the survey's definitions.

  | Strategy | Which side drives the work | Example from the survey | Two of the weaknesses the survey lists |
  |---|---|---|---|
  | DB-first | The DBMS; the LLM is a component or an operator | LLM functions in DuckDB (FlockMTL); text-to-SQL front ends | Limited context window (the maximum text an LLM reads at once); database constraints limit the LLM |
  | LLM-first | The LLM; the DBMS is a backend or cache | A chat assistant that stores and retrieves data through a database | Wrong SQL or invented answers; weak access control |
  | Middle layer | An orchestration layer, a program that routes requests and data between the two (for example the LangChain library) | Tools that turn user intent into SQL and pass results back | More complexity; harder to debug |
  | Pipe-connected | Neither; data flows between them | Streaming pipelines (Kafka and Flink, systems that move and process event streams) that feed LLM steps | Latency; state and recovery across stages |
  | Platform-based | The cloud provider | Snowflake Cortex, Oracle and Google cloud services | Vendor lock-in; little transparency |

- **Notes:** §4.2 narration, the last paragraph, from "The survey calls its categories non-orthogonal" to "a pipeline to an external LLM service."
- **Video min:** 0.7
- **Presenter:** D
- **Build note:** Table full width, bullet below; table text at 14 pt.

### Slide 63 · 4.4 · Bullets

- **Title:** Traditional optimizers cannot estimate an LLM operator's cost, and an LLM in control loses DBMS guarantees
- **Body:**
  - DB-first: an LLM operator is slow, variable in cost, non-deterministic
  - A traditional cost model cannot place it in a join order
  - LLM-first: gives up the optimizer and the declarative control of SQL
  - Correctness, efficiency and completeness of an answer are hard to guarantee
- **Notes:** §4.4 Takeaway and narration, from "Traditional optimizers cannot estimate" to "the risk of the whole system."
- **Video min:** 1.0
- **Presenter:** D

### Slide 64 · D5 · Divider

- **Title:** Part 5. Synthesis
- **Body:**
- **Figure:** `main-content-work/figures/F1_dbms_map.png`, inset at the right, the three paper badges highlighted (learned index, Bao, BIRD) · Credit: "Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2."
- **Notes:** None (Part 5 has no opening text).
- **Video min:** 0.1
- **Presenter:** D
- **Build note:** Inset of Figure F1 (small, right); highlight all three paper badges.

### Slide 65 · 5.1 · Table + bullets

- **Title:** In our reading, a learned component helps more when the system around it catches its mistakes
- **Body:**
  - Put a model where its errors are cheap to detect and repair and build the detection in
  - Because the three papers measure different metrics, this comparison shows a pattern across three cases
- **Table:** Table 3 of main-content.md §5.1, reproduced in full (native PowerPoint table), label "Table 3. The three papers on the guiding questions." Credit: "Made for this lecture."

  | Question | Learned index | Bao | LLM text-to-SQL (BIRD) |
  |---|---|---|---|
  | Place on the map | Storage and access methods | Optimizer | Interface |
  | T1. What does the model predict? | The position of a key: the CDF times N | The run time of the plan of each hint set | A whole SQL query from question, schema and evidence |
  | T2. What limits the damage? | Stored error bounds and a local search; a B-tree fallback | The optimizer builds every candidate, so every choice is a valid plan; bad hint sets stop being tried | Little: an error stops an invalid query, whereas a wrong result passes without a DBMS check; specialist evidence helps |
  | T3. Where does the signal come from? | The stored keys, free | One measured run time per executed query | Pretraining, prompts, or expensive human-written pairs |
  | Result in the paper | Up to about 3 times faster and up to two orders of magnitude smaller, on read-only data | Half the cloud cost in dollars of PostgreSQL's optimizer, a much shorter tail | 54.89% against 92.96% for humans |

- **Notes:** §5.1 Takeaway and narration, from "In our reading of the three papers" to "and building the detection in."
- **Video min:** 1.2
- **Presenter:** D
- **Build note:** Table full width; table text at 14 pt, first column narrow; bullet below.

### Slide 66 · 5.2 · Bullets

- **Title:** Skip the model when data changes faster than retraining, no fallback bounds it, or errors go undetected
- **Body:**
  - Learned indexes were tested only on read-only data
  - Bao needs many queries to learn from and a GPU for training
  - Text-to-SQL assumes someone can tell a wrong answer from a right one
  - When a condition fails, the hand-built component is the safer choice
- **Notes:** §5.2 Takeaway and narration, from "Skip the model when the data or workload" to "is the safer choice."
- **Video min:** 1.2
- **Presenter:** D

### Slide 67 · D6 · Divider

- **Title:** Part 6. Final quiz
- **Body:**
- **Notes:** §6 introduction, from "Eight questions, one or two per part." to "reads the answers and explanations."
- **Video min:** 0.1
- **Presenter:** D

### Slide 68 · QZ1 · Quiz

- **Title:** Questions 1 and 2
- **Body:**
  - 1. Multiple choice. In the map of Li, Zhou and Cao (2021), which group of AI for DB contains learned indexes, and which group contains learned join-order selection?
    - A. Configuration; monitoring.
    - B. Design; optimization.
    - C. Optimization; design.
    - D. Security; configuration.
  - 2. Calculation. The model $\hat p = \text{key}/4$ has minimum error $-1.5$ and maximum error $+2$ on the twelve running keys (3, 5, 6, 8, 11, 12, 30, 34, 36, 41, 43, 46). Which positions must a lookup of the stored key 43 search?
- **Notes:** §6 questions 1 and 2, from "Multiple choice. In the map of Li, Zhou and Cao (2021)" to "the stored key 43 search?"
- **Video min:** 0.6
- **Presenter:** D

### Slide 69 · QZ2 · Quiz

- **Title:** Questions 3 and 4
- **Body:**
  - 3. Multiple choice. Why does the recursive model index use a second stage of models?
    - A. The first model cannot run on a CPU.
    - B. One model fits the overall shape of the CDF easily but needs to be very large to get the last few hundred positions right; experts that each see a small region can.
    - C. The second stage sorts the keys.
    - D. The second stage stores the records.
  - 4. Multiple choice. For each query, what does Bao choose?
    - A. The join order.
    - B. A set of optimizer hints, from which the traditional optimizer builds the plan.
    - C. The cardinality estimate of each operator.
    - D. A rewrite of the SQL text.
- **Notes:** §6 questions 3 and 4, from "Multiple choice. Why does the recursive model index" to "D. A rewrite of the SQL text."
- **Video min:** 0.7
- **Presenter:** D

### Slide 70 · QZ3 · Quiz

- **Title:** Questions 5 and 6
- **Body:**
  - 5. Calculation. For query Qa (true times: H0 2.0 s, H1 95.0 s, H2 2.1 s), Thompson sampling draws a model that predicts H0 2.5 s, H1 1.8 s, H2 2.4 s. Which hint set does Bao run, and what is the regret?
  - 6. Calculation. Five predicted queries: numbers 1, 2 and 4 are correct, numbers 3 and 5 are wrong. The gold and predicted run times of the correct ones are (1 s, 1 s), (2 s, 0.5 s) and (4 s, 16 s). Compute EX and VES.
- **Notes:** §6 questions 5 and 6, from "Calculation. For query Qa" to "Compute EX and VES."
- **Video min:** 0.6
- **Presenter:** D

### Slide 71 · QZ4 · Quiz

- **Title:** Questions 7 and 8
- **Body:**
  - 7. Multiple choice. An LLM chat assistant is the main application. With no separate orchestration program, it decides on its own when to query a database and uses the rows in its answer. Which integration strategy of the survey fits best?
    - A. DB-first. B. LLM-first. C. Middle layer. D. Pipe-connected.
  - 8. Short answer. Of the learned index, Bao and LLM text-to-SQL, which has the weakest guard against a wrong prediction and why?
- **Notes:** §6 questions 7 and 8, from "Multiple choice. An LLM chat assistant" to "against a wrong prediction and why?"
- **Video min:** 0.5
- **Presenter:** D
- **Build note:** After this slide the presenter asks the viewer to pause; QZA1 follows.

### Slide 72 · QZA1 · Answer

- **Title:** Answers 1 and 2
- **Body:**
  - 1. B. Learned indexes belong to learned database design, and join-order selection to learned database optimization.
  - 2. Because $\hat p = 43/4 = 10.75$ gives range $[9.25, 12.75]$, the search covers positions 10 and 11 (position 12 does not exist). Key 43 is at position 10. For a stored key the plain window suffices; the extra position is needed only for keys that are not stored.
- **Notes:** §6 "Quiz answers" 1 and 2, from "B. Learned indexes belong to learned database design" to "for keys that are not stored."
- **Video min:** 0.5
- **Presenter:** D
- **Build note:** Equations with the PowerPoint equation editor.

### Slide 73 · QZA2 · Answer

- **Title:** Answers 3 and 4
- **Body:**
  - 3. B. The top model routes each key to an expert that fits the fine detail of its own region. Option A is false because Kraska et al. run all models on a CPU. Sorting keys (C) and storing records (D) are not tasks of the index model.
  - 4. B. Bao steers the optimizer by picking a hint set; the traditional optimizer still chooses the join order and operators. Bao leaves cardinality estimates (C) and the SQL text (D) unchanged.
- **Notes:** §6 "Quiz answers" 3 and 4, from "B. The top model routes" to "the SQL text (D) unchanged."
- **Video min:** 0.5
- **Presenter:** D

### Slide 74 · QZA3 · Answer

- **Title:** Answers 5 and 6
- **Body:**
  - 5. The sampled model predicts H1 as fastest (1.8 s) and so Bao runs H1. It takes 95.0 s while H0 takes 2.0 s, giving a regret of 93.0 s from exploring an uncertain hint set. Bao adds the 95-second run to its experience after execution. After the next retraining (every 100 queries in the paper), the new model has seen this run and is unlikely to pick H1 as fastest for Qa again.
  - 6. EX $= 3/5 = 0.60$. The rewards are $\sqrt{1/1} = 1$, $\sqrt{2/0.5} = 2$ and $\sqrt{4/16} = 0.5$; VES is therefore $(1 + 2 + 0.5)/5 = 0.70$. VES is higher than EX here because one prediction beat the gold query.
- **Notes:** §6 "Quiz answers" 5 and 6, from "The sampled model predicts H1 as fastest" to "beat the gold query."
- **Video min:** 0.8
- **Presenter:** D
- **Build note:** Equations with the PowerPoint equation editor. Verbatim text; about 115 words, so allow the body 18 pt in two paragraphs.

### Slide 75 · QZA4 · Answer

- **Title:** Answers 7 and 8
- **Body:**
  - 7. B. The LLM drives the work and the DBMS is its tool. The survey's categories overlap, and its middle-layer examples include tools that turn user intent into SQL. The stem rules out C because no orchestration program runs between them.
  - 8. LLM text-to-SQL. The learned index checks its prediction with a local search inside stored error bounds, and Bao runs only plans that the optimizer built. In contrast, a predicted query that runs and returns a wrong result passes without any DBMS check.
- **Notes:** §6 "Quiz answers" 7 and 8, from "B. The LLM drives the work" to "without any DBMS check."
- **Video min:** 0.6
- **Presenter:** D

### Slide 76 · D7 · Divider

- **Title:** Part 7. Closing
- **Body:**
- **Notes:** None (Part 7 has no opening text).
- **Video min:** 0.1
- **Presenter:** D

### Slide 77 · 7.1 · Closing

- **Title:** Ask your questions on the Canvas discussion board and give two minutes of anonymous feedback
- **Body:**
  - Feedback form: <feedback form link>
  - Canvas discussion board: <Canvas discussion board link>
  - Presenters: <presenter A name>, <presenter B name>, <presenter C name>, <presenter D name>
  - Copy SQL and code from the .pptx file of the slides; text copied from the PDF can lose characters
- **Notes:** §7.1 Takeaway and narration, from "Ask your questions on the Canvas discussion board" to "the setup and the core tasks."
- **Video min:** 0.6
- **Presenter:** D
- **Build note:** The video ends on this slide. The team replaces the three placeholders when the form and the board exist; the same feedback link goes into the description of the video.

## Read after the video

Material that the video does not narrate. Each slide has the words "Read after the video" in the footer.

### Slide 78 · R-0.3 · Bullets

- **Title:** Li, Zhou and Cao (2021) also cover the reverse direction, DB for AI
- **Body:** The tutorial of Li, Zhou and Cao (2021) also covers the reverse direction, DB for AI, which uses database techniques to train and serve models.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** C

### Slide 79 · R-1.4 · Bullets

- **Title:** A model beats a B-tree page if it narrows the search more than 100-fold for about 400 operations
- **Body:**
  - Four levels, each narrowing the range 100-fold: precision gain 1/100 per page.
  - A page costs about 50 cycles: about $50 \times 8 = 400$ arithmetic operations.
  - A linear model therefore fits within 400 operations; a large neural network does not.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** A
- **Build note:** Unit 1.4 condensed from two paragraphs to three bullets.

### Slide 80 · R-1.5 · Bullets

- **Title:** The Learning Index Framework runs a simple model in about 30 nanoseconds
- **Body:** Kraska et al.'s Learning Index Framework (LIF) does not call TensorFlow at lookup time; it extracts the trained weights and writes C++ code for the model.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** A

### Slide 81 · R-1.7 · Bullets

- **Title:** Training a simple RMI takes seconds, and the B-tree fallback gave no significant benefit on integer data
- **Body:** Training is cheap for linear models: a few seconds for a simple RMI over 200 million records. On the integer datasets of the paper the authors report no significant benefit from hybrids; on strings, hybrids help.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** A

### Slide 82 · R-1.8 · Bullets

- **Title:** On strings, learned indexes were at best slightly faster than the B-tree
- **Body:** On a string dataset, the plain learned indexes were slower than the B-tree, and only one of the four hybrid configurations and a quaternary-search variant were slightly faster.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** A

### Slide 83 · R-1.9 · Figure + bullets

- **Title:** A CDF model scaled to the number of slots is a hash function that spreads keys evenly
- **Body:**
  - With as many slots as keys, a random hash puts 35.3% of Map keys into conflict.
  - On the twelve running keys in twelve slots, a random hash causes five conflicts, whereas the RMI causes none.
  - Learned hashing lowered conflicts from 35.3% to 7.9% on Map, 35.3% to 24.7% on Web and 35.4% to 25.9% on log-normal.
  - The model adds 25 to 40 nanoseconds per key and helps most when resolving conflicts is slow.
- **Figure:** `main-content-work/figures/F9_hash_conflicts.png`, figure left 60%, bullets right · Credit: "Right panel: data from Kraska et al. (2018), Figure 8. Left panel: made for this lecture."
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** A
- **Build note:** Unit 1.9 condensed to four bullets.

### Slide 84 · R-1.10 · Figure + bullets

- **Title:** A learned Bloom filter backs a classifier with a small Bloom filter to prevent false negatives
- **Body:**
  - Classifier $f(x)$ with threshold $\tau$; keys scoring below $\tau$ go to an overflow filter.
  - A lookup checks the classifier and then the overflow filter; the filter therefore finds every stored key.
  - $\text{FPR}_O = \text{FPR}_\tau + (1 - \text{FPR}_\tau)\,\text{FPR}_B$; both at half of 1%: 0.998%.
  - 1.7 million phishing URLs: 2.04 MB for a Bloom filter, 1.31 MB learned, 36% less.
- **Figure:** `main-content-work/figures/F10_learned_bloom.png`, figure full width, bullets below · Credit: "Adapted from Kraska et al. (2018), Figure 9."
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** A
- **Build note:** Unit 1.10 condensed to four bullets.

### Slide 85 · R-2.2 · Bullets

- **Title:** Earlier learned optimizers failed in three ways: sample efficiency, brittleness and tail catastrophe
- **Body:**
  - Marcus et al., who built earlier learned optimizers, identify sample efficiency, brittleness and tail catastrophe:
  - 1. Sample efficiency. A learned cardinality estimator needs true cardinalities as labels, and computing them is the expensive work the estimator was meant to avoid. Reinforcement-learning optimizers needed thousands of queries, on the order of days, before they beat the traditional optimizer.
  - 2. Brittleness. When the data, the schema or the workload changed, the models went stale or had to be retrained from scratch.
  - 3. Tail catastrophe. On average the learned optimizers did well, but on a few queries they chose plans about 100 times slower. For a dashboard that displays only after its slowest query finishes, tail latency controls the user wait time.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B
- **Build note:** The bold lead-ins ("Sample efficiency", "Brittleness", "Tail catastrophe") stay bold.

### Slide 86 · R-2.3 · Bullets

- **Title:** Bao's paper does not list its 48 hint sets
- **Body:** Marcus et al. (2021) do not list the 48 sets or state which of the 49 combinations with at least one operator of each kind they leave out. They refer readers to an online appendix for details.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B

### Slide 87 · R-2.4 · Equation + bullets

- **Title:** Marcus et al. square the regret; one large loss therefore counts more than several small ones of the same total
- **Body:** Marcus et al. square the difference in their Equation 1, $R_q = \big(P(\text{chosen plan}) - \min_i P(\text{plan of hint set } i)\big)^2$, where $P$ is the run time of a plan. Squaring makes one large loss count more than several small ones with the same total. For Qb with H0 that is $20^2 = 400$ squared seconds. Part 2 uses the plain difference in seconds.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B
- **Build note:** Show the equation centred on its own line.

### Slide 88 · R-2.5b · Bullets

- **Title:** In the simulation, Thompson sampling draws from a normal distribution that narrows with each try
- **Body:** For each hint set, the simulated Thompson sampling draws an average log run time from a normal distribution centred on the observed mean. The distribution spread shrinks as the hint set runs more often, and the policy picks the hint set with the best draw.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B

### Slide 89 · R-2.6 · Bullets

- **Title:** A cache fraction in each scan node lets Bao prefer a plan whose input is already in memory
- **Body:** Bao can also add to each scan node the fraction of the scanned table that is already in the buffer cache. The cache fraction lets Bao prefer a plan whose input is already in memory. Traditional cost models capture this effect only with heavy engineering and hand-tuning.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B

### Slide 90 · R-2.7 · Bullets

- **Title:** Models that ignore the tree structure did not match PostgreSQL
- **Body:** To test whether Bao needs a neural network, Marcus et al. (2021) trained a random forest and a linear regression on summary statistics of the node vectors. Neither matched PostgreSQL's performance, which suggests that keeping the tree structure matters.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B

### Slide 91 · R-2.8 · Bullets

- **Title:** Bao increases query planning time
- **Body:** Planning becomes slower under Bao: maximum planning time reached 210 ms compared with 140 ms for PostgreSQL.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B

### Slide 92 · R-2.9 · Bullets

- **Title:** Against a commercial system Bao gained about 20%; on a stable workload Neo overtook Bao after 65 hours
- **Body:**
  - Against a commercial database system the gain was about 20%.
  - Neo, an earlier learned optimizer that builds plans itself, needed 24 hours to match PostgreSQL and overtook Bao after 65 hours on a stable workload.
  - No single fixed hint set beat PostgreSQL's default (even the best one, disabling loop joins, ran slower). Bao tried a cross-join hint set (100 times slower than optimal) once and did not pick it again.
  - Bao's rounds are not strictly independent bandit rounds because each executed plan changes which pages remain in the buffer cache for the next query.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B
- **Build note:** The block is condensed to four bullets because the full text does not fit at 18 pt; the lead-in "Two more experiments test the design." is dropped.

### Slide 93 · R-3.3 · Bullets

- **Title:** BIRD keeps a question-SQL pair when two independent annotators agree or a specialist decides
- **Body:**
  - Double-blind annotation: two annotators write SQL without talking to each other
  - Same result: the pair is kept; otherwise a domain specialist decides
  - Evidence has four kinds: numeric reasoning, domain knowledge, synonyms, value illustration
  - Value illustration is needed by 70.1% of the questions
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** C
- **Build note:** Source: the block "Read after the video" of §3.3.

### Slide 94 · R-3.4 · Bullets

- **Title:** The square root and 100 repeated runs make VES less sensitive to one unusually fast or slow run
- **Body:**
  - The square root damps the effect of an unusually fast or slow run
  - BIRD runs each query 100 times and drops outliers before averaging
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** C
- **Build note:** Source: the block "Read after the video" of §3.4.

### Slide 95 · R-3.5 · Bullets

- **Title:** GPT-4 with DIN-SQL reached 55.90% on BIRD; the same models scored far lower on BIRD than on Spider
- **Body:**
  - Best result in Li et al. (2023): GPT-4 with DIN-SQL reached 55.90% execution accuracy
  - DIN-SQL uses a reasoning prompt with value sampling, worked examples and self-correction
  - On the development set, ChatGPT scored 72.1% on Spider against 37.2% on BIRD
  - DIN-SQL scored 82.8% on Spider against 50.7% on BIRD
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** C
- **Build note:** Source: the block "Read after the video" of §3.5 (the paper's Figure 6).

### Slide 96 · R-3.7 · Bullets

- **Title:** Rewriting ten correct ChatGPT queries saved 77.75% of run time; an index saved 87.3% in a second example
- **Body:**
  - First write a correct query and then rewrite it into an equivalent faster query
  - Specialists' rewrites of ten correct ChatGPT queries saved 77.75% on average
  - In Li et al.'s "chat with the database" example, the model proposes an index that saved 87.3% of run time
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** C
- **Build note:** Unit 3.7 (marked read after the video).

### Slide 97 · R-4.1 · Bullets

- **Title:** A DBMS is exact and fast on structured data; an LLM handles language but is slower and opaque
- **Body:**
  - DBMS: structured data, SQL with low latency, ACID transactions, inspectable plans
  - LLM: text, documents and images, natural language, generalizes from examples
  - LLM: higher latency, opaque reasoning
  - An LLM cannot update a fact without retraining or retrieval
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** D
- **Build note:** Source: the block "Read after the video" of §4.1 (Table 1 of Yan et al.); write ACID as "atomic, consistent, isolated and durable (ACID)" in a small line below the bullets, and retrieval as "looking up documents and placing them in the prompt".

### Slide 98 · R-4.3 · Bullets

- **Title:** The best integration strategy depends on latency, data type and task
- **Body:**
  - Real-time, low-latency tasks: DB-first, pipe-connected or platform-based; offline analytics leaves more freedom
  - Relational tables with text or images: DB-first, which processes heterogeneous data natively
  - Code generation, reasoning, instruction following: LLM-first; cloud-native: platform-based
  - A hybrid, such as DB-first data access with platform-based coordination, often gives the best trade-off
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** D
- **Build note:** Unit 4.3 (marked read after the video). The last sentence of the unit (ratings of Figure F20) may be added as a small line: "DB-first is rated strong on coupling, real-time support and security, and weak on extensibility, which the other four strategies all rate strong."

## Glossary, figure credits and references

### Slide 99 · G · Table

- **Title:** Glossary
- **Body:** Table: Glossary of main-content.md, rows AI4DB to Contextual multi-armed bandit
- **Table:** Rows 1 to 9 of the Glossary, reproduced in full (native PowerPoint table):

  | Term | Meaning |
  |---|---|
  | AI4DB | AI for DB: machine learning that replaces hand-built rules inside a DBMS (configuration, optimization, design, monitoring, security) |
  | LLM4DATA | LLM for data: LLMs applied to data manipulation, data analysis and system optimization |
  | CDF | Cumulative distribution function: the fraction of keys at most a value |
  | RMI | Recursive model index: stages of models where each stage picks the model of the next |
  | Hybrid index | An RMI whose poorly fitting last-stage models are replaced by B-trees |
  | Error bounds | The minimum and maximum of true minus predicted position over the stored keys |
  | Lower bound | The position of the first key at least a given key; for an absent key it can lie one position past the window of the stored keys |
  | Hint, hint set | A boolean optimizer flag that discourages an operator; a valid combination of flags |
  | Contextual multi-armed bandit | Repeated choice among arms with feedback, after seeing context each round |

- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —
- **Build note:** Table full width at 14 pt. The glossary has 18 rows, split 9 and 9 over G and G-2.

### Slide 100 · G-2 · Table

- **Title:** Glossary (continued)
- **Body:** Table: Glossary of main-content.md, rows Regret to Schema linking
- **Table:** Rows 10 to 18 of the Glossary, reproduced in full (native PowerPoint table):

  | Term | Meaning |
  |---|---|
  | Regret | Performance lost against the best choice (in Bao's Equation 1, squared) |
  | Thompson sampling | Choosing by a model drawn at random from the models that fit the experience |
  | Tree convolution | A filter over a node and its children, slid over a tree |
  | Q-error | In Bao, $\max(x/y, y/x) - 1$ for prediction $x$ and true value $y$; the common definition omits the $-1$ |
  | Text-to-SQL, NL2SQL | Generating a SQL query from a natural-language question |
  | Evidence | Specialist-written knowledge that links question words to database values |
  | EX | Execution accuracy: share of predictions whose result equals the gold result |
  | VES | Valid efficiency score: EX weighted by the square root of the speed ratio |
  | Schema linking | Matching words of a question to tables and columns |

- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —
- **Build note:** Table full width at 14 pt. The formula of Q-error with the PowerPoint equation editor.

### Slide 101 · FC · Table

- **Title:** Figure credits
- **Body:** Table: Figure credits of main-content.md, rows F1 to F12
- **Table:** Rows 1 to 10 of the Figure credits table, reproduced in full (native PowerPoint table):

  | Figure | Credit |
  |---|---|
  | F1 | Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2. |
  | F2 | Adapted from Kraska et al. (2018), Figure 1. |
  | F3, F4, F7, Table 2 | Made for this lecture. |
  | F5 | Adapted from Kraska et al. (2018), Figure 2. Synthetic data. |
  | F6 | Adapted from Kraska et al. (2018), Figure 3. |
  | F8 | Data from Kraska et al. (2018), Figure 4. |
  | F9 | Right panel: data from Kraska et al. (2018), Figure 8. Left panel: made for this lecture. |
  | F10 | Adapted from Kraska et al. (2018), Figure 9. |
  | F11 | Made for this lecture from the PostgreSQL plans of the lab. |
  | F12 | Data from Marcus et al. (2021), Section 1. |

- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —
- **Build note:** Table full width at 14 pt. The credits table has 20 rows, split 10 and 10 over FC and FC-2.

### Slide 102 · FC-2 · Table

- **Title:** Figure credits (continued)
- **Body:** Table: Figure credits of main-content.md, rows F13 to Table 3
- **Table:** Rows 11 to 20 of the Figure credits table, reproduced in full (native PowerPoint table):

  | Figure | Credit |
  |---|---|
  | F13 | Made for this lecture (simulation). |
  | F14 | Adapted from Marcus et al. (2021), Figures 3 and 4. |
  | F15 | Adapted from the description in Marcus et al. (2021), Section 3.1.2 and Figure 5. |
  | F16 | Adapted from Marcus et al. (2021), Figure 2. |
  | F17 | Data from Marcus et al. (2021), Section 5.2 and Table 2. |
  | Table 1 | Adapted from Li et al. (2023), Figure 1. |
  | F18 | Data from Li et al. (2023), Table 2. |
  | F19 | Data from Li et al. (2023), Section 6.6. |
  | F20 | Adapted from Yan et al. (2025), Figure 1 and Table 3. |
  | Table 3 | Made for this lecture. |

- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —
- **Build note:** Table full width at 14 pt.

### Slide 103 · REF · Reference

- **Title:** References
- **Body:** The seven entries of the References list of main-content.md, in this order:
  - Kraska, T., Beutel, A., Chi, E. H., Dean, J., and Polyzotis, N. (2018). The Case for Learned Index Structures. *Proceedings of the 2018 International Conference on Management of Data (SIGMOD)*.
  - Li, G., Zhou, X., and Cao, L. (2021). AI Meets Database: AI4DB and DB4AI. *Proceedings of the 2021 International Conference on Management of Data (SIGMOD)*, tutorial.
  - Marcus, R., Negi, P., Mao, H., Tatbul, N., Alizadeh, M., and Kraska, T. (2021). Bao: Making Learned Query Optimization Practical. *Proceedings of the 2021 International Conference on Management of Data (SIGMOD)*. Preprint: "Bao: Learning to Steer Query Optimizers" (2020).
  - Li, J., Hui, B., Qu, G., et al. (2023). Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs. *Advances in Neural Information Processing Systems (NeurIPS) 36*.
  - Yan, Z., Yuan, G., Guo, Q., and Lu, J. (2025). DBMS-LLM Integration Strategies in Industrial and Business Applications: Current Status and Future Challenges. *VLDB 2025 Workshop GUIDE-AI*.
  - Zhou, X., He, J., Zhou, W., Chen, H., Tang, Z., Zhao, H., Tong, X., Li, G., et al. (2025). A Survey of LLM × DATA. arXiv preprint.
  - PostgreSQL Global Development Group. PostgreSQL Documentation, Section "Planner Method Configuration" (`enable_nestloop`, `enable_hashjoin`, `enable_mergejoin` and related settings).
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —
- **Build note:** Bullets at 14 pt, titles of the works in italics as in the source. The list does not need a second slide at 14 pt; split into REF and REF-2 (4 and 3 entries) only if it overflows.

## Backup: questions for the discussion board

The same text opens the Canvas discussion board of each part.

### Slide 104 · B1 · Bullets

- **Title:** Discussion board questions on learned indexes
- **Body:**
  - **Is the learned index used in real systems?** Kraska et al. (2018) evaluate a research prototype and report no production deployment. Their experiments use read-only in-memory data, and support for inserts is left open.
  - **Why not use interpolation search, which also guesses a position from the key?** Interpolation search is a learned index with the simplest model, a line through the first and last key of the current range. Kraska et al. compare against a fixed-size B-tree with interpolation search and report 280 ns against 105 ns for their multivariate learned index on log-normal data (Figure 5).
  - **What happens when the data changes?** The model and its error bounds are valid only for the keys they were computed on. New keys need retraining or a separate structure; a B-tree rebalances locally instead.
  - **Does a learned index need a GPU?** No. All results of the paper run on a CPU; the GPU argument concerns future hardware.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** A
- **Build note:** Full text of the four threads, the same text that opens the Canvas discussion board; use 18 pt, or split into two slides (B1 and B1-2) if it does not fit.

### Slide 105 · B2 · Bullets

- **Title:** Discussion board questions on Bao
- **Body:**
  - **Does Bao change the SQL?** No. It changes only which operators the optimizer is discouraged from using, through flags such as `enable_nestloop`. The result of the query is the same.
  - **Can I use Bao on any database?** The prototype runs on PostgreSQL and was also tested on a commercial system. It needs an optimizer that accepts hints and enough queries on the same database to learn from.
  - **What about a query Bao has never seen?** Because the model reads only plan structure and estimates without query text, it generalizes to new queries built from known operators. On the 113 held-out JOB queries, Bao regressed on only three (all under 3 seconds) and improved ten by more than 20 seconds.
  - **Why not use the most accurate model instead of sampling?** Because the most likely model never tries hint sets it predicts are slow, it cannot correct a wrong estimate.
  - **Greedy did better on the two invented queries Qa and Qb. Why not use greedy?** Greedy wins when the best hint set is far ahead because one try is enough to see it (153 against 174 seconds of regret). It fails when hint sets are close and run times are noisy: in the simulation of Part 2 it stayed with a worse hint set in 24.5% of the simulations, against 0.3% for Thompson sampling.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** B
- **Build note:** Five questions with their answers, verbatim; each question in bold, its answer after it. Because the text is the full set, it has five bullets. If it does not fit at 18 pt, split it into two slides after the third question (B2 and B2-2).

### Slide 106 · B3 · Bullets

- **Title:** Discussion board questions on text-to-SQL: EX and evidence
- **Body:** Content of main-content.md §3, "Questions for the discussion board", first two questions:
  - **If EX compares result sets, can a wrong query score as correct?** Yes, when the data does not separate it from the right one. On the example database of Part 3, `performance = 'Good' OR performance = 'Excellent'` returns the same rows as the gold query for question 3 because no employee is rated Good. Li et al. (2023) note a related false positive: comparing sets ignores `ORDER BY`.
  - **Why do the LLMs need evidence written by people?** Without it the model must guess what a coded value means, such as which account type is eligible for a loan. In a real deployment someone has to write that knowledge down, and it is part of the cost.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —
- **Build note:** The four questions of Part 3 do not fit one slide at 14 pt, so they take two slides, B3 and B3-2. The same text opens the Canvas discussion board.

### Slide 107 · B3-2 · Bullets

- **Title:** Discussion board questions on text-to-SQL: accuracy and SQLite
- **Body:** Content of main-content.md §3, "Questions for the discussion board", last two questions:
  - **Is 55% good enough to use?** For a person who cannot check SQL, a wrong answer that looks plausible is risky. Li et al.'s answer to their title question is "not yet".
  - **Why SQLite?** BIRD provides its databases as SQLite files, which are easy to distribute. The authors note two drawbacks: it is hard to fetch query execution plans from SQLite for precise efficiency measurement, and its SQL dialect differs from other systems. PostgreSQL and MySQL versions of BIRD are their future work.
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

## Foundations appendix

Background that the lecture does not present.

### Slide 108 · AP1 · Equation + bullets

- **Title:** A1. Sorted arrays, binary search and exponential search
- **Body:** Content of main-content.md, Foundations appendix, A1:
  - Binary search halves the range at each comparison: about $\log_2 N$ comparisons, 4 for the 12 keys of Part 1
  - Lower bound of a key $x$: the position of the first key at least $x$; a range query starts there
  - Exponential search checks distances 1, 2, 4, 8 and so on before running binary search; a guess off by $d$ needs about $2\log_2 d$ comparisons
  - For a monotonic model: $\hat p + e_{\min} \le L \le \hat p + e_{\max} + 1$ because the last stored key below $x$ is at position $L - 1 \le \hat p + e_{\max}$
  - For keys outside the bounds, widen the window or run exponential search from the prediction; model-biased search starts at $\hat p$
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 109 · AP2 · Equation + bullets

- **Title:** A2. B+ trees: fan-out and lookup cost
- **Body:** Content of main-content.md, Foundations appendix, A2:
  - Leaf pages store keys in sorted order and link to each other; inner pages store separator keys and pointers
  - With fan-out $f$, each inner page has $f$ children and a tree over $N$ keys has about $\log_f N$ levels
  - With $f = 100$ and $N = 10^8$ that is 4 levels; a lookup reads one page per level
  - The top levels stay in memory because every lookup uses them
  - Inserts and deletes split or merge pages locally; the tree therefore stays balanced with bounded cost per update
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 110 · AP3 · Equation + bullets

- **Title:** A3. Hash tables and collisions
- **Body:** Content of main-content.md, Foundations appendix, A3:
  - A hash function $h(\text{key})$ chooses the slot of each key; two keys with the same slot collide
  - With $n$ keys and $m$ slots and a random hash, a given slot stays empty with chance $(1 - 1/m)^n$
  - With $n = m$ this tends to $1/e \approx 0.368$: about 36.8% of the slots stay empty
  - The same share of keys (about 36.8%) hash to a slot that another key already uses
  - Hash tables resolve collisions with a linked list per slot (separate chaining), probing other slots or a second hash function (cuckoo hashing)
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 111 · AP4 · Bullets

- **Title:** A4. Bloom filters
- **Body:** Content of main-content.md, Foundations appendix, A4:
  - A bit array of $m$ bits with $k$ hash functions
  - Insert: set the $k$ bits that the key hashes to
  - Query: any 0 means the key was never inserted; all 1s mean it was probably inserted
  - No false negatives, some false positives; more bits per key lower the false-positive rate
  - Kraska et al.: about 1.76 GB for one billion records, without a stated false-positive rate, and about 2.23 GB at 0.01%
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 112 · AP5 · Equation + bullets

- **Title:** A5. CDF and least-squares regression
- **Body:** Content of main-content.md, Foundations appendix, A5:
  - CDF of a random variable $X$: $F(x) = P(X \le x)$; the empirical CDF of $N$ keys rises in steps of $1/N$ at each key
  - Least squares fits $\hat y = a x + b$ by minimizing $\sum_i (y_i - a x_i - b)^2$
  - $a = \sum_i (x_i - \bar x)(y_i - \bar y) / \sum_i (x_i - \bar x)^2$ and $b = \bar y - a \bar x$, where $\bar x$ and $\bar y$ are the means
  - For the twelve running keys: $\hat p = 0.208 \cdot \text{key} + 0.735$
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 113 · AP6 · Equation + bullets

- **Title:** A6. Neural network with one hidden layer
- **Body:** Content of main-content.md, Foundations appendix, A6:
  - $\hat y = w_2^\top \,\text{ReLU}(W_1 x + b_1) + b_2$
  - $x$ is multiplied by $W_1$, shifted by $b_1$ and passed through $\text{ReLU}(z) = \max(0, z)$; the output is a weighted sum of the hidden values
  - Training adjusts all weights by gradient descent to reduce a loss such as squared error
  - With zero hidden layers the network is a linear regression
  - Because every prediction multiplies every weight, a large network is slow for one lookup
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 114 · AP7 · Bullets

- **Title:** A7. Query plans, joins, cardinalities and cost
- **Body:** Content of main-content.md, Foundations appendix, A7:
  - A query plan is a tree of operators: scans at the leaves, joins and aggregates combine rows, the root returns the result
  - Nested-loop join: compares each row of one input with the other; cheap if one side is tiny, very slow if both are large
  - Hash join: builds a hash table on one input and probes it with the other; merge join: walks two inputs sorted on the join key
  - Cardinality: the estimated number of rows at an operator; the optimizer turns it into a cost and picks the lowest estimated cost
  - An error in a cardinality estimate can make a slow plan look cheapest; that error compounds across successive joins
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 115 · AP8 · Bullets

- **Title:** A8. Exploration, exploitation and the multi-armed bandit
- **Body:** Content of main-content.md, Foundations appendix, A8:
  - Multi-armed bandit: each pull of an arm returns a random reward from an unknown distribution of that arm
  - Goal: the largest total reward, which is the smallest regret, the reward lost against always pulling the best arm
  - Exploitation pulls the arm with the best estimate; exploration pulls another arm to improve the estimates
  - Because a contextual bandit shows context before each pull, the best arm can depend on that context
  - Thompson sampling draws one value per arm from a distribution over its mean and pulls the arm with the best draw
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 116 · AP9 · Bullets

- **Title:** A9. Convolution on images and trees
- **Body:** Content of main-content.md, Foundations appendix, A9:
  - Image convolution: a small filter, say 3 by 3 weights, slides over the image
  - At each position it multiplies the filter with the pixels under it and sums, giving one output value
  - Each position reuses the same weights to detect one pattern anywhere; stacked layers detect larger patterns
  - Tree convolution: the filter covers a node and its two children
  - One weight matrix per role: parent, left child, right child
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 117 · AP10 · Bullets

- **Title:** A10. LLM basics
- **Body:** Content of main-content.md, Foundations appendix, A10:
  - A large language model predicts the next token (a word piece) from the text before it and builds text by repeating that prediction
  - A prompt is the input text; in-context learning puts instructions and examples into the prompt without changing the weights; zero-shot uses no examples
  - Fine-tuning continues training the weights on task data, such as question-SQL pairs
  - Chain of thought asks for intermediate reasoning steps before the answer
  - A temperature of 0 picks the most likely token at each step: near-deterministic for a given prompt; a hosted model does not guarantee identical outputs
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —

### Slide 118 · AP11 · Bullets

- **Title:** A11. SQL of the BIRD examples
- **Body:** Content of main-content.md, Foundations appendix, A11:
  - `JOIN ... ON` combines rows of two tables whose join columns match
  - `COUNT(*)` and `AVG(x)` aggregate over the selected rows; `GROUP BY` aggregates per group
  - `SUBSTR(s, 4)` returns the text from the fourth character on; `REPLACE(s, ',', '')` removes commas; `CAST(s AS REAL)` converts text to a number. Because SQLite converts text that does not start with a number to 0, `AVG` over `'US$57,500.00'` returns 0
  - A subquery `x IN (SELECT ...)` and `EXISTS (SELECT 1 ... WHERE ...)` express the same condition. Their run times can differ widely, as BIRD's coach example shows (22.4 s against 4.0 s)
- **Notes:** None (not narrated)
- **Video min:** 0
- **Presenter:** —
