# Learned and LLM-powered DBMS components

Lecture backbone for the team-taught lecture video of COMP5330 Advanced Database Systems. Each `###` unit is one slide-sized idea. Its **takeaway** line becomes the slide title, its narration becomes the speaker notes and the spoken script of the video, and its figure, check and table blocks become the slide body. A unit marked *(read after the video)* and a block marked **Read after the video** are part of the deck and of the reading, but the video does not narrate them.

Sources: Kraska et al. (2018), "The Case for Learned Index Structures"; Marcus et al. (2021), "Bao: Learning to Steer Query Optimizers"; Li et al. (2023), "Can LLM Already Serve as a Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs" (BIRD); Yan et al. (2025), "DBMS-LLM Integration Strategies in Industrial and Business Applications". The map of Part 0 also draws on two overview papers: Li, Zhou and Cao (2021), "AI Meets Database: AI4DB and DB4AI", and Zhou et al. (2025), "A Survey of LLM × DATA". Full references are at the end. A check script in the work folder prints every number of the running examples.

## Timing

The lecture is a video of about 61 minutes. Each part has one presenter, and every member presents.

| Part | Presenter | Video (min) |
|---|---|---|
| 0. Opening and map | C | 6.5 |
| 1. Learned indexes | A | 15.1 |
| 2. Bao: learned steering of a query optimizer | B | 17.8 |
| 3. LLMs as database interfaces | C | 10.0 |
| 4. DBMS-LLM integration strategies | D | 3.3 |
| 5. Synthesis | D | 2.5 |
| 6. Final quiz | D | 4.9 |
| 7. Closing | D | 0.7 |
| Total | | 60.8 |

The minutes are the spoken words at 140 words per minute (the script `video_minutes` in the scratch folder of `main-content-work/`). The count takes the takeaway and the narration of each unit, the opening and closing sentences of each part, each check question with its answer and the quiz questions with their answers. A check runs in three steps: the presenter reads the question and asks you to pause the video, and after the pause the presenter reads the answer slide. The count cannot see the time to read a table or a figure aloud or the pauses between slides, so a rehearsal with a stopwatch sets the final pace.

| Unit | Spoken words | Video (min) |
|---|---|---|
| 0.1 | 211 | 1.5 |
| 0.2 | 70 | 0.5 |
| 0.3 | 288 | 2.1 |
| 0.4 | 334 | 2.4 |
| 1.1, with check Q1 | 350 | 2.5 |
| 1.2 | 244 | 1.7 |
| 1.3 | 355 | 2.5 |
| 1.5 | 326 | 2.3 |
| 1.6, with check Q2 | 419 | 3.0 |
| 1.7 | 121 | 0.9 |
| 1.8 | 241 | 1.7 |
| 1.11 | 63 | 0.5 |
| 2.1 | 362 | 2.6 |
| 2.2 | 68 | 0.5 |
| 2.3 | 284 | 2.0 |
| 2.4, with check Q3 | 324 | 2.3 |
| 2.5a | 330 | 2.4 |
| 2.5b | 261 | 1.9 |
| 2.6 | 173 | 1.2 |
| 2.7 | 234 | 1.7 |
| 2.8 | 100 | 0.7 |
| 2.9, with check Q4 | 308 | 2.2 |
| 2.10 | 53 | 0.4 |
| 3.1 | 224 | 1.6 |
| 3.2 | 207 | 1.5 |
| 3.3 | 91 | 0.7 |
| 3.4, with check Q5 | 335 | 2.4 |
| 3.5 | 189 | 1.4 |
| 3.6, with check Q6 | 318 | 2.3 |
| 3.8 | 33 | 0.2 |
| 4.1 | 76 | 0.5 |
| 4.2 | 255 | 1.8 |
| 4.4 | 131 | 0.9 |
| 5.1 | 173 | 1.2 |
| 5.2 | 170 | 1.2 |
| Quiz, questions and answers | 691 | 4.9 |
| 7.1 | 99 | 0.7 |
| Total | 8,511 | 60.8 |

The opening sentences of a part count with its first unit; the closing bridge of a part counts with its last unit. A part total comes from its word sum, so the rounded unit minutes of a part can differ from it by 0.1.

| Not in the video | Where |
|---|---|
| Units marked *(read after the video)* | 1.4, 1.9, 1.10, 3.7 and 4.3 |
| Blocks marked **Read after the video** | Units 0.3, 1.5, 1.7, 1.8, 2.2, 2.3, 2.4, 2.5b, 2.6, 2.7, 2.8, 2.9, 3.3, 3.4, 3.5 and 4.1 |
| Appendix, glossary and notes on the sources | After Part 7 |

The slides of this material follow the closing slide in the section "Read after the video" of the deck, and the slide PDF on Canvas contains them.

After the video, students ask their questions on the Canvas discussion board of the lecture. The presenter of each part answers the questions on that part within two working days. The prepared answers under **Questions for the discussion board** in Parts 1 to 3 are posted as the first threads of the board. The anonymous feedback form is linked from the closing slide and from the description of the video.

---

## 0. Opening and map

*Sources: Li, Zhou and Cao (2021); Zhou et al. (2025); Yan et al. (2025). Presenter C.*

### 0.1 Hand-built rules in a DBMS

**Takeaway:** A DBMS (database management system) is built from general rules fixed in advance by its developers; a learned component adapts to your particular data and workload, which can make it faster and can also make it wrong.

Suppose your table stores one record for each integer key from 1 to 100 million, sorted by key, and every record has the same size. Where is the record with key 1,000,009? You do not need an index to answer. Its position is 1,000,008, because the key minus one is the position. A B-tree with 100 keys per page would still walk four levels of pages to find it, because a B-tree assumes nothing about the keys. Kraska et al. (2018) open their paper with exactly this case: when you know the distribution of the data, a lookup over $n$ keys that costs $O(\log n)$ becomes $O(1)$, and the index that took $O(n)$ memory takes $O(1)$.

Real keys do not follow a known formula. Still, they follow some pattern, and machine learning is a method for finding patterns that nobody wrote down. Where in a DBMS can a learned model take over a hand-built rule, and which of those places do the four papers of this lecture study? We draw the map first.

### 0.2 Learning objectives

**Takeaway:** By the end of the lecture you can place a learned or LLM component on the map of a DBMS, compute a learned-index search window, trace one round of Bao's hint selection, and score a text-to-SQL prediction with its execution accuracy (EX) and valid efficiency score (VES).

| After this lecture you can... | Course learning objective (CLO) | Part |
|---|---|---|
| explain why a range index is a model of the cumulative distribution of the keys, and compute the search window of a learned index from its error bounds | CLO2 | 1 |
| describe how a recursive model index and a hybrid index bound the lookup cost, and compare learned and traditional indexes on speed, size and updates | CLO1, CLO2 | 1 |
| explain how Bao steers a cost-based optimizer with hint sets, and trace one round of Thompson sampling on a table of run times | CLO3 | 2 |
| compute the execution accuracy (EX) and the valid efficiency score (VES) of predicted SQL, and sort text-to-SQL failures into the BIRD error types | CLO6 | 3 |
| place a learned or LLM component on the map of a DBMS, and compare the five DBMS-LLM integration strategies | CLO1, CLO6 | 0, 4, 5 |

Each objective belongs to one part of the lecture, and the last one also frames it from the first slide to the last.

### 0.3 Map of a DBMS with learned components

**Takeaway:** Li, Zhou and Cao (2021) sort machine learning inside a DBMS by the part it serves: configuration, optimization, design of components such as indexes, monitoring and security.

Open any relational DBMS and you find the same parts. An interface accepts the query, and a parser turns it into a tree. The optimizer chooses a plan, the executor runs it, and storage with its access methods, such as indexes, finds the rows. Around them sit configuration, hundreds of settings (knobs) that control memory, input and output, and logging, and monitoring of the running system. Developers and database administrators fixed the rules of each part by hand.

Li, Zhou and Cao (2021) review where machine learning replaces those rules, a direction they call AI for DB (AI4DB), and sort the work into five groups. Learned configuration tunes knobs and advises which indexes and materialized views to build. Learned optimization estimates cardinalities and costs, chooses join orders, or replaces the whole optimizer. Learned design builds components themselves: learned indexes, learned data structures and transaction scheduling. Learned monitoring predicts query performance and diagnoses slow queries, and learned security discovers sensitive data and detects SQL injection. The left column of the map places the five groups on the parts of the DBMS.

> **Figure F1.** Map of a DBMS. Middle: interface, parser, optimizer, executor, storage and access methods, and configuration, monitoring and security. Left: where machine learning enters, by the groups of Li, Zhou and Cao (2021). Right: where an LLM enters, by the groups of Zhou et al. (2025), with the executor entry of Yan et al. (2025). Badges mark the four papers of the lecture: the learned index at storage and access methods, Bao at the optimizer, BIRD at the interface, and Yan et al. around the whole system.
> File: `main-content-work/figures/F1_dbms_map.png` (also `.svg`)
> Credit: Adapted from Li et al. (2021), Figure 1; Zhou et al. (2025), Figures 1 and 8; Yan et al. (2025), Figure 2.

Why learn at all? The tutorial's answer is that empirical rules "cannot meet the high-performance requirement" of large and varied workloads, especially in the cloud, where one provider runs millions of database instances, and that a model can explore a larger design space than a person. The same tutorial lists the problems that every learned component shares: getting enough training data, validating that the model beats the rule it replaces, and adapting when the data, the workload or the hardware changes.

> **Read after the video.** The tutorial of Li, Zhou and Cao (2021) also covers the reverse direction, DB for AI, which uses database techniques to train and serve models.

### 0.4 LLMs and the four papers of the lecture on the map

**Takeaway:** LLMs enter the same map at the interface, the optimizer, the executor and configuration; the papers of the lecture are at storage, the optimizer and the interface, and the survey of Yan et al. frames the whole system.

Large language models (LLMs) enter the map at other places. Zhou et al. (2025) call this direction LLM for data (LLM4DATA) and sort it into three groups. Data manipulation cleans, integrates and discovers data for later analysis. Data analysis lets users ask questions in natural language; for relational data that means NL2SQL, the translation of a question into SQL. System optimization uses an LLM to tune configurations, to rewrite queries or select plans, and to diagnose anomalies. Yan et al. (2025) add the executor, where an LLM runs as a function inside a query. An LLM brings knowledge that no rule encodes, but each call is expensive: Zhou et al. note that LLM-based query optimizers can need minutes per query, where a traditional optimizer needs milliseconds.

Now place the four papers on the map. The learned index of Kraska et al. (2018) replaces an access method at the bottom, in the design group of the tutorial. Bao (Marcus et al. 2021) steers the optimizer with hints, and its LLM relatives in the right column select hints with LLM-derived embeddings or a fine-tuned LLM. BIRD (Li et al. 2023) is a benchmark for NL2SQL at the interface. Yan et al. (2025) sort the ways a whole DBMS and an LLM are connected, the frame of the figure. We climb from the bottom: storage, the optimizer, the interface, then the whole system.

At each of the three components we ask the same three guiding questions, and they come back in the synthesis:

| Question | What it asks |
|---|---|
| T1. What does the model predict? | The output of the learned part, and its input |
| T2. What limits the damage of a wrong prediction? | The mechanism that keeps the system correct or fast when the model is wrong |
| T3. Where does the training signal come from? | The data the model learns from, and what that data costs |

T2 and T3 are two of the shared problems of the tutorial, validation and training data, asked of one component at a time. The bottom of the map is the oldest learned-looking part of a DBMS, although nobody called it learned: the index. We start there.

