# Architecture & Deep Dive

Technical documentation of the project's 4-phase pipeline, data structures, and optimization models.

---

## 🏗️ Overall Architecture

```
Input: Data2026.xlsx (demand, supply, BOM, costs)
  ↓
Phase 1: Data Validation & KPI Computation
  └─ phase1_kpi_enhanced.py
     ├─ Validates data integrity
     ├─ Computes haversine distances (km parcourus)
     └─ Allocates costs to customer-product pairs
  ↓
Phase 2: Digital Twin Methodology (Decomposition)
  └─ phase2_subproblems.py
     ├─ Solves downstream LP (PTF→Customer transport + production)
     ├─ Solves upstream LP (Supplier→PTF purchase + transport)
     ├─ Solves global LP (joint optimization)
     └─ Demonstrates coupling benefit (€67K, 5.1%)
  ↓
Phase 3: Scenario Modeling (LP/MIP Solver)
  └─ scenario_modeling.py ⭐ (CORE)
     ├─ Solves S1 (baseline, forced flows)
     ├─ Solves S2 (global MIP, open/close platforms)
     ├─ Solves S3, S4, S5 (variations)
     ├─ Solves S6 (break point sensitivity)
     └─ Outputs: all_scenarios.json
  ↓
Phase 4: Reporting & Visualization
  └─ phase4_report.py
     ├─ Generates 6 charts (matplotlib)
     ├─ Generates 7 maps (folium)
     ├─ Produces business case narrative
     └─ Exports final recommendation
  ↓
Deliverables: Charts + Maps + Business Case + Presentation Slides
```

---

## 📊 Data Flow & Dependencies

```
scenario_modeling.py (core module)
  ├─ Exports: build_and_solve(scenario_name, **kwargs)
  ├─ Used by: phase1_kpi_enhanced.py (KPI calculation)
  ├─ Used by: phase2_subproblems.py (subproblem solvers)
  └─ Imported by: phase4_report.py (reads all_scenarios.json output)

Data2026.xlsx
  ├─ Read by: scenario_modeling.py (lines 150-200)
  ├─ Structure: 8 sheets (demand, supply, BOM, transport, etc.)
  └─ Output: all_scenarios.json

all_scenarios.json (intermediate)
  └─ Read by: phase4_report.py
     ├─ Generates: charts/
     ├─ Generates: maps/
     └─ Generates: business_case_summary.txt
```

---

## 🔴 Phase 1: Data Validation & Enhanced KPIs

### Purpose
- Validate data integrity before optimization
- Compute distance-based KPIs (km parcourus) that solvers don't output
- Allocate costs to business dimensions (customer × product)

### Primary Script: `phase1_kpi_enhanced.py`

#### Key Functions

**`solve_with_flows(scenario_name, **kwargs)`**
```python
def solve_with_flows(scenario_name, **kwargs):
    """
    Calls scenario_modeling.build_and_solve() and extracts decision variables.
    
    Returns:
        dict with keys:
        - 'z_flows': supplier→platform quantities
        - 'y_flows': platform→customer quantities
        - 'distances': haversine distances for each route
        - 'volumes': shipment volumes
    """
```

**Haversine Distance Calculation**
```
Distance = 2 × R × arcsin(√[sin²(Δlat/2) + cos(lat1)×cos(lat2)×sin²(Δlon/2)])
R = 6371 km (Earth radius)
```

GPS coordinates hardcoded at line ~417 in `phase4_report.py`:
```python
sites_gps = {
    "F1": (52.40638, 16.92517),     # Poznan
    "F2": (43.29648, 5.36978),      # Marseille
    "PTF 1": (45.76404, 4.83566),   # Lyon
    "PTF 2": (49.86936, 2.20922),   # Amiens
    "PTF 3": (50.85000, 4.35000),   # Bruxelles
    "PTF 4": (41.38506, 2.17340),   # Barcelone
    "C1": (...), ..., "C15": (...)  # Customers
}
```

#### Outputs

**`kpi_km_parcourus.csv`**
| route_type | from_node | to_node | distance_km | volume_units | total_km |
|-----------|-----------|---------|------------|------------|---------|
| upstream | F1 | PTF 3 | 1,024 | 2,640 | 2,700,673 |
| downstream | PTF 1 | C5 | 310 | 100 | 31,000 |

