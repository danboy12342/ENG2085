"""
ENG2085 Fluid Mechanics 2 - what will each slot of the Dec 2026 paper contain?

Method (all reproducible from exam_parts.csv + teaching_examples.csv):
  1. Topic recurrence   - Bayesian (Beta-Binomial) probability each topic appears,
                          recency-weighted, per block.
  2. Teaching emphasis  - how many worked examples / tutorial problems each topic got.
  3. Slot fit           - does a topic's historical part size and kind (concept vs
                          calculation) fit the size and kind of each new slot?
  4. Slot probabilities - score = P(appear) x size fit x kind fit x emphasis^0.5,
                          normalised within each slot.
  5. Most-likely paper  - Hungarian assignment of topics to slots (no topic used
                          twice in the same question, except concept MCQs).
  6. Back-test          - forecast each past paper using only the papers before it,
                          and measure how much of its marks the forecast captured.

Run: python analyse.py   (writes figures/*.png and results/*.csv)
"""
import os, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.optimize import linear_sum_assignment

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures"); os.makedirs(FIG, exist_ok=True)
RES = os.path.join(HERE, "results"); os.makedirs(RES, exist_ok=True)

ex = pd.read_csv(os.path.join(HERE, "exam_parts.csv"))
te = pd.read_csv(os.path.join(HERE, "teaching_examples.csv"))
LABEL = dict(zip(ex.topic, ex.topic_label)) | dict(zip(te.topic, te.topic_label))
BLOCK = dict(zip(ex.topic, ex.block)) | dict(zip(te.topic, te.block))

# ---------------------------------------------------------------- style
INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SEQ = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.dpi": 200, "savefig.bbox": "tight",
})
BLOCK_NAME = {"B1": "Q1 - Block 1", "ST": "Q2 - Fluid statics", "BE": "Q3 - Bernoulli"}
TOPIC_ORDER = [t for b in ["B1", "ST", "BE"] for t in sorted({k for k, v in BLOCK.items() if v == b},
               key=lambda k: list(LABEL).index(k))]

# ---------------------------------------------------------------- papers used
# Full papers (all three areas examined). The 2024 resit only has Q1 available.
FULL = ["2020 Dec", "2022 Dec", "2023 Dec", "2024 Dec", "2025 Dec", "2026 Mock"]
MOCK_WEIGHT = 0.5   # the mock has half the slots, so its absences count half
PAPERS_FOR_BLOCK = {"B1": FULL + ["2024 Resit"], "ST": FULL, "BE": FULL}
YEAR = ex.drop_duplicates("paper").set_index("paper").year.to_dict()

def recency_weight(year, ref=2026, half_life=2.0):
    """Exponential recency weight: a paper `half_life` years older counts half."""
    return 0.5 ** ((ref - year) / half_life)

def paper_weight(p, ref):
    return recency_weight(YEAR[p], ref) * (MOCK_WEIGHT if "Mock" in p else 1.0)

# ======================================================== 1. topic recurrence
def recurrence(ex_df, papers_for_block, ref_year, prior=(1.0, 1.0)):
    """Recency-weighted Beta-Binomial posterior P(topic appears in its block)."""
    rows = []
    for t in TOPIC_ORDER:
        b = BLOCK[t]
        papers = [p for p in papers_for_block[b] if p in set(ex_df.paper)]
        if not papers:
            continue
        hits = [(p, int(((ex_df.paper == p) & (ex_df.topic == t)).any())) for p in papers]
        w = np.array([paper_weight(p, ref_year) for p, _ in hits])
        k = np.array([h for _, h in hits])
        a, bb = prior[0] + (w * k).sum(), prior[1] + (w * (1 - k)).sum()
        mean = a / (a + bb)
        lo, hi = [float(x) for x in __import__("scipy").stats.beta.ppf([0.1, 0.9], a, bb)]
        marks = ex_df[(ex_df.topic == t) & ex_df.paper.isin(papers)].groupby("paper").marks_per60.sum()
        rows.append(dict(topic=t, block=b, label=LABEL[t], papers=len(papers), hits=int(k.sum()),
                         raw_rate=k.mean(), p_appear=mean, p_lo=lo, p_hi=hi,
                         mean_marks_when_present=marks.mean() if len(marks) else 0.0))
    return pd.DataFrame(rows)

rec = recurrence(ex, PAPERS_FOR_BLOCK, 2026)

