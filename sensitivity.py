"""Sensitivity check: do the slot predictions change if we change the judgement-call settings?
Varies recency half-life, teaching-emphasis exponent and size-fit bandwidth (36 combinations)."""
import itertools, io, contextlib
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import analyse as A
base_size_fit = A.size_fit
rows = []
for hl, ee, bw in itertools.product([1.0, 2.0, 4.0, 100.0], [0.0, 0.5, 1.0], [0.4, 0.6, 0.9]):
    A.recency_weight = (lambda year, ref=2026, half_life=hl: 0.5 ** ((ref - year) / half_life))
    A.size_fit = (lambda f, m, p, bw=bw: base_size_fit(f, m, p, bw))
    fr = A.family_recurrence(A.prob, A.PAPERS_FOR_BLOCK, 2026)
    sc = A.slot_scores(A.prob, fr, emph_exp=ee)
    m = A.most_likely_paper(sc)
    rows.append(dict(half_life=hl, emph_exp=ee, bandwidth=bw, **dict(zip(m.slot, m.family))))
d = pd.DataFrame(rows)
d.to_csv("results/sensitivity.csv", index=False)
print(len(d), "settings")
for c in d.columns[3:]:
    print(f"{c:15s}", d[c].value_counts(normalize=True).round(2).to_dict())