**`kpi_cost_to_serve.csv`**
| customer | product | production_cost | upstream_transport | downstream_transport | total_cost |
|----------|---------|-----------------|-------------------|-------------------|-----------|
| C1 | P1 | 8 | 160 | 310 | 478 |
| C1 | P2 | 8 | 160 | 310 | 478 |

**`kpi_enhanced_report.txt`**
```
==== D4B 2026: Enhanced KPI Analysis ====

Total km (S1 baseline):    4,872,357 km
Total km (S2 optimized):   4,462,478 km
Improvement:               8.4% (410k km saved)

Most expensive customer-product pairs (S1):
  C4 / P1: €546/unit (100 units = €54.6k)
  C2 / P1: €542/unit (150 units = €81.3k)
  ...
```

### Key Results

| Metric | S1 Baseline | S2 Optimized | Delta |
|--------|-------------|--------------|-------|
| Upstream km | 3,248,933 | 2,701,524 | -16.8% |
| Downstream km | 1,623,424 | 1,760,954 | +8.5% |
| **Total km** | **4,872,357** | **4,462,478** | **-8.4%** |

**Insight:** S2 reduces overall logistics intensity despite slight downstream increase, because F1 consolidation to PTF3 (geographically optimal) dominates.

---

## 🟠 Phase 2: Digital Twin & Decomposition Analysis

### Purpose
Demonstrate pedagogical value of **joint optimization** vs. **sequential decomposition**.

### Primary Script: `phase2_subproblems.py`

#### Three LP Formulations

**1. Downstream LP** (`solve_downstream()`)
```python
def solve_downstream():
    """
    Decision Variables:
      y_{ptf,c} = units from platform ptf to customer c (each product)
    
    Objective:
      Minimize: transport_downstream + production_costs
    
    Constraints:
      - Demand satisfaction for each customer
      - Platform capacity bounds
      - Non-negativity
    
    Note: Treats PTF raw material requirements as EXOGENOUS
          (doesn't optimize where materials come from)
    """
```

**Result:** €626,794 (transport downstream + production)

---

**2. Upstream LP** (`solve_upstream(ptf_raw_required)`)
```python
def solve_upstream(ptf_raw_required):
    """
    Takes fixed input: ptf_raw_required from downstream solution
    
    Decision Variables:
      z_{f,ptf} = units from supplier f to platform ptf
    
    Objective:
      Minimize: supply_purchase + transport_upstream
    
    Constraints:
      - Supplier capacity bounds
      - PTF material balance equations
      - Non-negativity
    
    Note: Forced to satisfy arbitrary downstream requirements
          (can't optimize demand routing to leverage cheap suppliers)
    """
```

**Result:** €701,237 (supply purchase + transport upstream)

---

**3. Global LP** (`solve_global()`)
```python
def solve_global():
    """
    Combines BOTH subproblems with shared decision variables
    
    Decision Variables:
      z_{f,ptf} = supplier→platform flows
      y_{ptf,c} = platform→customer flows
      w_{ptf,p} = platform production
    
    Objective:
      Minimize: supply_purchase + transport_up + production + transport_down
    
    Constraints:
      - Full network balance equations
      - Supplier capacity, demand satisfaction, platform capacity
      - Non-negativity
    
    Note: Can simultaneously optimize both upstream sourcing AND downstream routing
    """
```

**Result:** €1,260,729 (all costs combined)

#### The Coupling Benefit

```
Sequential (Downstream → Upstream):  €626,794 + €701,237 = €1,328,031
Global (Joint Optimization):         €1,260,729
───────────────────────────────────────────────────
Coupling Benefit:                     €67,302 (5.1%)
```

**Why the gap?**
- Downstream LP routes all demand through available platforms without considering upstream costs
- This forces Upstream LP to satisfy arbitrary material requirements at expensive suppliers (F2)
- Global LP rebalances platform utilization: F1 (cheap) consolidates to PTF3 (geographically close), freeing PTF1/PTF2 from expensive F2 materials

#### Output: `phase2_subproblems.json`

