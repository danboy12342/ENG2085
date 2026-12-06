"""
ENG2085 Fluid Mechanics 2 - exam question dataset.

Every question part from every past paper we have, plus every worked example
from the lecture slides, class examples, tutorials and revision sheets,
coded with the same taxonomy so they can be analysed together.

Run:  python build_dataset.py   ->  writes exam_parts.csv and teaching_examples.csv
"""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Taxonomy
#   block : B1 (Block 1: properties, mass, momentum, dimensional analysis)
#           ST (fluid statics)     BE (flow characteristics + Bernoulli)
#   topic : fine-grained topic code (see TOPICS)
#   kind  : concept (define/explain/MCQ theory), calc (numerical),
#           derive (symbolic expression), lab (lab/experiment explanation)
# ---------------------------------------------------------------------------
TOPICS = {
    # Block 1
    "B1_concepts":      ("B1", "Fluid-property & definition concepts"),
    "B1_dimnumbers":    ("B1", "Dimensionless numbers (Re, Eu, Kn...) concepts"),
    "B1_dims":          ("B1", "Dimensions / homogeneity"),
    "B1_viscosity":     ("B1", "Viscosity / shear-stress calculation"),
    "B1_continuity":    ("B1", "Conservation of mass (CV)"),
    "B1_momentum":      ("B1", "Linear momentum CV force"),
    "B1_buckingham":    ("B1", "Buckingham Pi"),
    "B1_similitude":    ("B1", "Similitude / model scaling"),
    # Statics
    "ST_concepts":      ("ST", "Statics concepts (Pascal, depth, CoP, gauge/abs)"),
    "ST_pressure_depth":("ST", "Pressure vs depth / atmosphere"),
    "ST_manometer":     ("ST", "Manometer / multi-fluid pressure"),
    "ST_gate_force":    ("ST", "Gate: resultant force and/or CoP"),
    "ST_gate_moment":   ("ST", "Gate: moment about hinge / opening condition"),
    # Bernoulli
    "BE_flowchar":      ("BE", "Flow characteristics concepts (steady, inviscid, Re)"),
    "BE_continuity":    ("BE", "Continuity (velocities / flow rate)"),
    "BE_bern_pressure": ("BE", "Bernoulli: pressure / head at a point"),
    "BE_bern_flow":     ("BE", "Bernoulli: flow rate / height in pipe-tank system"),
    "BE_bern_manometer":("BE", "Bernoulli + manometer / Venturi"),
    "BE_siphon_loss":   ("BE", "Siphon / friction head loss"),
    "BE_cavitation":    ("BE", "Cavitation / vapour pressure"),
    "BE_flange":        ("BE", "Nozzle flange force (momentum + Bernoulli)"),
    "BE_pitot_lab":     ("BE", "Pitot-static / C-D duct lab"),
}