# ======================================================== 2. teaching emphasis
emph = te.groupby("topic").size().reindex(TOPIC_ORDER, fill_value=0)
# old exam questions reused in slides also count as emphasis
old = ex[ex.session == "slides"].groupby("topic").size().reindex(TOPIC_ORDER, fill_value=0)
emph_total = emph + old
rec["teaching_examples"] = rec.topic.map(emph_total)
rec["emphasis"] = (rec.teaching_examples + 1) / (rec.teaching_examples.mean() + 1)
rec.to_csv(os.path.join(RES, "topic_recurrence.csv"), index=False)

# ======================================================== 3. problem families
# A "problem" = one scenario in one paper (e.g. 2023 Q1(b) T-junction, all its parts).
# Calculation slots are filled by whole problems, so we score problem FAMILIES.
def problem_id(r):
    p = str(r.part)
    if r.paper == "2025 Dec":
        p = "1.6" if p.startswith("1.6") else ("2.9" if p.startswith("2.9") else p)
    elif r.paper == "2026 Mock":
        p = "Q3" if r.question == "Q3" else p
    else:
        p = p.split(".")[0]
    return f"{r.paper}|{r.question}|{p}"

FAMILY_OF = {"B1_buckingham": "B1_DA", "B1_similitude": "B1_DA",
             "ST_gate_force": "ST_gate", "ST_gate_moment": "ST_gate"}
SUPPORT = {"B1_continuity", "BE_continuity", "BE_flange"}   # steps inside a bigger problem
FAMILY_LABEL = {
    "B1_momentum": "Momentum CV force (tap/nozzle/elbow/bend/tee)",
    "B1_DA": "Dimensional analysis (Buckingham Pi + similitude)",
    "B1_continuity": "Continuity only (tank/syringe/jet engine)",
    "B1_viscosity": "Viscosity / shear stress between plates",
    "B1_dims": "Dimensions / homogeneity check",
    "ST_manometer": "Manometer / multi-fluid pressure",
    "ST_gate": "Submerged gate (force, CoP, hinge moment)",
    "ST_pressure_depth": "Pressure vs depth / atmosphere",
    "BE_bern_pressure": "Nozzle/pipe: velocities -> pressure (+flange force)",
    "BE_bern_flow": "Tank/pipe system: flow rate or height",
    "BE_bern_manometer": "Venturi / contraction with manometer",
    "BE_siphon_loss": "Siphon (with friction head loss)",
    "BE_cavitation": "Cavitation at a throat",
    "BE_continuity": "Continuity only (branching flow)",
}

ex["problem"] = ex.apply(problem_id, axis=1)
calc = ex[ex.kind.isin(["calc", "derive"])].copy()
def family(g):
    main = g[~g.topic.isin(SUPPORT)]
    src = main if len(main) else g
    t = src.groupby("topic").marks.sum().idxmax()
    return FAMILY_OF.get(t, t)
fam = calc.groupby("problem").apply(family).rename("family")
prob = (calc.groupby("problem").agg(paper=("paper", "first"), year=("year", "first"), session=("session", "first"),
        question=("question", "first"), block=("block", "first"), calc_marks=("marks_per60", "sum"),
        lead_part=("marks_per60", "max"), parts=("part", lambda x: ", ".join(map(str, x))),
        scenario=("scenario", lambda x: "; ".join(x)), fmt=("format", "first")).join(fam).reset_index())
prob.to_csv(os.path.join(RES, "problems.csv"), index=False)
te["family"] = te.topic.map(lambda t: FAMILY_OF.get(t, t))
fam_emph = (te.groupby("family").size()
            .add(prob[prob.session == "slides"].groupby("family").size(), fill_value=0))

def family_recurrence(prob_df, papers_for_block, ref_year):
    rows = []
    for f, lab in FAMILY_LABEL.items():
        b = f[:2]
        papers = [p for p in papers_for_block[b] if p in set(prob_df.paper) or True]
        papers = [p for p in papers if p in YEAR and YEAR[p] <= ref_year + 1]
        if not papers:
            continue
        k = np.array([int(((prob_df.paper == p) & (prob_df.family == f)).any()) for p in papers])
        w = np.array([paper_weight(p, ref_year) for p in papers])
        a, bb = 1 + (w * k).sum(), 1 + (w * (1 - k)).sum()
        lo, hi = __import__("scipy").stats.beta.ppf([0.1, 0.9], a, bb)
        sizes = prob_df[(prob_df.family == f)].calc_marks.values
        rows.append(dict(family=f, block=b, label=lab, hits=int(k.sum()), papers=len(papers),
                         p_appear=a / (a + bb), p_lo=lo, p_hi=hi,
                         teaching=int(fam_emph.get(f, 0)), sizes=list(np.round(sizes, 1))))
    d = pd.DataFrame(rows)
    d["emphasis"] = (d.teaching + 1) / (d.teaching.mean() + 1)
    return d