```json
{
  "downstream_lp": {
    "name": "Downstream Transport + Production",
    "solver_status": "Optimal",
    "objective_value": 626794.0,
    "cost_breakdown": {
      "transport_downstream": 534280,
      "production": 92514
    }
  },
  "global_lp": {
    "name": "Global Joint Optimization",
    "solver_status": "Optimal",
    "objective_value": 1260729.0,
    "cost_breakdown": {
      "supply_purchase": 41779,
      "transport_upstream": 535703,
      "production": 20315,
      "transport_downstream": 662932
    },
    "key_insight": "Coupling saves €67,302 (5.1%) vs sequential approach"
  }
}
```

---

## 🟡 Phase 3: Scenario Modeling (LP/MIP Solver)

### Purpose
Solve 6 distinct optimization scenarios using a maintainable **SCENARIOS dict** architecture.

### Primary Script: `scenario_modeling.py`

#### Data Dictionaries (Lines 18–120)

**Baseline Forced Flows**
```python
baseline_sup_ptf = {
    "F1": ["PTF 3"],
    "F2": ["PTF 1", "PTF 2", "PTF 4"]
}

baseline_ptf_cust = {
    "PTF 1": ["C5", "C10", "C11", "C12", "C13"],
    "PTF 2": ["C1", "C2", "C3", "C4", "C6", "C15"],
    "PTF 3": ["C7", "C8"],
    "PTF 4": ["C9", "C14"],
}
```

**Bill of Materials (BOM)**
```python
products_bom = {
    "P1": {"A": 2, "B": 1},  # P1 needs 2×material A, 1×material B
    "P2": {"A": 1, "B": 2},
    "P3": {"A": 1, "B": 1},
    "P4": {"A": 2, "B": 2},
}
```

**Demand (6,112 total units)**
```python
demand = {
    "C1": {"P1": 100, "P2": 150, "P3": 100, "P4": 150},
    "C2": {"P1": 150, "P2": 100, "P3": 150, "P4": 100},
    # ... C3–C15 similarly structured
}
```

**Supplier Costs & Capacity**
```python
supplier_costs = {
    ("F1", "A"): 6,      # €/unit
    ("F1", "B"): 7,
    ("F2", "A"): 10,
    ("F2", "B"): 12,
}

supplier_capacity = {
    ("F1", "A"): 2000,   # units
    ("F1", "B"): 1800,
    ("F2", "A"): 1900,
    ("F2", "B"): 3000,
}
```

**Transport Costs (Supplier → Platform)**
```
        PTF1    PTF2    PTF3    PTF4
F1      149.11  138.19  114.92  215.02  (€/unit)
F2      97.30   269.50  295.05  118.30

Key cheapest routes:
  F1→PTF3: €114.92 (geographically optimal: Poland→Belgium)
  F2→PTF1: €97.30  (regional: Marseille→Lyon)
```

#### SCENARIOS Dict Architecture

**Example: S1 (Baseline)**
```python
{
    "id": "S1",
    "number": 1,
    "name": "Baseline (Forced Current Flows)",
    "description": "Forces supplier-platform and platform-customer mappings to current state",
    "constraints": [
        "Forced supplier-platform assignments: F1→PTF3, F2→PTF1+PTF2+PTF4",
        "Forced platform-customer assignments per baseline mapping",
        "All 4 platforms open"
    ],
    "params": {
        "scenario_name": "S1 - Baseline (Forced Current Flows)",
        "force_supplier_platform": baseline_sup_ptf,
        "force_platform_customer": baseline_ptf_cust,
        "relax_platform_open": False
    }
}
```

**Example: S2 (Global MIP Optimum)**
```python
{
    "id": "S2",
    "number": 2,
    "name": "Global MIP Optimum",
    "description": "Binary variables for platform open/close; optimal flow routing",
    "constraints": [
        "Platform open/close decisions: y_{ptf} ∈ {0,1}",
        "Flow only if platform open",
        "No forced mappings; pure optimization"
    ],
    "params": {
        "scenario_name": "S2 - Global MIP Optimum",
        "force_supplier_platform": None,
        "force_platform_customer": None,
        "relax_platform_open": True,
        "use_mip": True
    }
}
```

