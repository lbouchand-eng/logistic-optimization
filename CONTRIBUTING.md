# Contributing Guide

Welcome! This guide helps teammates extend and improve the D4B 2026 Logistics Optimization project.

---

## 📖 Before You Start

**Read these in order:**

1. **[README.md](README.md)** — Project overview & canonical results
2. **[QUICKSTART.md](QUICKSTART.md)** — Get code running in 5 minutes
3. **[ARCHITECTURE.md](ARCHITECTURE.md)** — Deep technical dive
4. **This file** — Contribution guidelines

---

## 🎯 Common Contribution Tasks

### Task 1: Add a New Scenario

**Example:** You want to test "Minimize CO2 instead of cost"

#### Step 1: Add to SCENARIOS dict

Edit `scenario_modeling.py` (lines 18–120):

```python
SCENARIOS = [
    # ... existing S1–S6 ...
    {
        "id": "S7",
        "number": 7,
        "name": "CO2 Minimization",
        "description": "Optimize for logistics CO2 emissions instead of cost",
        "constraints": [
            "Minimize: emissions_km (from phase1 kpi_km_parcourus)",
            "All 4 platforms open",
            "Meet all demand"
        ],
        "params": {
            "scenario_name": "S7 - CO2 Minimization",
            "force_supplier_platform": None,
            "force_platform_customer": None,
            "relax_platform_open": False,
            "use_mip": False,
            "minimize_co2": True  # Custom parameter
        }
    }
]
```

#### Step 2: Update `build_and_solve()`

Edit `scenario_modeling.py` (line ~125):

```python
def build_and_solve(
    scenario_name,
    force_supplier_platform=None,
    force_platform_customer=None,
    relax_platform_open=False,
    use_mip=False,
    minimize_co2=False,  # NEW PARAMETER
    data=None,
    products=None
):
    # ... existing code ...
    
    # Modify objective function
    if minimize_co2:
        # Objective: minimize CO2 (from km parcourus)
        # CO2 = km * emission_factor (e.g., 0.1 kg CO2 per km)
        objective = lpSum([
            distance_km[route] * volume[route] * 0.1  # CO2 objective
            for route in all_routes
        ])
    else:
        # Original cost objective
        objective = lpSum([...])  # Existing code
    
    prob += objective
    
    # ... rest of code ...
```

#### Step 3: Test & Verify

```bash
python scenario_modeling.py
# Check console output for "S7 - CO2 Minimization... OPTIMAL ✓"

# Verify results
python -c "import json; s = json.load(open('outputs/results/all_scenarios.json')); print(s['s7'])"
```

#### Step 4: Update visualizations (optional)

Edit `phase4_report.py` to include S7 in charts:

```python
# Line ~450 (in chart generation loop):
scenarios_to_plot = ["s1", "s2", "s3", "s4", "s5", "s6", "s7"]  # ADD S7
```

---

### Task 2: Add a New KPI

**Example:** You want to compute "Platform utilization ratio"

#### Step 1: Create compute function

Edit `phase1_kpi_enhanced.py`:

```python
def compute_platform_utilization(y_flows, platform_capacity):
    """
    Compute platform utilization: used_capacity / max_capacity
    
    Args:
        y_flows: dict of platform→customer flows from solve_with_flows()
        platform_capacity: dict of platform max capacity
    
    Returns:
        dict mapping platform → utilization_ratio
    """
    utilization = {}
    for ptf, capacity in platform_capacity.items():
        total_flow = sum([
            flow for (p, c), flow in y_flows.items() 
            if p == ptf
        ])
        utilization[ptf] = total_flow / capacity if capacity > 0 else 0
    return utilization
```

#### Step 2: Call in main

```python
if __name__ == "__main__":
    # ... existing code ...
    
    for scenario in ["S1", "S2"]:
        flows = solve_with_flows(scenario)
        utilization = compute_platform_utilization(
            flows["y_flows"],
            platform_capacity
        )
        
        print(f"\n{scenario} Platform Utilization:")
        for ptf, ratio in utilization.items():
            print(f"  {ptf}: {ratio:.1%}")
    
    # Save to CSV
    df_util = pd.DataFrame.from_dict(utilization, orient='index')
    df_util.to_csv("outputs/results/platform_utilization.csv")
```

#### Step 3: Run & Verify