frec = family_recurrence(prob, PAPERS_FOR_BLOCK, 2026)
frec.to_csv(os.path.join(RES, "family_recurrence.csv"), index=False)

# ======================================================== 4. slot model
# New paper (Dec 2026 email) + topic per question (Lecture 0, slide 14)
SLOTS = [
    dict(slot="Q1.11", q="Q1", block="B1", marks=5,  cap=1),
    dict(slot="Q1.12", q="Q1", block="B1", marks=5,  cap=1),
    dict(slot="Q2.5",  q="Q2", block="ST", marks=3,  cap=2),
    dict(slot="Q2.6",  q="Q2", block="ST", marks=3,  cap=2),
    dict(slot="Q2.7 (2/2/1)", q="Q2", block="ST", marks=5, cap=2),
    dict(slot="Q2.8",  q="Q2", block="ST", marks=5,  cap=2),
    dict(slot="Q3 A (6/2/2)", q="Q3", block="BE", marks=10, cap=1, lead=6),
    dict(slot="Q3 B (4/3/3)", q="Q3", block="BE", marks=10, cap=1, lead=4),
]
# MCQ-calculation slots are new (2025 onward); a 3- or 5-mark MCQ is a cut-down
# version of a problem, so size fit uses the shrink factor seen in 2025
# (2025 calc-MCQs were 4 marks for what used to be 6-10 mark problems).
def size_fit(f, slot_marks, prob_df, bw=0.6):
    s = prob_df[prob_df.family == f].calc_marks.values
    if len(s) == 0:
        return 0.35
    return float(np.exp(-0.5 * ((np.log(slot_marks) - np.log(s)) / bw) ** 2).mean() * 0.5
                 + 0.5 * np.exp(-0.5 * ((np.log(slot_marks) - np.log(np.median(s) * 0.55)) / bw) ** 2))

def slot_scores(prob_df, frec_df, emph_exp=0.5):
    rows = []
    for s in SLOTS:
        for _, r in frec_df[frec_df.block == s["block"]].iterrows():
            sc = r.p_appear * size_fit(r.family, s["marks"], prob_df) * r.emphasis ** emph_exp
            if "lead" in s:   # how well the family's biggest single part matches the slot's first part
                leads = prob_df[prob_df.family == r.family].lead_part.values
                sc *= float(np.exp(-0.5 * ((np.log(s["lead"]) - np.log(leads)) / 0.35) ** 2).mean()) if len(leads) else 0.3
            rows.append(dict(slot=s["slot"], q=s["q"], slot_marks=s["marks"], family=r.family,
                             label=r.label, score=sc))
    d = pd.DataFrame(rows)
    d["prob"] = d.score / d.groupby("slot").score.transform("sum")
    return d

sc = slot_scores(prob, frec)
sc.to_csv(os.path.join(RES, "slot_family_probabilities.csv"), index=False)

# ======================================================== 5. most-likely paper
# Slots come in pairs. Within a pair the two problems are different types (every past
# statics question had one manometer + one gate problem; every Block 1 question
# had momentum and/or dimensional analysis), and within a pair problems follow
# lecture order (manometer before gate 5/5 times; momentum before DA in the notes).
PAIRS = [("Q1.11", "Q1.12"), ("Q2.5", "Q2.6"), ("Q2.7 (2/2/1)", "Q2.8"), ("Q3 A (6/2/2)", "Q3 B (4/3/3)")]
LECTURE_ORDER = {"B1_dims": 1, "B1_viscosity": 2, "B1_continuity": 3, "B1_momentum": 4, "B1_DA": 5,
                 "ST_pressure_depth": 1, "ST_manometer": 2, "ST_gate": 3}