---

## 1. Learned indexes

*Source: Kraska et al. (2018). Presenter A.*

On the map, Part 1 is at the bottom: storage and access methods, the design group of AI4DB.

### 1.1 B-tree as a prediction model

**Takeaway:** A B-tree maps a key to a page, which is a prediction of the key's position with an error of at most one page.

You know how a B+ tree answers a lookup: start at the root, follow the pointer whose range contains the key, and repeat until a leaf page. (Appendix A2 reviews the structure.) Now look at what the tree returns. It does not return the exact position of the record. It returns a page, and inside that page you still search. In effect, the tree takes a key as input and outputs "the record is somewhere between position `pos` and position `pos + page size`".

Read that sentence as a machine-learning person would. A function that takes a number and outputs a number with a known error is a **regression model**, and the B-tree is a regression tree: each node splits the key space with if-statements, and the leaves give a position with a minimum error of 0 and a maximum error of the page size. Kraska et al. state the consequence directly: if the B-tree is a model, we can replace it with another model, such as a linear function or a small neural network, as long as the new model gives a similar guarantee on its error.

> **Figure F2.** Left: a key goes down a B-tree to a leaf page; the page covers positions `pos` to `pos + page size` of the sorted array. Right: the key goes into a model that predicts a position, and a local search covers the predicted position plus or minus the model's error.
> File: `main-content-work/figures/F2_btree_vs_model.png` (also `.svg`)
> Credit: Adapted from Kraska et al. (2018), Figure 1.

The setting of the paper holds for the whole of Part 1: the data is an in-memory array sorted by key, of fixed-size records, and it is read-only. Inserts and pages on disk are harder, and we return to them at the end of Part 1.

> **Check Q1.** A B-tree indexes 100 million sorted records with 100 keys per page. In the language of a regression model, what are its minimum and maximum error, and how many levels does a lookup visit?

### 1.2 Key position and the cumulative distribution

**Takeaway:** In a sorted array, the position of a key equals N times the fraction of keys below it, so an index that predicts positions is a model of the cumulative distribution function.

What exactly must a model learn to replace the B-tree? Take our running example: twelve sorted keys.

| Position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Key | 3 | 5 | 6 | 8 | 11 | 12 | 30 | 34 | 36 | 41 | 43 | 46 |

The position of key 34 is 7, because seven keys are smaller than 34. In general, the position of a key is the count of keys smaller than it. Divide that count by the number of keys $N$ and you get the fraction of keys below the key, which is the empirical **cumulative distribution function** (CDF) $F$. (Appendix A5 reviews the CDF.) In symbols,

$$p = F(\text{key}) \cdot N$$

where $p$ is the position estimate, $F(\text{key})$ is the estimated probability that a key is at most the lookup key, and $N$ is the number of keys (Kraska et al., Equation 1). Indexing a sorted array therefore means learning a distribution, which is the central idea of the paper. A B-tree learns the distribution by building a regression tree. A linear regression learns it by fitting a straight line.

For the twelve keys, a least-squares fit gives $\hat p = 0.208 \cdot \text{key} + 0.735$. We use a simpler line that you can compute in your head, $\hat p = \text{key}/4$, which lies close to the least-squares line.

> **Figure F3.** The twelve keys as points (key, position), forming the empirical CDF, with the model line $\hat p = \text{key}/4$ and the least-squares line $\hat p = 0.208 \cdot \text{key} + 0.735$.
> File: `main-content-work/figures/F3_cdf_line.png` (also `.svg`)
> Credit: Made for this lecture.

The keys form two clusters, 3 to 12 and 30 to 46, so no straight line passes through all the points. Next, we see how a learned index bounds and shrinks that gap.

### 1.3 Error bounds and the search window

**Takeaway:** A learned index stores its largest over- and under-prediction over the stored keys, and a lookup searches only that window around the prediction, one position wider for a key that is not stored.

A model that predicts position 8.5 for key 34 is wrong: the key is at position 7. How can an index built on a wrong model still find every key? The way the B-tree does: it does not know the exact position either, only a range that must contain it.

We run the model on every stored key and record the error $e = p - \hat p$, the true position minus the predicted one.

| Key | 3 | 5 | 6 | 8 | 11 | 12 | 30 | 34 | 36 | 41 | 43 | 46 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $\hat p = \text{key}/4$ | 0.75 | 1.25 | 1.5 | 2 | 2.75 | 3 | 7.5 | 8.5 | 9 | 10.25 | 10.75 | 11.5 |
| $e = p - \hat p$ | −0.75 | −0.25 | +0.5 | +1 | +1.25 | +2 | −1.5 | −1.5 | −1 | −1.25 | −0.75 | −0.5 |

The smallest error is $e_{\min} = -1.5$: the model over-predicts keys 30 and 34 by one and a half positions. The largest is $e_{\max} = +2$: it under-predicts key 12 by two positions. Every stored key therefore lies between $\hat p - 1.5$ and $\hat p + 2$.

Look up key 34. The model gives $\hat p = 8.5$, so the key lies in $[7.0, 10.5]$, which means positions 7 to 10. A binary search over these four positions finds the key at position 7 after 2 comparisons. A binary search over all twelve keys needs 4.

> **Figure F4.** The twelve keys, the line $\hat p = \text{key}/4$ and the band from $\hat p - 1.5$ to $\hat p + 2$. The lookup of key 34 is marked: prediction 8.5, search positions 7 to 10, true position 7.
> File: `main-content-work/figures/F4_error_window.png` (also `.svg`)
> Credit: Made for this lecture.

The bounds come from the stored keys only, but a range query also asks for keys that are not stored. For key 13 it needs the **lower bound**, the first key at least 13, which is key 30 at position 6. The model gives $\hat p = 3.25$, so the window is positions 2 to 5, and position 6 lies outside it. The cause is key 12, the last stored key below 13: it lies at the top of its own band, and the lower bound is the position after it. The repair is one more position: for a key that may be absent, search from $\lceil \hat p + e_{\min} \rceil$ to $\lfloor \hat p + e_{\max} \rfloor + 1$, here positions 2 to 6. The repair holds because our line is **monotonic**: a larger key never gets a smaller prediction, so an absent key's prediction lies between the predictions of its stored neighbours. A model with bumps can break that order (the paper's footnote 2); Appendix A1 gives the repairs that the paper suggests.

### 1.4 Time budget of a lookup *(read after the video)*

**Takeaway:** A B-tree page of 100 keys narrows the search 100-fold in about 50 CPU cycles, so a model wins if it narrows the search more than that for about 400 arithmetic operations.

Before we choose a model, we need a budget. Take 100 million records and pages of 100 keys. The root narrows the range from 100 million to 1 million positions, the next level to 10,000, the next to 100, and the leaf to the record: four levels, each narrowing the range 100-fold. Kraska et al. call this a precision gain of 1/100 per page.

Searching inside one page costs about 50 cycles. A modern CPU does 8 to 16 SIMD (single instruction, multiple data) operations per cycle, so in the time of one page it could do about $50 \times 8 = 400$ arithmetic operations. A model that narrows the range by more than 100 for 400 operations beats a B-tree level. This budget is why a linear model, one multiplication and one addition, is attractive, and a large neural network is not.

### 1.5 Single neural network over all keys

**Takeaway:** A single neural network learns the overall shape of the CDF but is slow to run and cannot get the last few hundred positions right.

The authors first tried the obvious design: index 200 million web-server log records by timestamp with one neural network of two fully connected layers of 32 neurons each. What is such a network? A **layer** takes a vector of numbers $x$, multiplies it by a matrix of learned weights $W$, adds a vector of learned offsets $b$, and applies $\text{ReLU}(z) = \max(0, z)$ to each entry, so its output is $\text{ReLU}(Wx + b)$. "Fully connected" means that every input number feeds every output number; a layer of 32 neurons outputs 32 numbers. Training adjusts every $W$ and $b$ by gradient descent to reduce the squared error between predicted and true positions. (Appendix A6 has more.)

They called the network from Python through TensorFlow (a machine-learning library). Pause and predict: is it faster than a B-tree? It made about 1,250 predictions per second, about 80,000 nanoseconds each, before any search. A B-tree lookup over the same data took about 300 nanoseconds, and a binary search over the whole array about 900. The network lost by more than two orders of magnitude, for three reasons.

1. TensorFlow is built to run large models. Calling it for one small prediction from Python costs far more than the arithmetic.
2. The "last mile" is hard. Seen from far away, the CDF of real keys is a smooth curve, and a small network fits it well. Zoom in on a few dozen keys and the curve becomes a staircase of irregular steps. One network that must get every step right needs to be large.
3. A B-tree touches only the nodes on one path, and the top nodes stay in the cache. A network multiplies every weight for every prediction.

> **Figure F5.** Left: the CDF of 10,000 synthetic log-normal keys looks like a smooth curve. Right: a zoom on 40 consecutive keys near the median shows irregular steps.
> File: `main-content-work/figures/F5_cdf_zoom.png` (also `.svg`)
> Credit: Adapted from Kraska et al. (2018), Figure 2. Synthetic data.

The first reason is an engineering problem, and the second and third reasons need a different design.

> **Read after the video.** Kraska et al.'s Learning Index Framework (LIF) does not call TensorFlow at lookup time; it extracts the trained weights and writes C++ code, which runs a simple model in about 30 nanoseconds.

### 1.6 Recursive model index

**Takeaway:** A recursive model index (RMI) uses a small top model to pick one of many simple expert models, and the expert, which only sees its own region of keys, predicts the position.

Narrowing 100 million positions down to 10,000 is easy even for a simple model, and so is narrowing 10,000 down to 100 if the model only has to fit those 10,000 keys. The hard part is doing both with one model, so the work is split across several models.

A **recursive model index** has stages. The model of stage 1 takes the key and makes a rough prediction, which does not go to the search: it selects which model of the next stage handles the key. With $M$ models in the next stage, the key goes to model number

$$j = \left\lfloor \frac{M \cdot \hat p_1}{N} \right\rfloor$$

where $\hat p_1$ is the stage-1 prediction and $N$ the number of keys. The models of the next stage are the **experts**; the last stage predicts the position, and each of its models stores its own minimum and maximum error, as the single line did. Each model is trained with squared error on the keys that reach it, stage by stage.

We build a two-stage RMI on the twelve keys. Stage 1 is our line $\hat p_1 = \text{key}/4$, and stage 2 has $M = 2$ experts. Key 3 gets $\hat p_1 = 0.75$, so $j = \lfloor 2 \cdot 0.75 / 12 \rfloor = 0$. Key 30 gets $\hat p_1 = 7.5$, so $j = \lfloor 1.25 \rfloor = 1$. Every key below 24 goes to expert 0 and every key above it to expert 1, so each expert sees one cluster. Each expert fits its own line, rounded to two decimals so that you can recompute it:

| Expert | Keys it receives | Its rounded line | Error range of the rounded line | Width |
|---|---|---|---|---|
| 0 | 3, 5, 6, 8, 11, 12 | $\hat p = 0.53 \cdot \text{key} - 1.46$ | $[-0.37, +0.28]$ | 0.65 |
| 1 | 30, 34, 36, 41, 43, 46 | $\hat p = 0.31 \cdot \text{key} - 3.34$ | $[-0.37, +0.18]$ | 0.55 |

The single line had an error range of width 3.5 positions. Each expert has a width below one position. Look up key 34 again: expert 1 predicts 7.20, the window is $[6.83, 7.38]$, and the only position inside it is 7. The search checks one position.

