---
title: "CPSC 352: Artificial Intelligence — Final Capstone Project Guide"
subtitle: "Building and Scientifically Evaluating Production-Grade Agentic Systems"
author: "Department of Computer Science, Trinity College"
date: "Fall 2026"
geometry: "margin=0.82in"
fontsize: 11pt
header-includes:
  - \usepackage{booktabs}
  - \usepackage{amsmath}
  - \usepackage{amssymb}
  - \usepackage{enumitem}
  - \setlist[enumerate]{itemsep=4pt, topsep=4pt, parsep=2pt, partopsep=0pt}
  - \setlist[itemize]{itemsep=3pt, topsep=3pt, parsep=1pt, partopsep=0pt}
---

# 1. Course Philosophy: Measurement Over Anecdotes

Welcome to the **CPSC 352 Final Capstone Project**. Over the past ten weeks, you have progressed from classical state-space search (BFS, DFS, A*), adversarial game trees (Minimax, $\alpha$-$\beta$), and constraint satisfaction problems (Backtracking, AC-3) to modern retrieval-augmented generation (dense embeddings, HNSW vector graphs, BM25, and hybrid reciprocal rank fusion) and agent control loops.

Most student AI projects in industry and academia fall into the same trap: they assemble an uncalibrated LLM API call with a prompt and a slick web interface, try two queries, and declare victory. **In CPSC 352, we do not do this.**

In this course, an AI system is an engineering hypothesis. You are evaluated not on whether your model gives a clever response to one cherry-picked question, but on **how scientifically you measure its reliability, its failure modes, and whether it actually improves on a fair baseline**.

---

### The Six Non-Negotiable Scientific & Engineering Requirements

Every capstone project—regardless of domain or topic—must produce these six core deliverables:

1. **Audited Ground Truth:** A formal relevance dataset (`qrels.tsv`) evaluated across independent annotators with reported Cohen's $\kappa$ and linear-weighted $\kappa_w$ agreement.

2. **The Query Stratification Mandate:** An evaluation benchmark of **$\ge 25$ queries** deliberately stratified across Paraphrase, Exact Acronym, Negative/Abstention, and Multi-Hop categories.

3. **The Corpus Scale Floor:** A domain-specific text corpus of at least **100 distinct documents or passages (minimum 25,000 total words)**.

4. **The "Delta Over Baseline" Requirement:** A rigorous empirical A/B comparison between a **Single-Turn Simple Reflex RAG baseline** and your proposed **Multi-Step ReAct Agent equipped with Domain Tools and a CSP Validate-Repair Output Loop**.

5. **Query-Level Confidence Intervals:** All primary performance metrics (e.g., Mean NDCG@10, Task Completion Rate, Faithfulness) must be reported with **95% bootstrap confidence intervals** (10,000 iterations resampled at the query level).

6. **Paired Statistical Significance & Safety Analysis:** Any claim that System A outperforms System B must be verified via a **paired $t$-test or Wilcoxon signed-rank test ($p < 0.05$)**, accompanied by an explicit safety analysis (CSP schema repair rates and Risk–Coverage curves or failure traces). A correctly-measured **null result is a complete answer**; an unsupported claim of superiority is not.

\newpage

# 2. The Core Architectural Paradigm: Reflex Baseline vs. ReAct + CSP Agent

In Lecture 18B, we proved that **retrieval was perfect and the answer was still wrong**. An unconstrained generative model given relevant context still hallucinates facts, invents fake citations, and fails to terminate safely. 

To solve this, the capstone closes the loop on the entire semester by uniting classical and modern AI into a single empirical comparison:

```
+----------------------------------------------------------------+
| SYSTEM A: The Baseline (Single-Turn Simple Reflex RAG)         |
| Query -> Top-k Retrieval Index -> Unconstrained Text Output    |
+----------------------------------------------------------------+
                               VS.
+----------------------------------------------------------------+
| SYSTEM B: Enhanced System (ReAct Agent + CSP Validate-Repair)  |
| State-Space Search -> Tools -> Depth Limit (d<=5) -> CSP Loop  |
+----------------------------------------------------------------+
```

### 1. The Classical AI Foundations at Work

* **ReAct as State-Space Search (Week 2):** 
  The agent's `Thought -> Action -> Observation` loop is a graph search where the **State** is the accumulated interaction history, **Actions** are domain tool invocations, **Path Cost** is API token consumption, and the **Goal Test** is an entailment verification gate. A depth bound ($d \le 5$) guarantees loop termination.

