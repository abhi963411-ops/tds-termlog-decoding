# Instance: FG-FD0EC5EFF0  (Meridian Logistics night shift)
# Solver: Google OR-Tools CP-SAT.  Run: pip install ortools && python model.py
import json
from ortools.sat.python import cp_model

LINES = ["M1", "M2", "M3", "M4", "M5", "M6"]
# cost on M1..M6, then cleared lines (brief Section B, not the stale data block)
JOBS = {
    "J1":  ([9, 9, 10, 8, 1, 7],    "M2 M5"),
    "J2":  ([12, 9, 9, 12, 10, 1],  "M2 M4 M6"),
    "J3":  ([10, 10, 2, 8, 8, 9],   "M1 M3"),
    "J4":  ([7, 1, 10, 9, 13, 11],  "M1 M2 M3"),
    "J5":  ([11, 9, 11, 13, 8, 1],  "M1 M4 M6"),   # Section G waives the F bar on M6
    "J6":  ([9, 12, 8, 9, 2, 1],    "M1 M5 M6"),
    "J7":  ([3, 10, 11, 7, 8, 11],  "M1 M3"),
    "J8":  ([7, 8, 8, 7, 13, 1],    "M4 M6"),
    "J9":  ([10, 10, 8, 7, 2, 12],  "M2 M5 M6"),
    "J10": ([2, 13, 8, 13, 10, 13], "M1 M2 M3 M4"),
    "J11": ([11, 11, 7, 3, 12, 12], "M2 M3 M4"),
    "J12": ([8, 7, 1, 10, 7, 10],   "M2 M3 M5 M6"),
    "J13": ([12, 3, 12, 12, 13, 7], "M1 M2 M3 M4"),
    "J14": ([12, 8, 7, 1, 10, 8],   "M3 M4"),
    "J15": ([8, 12, 1, 11, 7, 13],  "M2 M3 M4 M6"),
    "J16": ([7, 7, 10, 13, 8, 1],   "M1 M2 M5 M6"),
    "J17": ([12, 2, 8, 13, 10, 10], "M2 M5 M6"),
    "J18": ([7, 13, 9, 1, 12, 12],  "M1 M4"),
}
SEPARATE = [("J17", "J18"), ("J13", "J14"), ("J11", "J17"), ("J13", "J18"), ("J11", "J16")]
# (a, b): a must be on a strictly lower tier number than b
BEFORE = [("J15", "J16"), ("J11", "J5"), ("J13", "J5"), ("J11", "J1")]

m = cp_model.CpModel()
x = {(j, l): m.NewBoolVar(f"{j}_{l}") for j in JOBS for l in LINES}
for j, (_, cleared) in JOBS.items():
    m.AddExactlyOne(x[j, l] for l in LINES)
    for l in LINES:
        if l not in cleared.split():
            m.Add(x[j, l] == 0)
for l in LINES:
    m.Add(sum(x[j, l] for j in JOBS) <= 4)          # Section A
m.Add(sum(x[j, "M1"] for j in JOBS) == 2)           # Section E2
for a, b in SEPARATE:                               # Section C
    for l in LINES:
        m.AddBoolOr([x[a, l].Not(), x[b, l].Not()])
tier = {j: sum((i + 1) * x[j, l] for i, l in enumerate(LINES)) for j in JOBS}
for a, b in BEFORE:                                 # Section D
    m.Add(tier[a] + 1 <= tier[b])
cost = sum(JOBS[j][0][i] * x[j, l] for j in JOBS for i, l in enumerate(LINES))
m.Minimize(cost)

s = cp_model.CpSolver()
status = s.Solve(m)
assert status == cp_model.OPTIMAL, s.StatusName(status)
a = {j: next(l for l in LINES if s.Value(x[j, l])) for j in JOBS}
print(json.dumps({"assignment": a, "objective": int(s.ObjectiveValue())}))