# paper, year, session, total, question, part, topic, kind, marks, fmt, scenario
# fmt: written | mcq (choose answer) | mcq_calc (calculate then choose)
EXAM = [
 # ---------------- Dec 2020 (online, 60 marks) ----------------
 ("2020 Dec", 2020, "main", 60, "Q1", "a",    "B1_buckingham", "calc", 10, "written", "centrifugal pump power"),
 ("2020 Dec", 2020, "main", 60, "Q1", "b",    "B1_similitude", "calc", 10, "written", "pump model -> gasoline pump"),
 ("2020 Dec", 2020, "main", 60, "Q2", "a.i",  "ST_manometer",  "calc", 4,  "written", "rocket tank mercury manometer"),
 ("2020 Dec", 2020, "main", 60, "Q2", "a.ii", "ST_manometer",  "concept", 3, "written", "will mercury flow into tank"),
 ("2020 Dec", 2020, "main", 60, "Q2", "b.i",  "ST_gate_force", "calc", 3,  "written", "butterfly valve under 9g"),
 ("2020 Dec", 2020, "main", 60, "Q2", "b.ii", "ST_gate_moment","calc", 3,  "written", "torque to keep valve shut"),
 ("2020 Dec", 2020, "main", 60, "Q2", "b.iii","ST_concepts",   "concept", 3, "written", "effect of atmospheric pressure"),
 ("2020 Dec", 2020, "main", 60, "Q2", "c",    "ST_concepts",   "concept", 4, "written", "absolute = gauge in space"),
 ("2020 Dec", 2020, "main", 60, "Q3", "a.i",  "BE_continuity", "calc", 2,  "written", "blood flow total Q"),
 ("2020 Dec", 2020, "main", 60, "Q3", "a.ii", "BE_continuity", "calc", 3,  "written", "aorta velocity"),
 ("2020 Dec", 2020, "main", 60, "Q3", "a.iii","BE_continuity", "calc", 3,  "written", "carotid area"),
 ("2020 Dec", 2020, "main", 60, "Q3", "b.i",  "BE_bern_pressure","calc", 6, "written", "heart pressure via Bernoulli"),
 ("2020 Dec", 2020, "main", 60, "Q3", "b.ii", "BE_flowchar",   "concept", 6, "written", "is blood an ideal fluid"),
 # ---------------- Dec 2022 ----------------
 ("2022 Dec", 2022, "main", 60, "Q1", "a.i",  "B1_buckingham", "calc", 2, "written", "wave period: variables & dims"),
 ("2022 Dec", 2022, "main", 60, "Q1", "a.ii", "B1_buckingham", "calc", 2, "written", "wave period: Pi form"),
 ("2022 Dec", 2022, "main", 60, "Q1", "a.iii","B1_buckingham", "calc", 2, "written", "wave period: neglect Y"),
 ("2022 Dec", 2022, "main", 60, "Q1", "b.i",  "B1_buckingham", "calc", 2, "written", "beam vibration: variables & dims"),
 ("2022 Dec", 2022, "main", 60, "Q1", "b.ii", "B1_buckingham", "calc", 2, "written", "beam vibration: Pi form"),
 ("2022 Dec", 2022, "main", 60, "Q1", "b.iii","B1_buckingham", "calc", 2, "written", "beam vibration: EI product"),
 ("2022 Dec", 2022, "main", 60, "Q1", "c.i",  "B1_continuity", "calc", 2, "written", "reducing bend V2"),
 ("2022 Dec", 2022, "main", 60, "Q1", "c.ii", "B1_momentum",   "calc", 3, "written", "reducing bend Fy"),
 ("2022 Dec", 2022, "main", 60, "Q1", "c.iii","B1_momentum",   "calc", 3, "written", "reducing bend Fx"),
 ("2022 Dec", 2022, "main", 60, "Q2", "a.i",  "ST_manometer",  "calc", 4, "written", "piston + U-tube pressure"),
 ("2022 Dec", 2022, "main", 60, "Q2", "a.ii", "ST_manometer",  "calc", 4, "written", "force on piston"),
 ("2022 Dec", 2022, "main", 60, "Q2", "b.i",  "ST_gate_moment","concept", 2, "written", "gate FBD"),
 ("2022 Dec", 2022, "main", 60, "Q2", "b.ii", "ST_gate_force", "calc", 3, "written", "glycerine force + CoP"),
 ("2022 Dec", 2022, "main", 60, "Q2", "b.iii","ST_gate_force", "derive", 3, "written", "water force + CoP in h"),
 ("2022 Dec", 2022, "main", 60, "Q2", "b.iv", "ST_gate_moment","calc", 4, "written", "h for zero force at B"),
 ("2022 Dec", 2022, "main", 60, "Q3", "a.i",  "BE_pitot_lab",  "lab", 2, "written", "Pitot-static velocity"),
 ("2022 Dec", 2022, "main", 60, "Q3", "a.ii", "BE_pitot_lab",  "lab", 2, "written", "total vs static at inlet/throat"),
 ("2022 Dec", 2022, "main", 60, "Q3", "b.i",  "BE_siphon_loss","derive", 2, "written", "siphon V2 expression"),
 ("2022 Dec", 2022, "main", 60, "Q3", "b.ii", "BE_siphon_loss","calc", 3, "written", "siphon flow rate"),
 ("2022 Dec", 2022, "main", 60, "Q3", "b.iii","BE_siphon_loss","calc", 5, "written", "siphon with friction"),
 ("2022 Dec", 2022, "main", 60, "Q3", "c.i",  "BE_bern_pressure","calc", 3, "written", "fire hose inlet pressure"),
 ("2022 Dec", 2022, "main", 60, "Q3", "c.ii", "BE_flange",     "calc", 3, "written", "fire hose flange bolt force"),
 # ---------------- Dec 2023 ----------------
 ("2023 Dec", 2023, "main", 60, "Q1", "a",    "B1_concepts",   "concept", 2, "written", "intensive vs extensive"),
 ("2023 Dec", 2023, "main", 60, "Q1", "b.i",  "B1_momentum",   "derive", 4, "written", "T-junction CV sketch"),
 ("2023 Dec", 2023, "main", 60, "Q1", "b.ii", "B1_continuity", "calc", 4, "written", "T-junction V2, V3"),
 ("2023 Dec", 2023, "main", 60, "Q1", "b.iii","B1_momentum",   "calc", 10, "written", "T-junction Fx, Fy"),
 ("2023 Dec", 2023, "main", 60, "Q2", "a",    "ST_manometer",  "calc", 8, "written", "seabed shell manometer -> patm"),
 ("2023 Dec", 2023, "main", 60, "Q2", "b.i",  "ST_gate_force", "derive", 2, "written", "CoP in terms of h"),
 ("2023 Dec", 2023, "main", 60, "Q2", "b.ii", "ST_gate_force", "derive", 2, "written", "force in terms of h"),
 ("2023 Dec", 2023, "main", 60, "Q2", "b.iii","ST_gate_moment","calc", 4, "written", "h to open (bottom hinge)"),
 ("2023 Dec", 2023, "main", 60, "Q2", "b.iv", "ST_gate_moment","calc", 4, "written", "h to open (top hinge)"),
 ("2023 Dec", 2023, "main", 60, "Q3", "a",    "BE_cavitation", "calc", 6, "written", "tank height for throat cavitation"),
 ("2023 Dec", 2023, "main", 60, "Q3", "b.i",  "BE_continuity", "calc", 2, "written", "velocity ratio"),
 ("2023 Dec", 2023, "main", 60, "Q3", "b.ii", "BE_bern_manometer","calc", 4, "written", "pressure difference from manometers"),
 ("2023 Dec", 2023, "main", 60, "Q3", "b.iii","BE_bern_manometer","calc", 4, "written", "flow rate"),
 ("2023 Dec", 2023, "main", 60, "Q3", "c.i",  "BE_pitot_lab",  "lab", 2, "written", "Pitot-static velocity"),
 ("2023 Dec", 2023, "main", 60, "Q3", "c.ii", "BE_pitot_lab",  "lab", 2, "written", "velocity coefficient max"),
 # ---------------- Dec 2024 ----------------
 ("2024 Dec", 2024, "main", 60, "Q1", "a",    "B1_concepts",   "concept", 1, "written", "compressible vs incompressible"),
 ("2024 Dec", 2024, "main", 60, "Q1", "b.i",  "B1_concepts",   "concept", 2, "written", "Newtonian + examples"),
 ("2024 Dec", 2024, "main", 60, "Q1", "b.ii", "B1_concepts",   "concept", 2, "written", "non-Newtonian + examples"),
 ("2024 Dec", 2024, "main", 60, "Q1", "c.i",  "B1_dimnumbers", "concept", 2, "written", "Re definition"),
 ("2024 Dec", 2024, "main", 60, "Q1", "c.ii", "B1_dimnumbers", "concept", 2, "written", "Re laminar/turbulent"),
 ("2024 Dec", 2024, "main", 60, "Q1", "c.iii","B1_dimnumbers", "concept", 1, "written", "Re when V doubles"),
 ("2024 Dec", 2024, "main", 60, "Q1", "d",    "B1_buckingham", "concept", 2, "written", "repeating vs non-repeating"),
 ("2024 Dec", 2024, "main", 60, "Q1", "e",    "B1_buckingham", "calc", 8, "written", "propeller thrust Pi groups"),
 ("2024 Dec", 2024, "main", 60, "Q2", "a.i",  "ST_manometer",  "derive", 5, "written", "differential manometer expression"),
 ("2024 Dec", 2024, "main", 60, "Q2", "a.ii", "ST_manometer",  "calc", 3, "written", "pressure drop number"),
 ("2024 Dec", 2024, "main", 60, "Q2", "a.iii","ST_manometer",  "concept", 2, "written", "effect of taller manometer"),
 ("2024 Dec", 2024, "main", 60, "Q2", "b.i",  "ST_gate_force", "calc", 3, "written", "CoP on hinged gate"),
 ("2024 Dec", 2024, "main", 60, "Q2", "b.ii", "ST_gate_force", "calc", 3, "written", "force on gate"),
 ("2024 Dec", 2024, "main", 60, "Q2", "b.iii","ST_gate_moment","calc", 4, "written", "force at bottom to keep closed"),
 ("2024 Dec", 2024, "main", 60, "Q3", "a",    "BE_flowchar",   "concept", 4, "written", "inviscid / ideal fluid, velocity profile"),
 ("2024 Dec", 2024, "main", 60, "Q3", "b.i",  "BE_pitot_lab",  "lab", 2, "written", "Pitot-static velocity"),
 ("2024 Dec", 2024, "main", 60, "Q3", "b.ii", "BE_pitot_lab",  "lab", 2, "written", "stagnation point"),
 ("2024 Dec", 2024, "main", 60, "Q3", "b.iii","BE_pitot_lab",  "lab", 2, "written", "duct flow & lowest static p"),
 ("2024 Dec", 2024, "main", 60, "Q3", "c.i",  "BE_bern_flow",  "calc", 3, "written", "pressurised tank: rise height"),
 ("2024 Dec", 2024, "main", 60, "Q3", "c.ii", "BE_bern_flow",  "calc", 4, "written", "flow rate"),
 ("2024 Dec", 2024, "main", 60, "Q3", "c.iii","BE_bern_pressure","calc", 3, "written", "static pressure in horizontal pipe"),
 # ---------------- 2024 resit (Q1 only available) ----------------
 ("2024 Resit", 2024, "resit", 60, "Q1", "a",  "B1_concepts",  "concept", 3, "written", "states of matter"),
 ("2024 Resit", 2024, "resit", 60, "Q1", "b",  "B1_concepts",  "concept", 3, "written", "viscid vs inviscid"),
 ("2024 Resit", 2024, "resit", 60, "Q1", "c.i","B1_dimnumbers","concept", 2, "written", "Euler number definition"),
 ("2024 Resit", 2024, "resit", 60, "Q1", "c.ii","B1_dimnumbers","concept", 2, "written", "Euler number significance"),
 ("2024 Resit", 2024, "resit", 60, "Q1", "d",  "B1_momentum",  "calc", 10, "written", "tap reaction forces x, z (with weight)"),
 # ---------------- Dec 2025 (two questions; MCQ format introduced) ----------------
 ("2025 Dec", 2025, "main", 60, "Q1", "1.1", "B1_concepts",   "concept", 2, "mcq", "no-slip condition"),
 ("2025 Dec", 2025, "main", 60, "Q1", "1.2", "B1_concepts",   "concept", 2, "mcq", "Newtonian fluid"),
 ("2025 Dec", 2025, "main", 60, "Q1", "1.3", "B1_dimnumbers", "concept", 2, "mcq", "Knudsen number"),
 ("2025 Dec", 2025, "main", 60, "Q1", "1.4", "B1_continuity", "concept", 2, "mcq", "continuity for steady CV"),
 ("2025 Dec", 2025, "main", 60, "Q1", "1.5", "B1_concepts",   "concept", 2, "mcq", "specific gravity"),
 ("2025 Dec", 2025, "main", 60, "Q1", "1.6A","B1_continuity", "calc", 2, "written", "tap V2"),
 ("2025 Dec", 2025, "main", 60, "Q1", "1.6B","B1_momentum",   "calc", 8, "written", "tap flange forces (abs inlet p)"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.1", "ST_concepts",   "concept", 2, "mcq", "Pascal's law"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.2", "ST_concepts",   "concept", 2, "mcq", "false statement: pressure distribution"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.3", "ST_concepts",   "concept", 2, "mcq", "CoP below centroid"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.4", "BE_flowchar",   "concept", 2, "mcq", "flow descriptor: 2D non-uniform unsteady"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.5", "BE_flowchar",   "concept", 2, "mcq", "Re = 1e5 conclusion"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.6", "BE_flowchar",   "concept", 2, "mcq", "false statement: inviscid flow"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.7", "ST_manometer",  "calc", 4, "mcq_calc", "pressure at A: oil/water/air"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.8", "ST_gate_force", "calc", 4, "mcq_calc", "force on vertical gate"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.9.i",  "BE_continuity",   "calc", 4, "written", "nozzle V1, V2"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.9.ii", "BE_bern_pressure","calc", 6, "written", "gauge + abs p1 with assumptions"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.9.iii","BE_flange",       "calc", 5, "written", "nozzle flange force"),
 ("2025 Dec", 2025, "main", 60, "Q2", "2.9.iv", "BE_bern_manometer","calc", 5, "written", "manometer -> jet velocity"),
 # ---------------- 2026 Mock (30 marks, half-scale of the Dec 2026 structure) ----------------
 ("2026 Mock", 2026, "mock", 30, "Q1", "1.1", "B1_concepts",   "concept", 1, "mcq", "specific weight"),
 ("2026 Mock", 2026, "mock", 30, "Q1", "1.2", "B1_concepts",   "concept", 1, "mcq", "no-slip condition"),
 ("2026 Mock", 2026, "mock", 30, "Q1", "1.3", "B1_concepts",   "concept", 1, "mcq", "uniform flow definition"),
 ("2026 Mock", 2026, "mock", 30, "Q1", "1.4", "B1_continuity", "concept", 1, "mcq", "continuity A1V1 = A2V2"),
 ("2026 Mock", 2026, "mock", 30, "Q1", "1.5", "B1_dimnumbers", "concept", 1, "mcq", "Reynolds number ratio"),
 ("2026 Mock", 2026, "mock", 30, "Q1", "1.6", "B1_momentum",   "calc", 5, "mcq_calc", "45 deg elbow, weight, resultant force"),
 ("2026 Mock", 2026, "mock", 30, "Q2", "2.1", "ST_concepts",   "concept", 1, "mcq", "false statement: pressure distribution (=2025 Q2.2)"),
 ("2026 Mock", 2026, "mock", 30, "Q2", "2.2", "BE_flowchar",   "concept", 1, "mcq", "false statement: inviscid flow (=2025 Q2.6)"),
 ("2026 Mock", 2026, "mock", 30, "Q2", "2.3", "ST_gate_force", "calc", 3, "mcq_calc", "vertical gate CoP + force per metre"),
 ("2026 Mock", 2026, "mock", 30, "Q2", "B",   "ST_gate_force", "calc", 5, "written", "hinged gate: depth h for CoP 0.8 m above bottom"),
 ("2026 Mock", 2026, "mock", 30, "Q3", "i",   "BE_continuity", "calc", 2, "written", "nozzle V1, V2 (=2025 Q2.9)"),
 ("2026 Mock", 2026, "mock", 30, "Q3", "ii",  "BE_bern_pressure","calc", 4, "written", "gauge p1 with assumptions (=2025 Q2.9)"),
 ("2026 Mock", 2026, "mock", 30, "Q3", "iii", "BE_flange",     "calc", 4, "written", "nozzle flange force (=2025 Q2.9)"),
 # ---------------- Older exam questions reproduced in Dr Febrianto's slides (80-mark papers) ----------------
 ("2017 (slides)", 2017, "slides", 80, "Q3", "c", "ST_gate_moment", "calc", 10, "written", "gate held by cable, hinged A"),
 ("2017 (slides)", 2017, "slides", 80, "Q4", "c", "BE_bern_flow",   "calc", 6,  "written", "vertical variable-area pipe, gauges"),
 ("2018 (slides)", 2018, "slides", 80, "Q3", "a", "ST_pressure_depth","calc", 3, "written", "ear pop, 46 m lift"),
 ("2018 (slides)", 2018, "slides", 80, "Q3", "b", "ST_manometer",   "calc", 6,  "written", "two pipes, SG 2.6 gauge fluid"),
 ("2018 (slides)", 2018, "slides", 80, "Q4", "c", "BE_bern_flow",   "calc", 8,  "written", "max Q before tube A overflows"),
 ("2019 (slides)", 2019, "slides", 80, "Q4", "b", "BE_bern_flow",   "calc", 7,  "written", "flow rate from large tank"),
 ("2019 (slides)", 2019, "slides", 80, "Q4", "c", "BE_bern_manometer","calc", 8, "written", "variable pipe manometer H"),
]

# Teaching examples: source, item, topic, note
TEACH = [
 # Block 1 lecture slides
 ("Lecture B1-2 Fluid properties", "spillway formula", "B1_dims", "dimensional homogeneity"),
 ("Lecture B1-3 CV analysis 1", "reducing bend", "B1_continuity", "linear profile, find V3"),
 ("Lecture B1-4 CV analysis 2", "elbow (0.5 m3/s, 23 kg)", "B1_momentum", "velocities + flange force with weight"),
 # Block 1 class examples
 ("B1 class examples", "Ex 1 three-port device", "B1_momentum", "Rx, Ry, neglect gravity"),
 ("B1 class examples", "Ex 2 pipe dp/length Part 1", "B1_buckingham", "rho, V, d repeating"),
 ("B1 class examples", "Ex 2 pipe dp/length Part 2", "B1_similitude", "1/4-scale model"),
 ("B1 class examples", "Ex 3 car drag Part a", "B1_buckingham", "V, A, rho repeating"),
 ("B1 class examples", "Ex 3 car drag Part b-c", "B1_similitude", "model speed, prototype drag"),
 ("B1 class example 1", "dam spillway", "B1_dims", "dimensional homogeneity"),
 ("B1 class example 2", "reducing bend", "B1_continuity", "non-uniform inlet profile"),
 ("B1 class example 3", "elbow", "B1_momentum", "with weight of elbow + water"),
 # Block 1 tutorials
 ("Tutorial 1", "P1 dimensions of groups", "B1_dims", ""),
 ("Tutorial 1", "P2 which group is dimensionless", "B1_dims", ""),
 ("Tutorial 1", "P3 stenosis constants", "B1_dims", ""),
 ("Tutorial 1", "P4 two fluid layers shear ratio", "B1_viscosity", ""),
 ("Tutorial 2", "P1 jet engine fuel flow", "B1_continuity", ""),
 ("Tutorial 2", "P2 syringe", "B1_continuity", ""),
 ("Tutorial 2", "P3 conical flask", "B1_continuity", ""),
 ("Tutorial 3", "P1 tank on cart", "B1_momentum", ""),
 ("Tutorial 3", "P2 reducer", "B1_momentum", ""),
 ("Tutorial 3", "P3 180 deg elbow", "B1_momentum", ""),
 ("Tutorial 3", "P4 horizontal tee", "B1_momentum", ""),
 ("Tutorial 4", "P1 belt Q", "B1_buckingham", ""),
 ("Tutorial 4", "P2 airship drag", "B1_similitude", ""),
 ("Tutorial 4", "P3 flow over plate", "B1_similitude", ""),
 # Revision worked examples (Block 1 & 2)
 ("Revision worked examples", "1 elbow + nozzle", "B1_momentum", ""),
 ("Revision worked examples", "2 converging elbow 135 deg", "B1_momentum", ""),
 ("Revision worked examples", "3 pump pressure rise", "B1_buckingham", ""),
 ("Revision worked examples", "4 elastic wire", "B1_buckingham", ""),
 ("Revision worked examples", "5 oscillating pipe flow", "B1_similitude", ""),
 ("Revision worked examples", "6 two pipes manometer", "ST_manometer", "same figure as 2018 Q3b"),
 ("Revision worked examples", "7 containers A, B", "ST_manometer", "oil / mercury / water"),
 ("Revision worked examples", "8 circular gate moment", "ST_gate_moment", ""),
 ("Revision worked examples", "9 seabed hatch", "ST_gate_moment", ""),
 ("Revision worked examples", "10 tank + nozzle + mercury manometer", "BE_bern_manometer", ""),
 ("Revision worked examples", "11 Venturi meter", "BE_bern_manometer", ""),
 ("Revision worked examples", "12 garden hose siphon", "BE_siphon_loss", ""),
 # Block 2 lecture slides
 ("Lecture B2-2 Pressure distribution", "Ex 1 lift ear pop (Exam 2018)", "ST_pressure_depth", ""),
 ("Lecture B2-2 Pressure distribution", "Ex 2 Kilimanjaro", "ST_pressure_depth", ""),
 ("Lecture B2-3 Manometry", "pressure head", "ST_pressure_depth", ""),
 ("Lecture B2-3 Manometry", "Exam 2018 Q3b two pipes", "ST_manometer", ""),
 ("Lecture B2-3 Manometry", "Ex 2 slanted pipe mercury", "ST_manometer", ""),
 ("Lecture B2-4 Flat surface", "Ex 1 swimming pool", "ST_gate_force", ""),
 ("Lecture B2-4 Flat surface", "Exam 2017 Q3c force", "ST_gate_force", ""),
 ("Lecture B2-5 Submerged bodies", "Exam 2017 Q3c cable", "ST_gate_moment", ""),
 ("Lecture B2-5 Submerged bodies", "Ex 1 triangular panel", "ST_gate_force", "force + CoP"),
 ("Lecture B2-6 Flow characteristics", "Exam 2023 hinged gate", "ST_gate_moment", "incl. 1.5 atm recompute"),
 ("Lecture B2-6 Flow characteristics", "steady/unsteady classification", "BE_flowchar", ""),
 ("Lecture B2-7 Bernoulli 1", "Ex 1 contraction manometer", "BE_bern_manometer", ""),
 ("Lecture B2-7 Bernoulli 1", "Exam 2017 Q4c vertical pipe", "BE_bern_flow", ""),
 ("Lecture B2-8 Bernoulli 2", "Ex 1 ramp channel", "BE_bern_flow", ""),
 ("Lecture B2-8 Bernoulli 2", "Exam 2018 Q4c open tube A", "BE_bern_flow", ""),
 ("Lecture B2-9 Applications", "Pitot-static probe", "BE_pitot_lab", ""),
 ("Lecture B2-9 Applications", "Ex 1 impinging jets", "BE_bern_flow", "stagnation point"),
 ("Lecture B2-9 Applications", "Exam 2019 Q4b tank", "BE_bern_flow", ""),
 ("Lecture B2-9 Applications", "Exam 2019 Q4c manometer H", "BE_bern_manometer", ""),
 # Block 2 tutorials
 ("Tutorial 5", "P1 Meriam blue manometer", "ST_manometer", ""),
 ("Tutorial 5", "P2 door force + moment", "ST_gate_moment", ""),
 ("Tutorial 5", "P3 pressurised door", "ST_gate_moment", ""),
 ("Tutorial 5", "P4 variable specific weight", "ST_gate_force", ""),
 ("Tutorial 6", "P1 contraction manometer", "BE_bern_manometer", ""),
 ("Tutorial 6", "P2 contraction manometer", "BE_bern_manometer", ""),
 ("Tutorial 6", "P3 nozzle Q and height", "BE_bern_flow", ""),
 ("Tutorial 6", "P4 pipe flow rate", "BE_bern_flow", ""),
 ("Tutorial 6", "P5 tanks hA", "BE_bern_flow", ""),
 ("Tutorial 6", "P6 suction device", "BE_bern_pressure", ""),
]

def main():
    with open(os.path.join(HERE, "exam_parts.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["paper","year","session","paper_total","question","part","topic","block",
                    "topic_label","kind","marks","marks_per60","format","scenario"])
        for (paper,yr,ses,tot,q,part,topic,kind,m,fmt,sc) in EXAM:
            blk, lab = TOPICS[topic]
            w.writerow([paper,yr,ses,tot,q,part,topic,blk,lab,kind,m,round(m*60/tot,2),fmt,sc])
    with open(os.path.join(HERE, "teaching_examples.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source","item","topic","block","topic_label","note"])
        for (src,item,topic,note) in TEACH:
            blk, lab = TOPICS[topic]
            w.writerow([src,item,topic,blk,lab,note])
    print(len(EXAM), "exam parts;", len(TEACH), "teaching examples")

if __name__ == "__main__":
    main()
