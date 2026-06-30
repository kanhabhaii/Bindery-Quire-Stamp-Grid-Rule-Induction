# Bindery Quire Stamp Grid Rule Induction

Complete Eris-style challenge package for a from-scratch symbolic grid-rule induction task.

- `raw/generate_raw.py` creates deterministic grid puzzle rows and `raw/data.csv`.
- `dataset_description_eris_upload.md` is the dataset description for Eris.
- `prepare.py` creates public/private deterministic splits and removes hidden generator metadata.
- `problem.md` is the solver-facing challenge statement.
- `grade.py` validates submissions and computes chance-adjusted multiple-choice accuracy.
- `rubrics.yaml` contains task-specific rubric criteria.
- `solution.ipynb` and `reference_solution.py` provide a rule-enumeration solvability baseline.

## Submission Mapping

Dataset upload:
- Title: `Bindery Quire Stamp Grid Dataset`
- Description: paste `dataset_description_eris_upload.md`
- Data files: upload a zip containing top-level `data.csv` and `generate_raw.py`
- License: `CC0 1.0 Public Domain`
- Source URL: use the GitHub repository URL once uploaded, or note deterministic synthetic local generation if the field accepts text.

Challenge:
- Domain: `From Scratch`
- Difficulty: `Medium`
- GPU: `A10G`
- Title: `Bindery Quire Stamp Grid Rule Induction`
- Grade direction: `Maximize`
- Min score: `0`
- Max score: `1`
- Tags: `text`, `feature-engineering`, `small-data`
- Problem description: paste `problem.md`
- Grading script: paste `grade.py`
- Prepare script: paste `prepare.py`
- Rubrics: use `rubrics.yaml`
- Reference solution: upload `solution.ipynb`

Reviewer-facing notes:
- This is a row-local symbolic grid induction task, not ordinary text classification.
- Answer choices are shuffled independently per row, and the grader is chance-adjusted, so weak label-prior agents score near 0.
- The exact reference solver uses only public demonstration pairs and choices.
- The raw upload includes `generate_raw.py`, making the synthetic source auditable.