```bash
python phase1_kpi_enhanced.py
# Should print utilization ratios for each platform
# Check outputs/results/platform_utilization.csv
```

---

### Task 3: Modify Solver Behavior

**Example:** You want to use GUROBI instead of CBC

#### Step 1: Install solver

```bash
pip install gurobipy
# (Requires license; open-source CBC works too)
```

#### Step 2: Update build_and_solve()

```python
# Line ~280 in scenario_modeling.py, near prob.solve():

# BEFORE:
prob.solve()

# AFTER:
from pulp import GUROBI_CMD
status = prob.solve(GUROBI_CMD(msg=0, timeLimit=300))

# Or keep CBC (default, free):
status = prob.solve()
```

#### Step 3: Test

```bash
python scenario_modeling.py
# Should still produce same results, possibly faster
```

---

### Task 4: Fix a Bug

**Example:** Cost calculation incorrect in S2

#### Step 1: Investigate

```bash
# Run phase 2 to get detailed cost breakdown
python phase2_subproblems.py

# Compare with expected costs from README.md
cat outputs/results/phase2_subproblems.json | grep "objective_value"
# Should show ~€1,260,729 for global LP
```

#### Step 2: Locate & Fix

Edit `scenario_modeling.py`:

```python
# Find the bug (e.g., in cost calculation)
# Example: Missing transport cost component

# BEFORE (buggy):
objective = lpSum([
    supply_cost +
    production_cost +
    downstream_transport  # ← Missing upstream_transport!
])

# AFTER (fixed):
objective = lpSum([
    supply_cost +
    upstream_transport +    # ← ADDED
    production_cost +
    downstream_transport
])
```

#### Step 3: Test & Verify

```bash
python scenario_modeling.py
python phase2_subproblems.py

# Verify results match canonical costs ±€1,000
cat outputs/results/all_scenarios.json | grep "s2" | grep "objective"
```

#### Step 4: Document

Add comment in code:

```python
# BUG FIX (Date, Author): Was missing upstream_transport in objective
# Ticket: [if applicable]
objective = lpSum([...])
```

---

## ✅ Code Quality Standards

### Style & Formatting

```python
# Good: Clear variable names
upstream_transport_cost = 500
for platform in platforms:
    demand_satisfied[platform] += flow

# Bad: Unclear abbreviations
utc = 500
for p in ps:
    ds[p] += f
```

### Comments

```python
# Good: Explains WHY, not WHAT
# Consolidate F1 material to PTF3 because it's geographically closest
# and has lowest transport cost per unit

# Bad: Restates code
# Add 1 to x
x += 1
```

### Functions

```python
# Good: Single responsibility, well-documented
def compute_haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate great-circle distance between two points.
    Uses haversine formula with Earth radius = 6371 km.
    
    Args:
        lat1, lon1: First point (degrees)
        lat2, lon2: Second point (degrees)
    
    Returns:
        Distance in kilometers
    """
    # ... implementation ...
```

### Testing

Before committing, run all phases:

```bash
python phase1_kpi_enhanced.py   # Should complete without error
python phase2_subproblems.py    # Should show coupling benefit ~€67K
python scenario_modeling.py     # Should solve all 6 scenarios OPTIMAL
python phase4_report.py         # Should generate 6 charts + 7 maps

# Quick sanity checks
grep -o '"objective_value": [0-9]*' outputs/results/all_scenarios.json
# Should show:
#   S1: 1811047
#   S2: 1260729
#   S3: 1260729
#   S4: 1259168
#   S5: 1411257
#   S6: varies
```

---

## 🔄 Workflow for Changes

### 1. Fork & Clone (for external contributors)

```bash
git clone https://github.com/YOUR_USERNAME/logistic-optimization.git
git checkout -b feature/my-feature
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/Scripts/activate  # Windows
pip install -r requirements.txt
```

### 3. Make Changes

- Edit relevant Python files
- Keep changes focused (one feature per branch)
- Test thoroughly

### 4. Test All Phases

```bash
python phase1_kpi_enhanced.py
python phase2_subproblems.py
python scenario_modeling.py
python phase4_report.py
```

### 5. Verify Canonical Results

Check that canonical costs remain:
- S1: €1,811,047 ± €1,000
- S2: €1,260,729 ± €1,000
- S3: €1,260,729 ± €1,000

