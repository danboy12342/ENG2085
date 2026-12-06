# ENG2085 Fluid Mechanics 2 – Dec 2026 exam prediction


## Files
- `build_dataset.py` 
- `exam_parts.csv`, `teaching_examples.csv` – the data
-
- `results/` – output
  - `most_likely_paper.csv` – the predicted paper
  - `slot_family_probabilities.csv`
  - `family_recurrence.csv`, `topic_recurrence.csv` 
  - `regularities.csv` 
  - `backtest.csv` 
  - `mark_twins.csv` 
  - `problems.csv` 
  - `sensitivity.csv` 
  - `console_output.txt` 
- `figures/` - any figures used

## run
    pip install pandas numpy scipy matplotlib
    python build_dataset.py && python analyse.py && python sensitivity.py

## Sources coded
Dec 2020, 2022, 2023, 2024, 2025 papers; 2024 resit Q1 (solutions); 2017-2019 exam questions reproduced in
Dr Febrianto's Block 2 slides; Block 1 lectures + class examples; Tutorials 1-6; revision worked examples;
Block 2 lectures 1-9; Lecture 0 slide 14 (Q1 Block 1 / Q2 statics / Q3 Bernoulli); the Dec 2026 email.