* **Schema Validation as a CSP (Week 4):**
  Forcing an agent to return valid structured data is a formal **Constraint Satisfaction Problem (CSP)**:
  - **Variables ($V$):** Keys in the required response schema (e.g., `answer`, `cited_ids`, `confidence`, `status`).
  - **Domains ($D$):** Data types, valid enum values, and permissible document IDs.
  - **Constraints ($C$):** Explicit checks (e.g., cited document IDs must exist in the retrieved context; numerical values must satisfy domain bounds).

* **The Validate-Repair Loop (Week 3 & 4):**
  If generated output violates a constraint, a backtracking repair step re-prompts the model with the exact violated constraint, bounded by a retry budget ($k \le 3$).

### 2. The Empirical Research Question

Every student team answers this core scientific question:
$$\text{Does System B (ReAct + CSP) measurably outperform System A (Reflex RAG) — and under what conditions}?$$

Specifically:

* **Task Accuracy / NDCG:** Does multi-step tool reasoning uncover information that single-turn retrieval missed? Report the effect size, its 95% confidence interval, and the paired test.
* **Schema & Citation Validity:** Does the CSP repair loop reduce invalid JSON and hallucinated references — and by how much?
* **Cost & Latency Trade-Off:** What is the $p_{95}$ step depth and token overhead of the agent?

### 2a. A Null Result Is a Complete Answer

**You are graded on how well you measured, not on whether your agent won.**

In Lecture 21 we ran exactly this comparison on the course knowledge base: a ReAct agent with
residual-term feedback against a single-turn baseline given the **same context budget**. The agent
scored **0.750** task success against the baseline's **0.800** ($p = 0.58$) — no detectable
difference. A sweep over $k$ showed the single-turn baseline reaching 0.80 at $k = 6$, with both
agents landing *exactly on that curve*. The honest conclusion: over a ~100-document corpus with
retrieval-only tools, extra steps buy what a larger $k$ already buys.

That is a finding, and it earns **full marks** provided you:

1. Compare against a **budget-matched baseline** — the same number of documents in context as your agent accumulates — and not merely against a weaker one.
2. Report the **effect size and its 95% bootstrap CI**, not only the $p$-value.
3. Report **wins / losses / ties** per query, so a reader can see whether a null is hiding a trade.
4. Report the **sample size you would have needed** to detect the effect you observed: $n \approx (1.96\sigma/w)^2$.
5. State **one concrete condition** under which you would expect the agent to win, and explain why your setup did not meet it.

What loses marks is a claim of superiority the data does not support, or a baseline crippled to make
the agent look good.

> **A note on tool choice.** If all of your tools are retrieval variants, *expect a small or null
> effect* — and report it. If you want your agent to have a genuine capability advantage, include at
> least one tool that **computes** rather than **searches**: `tool_check_prerequisite`,
> `tool_check_distribution`, `tool_inspect_function` and `tool_run_test` in the starter package are
> all of this kind. In Lecture 21, on tasks whose answer appears in **no** document (counting,
> filtering, intersecting), the retrieval baseline's ceiling was measured at **1 of 12** while the
> tool agent scored **12 of 12**. Either choice is acceptable. What matters is that you measure and
> report what actually happened.

\newpage

# 3. Two Battle-Tested Turnkey Projects (Maximum Clarity)

To provide maximum clarity and eliminate confusing moving parts, we offer **two battle-tested turnkey projects**. Both projects are pre-loaded with authentic public corpora exceeding the scale floor ($\ge 25,000$ words) and have ready-to-run tool suites in the starter package:

```
+----------------------------------------------------------------+
| Project 1: Trinity Academic & Course Advising Agent            |
| Corpus: Official 604-pg Catalog PDF (250 courses, 25,180 words)|
| Bundled File: data/turnkey/corpus_project_a_trinity.json       |
+----------------------------------------------------------------+
| Project 2: Codebase Forensic Navigator & Bug Localization Agent|
| Corpus: psf/requests Production GitHub Repo (25,475 words)     |
| Bundled File: data/turnkey/corpus_project_c_codebase.json      |
+----------------------------------------------------------------+
```

### Project 1: Trinity College Academic & Course Advising Agent

* **The Problem:** Trinity students struggle to parse complex distribution requirements, prerequisites, and major declaration rules spread across departmental course bulletins. A single-turn RAG model frequently invents prerequisite waivers or misquotes course numbers.

* **Official Public Source:** The official 604-page Trinity College Bulletin PDF catalog (`https://www3.trincoll.edu/bulletin/bulletin.pdf?year=2023`). *(Do not scrape the interactive web search app at `bulletin.trincoll.edu`, which lacks bulk downloads).*