#### Main Loop (Lines ~160–180)

```python
results = {}
for scenario_def in SCENARIOS:
    result = build_and_solve(
        **scenario_def["params"],
        data=data,
        products=products
    )
    results[scenario_def["id"].lower()] = result
    
    # Store in all_scenarios.json
```

**Benefits of Dict Architecture:**
- ✅ **DRY:** Single loop replaces 5 separate hardcoded calls
- ✅ **Self-documenting:** Constraints explicit in data structure
- ✅ **Extensible:** Add scenario = add dict to list
- ✅ **Maintainable:** Changes apply uniformly

#### Core Solver: `build_and_solve()` (Lines ~125–280)

```python
def build_and_solve(
    scenario_name,
    force_supplier_platform=None,
    force_platform_customer=None,
    relax_platform_open=False,
    use_mip=False,
    data=None,
    products=None
):
    """
    Builds and solves LP/MIP model for given scenario.
    
    Returns:
        {
            "scenario": scenario_name,
            "status": "Optimal",
            "objective_value": 1234567.89,
            "z_flows": {...},      # Supplier→Platform
            "y_flows": {...},      # Platform→Customer
            "x_production": {...}, # Platform production
            "active_platforms": [...]
        }
    """
    
    # 1. Create PuLP model
    prob = LpProblem(scenario_name, LpMinimize)
    
    # 2. Define decision variables
    z = LpVariable.dicts("z", ...)     # Supplier→Platform
    y = LpVariable.dicts("y", ...)     # Platform→Customer
    x = LpVariable.dicts("x", ...)     # Production
    y_ptf = LpVariable.dicts("y_ptf", ...) if use_mip else None
    
    # 3. Objective function
    objective = (
        lpSum([supplier_costs[...] * z[...] for ...]) +  # Supply cost
        lpSum([transport_costs_up[...] * z[...] for ...]) + # Upstream transport
        lpSum([production_costs[...] * x[...] for ...]) +    # Production
        lpSum([transport_costs_down[...] * y[...] for ...])  # Downstream transport
    )
    prob += objective
    
    # 4. Constraints
    # Supplier capacity
    for supplier, material in supplier_capacity:
        prob += lpSum([z[(supplier, ptf, material)] for ptf in platforms]) <= capacity[supplier, material]
    
    # Demand satisfaction
    for customer, product in demand:
        prob += lpSum([y[(ptf, customer, product)] for ptf in platforms]) == demand[customer, product]
    
    # Platform capacity
    for ptf in platforms:
        prob += lpSum([x[(ptf, product)] for product in products]) <= capacity[ptf]
    
    # Material balance
    for ptf, material in ...:
        consumption = lpSum([BOM[product][material] * x[(ptf, product)] for product in products])
        supply = lpSum([z[(supplier, ptf, material)] for supplier in suppliers])
        prob += supply >= consumption
    
    # Forced flows (if scenario requires)
    if force_supplier_platform:
        for supplier, forced_ptfs in force_supplier_platform.items():
            for ptf in all_platforms:
                if ptf not in forced_ptfs:
                    prob += z[(supplier, ptf, material)] == 0  # Ban flow
    
    # Platform open/close binary (if MIP)
    if use_mip:
        for ptf in platforms:
            prob += z[(supplier, ptf, material)] <= M * y_ptf[ptf]  # Big-M constraint
    
    # 5. Solve
    prob.solve()
    
    # 6. Extract results
    return extract_solution(prob)
```

#### Scenario Overview

| # | ID | Name | Type | Key Variable | Cost |
|---|----|----|------|------------|------|
| 1 | S1 | Baseline | LP + forced | Flows | €1,811,047 |
| 2 | S2 | Global Optimum ⭐ | MIP | Binary y_ptf | €1,260,729 |
| 3 | S3 | Network Design | LP | Flows (4 fixed PTF) | €1,260,729 |
| 4 | S4 | Green Field | LP | Flows (no capacity) | €1,259,168 |
| 5 | S5 | Brussels Closed | LP + force | Flows (PTF3=0) | €1,411,257 |
| 6 | S6 | Break Point | MIP sweep | F1 price × factor | varies |

