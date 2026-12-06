"""What if the mock counts more? The lecturer hinted the real paper has 'bits quite similar'
to the mock, so re-run the slot model with the mock weighted as 0.5, 1, 2 and 3 full papers."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import analyse as A
SLOTS = ["Q1.11", "Q1.12", "Q2.5", "Q2.6", "Q2.7 (2/2/1)", "Q2.8", "Q3 A (6/2/2)", "Q3 B (4/3/3)"]
for mw in (0.5, 1.0, 2.0, 3.0):
    A.MOCK_WEIGHT = mw
    fr = A.family_recurrence(A.prob, A.PAPERS_FOR_BLOCK, 2026)
    sc = A.slot_scores(A.prob, fr)
    m = A.most_likely_paper(sc)
    print(f"\n--- mock weight {mw}")
    for s in SLOTS:
        d = sc[sc.slot == s].sort_values("prob", ascending=False).head(3)
        print(f"{s:14s}", " | ".join(f"{r.family} {r.prob:.0%}" for _, r in d.iterrows()))
    print(m[["slot", "family", "pair_prob"]].to_string(index=False))