> **Figure F6.** The two-stage RMI of the running example. Stage 1 ($\hat p = \text{key}/4$) routes each key with $\lfloor 2\hat p/12 \rfloor$ to expert 0 (keys 3 to 12) or expert 1 (keys 30 to 46); each expert predicts the position within its half.
> File: `main-content-work/figures/F6_rmi.png` (also `.svg`)
> Credit: Adapted from Kraska et al. (2018), Figure 3.

> **Figure F7.** Left: one line over all twelve keys, error range 3.5 positions. Right: the two expert lines of the RMI, error ranges 0.65 and 0.55.
> File: `main-content-work/figures/F7_line_vs_rmi.png` (also `.svg`)
> Credit: Made for this lecture.

Why does this beat a B-tree? A lookup runs only one model per stage, so the size of the index is separate from its execution cost, and no search happens between stages: the output of one stage is the address of the next model.

> **Check Q2.** Look up key 41 in the two-stage RMI. Which expert does stage 1 choose, what does the expert predict, and which positions must the search check?

### 1.7 Hybrid index with a B-tree fallback

**Takeaway:** Training replaces any last-stage model whose worst error exceeds a threshold with a small B-tree, so a learned index is never much worse than a B-tree.

What happens if one region of the keys is too irregular for any simple model? Algorithm 1 of the paper (Hybrid End-to-End Training) answers with a fallback. It trains the stage-1 model on all keys and then each model on the keys routed to it. It then computes each last-stage model's maximum absolute error, and if that error is above a threshold, it replaces the model with a B-tree over its keys. In the worst case, data that no model can learn, every expert becomes a B-tree and the index is almost exactly a B-tree.

> **Read after the video.** Training is cheap for linear models: a few seconds for a simple RMI over 200 million records. On the integer datasets of the paper the authors report no significant benefit from hybrids; on strings, hybrids help.

### 1.8 Results and limits of learned range indexes

**Takeaway:** On three datasets of about 200 million keys, a two-stage RMI was up to about 3 times faster than a tuned B-tree and up to two orders of magnitude smaller; inserts remain an open problem.

The main experiment compares a cache-optimized B-tree with two-stage RMIs on two real datasets, web-server log timestamps (Web) and map longitudes (Map), and one synthetic log-normal dataset. The table shows the B-tree with 128 keys per page against the RMI with 100,000 experts.

| Dataset | B-tree size (MB) | B-tree lookup (ns) | RMI size (MB) | RMI lookup (ns) |
|---|---|---|---|---|
| Map | 13.11 | 265 | 1.53 | 82 |
| Web | 12.98 | 260 | 1.53 | 144 |
| Log-normal | 12.46 | 263 | 1.53 | 152 |

> **Figure F8.** Lookup time and index size of the B-tree (128 keys per page) and the two-stage RMI (100,000 experts) on the three datasets.
> File: `main-content-work/figures/F8_li_vs_btree.png` (also `.svg`)
> Credit: Data from Kraska et al. (2018), Figure 4.

On Map, the lookup time drops from 265 to 82 nanoseconds, a speed-up of about 3.2 times, and the index is 8.6 times smaller. With 10,000 experts the index shrinks to 0.15 MB, 87 times smaller than the B-tree, at 98 ns per lookup; that row is the source of "two orders of magnitude smaller". Map longitudes are close to linear, the easy case; Web timestamps follow class schedules, weekends and holidays, and the gain shrinks.

These gains hold for read-only, in-memory, sorted integer keys, and each part of that setting marks a limit. No insert is tested; an insert can shift many positions and change the distribution that the model learned, and the paper only sketches options, such as a separate index for new keys that is merged in later. Data spread over disk pages breaks the assumption of one contiguous array. The authors do not claim that learned indexes will replace B-trees, only that they open "an entirely new research direction".

> **Read after the video.** On a string dataset, the plain learned indexes were slower than the B-tree, and only one of the four hybrid configurations and a quaternary-search variant were slightly faster.

### 1.9 Learned hash functions *(read after the video)*

**Takeaway:** A model of the CDF, scaled to the number of slots, is a hash function that spreads the keys evenly, so fewer keys collide.

A hash table works best with every key in a different slot. With as many slots as keys, a random hash leaves about one key in three without a slot of its own; Kraska et al. measured 35.3% of keys in conflict on their Map data (Appendix A3). A CDF model spreads keys evenly by construction: if $F$ were exact, $h(\text{key}) = F(\text{key}) \cdot M$ for $M$ slots would give every key its own slot.

Try it on the twelve keys with twelve slots. A simple multiplicative hash, $(\text{key} \cdot 2654435761 \bmod 2^{32}) \bmod 12$, puts them in slots 11, 5, 6, 4, 11, 8, 6, 10, 8, 1, 11, 6: five keys go to a slot that already contains a key, close to the 4.2 that a random hash is expected to give. The rounded RMI positions put them in slots 0 to 11, one key each, with no conflicts.

> **Figure F9.** Left: the twelve running keys placed into twelve slots by a random hash (five conflicts) and by the RMI as a hash function (no conflicts). Right: share of keys in conflict on the paper's three datasets, random hash against learned hash.
> File: `main-content-work/figures/F9_hash_conflicts.png` (also `.svg`)
> Credit: Right panel: data from Kraska et al. (2018), Figure 8. Left panel: made for this lecture.

On the paper's data, conflicts fell from 35.3% to 7.9% on Map, from 35.3% to 24.7% on Web and from 35.4% to 25.9% on log-normal, for a model cost of 25 to 40 nanoseconds per key. Fewer conflicts pay off most when each conflict is expensive, such as large records or a hash table spread over machines.

### 1.10 Learned Bloom filters *(read after the video)*

**Takeaway:** A learned Bloom filter is a classifier that answers "probably in the set", backed by a small ordinary Bloom filter for the keys the classifier misses, so it keeps the rule of no false negatives.

A **Bloom filter** answers "is this key in the set?" with no false negatives and a small rate of false positives (Appendix A4). Can a model do the same in less memory? A Bloom filter is a binary classifier, key or non-key, so the natural model is a classifier $f(x)$ that outputs the probability that $x$ is a key, with a threshold $\tau$. A classifier alone has false negatives, keys that it scores below $\tau$. The repair is the pattern of the hybrid index: put the stored keys with $f(x) < \tau$ in a small ordinary Bloom filter, the **overflow filter**. A lookup checks the classifier first and, if the score is below $\tau$, checks the overflow filter. Every stored key is found by one of the two.

> **Figure F10.** Top: an ordinary Bloom filter, $k$ hash functions into a bit array. Bottom: the learned Bloom filter, a classifier with threshold $\tau$ and an overflow Bloom filter for the keys the classifier rejects.
> File: `main-content-work/figures/F10_learned_bloom.png` (also `.svg`)
> Credit: Adapted from Kraska et al. (2018), Figure 9.

A non-key passes if the classifier accepts it, or if the classifier rejects it and the overflow filter gives a false positive. With $\text{FPR}_\tau$ and $\text{FPR}_B$ the two false-positive rates, the total is $\text{FPR}_O = \text{FPR}_\tau + (1 - \text{FPR}_\tau)\,\text{FPR}_B$; with both at half of a 1% target, it is 0.998%. On 1.7 million phishing URLs, an ordinary Bloom filter at 1% false positives needs 2.04 MB; a small recurrent network over the characters of a URL plus its overflow filter need 1.31 MB, 36% less. Training needs examples of non-keys, taken from past queries, and the measured rate holds only for future queries like them.

### 1.11 Guiding questions for learned indexes

| Question | Learned index |
|---|---|
| T1. What does the model predict? | The position of a key in a sorted array, which is the CDF times N |
| T2. What limits the damage? | The stored minimum and maximum error and a local search; a B-tree replaces any expert whose error is too large; for learned Bloom filters (read after the video), an overflow Bloom filter |
| T3. Where does the signal come from? | The stored keys themselves: each key's position is its label, so training data costs nothing. The learned Bloom filter also needs non-keys, taken from past queries |

**Answers to the checks of Part 1.**

- **Q1.** The minimum error is 0 and the maximum error is the page size, 100 positions: the tree says "the key is in this page". A lookup visits $\log_{100}(10^8) = 4$ levels: 100 million, 1 million, 10,000 and 100 before reaching the record.
- **Q2.** Stage 1 predicts $41/4 = 10.25$ and computes $\lfloor 2 \cdot 10.25 / 12 \rfloor = \lfloor 1.708 \rfloor = 1$; expert 1 therefore handles the key. Expert 1 predicts $0.31 \cdot 41 - 3.34 = 9.37$ with window $[9.00, 9.55]$, and the search checks only position 9 (key 41).

**Questions for the discussion board.**

- *Is the learned index used in real systems?* Kraska et al. (2018) evaluate a research prototype and report no production deployment. Their experiments use read-only in-memory data, and support for inserts is left open.
- *Why not use interpolation search, which also guesses a position from the key?* Interpolation search is a learned index with the simplest model, a line through the first and last key of the current range. Kraska et al. compare against a fixed-size B-tree with interpolation search and report 280 ns against 105 ns for their multivariate learned index on log-normal data (Figure 5).
- *What happens when the data changes?* The model and its error bounds are valid only for the keys they were computed on. New keys need retraining or a separate structure; a B-tree rebalances locally instead.
- *Does a learned index need a GPU?* No. All results of the paper run on a CPU; the GPU argument concerns future hardware.

The sorted keys supply training labels at no extra cost because every stored key already has a known position. Most other DBMS components lack free labels. To learn which query plan is fast, you must run the plan and wait. How do you learn from labels that cost a query execution each? That is the problem of the query optimizer, one box up on the map.

---

## 2. Bao: learned steering of a query optimizer

*Source: Marcus et al. (2021). Presenter B.*

On the map, Part 2 is at the optimizer, in the optimization group of AI4DB.

### 2.1 Cardinality errors in the optimizer

**Takeaway:** A cost-based optimizer picks a plan from estimated row counts; when an estimate is far off, the same switch that makes one query 3 times faster makes another almost 50 times slower.

You have seen `EXPLAIN` in PostgreSQL: it shows the plan that the optimizer chose, with an estimated number of rows at each operator. The optimizer chooses join algorithms and join orders by a cost model, and the cost model runs on those estimates, the **cardinalities**. (Appendix A7 reviews plans, joins and cardinality estimation.) `EXPLAIN ANALYZE` also runs the query and prints, next to each estimate, the actual rows per loop and the number of loops; the actual row count of an operator is the two multiplied.

The figure shows a query of our lab: the orders of one warehouse, joined to their items and products. Its five filters on orders all follow from the warehouse, but the planner multiplies their selectivities as if they were independent, so the estimates of the scan and of every join above it up to the top join are orders of magnitude too small. With so few rows expected, nested-loop joins look cheap, and PostgreSQL picks them. After `SET enable_nestloop = off`, the same estimates lead to hash joins, which run faster on our recording; the figure prints both execution times.

> **Figure F11.** `EXPLAIN ANALYZE` of lab query q1 under the default settings (H0) and with `enable_nestloop = off` (H1). Each node shows the estimated rows and the actual rows (rows per loop times loops); the top join is outlined, and each panel prints its execution time.
> File: `main-content-work/figures/F11_explain_analyze.png` (also `.svg`)
> Credit: Made for this lecture from the PostgreSQL plans of the lab.