#### Fixed Costs Treatment

**CRITICAL: Variable costs only (as of April 2026)**

```python
# Line ~211
fixed_cost_total = 0  # Removed platform opening costs
# BEFORE (deprecated):
# fixed_cost_total = sum([opening_costs[ptf] for ptf in active_ptfs])
```

**Impact:**
- Both S1 and S2 benefit equally from cost reduction
- Relative savings unchanged: 30.4%
- Focus on operational re-optimization (routing/sourcing), not capital decisions

#### Output: `all_scenarios.json`

```json
{
  "s1": {
    "scenario": "S1 - Baseline (Forced Current Flows)",
    "solver_status": "Optimal",
    "objective_value": 1811047.0,
    "cost_breakdown": {
      "supply_purchase": 56268.0,
      "transport_upstream": 1007252.0,
      "production": 24979.0,
      "transport_downstream": 722548.0
    },
    "active_platforms": ["PTF 1", "PTF 2", "PTF 3", "PTF 4"],
    "z_flows": {"F1_PTF 3_A": 1400, ...},
    "y_flows": {"PTF 1_C1_P1": 100, ...},
    "x_production": {"PTF 1_P1": 500, ...}
  },
  "s2": {
    "scenario": "S2 - Global MIP Optimum",
    "solver_status": "Optimal",
    "objective_value": 1260729.0,
    ...
  }
}
```

---

## 🟢 Phase 4: Reporting & Visualization

### Purpose
Transform raw optimization results into business-ready charts, maps, and narrative.

### Primary Script: `phase4_report.py`

#### Chart Generation

**Chart 1: Cost by Scenario**
```python
# Bar chart: S1–S6 total costs
# Highlights S2 as minimum
import matplotlib.pyplot as plt
costs = [s1_cost, s2_cost, s3_cost, ...]
scenarios = ["S1", "S2", "S3", ...]
plt.bar(scenarios, costs)
plt.ylabel("Total Cost (€)")
plt.savefig("outputs/charts/cost_by_scenario.png")
```

**Chart 2: Cost Breakdown (Stacked)**
```python
# Stacked bar: supply_purchase, transport_up, production, transport_down
# Shows contribution of each cost component
components = ["Supply", "Transport Up", "Production", "Transport Down"]
s1_breakdown = [56k, 1007k, 24k, 722k]
s2_breakdown = [41k, 535k, 20k, 662k]
# Create stacked bar chart
```

**Chart 3: Savings Waterfall**
```python
# Waterfall from S1 (€1.81M) to S2 (€1.26M)
# Shows: supply savings, upstream transport savings, etc.
# Total savings: €550K
```

**Chart 4: Demand Heatmap**
```python
# 15×4 matrix: customers × products
# Color intensity = demand volume
# Identifies high-demand customer-product pairs
```

**Chart 5: Platform Volume Utilization**
```python
# Side-by-side: S1 vs S2 utilization of PTF1–4
# Shows how reoptimization shifts material through platforms
```

**Chart 6: Break Point Analysis**
```python
# Line chart: F1 price multiplier (1.0x–10.0x) vs total cost
# Horizontal line at S1 cost
# Shows topology stability (no platform switches)
```

#### Map Generation (Folium)

**Network Global Map**
```python
# All 19 sites (2 suppliers, 4 platforms, 15 customers)
# Markers with pop-ups showing coordinates
# Color-coded by type: suppliers (red), platforms (blue), customers (green)

import folium
m = folium.Map(center=[47, 10], zoom_start=4)
for site, (lat, lon) in sites_gps.items():
    folium.CircleMarker(
        location=(lat, lon),
        popup=f"{site}: ({lat:.3f}, {lon:.3f})",
        radius=5,
        color=color_by_type(site)
    ).add_to(m)
m.save("outputs/maps/network_global.html")
```

**Per-Scenario Flow Maps** (S1–S6)
```python
# Overlays flow arrows on network
# Arrow width = flow volume
# Arrow color = cost per unit
# Arrows show: supplier→platform→customer paths

# For S2 (optimized):
# Thick arrow: F1→PTF3 (cheap consolidation)
# Thinner arrows: F2→PTF1/2/4 (expensive, but must satisfy demand)
```

