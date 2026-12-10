# CPSC 352: Artificial Intelligence — Final Capstone Project Starter Package
**Department of Computer Science — Trinity College**  
**Instructor:** Prof. Chandranil Chakraborttii | **Term:** Fall 2026  

---

## 📦 What is Inside This Package

This package contains everything required to complete and submit your CPSC 352 Final Capstone Project:

1. **`CPSC352_Capstone_Project_Guide.pdf` (and `.docx` / `.md`)**:
   * The complete, official specification covering the **Six Non-Negotiable Requirements**, the Core Architectural Paradigm (Reflex Baseline vs. ReAct + CSP Agent), the Two Turnkey Projects, the Undergraduate Survival Guide, the Milestone Schedule, and the 100-Point Grading Rubric.
2. **`CPSC352_Capstone_Starter_Template.ipynb`**:
   * Complete, production-grade Python notebook designed for Google Colab.
   * **Module 0:** 1-Click Turnkey Project corpus loader (Project 1 vs Project 2) + automated corpus scale verification.
   * **Module 1–5:** Document loader, Cohen's κ calculator, BM25, ChromaDB dense retrieval, Reciprocal Rank Fusion ($k=60$), and Cross-Encoder reranking.
   * **Module 6–7:** Graded NDCG@10, 10,000-iteration bootstrap 95% confidence intervals, paired hypothesis testing against a **budget-matched** baseline (a correctly-measured null is a complete result), and selective abstention on unanswerable queries.
   * **Module 8–9:** ReAct agent control loops with **CSP Validate-Repair Schema Checking** (`AcademicAdvisingAgent` & `CodebaseForensicAgent`) and the A/B comparison benchmark against the single-turn reflex baseline.
3. **`data/turnkey/` (Pre-Packaged, Verified Authentic Corpora)**:
   * `corpus_project_a_trinity.json`: **250 genuine course and policy descriptions** extracted from the official 604-page Trinity College Bulletin PDF (**25,180 words**).
   * `corpus_project_c_codebase.json`: **120 AST functions and classes** from the production GitHub `psf/requests` repository (**25,475 words**).
   * *(Bonus corpora: `corpus_project_b_pubmed.json` and `corpus_project_d_sec10k.json` are also included for teams exploring medical/financial domains).*
4. **`ingestion_scripts/`**:
   * Standalone Python scripts for students wishing to inspect or pull fresh batches from source APIs:
     * `fetch_project_a_trinity.py`: Downloads from `www3.trincoll.edu/bulletin/bulletin.pdf?year=2023`.
     * `fetch_project_c_codebase.py`: Downloads from GitHub `psf/requests`.
     * `verify_corpus.py`: Audits any `corpus.json` file for compliance with the Scale Floor (≥ 100 docs, ≥ 25,000 words).
5. **`data/`**:
   * Starter toy reference files (`sample_corpus.json`, `sample_queries.tsv`, `sample_qrels.tsv`, `sample_dual_annotations.tsv`).

---

## 🚀 Quick Start Guide (Zero-Scraping Workflow)

### Step 1: Open the Starter Notebook in Google Colab
Upload `CPSC352_Capstone_Starter_Template.ipynb` to Google Colab.

### Step 2: Select Your Turnkey Project in Module 0
In Module 0, choose which project your team is pursuing:
```python
# --- PROJECT 1: Trinity Academic Advising Agent ---
active_corpus_file = 'data/turnkey/corpus_project_a_trinity.json'

# --- PROJECT 2: Codebase Forensic Navigator & Bug Localization Agent ---
# active_corpus_file = 'data/turnkey/corpus_project_c_codebase.json'
```
Run the verification cell: it will confirm that your selected corpus passes the **≥ 100 documents and ≥ 25,000 words floor** with all checks green.

### Step 3: Complete Milestone 1 (Due Friday, Nov 28)
Draft your **25 stratified queries** (`queries.tsv`) across our 4 strata (Paraphrase, Exact Acronym, Negative/Abstention, Multi-Hop) and annotate `qrels.tsv` across your two team members. Run Module 2 of the notebook to compute your observed agreement, chance agreement, and Cohen's κ.

---

## 📅 Milestone Summary & Deadlines

* **Milestone 1 (Due Friday, Nov 28, 11:59 PM):**  
  Proposal & Ground Truth Artifacts (`queries.tsv` across 4 strata, `qrels.tsv` with Cohen's κ, verified corpus).
* **Milestone 2 (Due Monday, Dec 01, 11:59 PM):**  
  Functional Colab notebook with active Baseline and ReAct+CSP Agent systems, producing execution logs and retrieval traces.
* **Milestone 3 (Due Monday, Dec 08, 11:59 PM):**  
  Final submission: Clean GitHub repo, 4–6 page PDF Technical Report with 95% bootstrap CIs and paired t-tests, and a **mandatory 5-minute individual oral code defense** with Prof. Chakraborttii.

---
*Department of Computer Science — Trinity College (Hartford, CT)*