Is switching nested loops off a general fix? Bao's Figure 1 tries exactly that on two queries of the Join Order Benchmark (JOB, 113 queries over the IMDb movie database). Query 16b runs 3 times faster without loop joins. Query 24b runs almost 50 times slower, because for that query the loop join was the right choice.

> **Figure F12.** Run time with nested-loop joins disabled, relative to PostgreSQL's default plan, on a log scale: query 16b becomes 3 times faster, query 24b almost 50 times slower.
> File: `main-content-work/figures/F12_loop_join_hint.png` (also `.svg`)
> Credit: Data from Marcus et al. (2021), Section 1.

Our running example for Part 2 copies that pattern with two invented queries and three **hint sets**, which are combinations of optimizer switches. Times are in seconds.

| Query | H0: no hint (all operators on) | H1: disable nested-loop join | H2: disable hash join |
|---|---|---|---|
| Qa (selective; the loop join is right) | 2.0 | 95.0 | 2.1 |
| Qb (rows under-estimated; the loop join is wrong) | 30.0 | 10.0 | 33.0 |

For Qb, H1 is 3 times faster than the default, whereas for Qa it is 47.5 times slower. Because no single hint set is best for both queries, the choice has to depend on the query.

### 2.2 Failures of earlier learned optimizers

**Takeaway:** Learned optimizers before Bao needed days of training, broke when the data or schema changed, and sometimes picked plans 100 times slower than the traditional optimizer.

Earlier systems trained models to replace the cardinality estimator or the whole optimizer, the end-to-end optimizers of the AI4DB map.

These failures shared one cause: because each system tried to replace the optimizer, it had to relearn everything the optimizer already knew.

> **Read after the video.** Marcus et al., who built earlier learned optimizers, identify sample efficiency, brittleness and tail catastrophe:
>
> 1. **Sample efficiency.** A learned cardinality estimator needs true cardinalities as labels, and computing them is the expensive work the estimator was meant to avoid. Reinforcement-learning optimizers needed thousands of queries, on the order of days, before they beat the traditional optimizer.
> 2. **Brittleness.** When the data, the schema or the workload changed, the models went stale or had to be retrained from scratch.
> 3. **Tail catastrophe.** On average the learned optimizers did well, but on a few queries they chose plans about 100 times slower. For a dashboard that displays only after its slowest query finishes, tail latency controls the user wait time.

### 2.3 Query hints and hint sets

**Takeaway:** Bao keeps the traditional optimizer and only chooses, per query, which hint set to give it, so every plan Bao can run is a plan the optimizer itself built.

Bao takes the opposite position. The traditional optimizer holds decades of hand-written knowledge, so Bao keeps it and only steers it with coarse **hints**. A hint is a boolean flag that the optimizer accepts, such as "disable nested-loop joins". In PostgreSQL the flags are planner settings such as `enable_nestloop`, `enable_hashjoin`, `enable_mergejoin`, `enable_seqscan`, `enable_indexscan` and `enable_indexonlyscan` (PostgreSQL documentation, "Planner Method Configuration"). A setting turned off does not forbid its operator: it discourages it by a large penalty on the estimated cost, so the planner uses the operator only when it has no other way to run the query.

A **hint set** is a valid combination of flags, and Bao assumes that the valid sets are known in advance. The paper's example of an invalid set is that, for PostgreSQL, one cannot disable loop, merge and hash joins at once. Read it as Bao's validity rule: with all three join settings off, PostgreSQL still returns a plan, but the penalties no longer steer the choice of join. Bao's experiments use 48 hint sets, each a subset of the join operators {hash, merge, loop} combined with a subset of the scan operators {sequential, index, index only}.

For each incoming query Bao asks the optimizer for one plan per hint set, predicts which plan will run fastest, and executes that one. Every candidate plan is a correct plan, because the optimizer built it, and the choice is small: 48 plans, where mixing parts of plans across hint sets would give, by the paper's bound $O(k \times 2^n)$ for $k$ hint sets and $n$ relations, on the order of $48 \cdot 2^5 = 1{,}536$ options for a query over 5 relations.

> **Read after the video.** Marcus et al. (2021) do not list the 48 sets or state which of the 49 combinations with at least one operator of each kind they leave out. They refer readers to an online appendix for details.

### 2.4 Hint selection as a contextual bandit

**Takeaway:** Each hint set is an arm of a contextual multi-armed bandit: Bao sees the plans, pulls one arm, observes the run time, and tries to keep its regret small.

Picture a row of slot machines, the "one-armed bandits" of a casino. You learn a machine's average reward only by playing it, and every pull of a machine you know is a pull you did not spend finding a better one. This is the **multi-armed bandit** problem (Appendix A8). In the **contextual** version, you see some information before each pull that hints at which machine gives the highest reward this time.

Bao maps onto it directly. Each hint set is an arm, and each query is one round. The context is the set of plans the optimizer produces, one per hint set, and the payout is the measured run time of the executed plan. After the run, the pair (plan, run time) is added to Bao's **experience**.

The quantity to keep small is the **regret**: how much slower the chosen plan was than the best plan for that query. In the running example, if Bao runs Qb with H0 it takes 30 seconds while H1 would have taken 10, a regret of 20 seconds. Running Qa with H1 costs a regret of 93 seconds, and running Qa with H2 only 0.1 seconds.

> **Read after the video.** Marcus et al. square the difference in their Equation 1, $R_q = \big(P(\text{chosen plan}) - \min_i P(\text{plan of hint set } i)\big)^2$, where $P$ is the run time of a plan. Squaring makes one large loss count more than several small ones with the same total. For Qb with H0 that is $20^2 = 400$ squared seconds. Part 2 uses the plain difference in seconds.

> **Check Q3.** Without any model, what is the regret of always choosing H0, on Qa and on Qb? Which single hint set has the smallest total regret over one run of Qa and one run of Qb?

### 2.5a Thompson sampling

**Takeaway:** Thompson sampling acts on a model drawn at random from the models that fit the experience, so hint sets that might be best still get tried, and hint sets that are clearly bad stop being tried.

Bao needs a rule that balances two goals. **Exploitation** means running the plan that looks fastest given the experience so far. **Exploration** means sometimes running another plan, because the experience may be wrong. Pure exploitation can stick with a mediocre plan forever; pure exploration wastes time on plans known to be slow.

Here is the failure of pure exploitation in the running example. Suppose the experience so far fits two models of Qb's run times equally well:

| Model of Qb's run times (s) | H0 | H1 | H2 | Picks |
|---|---|---|---|---|
| $\theta_1$ | 25.0 | 40.0 | 31.0 | H0 |
| $\theta_2$ | 26.0 | 12.0 | 30.0 | H1 |
| Average of the two | 25.5 | 26.0 | 30.5 | H0 |

A system that always trusts the average model picks H0 every time. Because it never runs H1, it never learns that H1 takes 10 seconds, and it loses 20 seconds on every run of Qb.

**Thompson sampling** fixes this with randomness. Write $\theta$ for the parameters (the weights) of the model and $E$ for the experience. Instead of the single most plausible $\theta$, Thompson sampling draws $\theta$ at random from the distribution of plausible models given $E$, in which each model's chance grows with how well it fits, and acts on the drawn model. In the table, it draws $\theta_1$ or $\theta_2$ with equal chance, so half the time it runs H1 and sees 10 seconds, and from then on the experience rules $\theta_1$ out. A hint set that no plausible model favours, such as H2 here, is rarely tried. (Students who know Bayes' rule will recognize the distribution as the posterior $P(\theta \mid E)$.)

How does a neural network "draw a model"? Bao uses the simplest known method, the **bootstrap**: draw $|E|$ examples from the experience with replacement, so some examples appear twice and some not at all, and train the network on that sample. Each resample gives a slightly different network, and the spread between them reflects how uncertain the data leaves the model.

### 2.5b Exploration under noise

**Takeaway:** In simulation, exploring costs a little regret when one hint set is far ahead and saves a lot when hint sets are close and run times are noisy.

Does exploration always pay? We simulate three policies: always the default H0, **greedy** (try each hint set once per query, then always take the best average seen so far) and Thompson sampling, with run times that vary randomly around their table values (the logarithm of the time gets noise with standard deviation 0.4).

On the running example, where each query's best hint set is far ahead or almost tied, exploring costs a little: over 500 runs, always H0 loses 5,005 seconds, greedy 153 and Thompson sampling 174. (The lab repeats this experiment.) Now make the hint sets close but not tied: one repeated query whose typical (median) run time is 12 seconds under H0, 10 under H1 and 15 under H2, with the same noise. The figure compares the same three policies.

> **Figure F13.** Cumulative regret over 500 runs of the toy query (median run times H0 12 s, H1 10 s, H2 15 s, noisy runs): always the default H0, greedy (try each hint set once, then always the best average so far), and Thompson sampling. Lines are means over 1,000 simulations; bands span the 5th to 95th percentile.
> File: `main-content-work/figures/F13_bandit_regret.png` (also `.svg`)
> Credit: Made for this lecture (simulation).

Always running the default costs 2 seconds on every run, 1,000 seconds in total. Greedy averages 297 seconds, but in 24.5% of the simulations an unlucky early run made H1 look slow, greedy locked onto a worse hint set, and it was still losing time at the end. Thompson sampling averages 103 seconds, and only 0.3% of its simulations were still losing at the end. Bao cannot know in advance which case a query is in, so it accepts the small loss to avoid the large one. Both experiments are toys that show the mechanism; they do not reproduce Bao's numbers.

> **Read after the video.** For each hint set, the simulated Thompson sampling draws an average log run time from a normal distribution centred on the observed mean. The distribution spread shrinks as the hint set runs more often, and the policy picks the hint set with the best draw.

### 2.6 Plan trees as vectors