def most_likely_paper(sc_df):
    out = []
    for a, b in PAIRS:
        fa = sc_df[sc_df.slot == a].set_index("family").prob
        fb = sc_df[sc_df.slot == b].set_index("family").prob
        best = max(((x, y, fa[x] * fb[y]) for x in fa.index for y in fb.index if x != y), key=lambda t: t[2])
        x, y = best[0], best[1]
        if a.startswith(("Q1", "Q2")) and LECTURE_ORDER.get(x, 0) > LECTURE_ORDER.get(y, 0):
            x, y = y, x
        z = sum(fa[i] * fb[j] for i in fa.index for j in fb.index if i != j)
        # probability of this unordered PAIR of problem types (either order)
        best = (best[0], best[1], fa[best[0]] * fb[best[1]] + fa.get(best[1], 0) * fb.get(best[0], 0))
        for sl, f, pr in ((a, x, fa), (b, y, fb)):
            out.append(dict(slot=sl, family=f, label=FAMILY_LABEL[f], slot_prob=round(float(pr[f]), 3),
                            pair_prob=round(float(best[2] / z), 3)))
    return pd.DataFrame(out)

# Regularity tests: how surprising would these patterns be by chance?
def regularities():
    rows = []
    st = prob[(prob.block == "ST") & prob.paper.isin(FULL)]
    both = [p for p in FULL if {"ST_manometer", "ST_gate"} <= set(st[st.paper == p].family)]
    order = []
    for p in FULL:
        d = st[st.paper == p].sort_values("problem")
        fams = [f for f in d.family if f in ("ST_manometer", "ST_gate")]
        if {"ST_manometer", "ST_gate"} <= set(fams):
            order.append(fams[0] == "ST_manometer")
    rows.append(dict(rule="Statics question contains a manometer AND a gate problem", hits=len(both), of=len(FULL),
                     chance=None))
    rows.append(dict(rule="Manometer problem comes before the gate problem (papers with both)", hits=int(sum(order)), of=len(order),
                     chance=0.5 ** len(order)))
    b1 = prob[(prob.block == "B1")]
    b1p = FULL + ["2024 Resit"]
    mo = [p for p in b1p if {"B1_momentum", "B1_DA"} & set(b1[b1.paper == p].family)]
    rows.append(dict(rule="Block 1 question has a momentum or dimensional-analysis calculation", hits=len(mo), of=len(b1p), chance=None))
    mom = [p for p in b1p if "B1_momentum" in set(b1[b1.paper == p].family)]
    rows.append(dict(rule="Block 1 question has a momentum CV force problem", hits=len(mom), of=len(b1p), chance=None))
    da = [p for p in b1p if "B1_DA" in set(b1[b1.paper == p].family)]
    rows.append(dict(rule="Block 1 question has a dimensional-analysis problem", hits=len(da), of=len(b1p), chance=None))
    be = prob[(prob.block == "BE")]
    bern = [p for p in FULL if set(be[be.paper == p].family) - {"BE_continuity"}]
    rows.append(dict(rule="Bernoulli question has a pipe/tank/nozzle Bernoulli calculation", hits=len(bern), of=len(FULL), chance=None))
    lab = [p for p in FULL if ((ex.paper == p) & (ex.topic == "BE_pitot_lab")).any()]
    rows.append(dict(rule="Pitot-static / duct lab explanation asked", hits=len(lab), of=len(FULL), chance=None))
    return pd.DataFrame(rows)

reg = regularities()
reg.to_csv(os.path.join(RES, "regularities.csv"), index=False)

mlp = most_likely_paper(sc)
mlp.to_csv(os.path.join(RES, "most_likely_paper.csv"), index=False)

# ======================================================== 5b. exact mark twins
# For every sub-part of the new paper, list every past part in the same area with the same marks.
NEW_PARTS = (
    [("Q1.1-1.10", "B1", 1, "concept")] + [("Q1.11", "B1", 5, "calc"), ("Q1.12", "B1", 5, "calc")] +
    [("Q2.1-2.4", "ST", 1, "concept"), ("Q2.5", "ST", 3, "calc"), ("Q2.6", "ST", 3, "calc"),
     ("Q2.7(a)", "ST", 2, "any"), ("Q2.7(b)", "ST", 2, "any"), ("Q2.7(c)", "ST", 1, "any"), ("Q2.8", "ST", 5, "any")] +
    [("Q3 A(i)", "BE", 6, "calc"), ("Q3 A(ii)", "BE", 2, "any"), ("Q3 A(iii)", "BE", 2, "any"),
     ("Q3 B(i)", "BE", 4, "calc"), ("Q3 B(ii)", "BE", 3, "calc"), ("Q3 B(iii)", "BE", 3, "calc")])