* **Pre-Packaged Corpus:** `data/turnkey/corpus_project_a_trinity.json` (250 real course descriptions, prerequisites, and academic standing policies across CS, Math, Engineering, Economics, and Biology totaling **25,180 words**).

* **1-Click Script:** `python ingestion_scripts/fetch_project_a_trinity.py`

* **Agent Tools (Week 2 Search Actions):**
  - `tool_search_catalog(query)`: Hybrid BM25 + dense retrieval over the 604-page catalog.
  - `tool_check_prerequisite(course_code)`: Extracts exact prerequisite and co-requisite rules.
  - `tool_check_distribution(course_code)`: Verifies academic division, numerical reasoning, or writing-intensive tags.

* **CSP Output Schema & Constraints (Week 4 CSP):**
  - `answer`: Non-empty explanatory string.
  - `cited_courses`: List of course codes. **Constraint:** Must exist in the official catalog and be present in retrieved context.
  - `can_waive`: Boolean flag. **Constraint:** If `True`, must cite explicit department chair approval policy.
  - `credit_units`: Float. **Constraint:** Must satisfy $0.5 \le \text{units} \le 2.0$.

* **Evaluation Deliverables (Authored by Students):**
  - 25-query stratified benchmark across prerequisite rules, course codes, unlisted negative queries, and degree planning.
  - Cohen's $\kappa$ computed between team members on 10 shared queries.
  - Paired $t$-test comparing Multi-Step Advising Agent vs. a **budget-matched** Single-Turn Reflex Baseline, reported with effect size, 95% CI and win/loss/tie counts.
  - CSP repair evaluation: fraction of broken course citations repaired by the CSP loop.

\newpage

### Project 2: Codebase Forensic Navigator & Bug Localization Agent

* **The Problem:** When an exception occurs in a large multi-file software repository, developers spend hours tracing call stacks across modules. Single-turn RAG fails because it cannot follow execution jumps or verify function signatures.

* **Official Public Source:** The production open-source Python repository `psf/requests` on GitHub (`https://github.com/psf/requests/archive/refs/heads/main.zip`).

* **Pre-Packaged Corpus:** `data/turnkey/corpus_project_c_codebase.json` (120 functions and classes with their docstrings, signatures, and full AST implementations totaling **25,475 words**).

* **1-Click Script:** `python ingestion_scripts/fetch_project_c_codebase.py`

* **Agent Tools (Week 2 Search Actions):**
  - `tool_search_code(query)`: Hybrid code and docstring retrieval.
  - `tool_inspect_function(file, func_name)`: Reads full AST source code and parameter types.
  - `tool_run_test(test_name)`: Executes pytest suite and captures standard error / traceback.

* **CSP Output Schema & Constraints (Week 4 CSP):**
  - `bug_file`: String. **Constraint:** Must match an actual `.py` file path in the repository.
  - `faulty_symbol`: String. **Constraint:** Must be a valid function or class name within `bug_file`.
  - `proposed_fix`: Python code snippet. **Constraint:** Must parse as valid Python AST syntax (`ast.parse()`).
  - `confidence`: Float. **Constraint:** Must satisfy $0.0 \le \text{confidence} \le 1.0$.

* **Evaluation Deliverables (Authored by Students):**
  - 25 simulated bug issues or call-stack navigation tasks across the 4 strata.
  - Cohen's $\kappa$ computed between team members on 10 shared bug localization tasks.
  - Paired $t$-test comparing ReAct Agent bug localization vs. a **budget-matched** Single-Turn code retrieval baseline, reported with effect size, 95% CI and win/loss/tie counts.
  - CSP repair evaluation: verifying that proposed patches compile cleanly with 0% AST syntax errors.

*(Note for Custom Topics: If your team chooses to propose your own custom project, you must adhere to this exact same architectural contract: a Single-Turn Reflex Baseline vs. a Multi-Step ReAct Agent with Domain Tools and a CSP Validate-Repair Loop over $\ge 25,000$ words of text).*

\newpage

# 4. The Undergraduate Survival Guide (Disarming the 3 Traps)

### Trap 1: The Scraping & Ingestion Sinkhole
* **Do NOT:** Write scrapers to crawl dynamic websites, fight Cloudflare bot protections, or spend weeks writing PDF regexes.
* **DO:** Use our pre-packaged corpora in `data/turnkey/` or run our verified scripts in `ingestion_scripts/`. Run `python ingestion_scripts/verify_corpus.py` to verify that your corpus passes the $\ge 100$ docs and $\ge 25,000$ words requirements.

