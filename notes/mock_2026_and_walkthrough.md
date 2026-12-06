# 2026 mock exam + lecturer walkthrough (added 6 Dec 2026)

## The mock
30 marks, exactly half of the Dec 2026 structure:
Q1 = 5 x 1-mark MCQ + one 5-mark calc MCQ; Q2 = 2 x 1-mark MCQ + one 3-mark calc MCQ + one 5-mark short problem;
Q3 = one 10-mark problem.

## Blind test (predictions in `results_pre_mock/` were made before the mock was seen)
| Mock item | What it was | Pre-mock prediction | Result |
|---|---|---|---|
| Q1.1-1.5 | specific weight, no-slip, uniform flow, continuity, Re | all in the 1-mark pool | 5/5 |
| Q1.6 [5] | 45 deg elbow with weight, resultant force | momentum CV force (#1, 49%) | hit |
| Q2.1-2.2 | false statements: pressure distribution, inviscid flow (both copied from 2025) | in pools | hit |
| Q2.3 [3] | vertical gate CoP + force/m | gate #2 (44%) | 2nd pick |
| Q2 B [5] | hinged gate, depth for CoP 0.8 m above bottom | gate #1 (55%) | hit |
| Q3 [10] | firefighter nozzle (copied from 2025 Q2.9) | nozzle #4 (15%) | miss on scenario |

## Answers (match the lecturer's walkthrough)
Q1: B, A, B, C, C; Q1.6 C (|R| = 592 N; Rx = -590.7 N, Ry = 49.7 N).
Q2.1 C; Q2.2 A; Q2.3 B (3.44 m, 117.7 kN/m); Q2 B: h = 3.6 m.
Q3: V1 = 2.60 m/s, V2 = 7.96 m/s; p1 = 28.3 kPa gauge (129.3 kPa abs); flange force -55.3 N (55.3 N upstream).

## Hints from Dr Febrianto's walkthrough (transcript)
- 01:46 Real exam: 60 marks, 1.5 h, mix of MCQ, short and long questions.
- 10:29 Q1 = Dr Tassieri (Block 1); "my part will be Q2 and 3".
- 02:55 / 24:47 / 31:28 Concept MCQs need no working; **Dr Tassieri's calculation MCQs need working shown to get the marks**; Dr Febrianto's Q2 MCQs do not.
- 35:45 Formula sheet vs mock: "there will be some bits quite similar... I cannot say it out loud... if I were you I would prefer this" (the mock).
- 36:00 Formula sheet gives only the general integral equations; know the reduced forms yourself.
- 38:38 I_xc = bd^3/12 is given in the question.
- 39:54 "The short question constitutes between four to six [marks] usually."
- 45:22 Gate: "the key is h_c = h - 0.9 and h_cop = h - 0.8... then algebra".
- 51:22 Q3(ii) [4] marking: 1 assumptions, 2 Bernoulli with zero terms crossed out, 1 answer.
- Office hours in revision week: Mon-Fri 12-2 pm, email first.

## Effect of weighting the mock more (`mock_weight_scenarios.py`)
With the mock counting as 0.5, 1, 2 or 3 full papers, the predicted Q1 and Q2 papers do not change.
Q3 Part A nozzle/pipe-pressure rises from 26% to 36-41%.