twins = []
for slot, b, m, kind in NEW_PARTS:
    d = ex[(ex.block == b) & (np.isclose(ex.marks_per60, m, atol=0.6))]
    if kind == "calc":
        d = d[d.kind.isin(["calc", "derive"])]
    elif kind == "concept":
        d = ex[(ex.block == b) & (ex.marks_per60 <= 2.1) & ex.kind.isin(["concept"])]
    for _, r in d.iterrows():
        twins.append(dict(new_slot=slot, new_marks=m, paper=r.paper, part=f"{r.question} {r.part}",
                          marks=r.marks, topic=r.topic_label, scenario=r.scenario))
twins = pd.DataFrame(twins)
twins.to_csv(os.path.join(RES, "mark_twins.csv"), index=False)
twin_summary = (twins.groupby(["new_slot", "topic"]).size().rename("n").reset_index()
                .sort_values(["new_slot", "n"], ascending=[True, False]))
twin_summary.to_csv(os.path.join(RES, "mark_twins_summary.csv"), index=False)

# ======================================================== 6. back-test
def backtest():
    """Forecast each paper's calculation problems using only earlier papers.
    Metric: share of the held-out paper's calculation marks whose family was in the
    forecast's top-k families for that question area; baseline = random k families."""
    rows = []
    for target in ["2022 Dec", "2023 Dec", "2024 Dec", "2025 Dec", "2026 Mock"]:
        ty = YEAR[target]
        train = prob[(prob.year < ty)]
        pfb = {b: [p for p in v if YEAR[p] < ty] + [p for p in prob.paper.unique() if "slides" in p]
               for b, v in PAPERS_FOR_BLOCK.items()}
        fr = family_recurrence(train, pfb, ty - 1)
        fr["rank"] = fr.p_appear * fr.emphasis ** 0.5
        tgt = prob[prob.paper == target]
        for b in ["B1", "ST", "BE"]:
            rb = fr[fr.block == b].sort_values("rank", ascending=False)
            tb = tgt[tgt.block == b]
            if tb.empty:
                continue
            for k in (1, 2, 3):
                top = set(rb.family.head(k))
                cap = tb[tb.family.isin(top)].calc_marks.sum() / tb.calc_marks.sum()
                rng = np.random.default_rng(0)
                base = np.mean([tb[tb.family.isin(set(rng.choice(rb.family, k, replace=False)))].calc_marks.sum()
                                / tb.calc_marks.sum() for _ in range(4000)])
                rows.append(dict(target=target, block=b, k=k, n_families=len(rb), captured=cap,
                                 random_baseline=base, top=", ".join(rb.family.head(k))))
    return pd.DataFrame(rows)

bt = backtest()
bt.to_csv(os.path.join(RES, "backtest.csv"), index=False)

# ======================================================== figures
def short(t):
    return LABEL[t].replace(" (", "\n(") if len(LABEL[t]) > 34 else LABEL[t]

# Fig 1 - heatmap: share of each question's marks by topic, per paper
papers = ["2017 (slides)", "2018 (slides)", "2019 (slides)", "2020 Dec", "2022 Dec", "2023 Dec",
          "2024 Dec", "2024 Resit", "2025 Dec", "2026 Mock"]
mat = (ex.groupby(["topic", "paper"]).marks_per60.sum().unstack().reindex(index=TOPIC_ORDER, columns=papers).fillna(0))
fig, ax = plt.subplots(figsize=(9.5, 8.6))
im = ax.imshow(mat.values, cmap=SEQ, aspect="auto", vmin=0, vmax=14)
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        v = mat.values[i, j]
        if v > 0:
            ax.text(j, i, f"{v:g}", ha="center", va="center", fontsize=8.5,
                    color="#ffffff" if v >= 7 else INK)
ax.set_xticks(range(len(papers)), [p.replace(" (slides)", "\n(in slides)") for p in papers], fontsize=8.5)
ax.set_yticks(range(len(TOPIC_ORDER)), [LABEL[t] for t in TOPIC_ORDER], fontsize=8.5)
ax.tick_params(length=0)
for y in [sum(BLOCK[t] == "B1" for t in TOPIC_ORDER) - 0.5,
          sum(BLOCK[t] in ("B1", "ST") for t in TOPIC_ORDER) - 0.5]:
    ax.axhline(y, color=INK, lw=1.2)
ax.axvline(2.5, color=INK2, lw=0.8, ls=(0, (3, 3)))
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02); cb.outline.set_visible(False)
cb.set_label("marks (scaled to a 60-mark paper)", color=INK2)
ax.set_title("Where the marks went: every past question part, by topic and paper",
             loc="left", fontsize=12, fontweight="bold", pad=12)