#### Business Case Narrative: `business_case_summary.txt`

**10 Sections:**

1. **Executive Summary** (€550K/year, 30.4% reduction, ROI 1.4 months)
2. **Financial Performance** (payback timeline, 5-year NPV, IRR)
3. **Cost Breakdown Analysis** (transport upstream dominates savings)
4. **Scenario Comparison Table** (S1–S6 side-by-side)
5. **Sensitivity Analysis** (break point, price stability)
6. **Recommended Network Configuration** (S2 details, flow volumes)
7. **Implementation Roadmap** (8-month phased plan)
8. **Risk Assessment** (PTF3 capacity constraints, F1 price shock)
9. **Stakeholder Impact** (suppliers, platforms, customers)
10. **Conclusion** (99.6% of savings from routing, not closures)

#### Final Recommendation: `final_recommendation.json`

```json
{
  "recommended_scenario": "S2",
  "rationale": "Maximizes cost savings while maintaining operational flexibility",
  "key_metrics": {
    "total_cost": 1260729,
    "savings_vs_baseline": 550318,
    "savings_percentage": 30.4,
    "payback_months": 1.4,
    "npv_5_year": 2100000
  },
  "implementation_phases": [
    {
      "phase": 1,
      "duration": "2 months",
      "activities": "Renegotiate supplier contracts with F1, secure additional capacity"
    },
    {
      "phase": 2,
      "duration": "3 months",
      "activities": "Deploy new routing logic in TMS, train warehouse staff"
    },
    ...
  ],
  "risks": [
    {
      "risk": "PTF3 (Brussels) capacity shortage",
      "impact": "high",
      "mitigation": "Expand PTF3 capacity +20% or implement demand smoothing"
    }
  ]
}
```

---

## 🔧 Module Dependencies & Import Graph

```
scenario_modeling.py ← Core solver module
├── PuLP (external)
├── pandas (external)
├── openpyxl (external)
│
├─→ Used by: phase1_kpi_enhanced.py
│   └─ Imports: build_and_solve() function
│   └─ Calls: solve_with_flows("S1"), solve_with_flows("S2")
│
├─→ Used by: phase2_subproblems.py
│   └─ Imports: product definitions, supplier info
│   └─ Defines: 3 independent LP solvers (downstream, upstream, global)
│
└─→ Used by: phase4_report.py
    └─ Reads: all_scenarios.json (output from scenario_modeling.py)
    └─ Generates: charts, maps, business case
```

**Safe Import Pattern:**
```python
# In phase1_kpi_enhanced.py:
from scenario_modeling import build_and_solve, products_bom, suppliers

# In phase2_subproblems.py:
import json
from scenario_modeling import build_and_solve

# In phase4_report.py:
import json
# Reads outputs/results/all_scenarios.json (never imports scenario_modeling)
```

---

## 📐 Optimization Variable Naming Conventions

**Decision Variables in PuLP:**

| Variable | Meaning | Bounds | Example |
|----------|---------|--------|---------|
| `z_{f,ptf,m}` | Raw material m from supplier f to platform ptf | 0 ≤ units | z_F1_PTF3_A |
| `y_{ptf,c,p}` | Product p from platform ptf to customer c | 0 ≤ units | y_PTF1_C1_P1 |
| `x_{ptf,p}` | Production of product p at platform ptf | 0 ≤ units | x_PTF1_P1 |
| `y_ptf_{ptf}` | Binary: platform ptf open (1) or closed (0) | {0, 1} | y_ptf_PTF2 |

**In Code:**
```python
z = LpVariable.dicts("z", [(f, ptf, m) for ...], lowBound=0, cat='Continuous')
y = LpVariable.dicts("y", [(ptf, c, p) for ...], lowBound=0, cat='Continuous')
x = LpVariable.dicts("x", [(ptf, p) for ...], lowBound=0, cat='Continuous')
y_ptf = LpVariable.dicts("y_ptf", platforms, cat='Binary')  # MIP only
```

**Extraction Pattern:**
```python
z_flows = {(f, ptf, m): z[(f, ptf, m)].varValue for f in suppliers ...}
y_flows = {(ptf, c, p): y[(ptf, c, p)].varValue for ptf in platforms ...}
```

