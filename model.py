
# GA8 Question 4 - Formaliser's Gauntlet
# Instance: FG-638AD517EE

from z3 import *
import json

jobs = [f"J{i}" for i in range(1, 19)]
machines = ["M1", "M2", "M3", "M4", "M5", "M6"]

cost = [
    [13,8,10,1,7,9],
    [13,8,2,8,13,12],
    [11,2,10,8,1,13],
    [11,10,3,12,11,12],
    [12,9,13,7,1,11],
    [13,8,8,8,1,9],
    [10,10,12,10,1,7],
    [2,10,13,12,8,10],
    [10,10,9,13,12,3],
    [7,9,2,7,7,13],
    [1,8,9,9,10,7],
    [13,1,8,8,12,7],
    [11,7,12,8,1,12],
    [9,12,9,2,7,13],
    [7,2,11,13,13,8],
    [7,12,11,1,13,11],
    [9,9,13,9,13,1],
    [1,11,13,9,8,12]
]

# Corrected eligibility according to the prose brief
eligibility = {
    "J1": [1,2,4,6],
    "J2": [3,5],
    "J3": [2,4,5],
    "J4": [3,4],
    "J5": [4,5],
    "J6": [2,4,5],
    "J7": [2,3,5],
    "J8": [1,6],
    "J9": [2,5,6],
    "J10": [2,3,4],
    "J11": [1,4],
    "J12": [2,3,5,6],
    "J13": [4,5],
    "J14": [2,3,4,5],
    "J15": [2,3,5],
    "J16": [4,5],
    "J17": [1,4,5,6],
    "J18": [1,4,5,6]
}

solver = Optimize()

# One integer variable for each job
x = {j: Int(j) for j in jobs}

# Section B: each job gets one eligible line
for j in jobs:
    solver.add(
        Or([x[j] == m for m in eligibility[j]])
    )

# Section A: maximum four jobs per line
for m in range(1, 7):
    solver.add(
        Sum([If(x[j] == m, 1, 0)
             for j in jobs]) <= 4
    )

# Section E2: exactly three jobs on M1
solver.add(
    Sum([If(x[j] == 1, 1, 0)
         for j in jobs]) == 3
)

# Section C: job separations
conflicts = [
    ("J1", "J11"),
    ("J4", "J9"),
    ("J15", "J5"),
    ("J10", "J3"),
    ("J14", "J9")
]

for a, b in conflicts:
    solver.add(x[a] != x[b])

# Section D: strict tier precedence
precedence = [
    ("J8", "J10"),
    ("J18", "J2"),
    ("J12", "J10"),
    ("J18", "J5")
]

for a, b in precedence:
    solver.add(x[a] < x[b])

# Section E is guidance, not a hard constraint.
# Section G waives the restriction on J7 using M5.

# Calculate total running cost
total = Sum([
    If(x[j] == m, cost[i][m-1], 0)
    for i, j in enumerate(jobs)
    for m in range(1, 7)
])

# Minimize total running cost
solver.minimize(total)

status = solver.check()

if status == sat:

    model = solver.model()

    assignment = {
        j: "M" + str(model[x[j]].as_long())
        for j in jobs
    }

    objective = model.eval(total).as_long()

    # Independently verify the allocation
    values = {
        j: int(assignment[j][1:])
        for j in jobs
    }

    assert len(assignment) == 18

    for j in jobs:
        assert values[j] in eligibility[j]

    for m in range(1, 7):
        assert list(values.values()).count(m) <= 4

    assert list(values.values()).count(1) == 3

    for a, b in conflicts:
        assert values[a] != values[b]

    for a, b in precedence:
        assert values[a] < values[b]

    verified_cost = sum(
        cost[i][values[j]-1]
        for i, j in enumerate(jobs)
    )

    assert verified_cost == objective
    assert objective <= 28

    print("SUCCESS: All constraints verified")
    print("Minimum cost:", objective)

    answer = {
        "assignment": assignment,
        "objective": objective,
        "model_url": "REPLACE_WITH_RAW_GITHUB_URL"
    }

    print(json.dumps(answer, indent=2))

else:
    print("Solver status:", status)