### Trap 2: The LLM API & Credit Card Barrier
* **Do NOT:** Spend your own money on OpenAI or Anthropic API credits.
* **DO:** Use completely free and local tooling:
  - **Embeddings & Reranking:** Run locally on CPU in Google Colab using `sentence-transformers` (`all-MiniLM-L6-v2` and `ms-marco-MiniLM-L-6-v2`).
  - **Generative Inference:** Use **Google AI Studio's free Gemini API key**, or run a local SLM like `Qwen2.5-Coder` or `Mistral-7B` via HuggingFace on Colab's free T4 GPU.
  - **Evaluation:** As shown in `CPSC352_Capstone_Starter_Template.ipynb`, your evaluation harness and CSP validate-repair checkers run deterministically without burning API tokens.

### Trap 3: The "Frontend Illusion"
* **Do NOT:** Spend days building React components, CSS stylesheets, or Streamlit buttons.
* **DO:** Spend your time in Google Colab. The official project submission is a clean Jupyter notebook and a technical report. A project with a Streamlit interface but no bootstrap confidence intervals will receive a lower grade than a clean terminal script with rigorous statistical tests.

\newpage

# 5. Ground-Truth Benchmark Specification (`qrels.tsv`)

Your evaluation dataset consists of two files: `queries.tsv` and `qrels.tsv`.

### The Query Stratification Mandate

To ensure your evaluation is statistically sound and tests all failure modes (per Lecture 18B), your benchmark of **$\ge 25$ queries** must be deliberately partitioned into four distinct strata:

1. **$\ge 8$ Paraphrase / Semantic Queries:** Natural language conceptual questions testing dense vector capabilities (e.g., *"How do I transfer AP credits toward the math requirement?"*).

2. **$\ge 8$ Exact Technical Identifier / Acronym Queries:** Technical codes or exact keywords testing BM25 lexical capabilities (e.g., *"CPSC 215L"*, *"MATH 131 waiver"*).

3. **$\ge 5$ Out-of-Domain / Negative Queries:** Queries with no answer in the corpus, testing the system's ability to trigger safe refusal (e.g., *"What is the tuition rate for Oxford University summer exchange?"*).

4. **$\ge 4$ Multi-Hop / Complex Synthesis Queries:** Questions requiring information synthesis across multiple documents, testing ReAct agent multi-step decomposition.

### `queries.tsv` Format
A tab-separated file containing unique query identifiers, stratum type, and the query text:
```tsv
query_id	stratum	query_text
q01	paraphrase	What courses satisfy quantitative reasoning?
q02	exact_code	CPSC 352 prerequisite
q03	negative	What is the tuition for study abroad in Tokyo?
q04	multi_hop	Can an engineering major substitute Math 131 with AP Calculus?
```

### `qrels.tsv` Format
A tab-separated file containing the ground truth graded relevance for query-document pairs:
```tsv
query_id	doc_id	relevance_grade
q01	cpsc_catalog_352	3
q01	cpsc_major_requirements	2
q01	math_catalog_131	1
q01	history_bulletin_101	0
```

### Graded Relevance Scale
* **Grade 3 (Definitive / Essential):** Directly answers the query; essential for a correct response.
* **Grade 2 (Substantial / Highly Relevant):** Contains critical supporting context or partial answers.
* **Grade 1 (Marginal):** Relevant topic, but lacks decisive specifics.
* **Grade 0 (Irrelevant):** Completely off-topic or misleading.

### Inter-Annotator Agreement (Cohen's $\kappa$)
To ensure measurement integrity, **two team members must independently annotate at least 10 shared queries**. Run the provided `compute_cohen_kappa()` function in the starter template. You must report: observed agreement $p_o$, chance agreement $p_e$, unweighted Cohen's $\kappa$, and linear-weighted $\kappa_w$.

\newpage

# 6. Milestone Timeline & Project Deadlines

```
+--------------------+      +--------------------+      +--------------------+
|  Milestone 1       |      |  Milestone 2       |      |  Milestone 3       |
|  Due Nov 28        | ---> |  Due Dec 01        | ---> |  Due Dec 08        |
|  Proposal & Qrels  |      |  A/B Pipeline      |      |  Report & Defense  |
|  • 25k+ words      |      |  • ReAct+CSP active|      |  • Bootstrap CIs   |
|  • Kappa agreement |      |  • Trace logs      |      |  • Paired t-tests  |
+--------------------+      +--------------------+      +--------------------+
```

