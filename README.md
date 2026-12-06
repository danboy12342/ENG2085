# ENG2085 Fluid Mechanics 2 – Dec 2026 exam prediction


## Files
- `build_dataset.py` – codes every past question part (115, incl. the 2026 mock) and teaching example (66)
- `exam_parts.csv`, `teaching_examples.csv` – the data
- `analyse.py` – recurrence model, problem families, slot model, pair assignment, regularity tests, back-test, figures
- `sensitivity.py` – re-runs the slot model under 36 combinations of settings
- `mock_weight_scenarios.py` – re-runs it with the mock counted as 0.5, 1, 2 and 3 full papers
- `results/` – output (model **including** the 2026 mock)
  - `most_likely_paper.csv` – the predicted paper
  - `slot_family_probabilities.csv`
  - `family_recurrence.csv`, `topic_recurrence.csv`
  - `regularities.csv`
  - `backtest.csv` – includes the blind test on the mock
  - `mark_twins.csv`
  - `problems.csv`
  - `sensitivity.csv`
  - `mock_weight_scenarios.txt`
  - `console_output.txt`
- `results_pre_mock/`, `figures_pre_mock/` – the model as it stood **before** the mock was seen (the blind test)
- `figures/` - any figures used
- `notes/mock_2026_and_walkthrough.md` – mock scorecard, answers and the lecturer's hints from the walkthrough

## run
    pip install pandas numpy scipy matplotlib
    python build_dataset.py && python analyse.py && python sensitivity.py && python mock_weight_scenarios.py

## Sources coded
Dec 2020, 2022, 2023, 2024, 2025 papers; 2024 resit Q1 (solutions); 2026 mock (30 marks, weighted 0.5);
2017-2019 exam questions reproduced in Dr Febrianto's Block 2 slides; Block 1 lectures + class examples;
Tutorials 1-6; revision worked examples; Block 2 lectures 1-9; Lecture 0 slide 14
(Q1 Block 1 / Q2 statics / Q3 Bernoulli); the Dec 2026 email; the mock walkthrough transcript.