**Takeaway:** Bao turns each plan into a binary tree whose nodes are short vectors (the operator type, the optimizer's row estimate and cost estimate), and never encodes table or column names.

To predict the run time of a plan, the model needs the plan as numbers. Bao does it in two steps. First, **binarization**: some operators, such as Sort or Aggregate, have one child, and joins have two, so Bao gives each one-child node an empty "null" right child, which keeps the tree shape uniform. Second, **vectorization**: each node becomes a vector of a one-hot encoding of the operator type (a 1 in the position of, say, Merge join and 0 elsewhere) and the optimizer's cardinality and cost estimates for that node.

> **Figure F14.** A plan (Aggregate over a Merge join of Sort(Seq scan A) and Seq scan B), its binarized form with null children, and the same tree with each node replaced by its vector: operator one-hot, estimated cardinality and estimated cost.
> File: `main-content-work/figures/F14_plan_vectors.png` (also `.svg`)
> Credit: Adapted from Marcus et al. (2021), Figures 3 and 4.

The encoding avoids the brittleness of earlier learned optimizers because its vectors contain no table names and no column names, so a schema change does not invalidate the model. The data enters only through the optimizer's own estimates, so when the data changes, the estimates change with it.

> **Read after the video.** Bao can also add to each scan node the fraction of the scanned table that is already in the buffer cache. The cache fraction lets Bao prefer a plan whose input is already in memory. Traditional cost models capture this effect only with heavy engineering and hand-tuning.

### 2.7 Tree convolution

**Takeaway:** A tree convolutional network slides small filters over each parent and its two children, so it learns the plan patterns that engineers look for, and outputs one predicted run time.

An experienced engineer reads a plan by spotting patterns: a chain of merge joins with no sorts between them is good; a hash join that builds its table over a huge input may spill to disk. No single pattern decides whether a plan is fast, but the engineer judges the plan from all of them together. **Tree convolution** learns such patterns from data.

It works like image convolution (Appendix A9), where a small filter looks at a pixel and its neighbours. In a tree, a filter looks at a node and its two children. It is a layer as in the neural network of Part 1, with one weight matrix per role: one standard way to write it is $\text{ReLU}(W_p x_{\text{parent}} + W_l x_{\text{left}} + W_r x_{\text{right}} + b)$, where the $x$ are node vectors. The same filter slides over every node, so one filter detects one pattern wherever it occurs. Bao stacks three such layers, so later layers see larger patterns, then pools the tree into one vector ("dynamic pooling": in the tree-based network that Bao builds on, the maximum of each feature over all nodes, so a tree of any size gives a vector of fixed length) and passes it through two fully connected layers to output the predicted run time.

> **Figure F15.** One tree-convolution filter covering a parent and its two children, sliding over the binarized plan; after three layers, dynamic pooling and two fully connected layers give the predicted run time.
> File: `main-content-work/figures/F15_tree_conv.png` (also `.svg`)
> Credit: Adapted from the description in Marcus et al. (2021), Section 3.1.2 and Figure 5.

> **Read after the video.** To test whether Bao needs a neural network, Marcus et al. (2021) trained a random forest and a linear regression on summary statistics of the node vectors. Neither matched PostgreSQL's performance, which suggests that keeping the tree structure matters.

### 2.8 Training loop of Bao

**Takeaway:** For each query Bao plans once per hint set, predicts each plan's run time, executes the Thompson-sampled choice, stores the result, and retrains every n queries on the last k results.

> **Figure F16.** Bao's loop: the query goes to the optimizer once per hint set; each plan is vectorized; the tree convolutional network predicts its run time; Thompson sampling picks one plan; the execution engine runs it; the (plan, run time) pair joins the experience, which retrains the network periodically.
> File: `main-content-work/figures/F16_bao_loop.png` (also `.svg`)
> Credit: Adapted from Marcus et al. (2021), Figure 2.

Classical Thompson sampling draws a new model after every round. For Bao that would mean training a neural network after every query, on an experience that grows without bound. Bao therefore retrains only every $n$ queries and keeps only the $k$ most recent experiences; the experiments use $n = 100$ and $k = 2000$. Between retrainings Bao keeps the same sampled model, so a bad choice can repeat until the next retraining.

> **Read after the video.** Planning becomes slower under Bao: maximum planning time reached 210 ms compared with 140 ms for PostgreSQL.

### 2.9 Results and limits of Bao

**Takeaway:** On a cloud workload Bao halved the cloud cost of PostgreSQL's optimizer, cut 99th-percentile latency from 130 s to under 20 s, and beat PostgreSQL within about two hours of learning.

The experiments run three workloads on Google Cloud machines, among them IMDb (7.2 GB, 5,000 queries, an extension of the JOB benchmark). On the IMDb workload with an N1-16 machine (16 virtual CPUs), Bao reduced the cloud cost from $4.60 to $2.20, 52% lower including the GPU. Most of the gain came from the tail: on an N1-8 machine the 99th-percentile latency fell from 130 seconds to under 20. From a cold start, Bao matched PostgreSQL within an hour and beat it within two.

> **Figure F17.** Three results on PostgreSQL: cloud cost in dollars of the IMDb workload on an N1-16 machine ($4.60 against $2.20), 99th-percentile latency on an N1-8 machine (130 s against under 20 s), and the time to match a traditional optimizer that the paper's Table 2 gives (Neo 24 hours, Bao 1 hour).
> File: `main-content-work/figures/F17_bao_results.png` (also `.svg`)
> Credit: Data from Marcus et al. (2021), Section 5.2 and Table 2.

A smaller experiment shows that the model starts inaccurate. Bao's prediction error peaked at 300%, yet it did not choose catastrophic plans. Bao measures the error with its own version of the **Q-error**, $\max(x/y, y/x) - 1$ for prediction $x$ and true value $y$ (the common definition omits the $-1$): predicting 8 seconds for a plan that takes 2 gives 3, that is 300%.

> **Check Q4.** Bao predicts 2 seconds for a plan that takes 8. What is its Q-error? Why does the Q-error treat over- and under-estimates the same way, while the plain ratio $x/y$ does not?

Bao can only choose among plans the optimizer produces, so it cannot find a plan that no hint set leads to. It needs many queries on the same database to learn from, a GPU for training, and a cost-based optimizer that accepts hints.

> **Read after the video.** Against a commercial database system the gain was about 20%. Neo, an earlier learned optimizer that builds plans itself, needed 24 hours to match PostgreSQL and overtook Bao after 65 hours on a stable workload. Two more experiments test the design. No single fixed hint set beat PostgreSQL's default (even the best one, disabling loop joins, ran slower). Bao tried a cross-join hint set (100 times slower than optimal) once and did not pick it again. Bao's rounds are not strictly independent bandit rounds because each executed plan changes which pages remain in the buffer cache for the next query.

### 2.10 Guiding questions for Bao

| Question | Bao |
|---|---|
| T1. What does the model predict? | The run time of the plan that each hint set produces |
| T2. What limits the damage? | The traditional optimizer still builds every candidate plan, so every choice is a valid plan; Thompson sampling stops choosing hint sets that are clearly bad |
| T3. Where does the signal come from? | The measured run time of each executed query: one label per query, obtained by running it |

**Answers to the checks of Part 2.**

- **Q3.** Always H0: regret 0 on Qa (H0 is best there) and 20 seconds on Qb, total 20. H1: 93 on Qa and 0 on Qb, total 93. H2: 0.1 on Qa and 23 on Qb, total 23.1. H0 has the smallest total yet still loses 20 seconds on every run of Qb. Choosing per query (H0 for Qa and H1 for Qb) gives regret 0.
- **Q4.** $\max(2/8, 8/2) - 1 = 4 - 1 = 3$, a Q-error of 300%, the same as predicting 8 for a plan that takes 2. The plain ratio would give 0.25 for one error and 4 for the other, as if under-estimating were a smaller mistake; Q-error measures both as "off by a factor of 4". Under the common definition without $-1$, both errors score 4.

**Questions for the discussion board.**

- *Does Bao change the SQL?* No. It changes only which operators the optimizer is discouraged from using, through flags such as `enable_nestloop`. The result of the query is the same.
- *Can I use Bao on any database?* The prototype runs on PostgreSQL and was also tested on a commercial system. It needs an optimizer that accepts hints and enough queries on the same database to learn from.
- *What about a query Bao has never seen?* Because the model reads only plan structure and estimates without query text, it generalizes to new queries built from known operators. On the 113 held-out JOB queries, Bao regressed on only three (all under 3 seconds) and improved ten by more than 20 seconds.
- *Why not use the most accurate model instead of sampling?* Because the most likely model never tries hint sets it predicts are slow, it cannot correct a wrong estimate.
- *Greedy did better on the two invented queries Qa and Qb. Why not use greedy?* Greedy wins when the best hint set is far ahead because one try is enough to see it (153 against 174 seconds of regret). It fails when hint sets are close and run times are noisy: in the simulation of Part 2 it stayed with a worse hint set in 24.5% of the simulations, against 0.3% for Thompson sampling.

The index model and Bao both predict a number, and a working system checks that number: the local search checks the position, the optimizer guarantees each plan. What if the model produces the whole query? Then there is no hand-built system behind it to catch the mistake. That is the setting of text-to-SQL.

---

## 3. LLMs as database interfaces

*Source: Li et al. (2023), the BIRD benchmark. Presenter C.*

On the map, Part 3 is at the top: the interface, where Zhou et al. (2025) place NL2SQL among the LLM tasks of data analysis.

### 3.1 Text-to-SQL task

**Takeaway:** Text-to-SQL turns a question in natural language, the database schema and any extra knowledge into a SQL query, so that a person who cannot write SQL can still query the data.

A manager asks: "What is the average salary of employees whose performance is poor?" The answer sits in a database, but the manager does not write SQL. A **text-to-SQL** system writes the query, and LLMs such as GPT-4 write SQL well enough that this has become a product feature. (Appendix A10 reviews how an LLM is prompted.)

Li et al. state the task as a function:

$$Y = f(Q, D, K \mid \theta)$$

where $Q$ is the question, $D$ the database (its tables and columns), $K$ the **external knowledge evidence**, a short note written by a domain specialist that links words in the question to values in the data, $Y$ the SQL query, and $\theta$ the parameters of the model $f$.

Our running example for Part 3 is a database of two tables, after the example of the paper's Figure 1:

| Table | Columns |
|---|---|
| `position` | `positionID`, `positiontitle` (Manager, Trainee, Analyst) |
| `employee` | `em_id`, `last_name`, `salary`, `performance`, `positionID` |

It has five employees:

| em_id | last_name | salary | performance | positionID |
|---|---|---|---|---|
| 1 | Milgrom | US$57,500.00 | Average | 1 (Manager) |
| 2 | Adams | US$19,500.00 | Poor | 2 (Trainee) |
| 3 | Wood | US$69,000.00 | Excellent | 1 (Manager) |
| 4 | Tran | US$42,000.00 | Poor | 3 (Analyst) |
| 5 | Nguyen | US$75,000.00 | Excellent | 3 (Analyst) |

In this database `salary` is stored as text, in the form `US$57,500.00`, the way it arrived from another system. Production databases often store numeric values in formatted text like this.

### 3.2 Limits of earlier benchmarks

**Takeaway:** On the Spider benchmark, the best execution accuracy rose from 53.5% to 85.3% in three years, but Spider's databases hold few rows and clean values; BIRD adds the three things real databases have: dirty values, knowledge outside the schema, and queries large enough that efficiency matters.

By 2023 the best system on the Spider benchmark answered 85.3% of its questions correctly; three years before, the best system answered 53.5%. The paper's title asks the natural question: can an LLM already serve as a database interface? The authors' answer is no, because Spider tests mostly the schema. Its databases average about 2,000 rows each; BIRD's average 549,000. With few rows, a model can get the query right without ever looking at the values. With real data, three problems appear, and BIRD's Figure 1 shows one example of each.

| Challenge | Example question | What the correct SQL needs |
|---|---|---|
| Dirty values | "What is the average salary of the worst performing managers?" | Salaries are text such as `US$57,500.00`; the SQL must strip `US$` and the commas and convert the rest to a number before `AVG` |
| External knowledge | "How many accounts are eligible for loans in New York City?" | A fact from outside the schema: only accounts of type `OWNER` are eligible |
| Efficiency | "Among the coaches who have served more than 2 NBA teams, ..." | Two correct queries return the same rows; one runs in 22.4 s, the other, written with `EXISTS`, in 4.0 s |

Table 1.

Our running example reproduces the first problem. Ask SQLite `SELECT AVG(salary) FROM employee WHERE performance = 'Poor'` and it answers 0.0, without an error: SQLite reads the text `US$19,500.00` as the number 0. The correct query, `AVG(CAST(REPLACE(SUBSTR(salary, 4), ',', '') AS REAL))`, answers 30,750. The wrong answer 0.0 looks like a valid number, and so a user who does not read the SQL has no sign that it is wrong.

### 3.3 Construction of BIRD

**Takeaway:** BIRD has 12,751 question-SQL pairs over 95 real databases (33.4 GB, 37 domains), each SQL written twice by independent annotators and checked by experts.

The databases come from Kaggle (32%), the CTU Prague Relational Learning Repository (48%) and open tables that the authors cleaned into schemas (20%). They are split into 69 databases for training, 11 for development and 15 for a hidden test set, so a model cannot have seen the test databases. Each database comes with a **description file** that spells out abbreviated column names and explains coded values.

> **Read after the video.** Two features protect the quality. In **double-blind annotation**, two annotators write SQL for the same question without talking to each other; if their queries return the same result, the pair is kept, and if not, a domain specialist decides. And when a question needs knowledge outside the schema, the annotator writes it down as **evidence**, in one of four kinds: numeric reasoning (a formula), domain knowledge, synonyms, and value illustration (what a coded value means). Value illustration is needed by 70.1% of the questions.

### 3.4 Execution accuracy and valid efficiency score

**Takeaway:** Execution accuracy (EX) counts the predictions whose result equals the result of the reference query; the valid efficiency score (VES) gives each correct prediction a credit scaled by its speed relative to the reference.

How do you decide whether a predicted query is right? Comparing the SQL text fails, because many different queries are correct. BIRD runs both the predicted query and the **gold query**, the reference SQL written by the annotators, and compares the results. The **execution accuracy** is the share of questions whose predicted query returns the same result set as the gold query:

$$\text{EX} = \frac{1}{N} \sum_{n=1}^{N} \mathbb{1}(V_n = \hat V_n)$$

where $V_n$ is the result of the gold SQL for question $n$, $\hat V_n$ the result of the predicted SQL, $N$ the number of questions, and $\mathbb{1}$ equals 1 when the two results are equal and 0 otherwise. The results are compared as sets, so row order and duplicate rows do not count.

The **valid efficiency score** adds speed. A prediction scores only if it is correct, and its score is the square root of how much faster it is than the gold query:

$$\text{VES} = \frac{1}{N} \sum_{n=1}^{N} \mathbb{1}(V_n = \hat V_n) \cdot \sqrt{\frac{T(Y_n)}{T(\hat Y_n)}}$$

where $T(\cdot)$ is the measured run time of a query, $Y_n$ the gold query and $\hat Y_n$ the predicted query of question $n$ (the paper writes $E(\cdot)$; we use $T$ because $E$ already names Bao's experience). A correct prediction as fast as the gold query scores 1, one twice as fast scores $\sqrt 2 = 1.414$, and one four times slower scores 0.5.

> **Read after the video.** The square root damps the effect of a run that happens to be unusually fast or slow; BIRD also runs each query 100 times and drops outliers before averaging.

Here are four questions on our running database, with a gold query, a model's predicted query, and run times that we assume for the example.

| # | Question | Predicted SQL | Result vs gold | Gold time | Predicted time | Hit | $\sqrt{T(Y)/T(\hat Y)}$ |
|---|---|---|---|---|---|---|---|
| 1 | How many employees are managers? | Same as gold (`COUNT(*)` with a join on `position`) | 2 = 2 | 0.04 s | 0.04 s | 1 | 1.00 |
| 2 | Average salary of employees with poor performance? | `AVG(salary)` on the text column | 0.0 ≠ 30,750 | 0.05 s | 0.05 s | 0 | (not counted) |
| 3 | Last names of employees eligible for a bonus? (evidence: eligible means `performance = 'Excellent'`) | `WHERE performance <> 'Poor'` | Milgrom, Nguyen, Wood ≠ Nguyen, Wood | 0.03 s | 0.03 s | 0 | (not counted) |
| 4 | Which analysts earn more than the average salary? | A join on `position` by title, with the correct salary conversion | Nguyen = Nguyen | 0.90 s | 3.60 s | 1 | 0.50 |

Table 2. Four predicted queries on the employee database.

Two of four predictions are correct, so $\text{EX} = 2/4 = 0.5$. The VES adds the rewards of the correct ones and divides by all four: $(1 + 0.5)/4 = 0.375$. Question 4 shows what VES adds: the query is right but four times slower than the gold query, and VES takes half its credit away.

> **Check Q5.** Suppose the model fixes question 2 with the correct salary conversion at the same run time as the gold query. What are the new EX and VES? What would the reward of question 4 be if its predicted query ran in 0.45 s instead of 3.60 s?

### 3.5 Accuracy of LLMs on BIRD

**Takeaway:** On BIRD's test set, GPT-4 with evidence reached 54.89% execution accuracy against 92.96% for humans; giving the evidence raised every model of the paper's Table 2, by 5.8 to 20 points.

The paper tests two families of models. **Fine-tuned** models, the T5 family of smaller pretrained language models (under 5 billion parameters), are trained further on BIRD's training set. **In-context learning** models (ChatGPT, Claude-2, GPT-4 and others) get only a prompt: the table definitions, the evidence and the question, with no training on BIRD. Each model runs with and without the evidence.

> **Figure F18.** Execution accuracy on BIRD's test set without and with the evidence: T5-3B 11.17% and 24.05%, ChatGPT 26.77% and 39.30%, Claude-2 34.60% and 49.02%, GPT-4 34.88% and 54.89%, humans 72.37% and 92.96%.
> File: `main-content-work/figures/F18_bird_ex.png` (also `.svg`)
> Credit: Data from Li et al. (2023), Table 2.

The figure shows a large gap to humans: 54.89% against 92.96%, 38.07 points. Evidence helps every model, from 5.83 points for the smallest T5 to 20.01 points for GPT-4, which says that much of the difficulty lies in knowing what the values mean rather than in writing SQL. The in-context LLMs, with no training on BIRD, beat the fine-tuned T5 models. Efficiency shows the same gap: GPT-4's VES was 60.77 against 90.27 for humans. These are the 2023 numbers of the paper; newer models may score differently, and the lesson is the gap that the paper measured.

> **Read after the video.** The best result in the paper, GPT-4 with DIN-SQL (a reasoning prompt with value sampling, worked examples and self-correction), reached 55.90%. On the development set, the paper's Figure 6 runs the same prompts on Spider and on BIRD: ChatGPT scores 72.1% on Spider and 37.2% on BIRD, DIN-SQL 82.8% and 50.7%.

### 3.6 Error types of ChatGPT on BIRD

**Takeaway:** In 500 sampled ChatGPT errors, 41.6% linked the question to the wrong columns or tables, 40.8% misread the database content, and 17.6% misused the evidence.

The authors examined 500 wrong answers of ChatGPT and sorted them into three groups.

> **Figure F19.** Share of 500 sampled ChatGPT errors on BIRD: wrong schema linking 41.6%, misunderstood database content 40.8%, misunderstood the evidence 17.6%.
> File: `main-content-work/figures/F19_bird_errors.png` (also `.svg`)
> Credit: Data from Li et al. (2023), Section 6.6.

**Wrong schema linking** means the model understood the structure of the database but tied a word of the question to the wrong column or table. **Misunderstood database content** means it recalled the structure wrongly, for example a column placed in a table that does not have it, or invented a table that does not exist; the paper adds that many values are predicted incorrectly, especially on large databases. **Misunderstood evidence** means it was given the right hint and misused it; in one case it copied the evidence formula `DIVIDE(SUM(spent), COUNT(spent))` into the SQL, where `DIVIDE` is not a function. The failure of question 2 in our running example, a text salary read as a number, is the dirty-value challenge of BIRD; the three groups do not name it separately. The models also did worst on questions that need ranking or arithmetic.

> **Check Q6.** On the example database of Part 3, sort each wrong prediction into one of the three error groups. (a) "How many employees are managers?" predicted as `SELECT COUNT(*) FROM employee WHERE positiontitle = 'Manager'`. (b) "Which employees have poor performance?" predicted as `SELECT last_name FROM employee WHERE salary = 'Poor'`. (c) Question 3 of Table 2, with the evidence "eligible means `performance = 'Excellent'`", predicted as `WHERE performance <> 'Poor'`.

### 3.7 Efficiency of generated SQL *(read after the video)*

**Takeaway:** On ten correct ChatGPT queries, rewriting them by known optimization rules saved 77.75% of the run time on average, and adding indexes saved 87.3% in a second example; a text-to-SQL system can optimize after it gets the answer right.

BIRD treats efficiency as part of the task, because its largest database holds 4.5 GB, where a correct query can still run slowly. The authors suggest two steps: first produce a correct query, then rewrite it into an equivalent, faster one. On ten correct ChatGPT queries, specialists' rewrites saved 77.75% of the run time on average. A second idea, which they call "chat with the database", lets the model look at the data and its types and propose changes such as an index; in their example an index saved 87.3%. This is where the interface meets the optimizer of Part 2.

### 3.8 Guiding questions for text-to-SQL

| Question | LLM text-to-SQL (BIRD) |
|---|---|
| T1. What does the model predict? | A whole SQL query, from the question, the schema and the evidence |
| T2. What limits the damage? | The weakest of the three: the query either stops with an error or returns a result that the DBMS does not check against user intent; specialist evidence reduces errors. GPT-4 reaches 54.89% against 92.96% for humans |
| T3. Where does the signal come from? | Pretraining on text and code, examples in the prompt, or fine-tuning on question-SQL pairs written by people, which are expensive |

**Answers to the checks of Part 3.**

- **Q5.** Because three of four predictions are correct, $\text{EX} = 3/4 = 0.75$. The VES is $(1 + 1 + 0 + 0.5)/4 = 0.625$. At 0.45 s, question 4 scores $\sqrt{0.90/0.45} = \sqrt 2 = 1.414$ (above 1) because it beats the gold query.
- **Q6.** (a) Misunderstood database content: because `positiontitle` belongs to `position` and `employee` has no such column, the model recalled the structure wrongly (like the paper's example of a column in the wrong table). (b) Wrong schema linking: the columns exist, but the model tied the word "performance" to `salary` instead of `performance`. (c) Misunderstood evidence: the evidence said "eligible means Excellent", and the query used "not Poor".

**Questions for the discussion board.**

- *If EX compares result sets, can a wrong query score as correct?* Yes, when the data does not separate it from the right one. On the example database of Part 3, `performance = 'Good' OR performance = 'Excellent'` returns the same rows as the gold query for question 3 because no employee is rated Good. Li et al. (2023) note a related false positive: comparing sets ignores `ORDER BY`.
- *Why do the LLMs need evidence written by people?* Without it the model must guess what a coded value means, such as which account type is eligible for a loan. In a real deployment someone has to write that knowledge down, and it is part of the cost.
- *Is 55% good enough to use?* For a person who cannot check SQL, a wrong answer that looks plausible is risky. Li et al.'s answer to their title question is "not yet".
- *Why SQLite?* BIRD provides its databases as SQLite files, which are easy to distribute. The authors note two drawbacks: it is hard to fetch query execution plans from SQLite for precise efficiency measurement, and its SQL dialect differs from other systems. PostgreSQL and MySQL versions of BIRD are their future work.

The three papers placed models at three boxes of the map. Real products connect LLMs and databases in more ways than these three, and the survey of Yan et al. (2025) maps them.

---

## 4. DBMS-LLM integration strategies

*Source: Yan et al. (2025). Presenter D.*

On the map, Part 4 is the frame around the whole system.

### 4.1 Strengths of DBMSs and LLMs

**Takeaway:** A DBMS gives exact answers, transactions and fast plans over structured data; an LLM reads and writes language and unstructured data but is slow, opaque and can be wrong; products combine them to get both.

Why connect the two at all? Yan et al. call them complementary and expect organizations to run them side by side as "dual infrastructures", combining structured query execution with natural-language understanding.

> **Read after the video.** Yan et al. compare the two side by side (their Table 1). A DBMS stores structured data, answers SQL with low latency through optimized plans, guarantees atomic, consistent, isolated and durable (ACID) transactions, and its plans can be inspected. An LLM handles text, documents and images, talks in natural language and generalizes from examples, but its latency is higher, its reasoning is opaque, and it cannot update a fact without retraining or retrieval (looking up documents and placing them in the prompt).

### 4.2 Entry points and integration strategies

**Takeaway:** Inside a DBMS an LLM can enter as the interface, the optimizer or an operator of the executor; across whole systems, Yan et al. describe designs by purpose, system layer and coupling, and identify five strategies.

Go back to the map. Yan et al. name three entry points inside a DBMS. **LLM as interface** is text-to-SQL, Part 3. **LLM as optimizer** uses an LLM to rewrite queries, enumerate join orders or choose plans. One system they list, LLM-PM, leaves the optimizer in place and suggests performance hints such as join strategies, from LLM-derived embeddings of the plans: close to Bao's design, with an LLM in place of the tree convolution. **LLM as executor** calls the LLM while the query runs, as a user-defined function (UDF) inside SQL or as a native operator of the plan; FlockMTL, for example, adds LLM functions to the DuckDB engine, so a query can classify or summarize each row inside an ordinary `SELECT`.

Across whole systems, the survey describes a design along three dimensions: its purpose, such as understanding or augmenting a query; the system layer or endpoint where the integration happens, inside the DBMS, at the interface or outside; and the degree of coupling, from tight to loose. From these it identifies five strategies. The second column of the table is our summary of the survey's definition of each strategy.

> **Figure F20.** Top: the five integration strategies as nested boxes. DB-first: the LLM inside the DBMS. LLM-first: the DBMS as a tool of the LLM. Middle layer: an orchestration layer between them. Pipe-connected: separate systems joined by data pipelines. Platform-based: both as services of one cloud platform. Bottom: the survey's ratings of each strategy on coupling, real-time support, scalability, extensibility, complexity and security.
> File: `main-content-work/figures/F20_integration_map.png` (also `.svg`)
> Credit: Adapted from Yan et al. (2025), Figure 1 and Table 3.

| Strategy | Which side drives the work | Example from the survey | Two of the weaknesses the survey lists |
|---|---|---|---|
| DB-first | The DBMS; the LLM is a component or an operator | LLM functions in DuckDB (FlockMTL); text-to-SQL front ends | Limited context window (the maximum text an LLM reads at once); database constraints limit the LLM |
| LLM-first | The LLM; the DBMS is a backend or cache | A chat assistant that stores and retrieves data through a database | Wrong SQL or invented answers; weak access control |
| Middle layer | An orchestration layer, a program that routes requests and data between the two (for example the LangChain library) | Tools that turn user intent into SQL and pass results back | More complexity; harder to debug |
| Pipe-connected | Neither; data flows between them | Streaming pipelines (Kafka and Flink, systems that move and process event streams) that feed LLM steps | Latency; state and recovery across stages |
| Platform-based | The cloud provider | Snowflake Cortex, Oracle and Google cloud services | Vendor lock-in; little transparency |

The survey calls its categories non-orthogonal: a real system often mixes two of them, for example LLM operators inside the engine and a pipeline to an external LLM service.

### 4.3 Choosing a strategy *(read after the video)*

**Takeaway:** The survey matches strategies to needs: low latency favours DB-first, pipe-connected or platform-based designs, heavy use of the LLM's own abilities favours LLM-first, and cloud deployment favours platform-based.

Which strategy should a team pick? The survey answers with five factors. Real-time and low-latency tasks are better served by DB-first, pipe-connected or platform-based designs, while offline analytics leaves more freedom. Queries that combine relational tables with text or images favour DB-first, which processes heterogeneous data natively. Applications that rely on the LLM's code generation, reasoning and instruction following favour LLM-first, because a database engine constrains what an embedded LLM may do. Cloud-native deployments favour platform-based designs, with unified management and standard interfaces. And a hybrid, such as DB-first data access with platform-based coordination, often gives the best trade-off. The ratings in Figure F20 explain part of this advice: DB-first is rated strong on coupling, real-time support and security, and weak on extensibility, which the other four strategies all rate strong.

### 4.4 Open problems of integration

**Takeaway:** Traditional optimizers cannot estimate the cost of an LLM operator inside a query plan, and an LLM in control loses the guarantees of the DBMS.

The survey ends with open problems, and two connect to the papers of this lecture. First, a DB-first design puts LLM calls inside query plans. Such an operator is slow, its cost varies, and its output is not deterministic, so a traditional cost model cannot place it in a join order: the problem that Bao addressed for ordinary operators returns in a harder form. Second, an LLM-first design gives up the optimizer and the declarative control of SQL, so correctness, efficiency and even completeness of an answer are hard to guarantee: the gap that BIRD measured becomes the risk of the whole system.

---

## 5. Synthesis

### 5.1 Comparison of the learned components

**Takeaway:** In our reading of the three papers, a learned component helps more when the system around it catches its mistakes.

| Question | Learned index | Bao | LLM text-to-SQL (BIRD) |
|---|---|---|---|
| Place on the map | Storage and access methods | Optimizer | Interface |
| T1. What does the model predict? | The position of a key: the CDF times N | The run time of the plan of each hint set | A whole SQL query from question, schema and evidence |
| T2. What limits the damage? | Stored error bounds and a local search; a B-tree fallback | The optimizer builds every candidate, so every choice is a valid plan; bad hint sets stop being tried | Little: an error stops an invalid query, whereas a wrong result passes without a DBMS check; specialist evidence helps |
| T3. Where does the signal come from? | The stored keys, free | One measured run time per executed query | Pretraining, prompts, or expensive human-written pairs |
| Result in the paper | Up to about 3 times faster and up to two orders of magnitude smaller, on read-only data | Half the cloud cost in dollars of PostgreSQL's optimizer, a much shorter tail | 54.89% against 92.96% for humans |

Table 3. The three papers on the guiding questions.

Go back to the map one last time and climb it as we did. At the bottom, the learned index predicts one number, has the cheapest signal and the strongest guard, and gave the clearest win, in a narrow setting. One box up, Bao predicts which of the optimizer's own plans to run; each label costs a query execution, so it was built to learn from few labels and to keep the optimizer as its guard. At the top, the text-to-SQL model writes the whole query, and no component in the DBMS checks whether the result answers the question. Because the three papers measure different metrics (a speed-up, a cost ratio, an accuracy) on tasks of different difficulty, this comparison shows a pattern across three cases. For a system designer, the pattern suggests putting a model where its errors are cheap to detect and repair and building the detection in.

### 5.2 Limits of learned components

**Takeaway:** Skip the model when the data or workload changes faster than it can be retrained, when no fallback bounds its worst case, or when its errors cannot be detected.

Each paper shows one of these conditions. Learned indexes were tested only on read-only data; for inserts in the middle of the key range the paper offers no tested solution, while a B-tree absorbs them with bounded cost. Bao needs many queries on the same database and a GPU for training; a handful of one-off queries gives it little to learn from. Text-to-SQL assumes someone can tell a wrong answer from a right one; for a user who cannot read SQL, a plausible wrong number is worse than no answer. These are the shared problems that the map of Li, Zhou and Cao (2021) lists for every learned component, adaptation, validation and training data, and Zhou et al. (2025) add the cost of each LLM call. When one of these conditions fails, the hand-built component that assumes nothing about the data is the safer choice.

---

## 6. Final quiz

Eight questions, one or two per part. The presenter reads the eight questions, you pause the video and answer them, and the presenter then reads the answers and explanations.

1. **Multiple choice.** In the map of Li, Zhou and Cao (2021), which group of AI for DB contains learned indexes, and which group contains learned join-order selection?
   A. Configuration; monitoring.
   B. Design; optimization.
   C. Optimization; design.
   D. Security; configuration.
2. **Calculation.** The model $\hat p = \text{key}/4$ has minimum error $-1.5$ and maximum error $+2$ on the twelve running keys (3, 5, 6, 8, 11, 12, 30, 34, 36, 41, 43, 46). Which positions must a lookup of the stored key 43 search?
3. **Multiple choice.** Why does the recursive model index use a second stage of models?
   A. The first model cannot run on a CPU.
   B. One model fits the overall shape of the CDF easily but needs to be very large to get the last few hundred positions right; experts that each see a small region can.
   C. The second stage sorts the keys.
   D. The second stage stores the records.
4. **Multiple choice.** For each query, what does Bao choose?
   A. The join order.
   B. A set of optimizer hints, from which the traditional optimizer builds the plan.
   C. The cardinality estimate of each operator.
   D. A rewrite of the SQL text.
5. **Calculation.** For query Qa (true times: H0 2.0 s, H1 95.0 s, H2 2.1 s), Thompson sampling draws a model that predicts H0 2.5 s, H1 1.8 s, H2 2.4 s. Which hint set does Bao run, and what is the regret?
6. **Calculation.** Five predicted queries: numbers 1, 2 and 4 are correct, numbers 3 and 5 are wrong. The gold and predicted run times of the correct ones are (1 s, 1 s), (2 s, 0.5 s) and (4 s, 16 s). Compute EX and VES.
7. **Multiple choice.** An LLM chat assistant is the main application. With no separate orchestration program, it decides on its own when to query a database and uses the rows in its answer. Which integration strategy of the survey fits best?
   A. DB-first. B. LLM-first. C. Middle layer. D. Pipe-connected.
8. **Short answer.** Of the learned index, Bao and LLM text-to-SQL, which has the weakest guard against a wrong prediction and why?

### Quiz answers

1. **B.** Learned indexes belong to learned database design, and join-order selection to learned database optimization.
2. Because $\hat p = 43/4 = 10.75$ gives range $[9.25, 12.75]$, the search covers positions 10 and 11 (position 12 does not exist). Key 43 is at position 10. For a stored key the plain window suffices; the extra position is needed only for keys that are not stored.
3. **B.** The top model routes each key to an expert that fits the fine detail of its own region. Option A is false because Kraska et al. run all models on a CPU. Sorting keys (C) and storing records (D) are not tasks of the index model.
4. **B.** Bao steers the optimizer by picking a hint set; the traditional optimizer still chooses the join order and operators. Bao leaves cardinality estimates (C) and the SQL text (D) unchanged.
5. The sampled model predicts H1 as fastest (1.8 s) and so Bao runs H1. It takes 95.0 s while H0 takes 2.0 s, giving a regret of 93.0 s from exploring an uncertain hint set. Bao adds the 95-second run to its experience after execution. After the next retraining (every 100 queries in the paper), the new model has seen this run and is unlikely to pick H1 as fastest for Qa again.
6. EX $= 3/5 = 0.60$. The rewards are $\sqrt{1/1} = 1$, $\sqrt{2/0.5} = 2$ and $\sqrt{4/16} = 0.5$; VES is therefore $(1 + 2 + 0.5)/5 = 0.70$. VES is higher than EX here because one prediction beat the gold query.
7. **B.** The LLM drives the work and the DBMS is its tool. The survey's categories overlap, and its middle-layer examples include tools that turn user intent into SQL. The stem rules out C because no orchestration program runs between them.
8. LLM text-to-SQL. The learned index checks its prediction with a local search inside stored error bounds, and Bao runs only plans that the optimizer built. In contrast, a predicted query that runs and returns a wrong result passes without any DBMS check.

---

## 7. Closing

### 7.1 Questions and feedback

**Takeaway:** Ask your questions on the Canvas discussion board of the lecture, and give two minutes of anonymous feedback through the linked form.

Thank you for watching. Please give us your anonymous feedback through the link on the slide, which is also in the description of the video; it takes two minutes. Post your questions on the Canvas discussion board of the lecture, and the presenter of each part answers the questions on that part. The lab of this week puts all three components on your laptop, and its walk-through video takes you through the setup and the core tasks.

> **Slide body.** The feedback link (to be added by the team when the form exists), the link to the Canvas discussion board, the names of the four presenters, and a note to copy SQL and code from the .pptx file of the slides, because text copied from the PDF can lose characters.

---

## Foundations appendix

These pages are not presented. They review the background that a student may lack.

### A1. Sorted arrays, binary search and exponential search

A sorted array keeps keys in increasing order, so the keys of a range sit next to each other. **Binary search** finds a key by comparing it with the middle element and discarding the half that cannot contain it. Each comparison halves the range, so an array of $N$ keys needs about $\log_2 N$ comparisons: 4 for the 12 keys of Part 1. The **lower bound** of a key $x$ is the position of the first key at least $x$; a range query starts there. **Exponential search** starts at a guessed position and checks positions at distance 1, 2, 4, 8 and so on until it passes the key, then runs a binary search in the last interval. If the guess is off by $d$ positions, it needs about $2\log_2 d$ comparisons, so a good guess makes it fast without any stored error bound.

For a learned index with prediction $\hat p$ and error bounds $e_{\min}$ and $e_{\max}$ over the stored keys, a monotonic model puts the lower bound $L$ of any key in $\hat p + e_{\min} \le L \le \hat p + e_{\max} + 1$. The upper end holds because the last stored key below $x$ has a prediction at most $\hat p$ and is at position $L - 1 \le \hat p + e_{\max}$. Kraska et al. suggest two ways to handle keys that the bounds do not cover: widen the window when the answer sits on its edge, or run exponential search from the prediction. The search inside a window can also use the prediction: **model-biased search** is a binary search whose first middle point is the predicted position instead of the middle of the window.

### A2. B+ trees: fan-out and lookup cost

A B+ tree stores keys in leaf pages, linked in order, and builds inner pages that hold separator keys and pointers. An inner page with **fan-out** $f$ has $f$ children, so a tree over $N$ keys has about $\log_f N$ levels. With $f = 100$ and $N = 10^8$ that is 4 levels. A lookup reads one page per level; the top levels stay in memory because every lookup uses them. Inserts and deletes split or merge pages locally, so the tree stays balanced with bounded cost per update.

### A3. Hash tables and collisions

A hash table stores each key in a slot chosen by a hash function $h(\text{key})$. Two keys with the same slot **collide**. With $n$ keys and $m$ slots and a random hash, the chance that a given slot stays empty is $(1 - 1/m)^n$. With $n = m$ this tends to $1/e \approx 0.368$, so about 36.8% of the slots stay empty and the same share of keys (about 36.8%) hash to a slot that another key already uses. Collisions are resolved by a linked list per slot (separate chaining), by probing other slots, or by a second hash function (cuckoo hashing).

### A4. Bloom filters

A Bloom filter is a bit array of $m$ bits with $k$ hash functions. To insert a key, set the $k$ bits it hashes to. To query a key, check its $k$ bits: any 0 means the key was never inserted; all 1s mean the key was probably inserted, but other keys may have set those bits. As a result, a Bloom filter has **no false negatives** and some **false positives**. More bits per key lower the false-positive rate. Kraska et al. give the size of a Bloom filter for one billion records as about 1.76 GB, without stating the false-positive rate of that figure, and about 2.23 GB at 0.01%.

### A5. CDF and least-squares regression

The **cumulative distribution function** of a random variable $X$ is $F(x) = P(X \le x)$, the probability that $X$ is at most $x$. For a set of $N$ keys, the empirical CDF is the fraction of keys at most $x$; it rises in steps of $1/N$ at each key. **Least-squares linear regression** fits a line $\hat y = a x + b$ by choosing $a$ and $b$ that minimize $\sum_i (y_i - a x_i - b)^2$. The solution is $a = \sum_i (x_i - \bar x)(y_i - \bar y) / \sum_i (x_i - \bar x)^2$ and $b = \bar y - a \bar x$, where $\bar x$ and $\bar y$ are the means. For the twelve running keys this gives $\hat p = 0.208 \cdot \text{key} + 0.735$.

### A6. Neural network with one hidden layer

A neural network with one hidden layer computes $\hat y = w_2^\top \,\text{ReLU}(W_1 x + b_1) + b_2$. The input $x$ is multiplied by a weight matrix $W_1$, shifted by $b_1$, and passed through $\text{ReLU}(z) = \max(0, z)$, which keeps positive values and sets negative ones to 0. The output is a weighted sum of these hidden values. Training adjusts all weights by gradient descent to reduce a loss such as squared error. With zero hidden layers the network is a linear regression. Every prediction multiplies every weight, which is why a large network is slow for one lookup.

### A7. Query plans, joins, cardinalities and cost

A **query plan** is a tree of operators: scans at the leaves read tables, joins and aggregates combine rows, and the root returns the result. Three join algorithms matter here. A **nested-loop join** compares each row of one input with the other input, cheap when one side is tiny, very slow when both are large. A **hash join** builds a hash table on one input and probes it with the other. A **merge join** walks two inputs sorted on the join key. The optimizer estimates the number of rows, the **cardinality**, at each operator from statistics, turns it into a **cost**, and picks the plan with the lowest estimated cost. An error in a cardinality estimate can make a bad plan look cheapest; the error grows as it passes up through several joins.

### A8. Exploration, exploitation and the multi-armed bandit

A **multi-armed bandit** has several arms; each pull returns a random reward from an unknown distribution of that arm. The goal is the largest total reward over many pulls, which is the same as the smallest **regret**, the reward lost against always pulling the best arm. **Exploitation** pulls the arm with the best estimate; **exploration** pulls another arm to improve the estimates. A **contextual** bandit shows some information before each pull, so the best arm can depend on it. **Thompson sampling** keeps a distribution over what each arm's mean might be, draws one value per arm, and pulls the arm with the best draw: arms that might be best keep being tried, and arms that are clearly worse fade out.

### A9. Convolution on images and trees

An image convolution slides a small filter, say 3 by 3 weights, over the image; at each position it multiplies the filter with the pixels under it and sums, giving one output value. The same weights are used at every position, so the filter detects one pattern, such as an edge, anywhere in the image. Stacking layers detects larger patterns. A **tree convolution** does the same on a binary tree: the filter covers a node and its two children, with one weight matrix per role (parent, left child, right child).

### A10. LLM basics

A **large language model** predicts the next **token** (a word piece) from the text before it, and generates text by repeating that prediction. A **prompt** is the input text. **In-context learning** puts instructions and examples into the prompt and asks for the answer, with no change to the model's weights; zero-shot means no examples. **Fine-tuning** continues training the model's weights on task data, such as question-SQL pairs. **Chain of thought** asks the model to write intermediate reasoning steps before the answer. A temperature of 0 makes generation pick the most likely token at each step, so the output is near-deterministic for a given prompt; a hosted model does not guarantee identical outputs.

### A11. SQL of the BIRD examples

- `JOIN ... ON` combines rows of two tables whose join columns match.
- `COUNT(*)` and `AVG(x)` aggregate over the selected rows; `GROUP BY` aggregates per group.
- `SUBSTR(s, 4)` returns the text from the fourth character on; `REPLACE(s, ',', '')` removes commas; `CAST(s AS REAL)` converts text to a number. SQLite converts text that does not start with a number to 0, which is why `AVG` over `'US$57,500.00'` returns 0.
- A subquery `x IN (SELECT ...)` and `EXISTS (SELECT 1 ... WHERE ...)` express the same condition. Their run times can differ widely, as BIRD's coach example shows (22.4 s against 4.0 s).

---

## Glossary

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
| Regret | Performance lost against the best choice (in Bao's Equation 1, squared) |
| Thompson sampling | Choosing by a model drawn at random from the models that fit the experience |
| Tree convolution | A filter over a node and its children, slid over a tree |
| Q-error | In Bao, $\max(x/y, y/x) - 1$ for prediction $x$ and true value $y$; the common definition omits the $-1$ |
| Text-to-SQL, NL2SQL | Generating a SQL query from a natural-language question |
| Evidence | Specialist-written knowledge that links question words to database values |
| EX | Execution accuracy: share of predictions whose result equals the gold result |
| VES | Valid efficiency score: EX weighted by the square root of the speed ratio |
| Schema linking | Matching words of a question to tables and columns |

## Figure credits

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

Tables 1, 2 and 3 are tables in this file, to be rebuilt as native PowerPoint tables.

## References

- Kraska, T., Beutel, A., Chi, E. H., Dean, J., and Polyzotis, N. (2018). The Case for Learned Index Structures. *Proceedings of the 2018 International Conference on Management of Data (SIGMOD)*.
- Li, G., Zhou, X., and Cao, L. (2021). AI Meets Database: AI4DB and DB4AI. *Proceedings of the 2021 International Conference on Management of Data (SIGMOD)*, tutorial.
- Marcus, R., Negi, P., Mao, H., Tatbul, N., Alizadeh, M., and Kraska, T. (2021). Bao: Making Learned Query Optimization Practical. *Proceedings of the 2021 International Conference on Management of Data (SIGMOD)*. Preprint: "Bao: Learning to Steer Query Optimizers" (2020).
- Li, J., Hui, B., Qu, G., et al. (2023). Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs. *Advances in Neural Information Processing Systems (NeurIPS) 36*.
- Yan, Z., Yuan, G., Guo, Q., and Lu, J. (2025). DBMS-LLM Integration Strategies in Industrial and Business Applications: Current Status and Future Challenges. *VLDB 2025 Workshop GUIDE-AI*.
- Zhou, X., He, J., Zhou, W., Chen, H., Tang, Z., Zhao, H., Tong, X., Li, G., et al. (2025). A Survey of LLM × DATA. arXiv preprint.
- PostgreSQL Global Development Group. PostgreSQL Documentation, Section "Planner Method Configuration" (`enable_nestloop`, `enable_hashjoin`, `enable_mergejoin` and related settings).

## Notes on reading the sources

- Kraska et al. state the speed gain two ways: "up to 70% in speed" in the abstract and "1.5 to 3 times faster" in Section 3.7. Our reading: on the Map data, 82 ns against 265 ns is 69% less time and a 3.2-times speed-up, so both statements fit the same row. The paper does not make this link, and its abstract credits "neural nets", while the best rows of its Figure 4 use linear second-stage models.
- Kraska et al. give "around 33%" conflicts for a random hash with as many slots as keys. The expected share tends to $1/e \approx 36.8\%$ (Appendix A3), and their own measurement is 35.3% (Figure 8). The text quotes the measured value.
- Kraska et al. state the monotonicity condition for absent keys in their footnote 2 without the extra position of unit 1.3; the bound in Appendix A1 is our derivation.
- Bao's paper states the validity of hint sets as an assumption ("one cannot disable loop joins, merge joins, and hash joins at once"). It does not name the PostgreSQL flags of its 48 hint sets and points to an online appendix. The flag names, and the behaviour of a flag turned off as a cost penalty, come from the PostgreSQL documentation.
- The numbers of Figure F11 come from the lab's recorded plans (`lab-work-work/prototype/data/plans/q1_H0.json` and `q1_H1.json`), which the figure script reads at render time, and change when the lab re-records them; the narration of unit 2.1 describes only the pattern.