---

## 🧪 Testing & Verification Checklist

### Phase 1 Checks
- [ ] Haversine distances match spot-check (e.g., F1→PTF3 ≈ 1,024 km)
- [ ] Total km sums correctly (upstream + downstream = total)
- [ ] S2 < S1 in upstream km (F1 consolidation effect)
- [ ] Cost-to-serve allocates 100% of costs to (customer, product) pairs

### Phase 2 Checks
- [ ] Downstream LP cost < downstream portion of Global LP
- [ ] Upstream LP cost < upstream portion of Global LP
- [ ] Sequential (Down + Up) > Global (joint optimization)
- [ ] Coupling benefit in range 4–6% (€60K–€75K)
- [ ] Cost components sum: supply + up_transport + prod + down_transport = total

### Phase 3 Checks
- [ ] S1 cost = €1,811,047 ± €1,000
- [ ] S2 cost = €1,260,729 ± €1,000
- [ ] S3 cost ≈ S2 cost (both keep 4 platforms open)
- [ ] S4 < S2 (Green Field has no capacity limits)
- [ ] S5 cost > S2 (cost of closing PTF3)
- [ ] S6 topology stable across ×1.0 to ×10.0 F1 multiplier
- [ ] All scenarios have status = "Optimal"

### Phase 4 Checks
- [ ] 6 PNG charts render without errors
- [ ] 7 HTML maps load in browser with proper markers
- [ ] `business_case_summary.txt` references correct costs from JSON
- [ ] Numbers in final_recommendation.json match all_scenarios.json

---

## 🚀 Extension Points for Future Development

### Add a New Scenario

Edit `SCENARIOS` list in `scenario_modeling.py`:
```python
SCENARIOS = [
    # ... existing S1–S5
    {
        "id": "S7",
        "number": 7,
        "name": "My Custom Scenario",
        "description": "Custom description",
        "constraints": [...],
        "params": {
            "scenario_name": "S7 - My Custom Scenario",
            "force_supplier_platform": None,
            "force_platform_customer": None,
            "relax_platform_open": True,
            "use_mip": True
        }
    }
]
```

Run: `python scenario_modeling.py` → all_scenarios.json auto-includes S7

### Add a New KPI

Edit `phase1_kpi_enhanced.py`:
```python
def compute_my_new_kpi(flows, costs):
    """Compute custom KPI from flow data."""
    result = ...
    return result

# In main:
for scenario in ["S1", "S2"]:
    flows = solve_with_flows(scenario)
    my_kpi = compute_my_new_kpi(flows, costs)
    print(f"{scenario}: {my_kpi}")
```

### Change Solver

Edit `build_and_solve()` in `scenario_modeling.py`:
```python
# BEFORE:
prob.solve()  # Default CBC solver

# AFTER (use GLPK):
prob.solve(GLPK_CMD(msg=0))
# Or (use GUROBI, if licensed):
prob.solve(GUROBI_CMD(msg=0))
```

All phases auto-adapt!

### Extend Break Point Analysis (S6)

Edit `scenario_modeling.py` S6 sweep:
```python
# BEFORE:
factors = [1.0, 1.5, 2.0, 3.0, 5.0, 10.0]

# AFTER (finer granularity):
factors = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.5, 10.0, 15.0]
```

Re-run: `python scenario_modeling.py` → S6 includes more data points

---

## 📖 Summary

The D4B 2026 project is a **4-phase supply chain optimization pipeline**:

1. **Phase 1:** Validates data, computes non-standard KPIs (km parcourus, cost-to-serve)
2. **Phase 2:** Demonstrates pedagogical value of joint optimization over decomposition
3. **Phase 3:** Solves 6 scenarios (LP/MIP) using maintainable **SCENARIOS dict** pattern
4. **Phase 4:** Generates business-ready visualizations (charts + maps + narrative)

**Core Insight:** 30.4% cost savings (€550K) come almost entirely from intelligent re-routing, not from platform closures. F1 (Poland) material consolidates to PTF3 (Belgium) due to proximity and cost.

---

**Last Updated:** April 29, 2026