for t, y in zip(["Block 1", "Statics", "Bernoulli"], [3.5, 10.5, 17.5]):
    ax.text(-0.02, y, "", transform=ax.get_yaxis_transform())
fig.savefig(os.path.join(FIG, "fig1_topic_heatmap.png")); plt.close(fig)

# Fig 2 - recurrence probability with 80% credible interval
r2 = rec.copy(); r2["order"] = r2.topic.map({t: i for i, t in enumerate(TOPIC_ORDER)})
r2 = r2.sort_values("order", ascending=False)
fig, ax = plt.subplots(figsize=(9, 8))
cols = {"B1": SERIES[0], "ST": SERIES[1], "BE": SERIES[2]}
y = np.arange(len(r2))
ax.hlines(y, r2.p_lo, r2.p_hi, color=GRID, lw=6, capstyle="round")
ax.scatter(r2.p_appear, y, s=70, c=[cols[b] for b in r2.block], zorder=3, edgecolor=SURF, linewidth=2)
for yi, (_, r) in zip(y, r2.iterrows()):
    ax.text(1.02, yi, f"{r.hits}/{r.papers} papers", va="center", fontsize=8.5, color=INK2,
            transform=ax.get_yaxis_transform())
ax.set_yticks(y, r2.label, fontsize=8.5); ax.set_xlim(0, 1); ax.tick_params(length=0)
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_xlabel("Probability the topic appears in its question in Dec 2026 (recency-weighted Beta-Binomial; bar = 80% interval)")
handles = [plt.Line2D([], [], marker="o", ls="", color=c, markersize=8, label=BLOCK_NAME[b]) for b, c in cols.items()]
ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9)
ax.set_title("How likely is each topic to appear?", loc="left", fontsize=12, fontweight="bold", pad=28)
fig.savefig(os.path.join(FIG, "fig2_topic_probability.png")); plt.close(fig)

# Fig 3 - exam recurrence vs teaching emphasis (problem families)
fig, ax = plt.subplots(figsize=(9, 6.2))
OFF = {"B1_momentum": (8, 6), "B1_DA": (-40, 10), "ST_manometer": (-10, 10), "ST_gate": (8, -14),
       "BE_bern_flow": (-60, 10), "BE_bern_manometer": (8, -14), "BE_bern_pressure": (8, 4),
       "BE_cavitation": (8, 6), "BE_siphon_loss": (8, -12), "B1_dims": (8, 4),
       "ST_pressure_depth": (8, 4)}
SHORT = {"B1_momentum": "Momentum CV force", "B1_DA": "Dimensional analysis", "ST_manometer": "Manometer",
         "ST_gate": "Submerged gate", "BE_bern_flow": "Tank/pipe flow rate or height",
         "BE_bern_manometer": "Venturi + manometer", "BE_bern_pressure": "Nozzle/pipe pressure",
         "BE_cavitation": "Cavitation", "BE_siphon_loss": "Siphon", "B1_dims": "Dimensions check / continuity only",
         "B1_continuity": "Continuity only", "ST_pressure_depth": "Pressure vs depth"}
for bk, c in cols.items():
    d = frec[frec.block == bk]
    ax.scatter(d.teaching, d.p_appear, s=90, c=c, edgecolor=SURF, linewidth=2, label=BLOCK_NAME[bk], zorder=3)
for _, r in frec.iterrows():
    if r.family in OFF:
        ax.annotate(SHORT[r.family], (r.teaching, r.p_appear), xytext=OFF[r.family],
                    textcoords="offset points", fontsize=8.5, color=INK)
ax.set_xlabel("Teaching emphasis: worked examples + tutorial problems + old exam questions shown in slides")
ax.set_ylabel("P(problem type appears in Dec 2026)")
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_ylim(0, 1.0); ax.set_xlim(-0.8, 13)
ax.legend(frameon=False, loc="upper right", fontsize=9)
ax.set_title("Examined every year AND drilled in class = the safest bets", loc="left", fontsize=12, fontweight="bold")
fig.savefig(os.path.join(FIG, "fig3_emphasis_vs_recurrence.png")); plt.close(fig)