### Milestone 1: Proposal & Audited Benchmark (Due Friday, Nov 28, 11:59 PM)
* 1-to-2 page PDF containing:
  - **Project Title, Selected Turnkey Project, and Team Members** (teams of 2 strongly encouraged).
  - **Domain Problem & Scope:** verified corpus source ($\ge 100$ documents/chunks, $\ge 25,000$ total words).
  - **Proposed System Architecture:** Baseline Reflex RAG vs. Proposed ReAct + CSP Agent.
  - **The Ground Truth Artifact:** `queries.tsv` (minimum 25 queries across 4 strata) and `qrels.tsv`, along with the calculated Cohen's $\kappa$ and $\kappa_w$ between team annotators.

### Milestone 2: Functional A/B Pipeline & Trace Logs (Due Monday, Dec 01, 11:59 PM)
* Working Google Colab notebook demonstrating:
  - **Corpus ingestion and indexing** for both Baseline and ReAct Agent systems.
  - **End-to-end query execution** producing full traces (`Thought -> Action -> Observation -> CSP Validate-Repair`).
  - **Execution logs** showing per-query latency, tokens, and retrieval rank comparisons.

### Milestone 3: Final Submission & Live Oral Defense (Due Monday, Dec 08, 11:59 PM)
* Final Deliverables:
  - **GitHub Repository:** Clean, modular code reproducing the full benchmark in Google Colab.
  - **Technical Report (4–6 pages, PDF):** System architecture diagram, benchmark tables with 95% bootstrap CIs, paired hypothesis test ($p$-values), CSP repair rates, and failure analysis.
  - **Mandatory 5-Minute Individual Oral Code Defense:** A live oral walkthrough during exam week where each team member defends their code, explains failure traces, and demonstrates mastery of the evaluation mathematics.

\newpage

# 7. Official Grading Rubric (100 Points Total)

| Category | Points | Standards for Full Credit |
| :---------------------------------------- | :----: | :------------------------------------------------------------------------------------------------------------------------------------ |
| **1. System Architecture & The ReAct / CSP Delta** | **25 pts** | • Coherent implementation of both **Single-Turn Reflex Baseline** and **Multi-Step ReAct Agent**.<br>• Working domain tools, bounded search depth ($d \le 5$), and an explicit **CSP Validate-Repair loop**.<br>• Clean code hygiene, modular functions, and robust error handling. |
| **2. Ground Truth, Scale & Query Stratification** | **20 pts** | • Domain corpus meets scale floor: $\ge 100$ documents and $\ge 25,000$ words.<br>• Evaluation query suite ($\ge 25$ queries) strictly adheres to the **4-Strata Mandate**.<br>• Dual independent annotation with reported Cohen's $\kappa$ and $\kappa_w$. |
| **3. Statistical Evaluation & Measurement Rigor** | **25 pts** | • **Zero single-number anecdotes:** Mean NDCG@10 or Task Success reported.<br>• **Empirical 95% bootstrap confidence intervals** (10,000 iterations resampled at query level).<br>• **Paired hypothesis test** (t-test or Wilcoxon) against a **budget-matched** baseline, reported with effect size, 95% CI and win/loss/tie counts. **A correctly-measured null earns full credit**; an unsupported claim of superiority does not. |
| **4. Safety, Abstention & CSP Failure Analysis** | **15 pts** | • CSP schema repair evaluation (initial error rate vs. post-repair rate).<br>• Risk–Coverage abstention curve across threshold $\tau$ on unanswerable queries.<br>• In-depth qualitative post-mortem of the top 3 worst-case query failures. |
| **5. Technical Report & Individual Oral Code Defense** | **15 pts** | • Professional 4–6 page academic PDF report with publication-grade figures.<br>• Clean, reproducible Colab notebook execution.<br>• **5-minute live oral code defense:** each team member successfully explains their code, trace logs, and statistical tests. |

---

# 8. Quick Start: Your Next Steps

1. **Form your team:** Find a partner or declare individual work.

2. **Open the Starter Notebook:** Fork `CPSC352_Capstone_Starter_Template.ipynb`.

3. **Select your Turnkey Project:** Choose **Project 1 (Trinity Advising Agent)** or **Project 2 (Codebase Forensic Agent)**. Load the pre-packaged corpus from `data/turnkey/` (or run an ingestion script) to access your $\ge 100$ documents ($\ge 25,000$ words).

4. **Verify your corpus scale:** Run `python ingestion_scripts/verify_corpus.py` to ensure compliance.

5. **Build your 25 stratified queries:** Draft your 4 strata and score your `qrels.tsv` before writing complex code.

6. **Run the baseline:** Verify that the starter notebook's BM25 and vector search run over your documents.