### 6. Commit with Clear Message

```bash
git add scenario_modeling.py
git commit -m "Add S7 CO2 minimization scenario"

# Good commit messages:
# - "Add new scenario S7: CO2 minimization"
# - "Fix: Platform capacity constraint in S2 solver"
# - "Improve: Refactor build_and_solve for readability"

# Avoid:
# - "Update file" ← Too vague
# - "Bug fix" ← No context
```

### 7. Push & Create Pull Request

```bash
git push origin feature/my-feature
# Then create PR on GitHub with description
```

---

## ⚠️ Important Rules

### ❌ DO NOT

1. **Modify `Data2026.xlsx` without coordination**
   - Changes affect all scenarios
   - Canonical costs will change
   - Notify instructors first

2. **Commit virtual environment**
   - Use `.gitignore` (already set up)
   - Contributors create their own `venv`

3. **Change fixed cost treatment without reason**
   - Currently: variable costs only (professor requirement)
   - This applies to ALL scenarios
   - Ask instructors before changing

4. **Hardcode values**
   - Use dictionaries at top of file
   - Makes scenarios extensible

```python
# Bad:
objective += 1000 * flow

# Good:
transport_cost = 1000  # € per unit
objective += transport_cost * flow
```

### ✅ DO

1. **Keep phases independent**
   - Phase 1 can run without Phase 2
   - Phase 4 reads Phase 3 output (OK)
   - Avoid circular imports

2. **Test before committing**
   - All 4 phases run without error
   - Canonical costs within ±€1,000
   - Charts & maps generate

3. **Document your changes**
   - Add comments for non-obvious logic
   - Update README.md if adding features
   - Update ARCHITECTURE.md for major changes

4. **Preserve backward compatibility**
   - Adding features: OK
   - Removing features: discuss first
   - Changing costs: notify team

---

## 📝 Documentation Updates

### When to Update README.md

- Adding a new scenario (update scenario table)
- Changing canonical costs (update results table)
- Adding new output file (update file structure)

### When to Update ARCHITECTURE.md

- Changing Phase 3 SCENARIOS dict structure
- Adding new decision variables
- Changing objective function components

### When to Update This File

- New common contribution task
- New code quality standard
- New workflow step

---

## 🆘 Getting Help

### Questions?

1. **Read [ARCHITECTURE.md](ARCHITECTURE.md)** — Most questions answered there
2. **Search [README.md](README.md)** — Key numbers and concepts
3. **Check git history** — `git log` shows recent changes
4. **Ask on GitHub** — Create an issue with context

### If Something Breaks

```bash
# Reset to last working state
git status                  # See what changed
git diff filename.py        # View specific changes
git checkout filename.py    # Discard changes
# OR
git reset --hard HEAD       # Discard ALL changes
```

---

## 🎓 Learning Resources

### Understanding the Optimization

- **Linear Programming:** See ARCHITECTURE.md Phase 3
- **Mixed-Integer Programming:** See ARCHITECTURE.md (S2, S6)
- **Haversine Distance:** See ARCHITECTURE.md Phase 1

### Understanding PuLP

```python
# Minimal LP example:
from pulp import *

prob = LpProblem("MyProblem", LpMinimize)
x = LpVariable("x", lowBound=0)
y = LpVariable("y", lowBound=0)

prob += 2*x + 3*y          # Objective
prob += x + y >= 10        # Constraint 1
prob += x <= 5             # Constraint 2

prob.solve()
print(f"x = {x.varValue}, y = {y.varValue}")
print(f"Optimal cost = {value(prob.objective)}")
```

---

## 🏆 Best Practices Checklist

- ✅ Read all documentation before coding
- ✅ Create feature branch for each change
- ✅ Test all 4 phases before committing
- ✅ Verify canonical costs match
- ✅ Write clear commit messages
- ✅ Document changes in code comments
- ✅ Update README/ARCHITECTURE if needed
- ✅ Keep changes focused (one feature per PR)

---

## 📞 Contact

**Course Instructors:**
- Mohamed LONGOU (Supply Chain Team Manager)
- Marie DAVENNE (Optimization Consultant)

**Original Author:**
- L. Bouchand (lbouchand@albertschool.com)

---

**Last Updated:** April 29, 2026  
**Status:** Ready for team contributions! 🚀