# Fig 4 - format shift over time
fmt = ex[ex.session != "slides"].copy()
fmt["fmt2"] = np.where(fmt.format == "mcq", "Concept MCQ",
               np.where(fmt.format == "mcq_calc", "Calculation MCQ",
               np.where(fmt.kind.isin(["concept", "lab"]), "Written explanation", "Written calculation")))
order_f = ["Written calculation", "Written explanation", "Calculation MCQ", "Concept MCQ"]
share = fmt[fmt.session == "main"].groupby(["year", "fmt2"]).marks.sum().unstack().reindex(columns=order_f).fillna(0)
share = share.div(share.sum(axis=1), axis=0) * 100
share.loc[2026] = [50 - 0, 0, 0, 0]  # placeholder, replaced below
# Dec 2026 from the email: 30 MCQ marks (10+4 concept=14, calc MCQ 10+6=16), 30 written
share.loc[2026] = [100 * 29 / 60, 100 * 1 / 60, 100 * 16 / 60, 100 * 14 / 60]
fig, ax = plt.subplots(figsize=(8.5, 4.6))
left = np.zeros(len(share))
labels = [str(i) if i != 2026 else "2026\n(email)" for i in share.index]
for c, f in zip([SERIES[0], SERIES[2], SERIES[1], SERIES[6]], order_f):
    ax.barh(labels, share[f], left=left, color=c, edgecolor=SURF, linewidth=2, height=0.62, label=f)
    for i, (l, v) in enumerate(zip(left, share[f])):
        if v >= 6:
            ax.text(l + v / 2, i, f"{v:.0f}%", ha="center", va="center", fontsize=8.5, color="#ffffff")
    left += share[f].values
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.tick_params(length=0)
ax.set_xlabel("% of the paper's marks")
ax.legend(ncol=4, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=8.5)
ax.set_title("The paper has been moving to multiple choice since 2025", loc="left",
             fontsize=12, fontweight="bold", pad=26)
fig.savefig(os.path.join(FIG, "fig4_format_shift.png")); plt.close(fig)

# Fig 5 - slot x family probability map
slot_names = [s["slot"] for s in SLOTS]
fam_order = [f for f in FAMILY_LABEL if f in set(sc.family)]
pm = sc.pivot_table(index="family", columns="slot", values="prob", aggfunc="sum").reindex(index=fam_order, columns=slot_names)
fig, ax = plt.subplots(figsize=(10, 6.6))
im = ax.imshow(np.nan_to_num(pm.values) * 100, cmap=SEQ, aspect="auto", vmin=0, vmax=60)
best = mlp.set_index("slot").family.to_dict()
for i, f in enumerate(pm.index):
    for j, sl in enumerate(slot_names):
        v = pm.values[i, j]
        if np.isnan(v):
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color="#f4f4f4", lw=0))
            continue
        txt = f"{v*100:.0f}%"
        ax.text(j, i, txt, ha="center", va="center", fontsize=8.5,
                color="#ffffff" if v * 100 >= 32 else INK, fontweight="bold" if best.get(sl) == f else "normal")
        if best.get(sl) == f:
            ax.add_patch(plt.Rectangle((j - .46, i - .46), .92, .92, fill=False, ec=INK, lw=1.6))
ax.set_xticks(range(len(slot_names)), [n.replace(" (", "\n(") + f"\n[{s['marks']} marks]" for n, s in zip(slot_names, SLOTS)], fontsize=8.3)
ax.set_yticks(range(len(fam_order)), [FAMILY_LABEL[f] for f in fam_order], fontsize=8.5)
ax.tick_params(length=0)
for x in [1.5, 5.5]:
    ax.axvline(x, color=INK, lw=1.2)
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02); cb.outline.set_visible(False)
cb.set_label("probability this problem type fills the slot (%)", color=INK2)
ax.set_title("Prediction map for every calculation slot (outlined = most-likely paper)",
             loc="left", fontsize=12, fontweight="bold", pad=12)
fig.savefig(os.path.join(FIG, "fig5_slot_prediction_map.png")); plt.close(fig)

# Fig 6 - back-test by question area
b2 = bt[bt.k == 2].groupby("block")[["captured", "random_baseline"]].mean().reindex(["B1", "ST", "BE"]) * 100
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(len(b2)); w = 0.36
ax.bar(x - w / 2 - 0.01, b2.captured, w, color=SERIES[0], label="Method: top-2 problem types")
ax.bar(x + w / 2 + 0.01, b2.random_baseline, w, color="#c9c9c9", label="Random pick of 2 problem types")
for xi, v in zip(x - w / 2, b2.captured):
    ax.text(xi, v + 1.5, f"{v:.0f}%", ha="center", fontsize=9.5)
for xi, v in zip(x + w / 2, b2.random_baseline):
    ax.text(xi, v + 1.5, f"{v:.0f}%", ha="center", fontsize=9.5, color=INK2)
ax.set_xticks(x, [BLOCK_NAME[b] for b in b2.index]); ax.set_ylim(0, 110); ax.tick_params(length=0)
ax.set_ylabel("% of calculation marks forecast")
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=8.5)
ax.set_title("Back-test: forecast 2022, 2023, 2024 and 2025 using only earlier papers (average)", loc="left",
             fontsize=11.5, fontweight="bold", pad=26)
fig.savefig(os.path.join(FIG, "fig6_backtest.png")); plt.close(fig)

# Fig 7 - every past calculation problem's size vs the new slot sizes
fig, ax = plt.subplots(figsize=(9.5, 6))
ylab = []
for i, f in enumerate(fam_order[::-1]):
    d = prob[prob.family == f]
    jit = (np.random.default_rng(i).random(len(d)) - .5) * 0.25
    c = cols[f[:2]]
    ax.scatter(d.calc_marks, i + jit, s=46, c=c, edgecolor=SURF, linewidth=1.5, zorder=3,
               marker="o")
    ylab.append(FAMILY_LABEL[f])
for m, lab in [(3, "3 marks\nQ2.5, Q2.6"), (5, "5 marks\nQ1.11, Q1.12,\nQ2.7, Q2.8"), (10, "10 marks\nQ3 A, Q3 B")]:
    ax.axvline(m, color=INK2, lw=1, ls=(0, (3, 3)), zorder=1)
    ax.text(m + 0.15, len(fam_order) - 0.35, lab, ha="left", va="bottom", fontsize=8, color=INK2)
for i, f in enumerate(fam_order[::-1]):
    if (prob.family == f).sum() == 0:
        ax.text(0.3, i, "never examined", va="center", fontsize=8, color=INK2, style="italic")
ax.set_yticks(range(len(ylab)), ylab, fontsize=8.5); ax.tick_params(length=0)
ax.set_xlabel("Marks the whole problem was worth (scaled to a 60-mark paper)", labelpad=6)
ax.set_ylim(-0.6, len(fam_order) + 1.1)
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_xlim(0, 21)
handles = [plt.Line2D([], [], marker="o", ls="", color=c, markersize=7, label=BLOCK_NAME[b]) for b, c in cols.items()]
ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9)
ax.set_title("How big each type of problem has been vs the new slot sizes (dashed)", loc="left",
             fontsize=12, fontweight="bold", pad=26)
fig.savefig(os.path.join(FIG, "fig7_problem_sizes.png")); plt.close(fig)

# ---------------------------------------------------------------- console summary
pd.set_option("display.width", 220, "display.max_columns", 20, "display.max_colwidth", 60)
print("\n=== Topic recurrence (part level) ===")
print(rec[["label", "hits", "papers", "p_appear", "p_lo", "p_hi", "teaching_examples"]].round(2).to_string(index=False))
print("\n=== Family recurrence (problem level) ===")
print(frec[["label", "hits", "papers", "p_appear", "p_lo", "p_hi", "teaching", "sizes"]].round(2).to_string(index=False))
print("\n=== Slot probabilities ===")
for s in SLOTS:
    d = sc[sc.slot == s["slot"]].sort_values("prob", ascending=False).head(4)
    print(f'{s["slot"]:14s}', " | ".join(f'{r.family} {r.prob:.0%}' for _, r in d.iterrows()))
print("\n=== Most likely paper ===")
print(mlp.to_string(index=False))
print("\n=== Regularities ===")
print(reg.to_string(index=False))
print("\n=== Back-test ===")
print((bt.groupby(["target", "k"])[["captured", "random_baseline"]].mean() * 100).round(0).unstack())
print(bt[bt.k == 1][["target", "block", "top", "captured"]].to_string(index=False))
print("\n=== Mark twins summary ===")
print(twin_summary.to_string(index=False))
summary = {f"backtest_top{k}_mean": float(bt[bt.k == k].captured.mean()) for k in (1, 2, 3)} | \
          {f"baseline_top{k}_mean": float(bt[bt.k == k].random_baseline.mean()) for k in (1, 2, 3)}
json.dump(summary, open(os.path.join(RES, "summary.json"), "w"), indent=2)
print(summary)
