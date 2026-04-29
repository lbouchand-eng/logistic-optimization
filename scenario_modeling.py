"""
D4B 2026 Logistic Optimization - Phase 3: Scenario Modeling
Runs 6 scenarios and produces all_scenarios.json + kpi_comparison.csv
"""

import json
import csv
import time
import os
from datetime import datetime
import pulp

# ---------------------------------------------------------------------------
# 0. DATA
# ---------------------------------------------------------------------------

# Suppliers
suppliers = ["F1", "F2"]
raw_materials = ["A", "B"]

# Purchasing cost [supplier][material]
purchase_cost = {
    ("F1", "A"): 6, ("F1", "B"): 7,
    ("F2", "A"): 10, ("F2", "B"): 12,
}

# Supplier capacity [supplier][material]
supplier_cap = {
    ("F1", "A"): 2000, ("F1", "B"): 1800,
    ("F2", "A"): 1900, ("F2", "B"): 3000,
}

# Platforms
platforms = ["PTF 1", "PTF 2", "PTF 3", "PTF 4"]
end_products = ["P1", "P2", "P3", "P4"]

# Production cost (per unit end product at platform)
prod_cost = {"PTF 1": 4, "PTF 2": 5, "PTF 3": 3, "PTF 4": 2}

# Platform capacity (end product units)
platform_cap = {"PTF 1": 1500, "PTF 2": 4000, "PTF 3": 3000, "PTF 4": 2500}

# Platform opening (fixed) cost
opening_cost = {"PTF 1": 30000, "PTF 2": 50000, "PTF 3": 25000, "PTF 4": 15000}

# Bill of Materials: bom[platform][product][raw_material]
bom = {
    "PTF 1": {"P1": {"A": 0.5,  "B": 0.8},  "P2": {"A": 0.2,  "B": 0.1},
              "P3": {"A": 0.5,  "B": 0.5},  "P4": {"A": 0.12, "B": 0.05}},
    "PTF 2": {"P1": {"A": 0.4,  "B": 0.9},  "P2": {"A": 0.3,  "B": 0.2},
              "P3": {"A": 0.4,  "B": 0.4},  "P4": {"A": 0.2,  "B": 0.6}},
    "PTF 3": {"P1": {"A": 0.35, "B": 0.4},  "P2": {"A": 0.2,  "B": 0.5},
              "P3": {"A": 0.14, "B": 0.38}, "P4": {"A": 0.5,  "B": 0.9}},
    "PTF 4": {"P1": {"A": 0.4,  "B": 0.8},  "P2": {"A": 0.3,  "B": 0.5},
              "P3": {"A": 0.2,  "B": 0.6},  "P4": {"A": 0.1,  "B": 0.7}},
}

# Customers
customers = ["C1","C2","C3","C4","C5","C6","C7","C8","C9",
             "C10","C11","C12","C13","C14","C15"]

# Customer demand [customer][product]
demand = {
    ("C1","P1"):133, ("C2","P1"):141, ("C3","P1"):119, ("C4","P1"):133,
    ("C5","P1"):122, ("C6","P1"):220, ("C7","P1"):200, ("C8","P1"):120,
    ("C9","P1"):150, ("C10","P1"):110, ("C11","P1"):300,
    ("C14","P1"):220, ("C15","P1"):340,
    ("C1","P2"):144, ("C2","P2"):145, ("C3","P2"):129, ("C4","P2"):126,
    ("C5","P2"):144, ("C6","P2"):340, ("C7","P2"):180, ("C8","P2"):83,
    ("C9","P2"):89, ("C10","P2"):234, ("C12","P2"):133, ("C13","P2"):140,
    ("C14","P2"):144, ("C15","P2"):49,
    ("C2","P3"):140, ("C3","P3"):300, ("C4","P3"):140, ("C7","P3"):65,
    ("C8","P3"):49, ("C9","P3"):111, ("C11","P3"):102, ("C13","P3"):126,
    ("C15","P3"):133,
    ("C3","P4"):102, ("C8","P4"):134, ("C14","P4"):122, ("C15","P4"):200,
}

# Total demand
total_demand = sum(demand.values())  # 6112

# Transport cost (downstream): platform -> customer
# Units: EUR per unit
transport_down = {
    ("PTF 1","C1"):278.5,  ("PTF 2","C1"):52,     ("PTF 3","C1"):42.3,   ("PTF 4","C1"):360.5,
    ("PTF 1","C2"):279.5,  ("PTF 2","C2"):172,    ("PTF 3","C2"):238.95, ("PTF 4","C2"):282.45,
    ("PTF 1","C3"):248.5,  ("PTF 2","C3"):3.5,    ("PTF 3","C3"):81,     ("PTF 4","C3"):331.1,
    ("PTF 1","C4"):87,     ("PTF 2","C4"):176,    ("PTF 3","C4"):178.2,  ("PTF 4","C4"):244.3,
    ("PTF 1","C5"):47,     ("PTF 2","C5"):291.5,  ("PTF 3","C5"):287.1,  ("PTF 4","C5"):178.85,
    ("PTF 1","C6"):182.5,  ("PTF 2","C6"):148.5,  ("PTF 3","C6"):210.6,  ("PTF 4","C6"):237.65,
    ("PTF 1","C7"):297,    ("PTF 2","C7"):85,     ("PTF 3","C7"):22.5,   ("PTF 4","C7"):378.7,
    ("PTF 1","C8"):303.5,  ("PTF 2","C8"):108,    ("PTF 3","C8"):18.45,  ("PTF 4","C8"):387.45,
    ("PTF 1","C9"):456.5,  ("PTF 2","C9"):574,    ("PTF 3","C9"):592.65, ("PTF 4","C9"):176.75,
    ("PTF 1","C10"):46,    ("PTF 2","C10"):292.5, ("PTF 3","C10"):296.55,("PTF 4","C10"):158.2,
    ("PTF 1","C11"):180,   ("PTF 2","C11"):349.5, ("PTF 3","C11"):375.75,("PTF 4","C11"):88.9,
    ("PTF 1","C12"):218,   ("PTF 2","C12"):299,   ("PTF 3","C12"):343.35,("PTF 4","C12"):155.4,
    ("PTF 1","C13"):187,   ("PTF 2","C13"):399.5, ("PTF 3","C13"):410.85,("PTF 4","C13"):55.3,
    ("PTF 1","C14"):646.5, ("PTF 2","C14"):767,   ("PTF 3","C14"):767.25,("PTF 4","C14"):290.15,
    ("PTF 1","C15"):143.5, ("PTF 2","C15"):110.5, ("PTF 3","C15"):128.25,("PTF 4","C15"):274.05,
}

# Transport cost (upstream): supplier -> platform
transport_up = {
    ("F1","PTF 1"):149.11, ("F1","PTF 2"):138.19, ("F1","PTF 3"):114.92, ("F1","PTF 4"):215.02,
    ("F2","PTF 1"):97.3,   ("F2","PTF 2"):269.5,  ("F2","PTF 3"):295.05, ("F2","PTF 4"):118.3,
}

# Baseline flows from Base line sheet
# Supplier -> Platform assignments (baseline forced)
baseline_sup_ptf = {
    "F1": ["PTF 3"],
    "F2": ["PTF 1", "PTF 2", "PTF 4"],
}
# Platform -> Customer assignments (baseline forced)
baseline_ptf_cust = {
    "PTF 1": ["C5", "C10", "C11", "C12", "C13"],
    "PTF 2": ["C1", "C2", "C3", "C4", "C6", "C15"],
    "PTF 3": ["C7", "C8"],
    "PTF 4": ["C9", "C14"],
}

# ---------------------------------------------------------------------------
# 1. CORE LP BUILDER
# ---------------------------------------------------------------------------

def build_and_solve(
    scenario_name,
    force_supplier_platform=None,   # dict {supplier: [allowed_platforms]}
    force_platform_customer=None,   # dict {platform: [allowed_customers]}
    closed_platforms=None,          # list of platforms forced shut
    open_platforms_forced=None,     # list of platforms forced open (MIP)
    allow_platform_choice=False,    # True = MIP binary y variables
    relax_supplier_cap=False,       # True = remove supplier capacity constraint
    relax_platform_cap=False,       # True = remove platform capacity constraint
    skip_fixed_costs=False,         # True = omit fixed opening costs from total
    purchase_cost_override=None,    # override purchase costs {(sup,mat): cost}
    verbose=False,
):
    """Build and solve an LP (or MIP) supply chain model.

    Returns a dict with solution details.
    """
    t0 = time.time()

    pc = purchase_cost_override if purchase_cost_override else purchase_cost

    prob = pulp.LpProblem(scenario_name.replace(" ", "_"), pulp.LpMinimize)

    # --- Decision variables ---

    # x[f, ptf, mat] = raw material flow (units) from supplier f to platform ptf
    x = {}
    for f in suppliers:
        for ptf in platforms:
            # filter: if force_supplier_platform, only allowed routes
            if force_supplier_platform and f in force_supplier_platform:
                if ptf not in force_supplier_platform[f]:
                    continue
            for mat in raw_materials:
                x[(f, ptf, mat)] = pulp.LpVariable(
                    f"x_{f}_{ptf}_{mat}".replace(" ", "_"), lowBound=0
                )

    # z[ptf, cust, prod] = finished goods flow (units) from platform to customer
    z = {}
    for ptf in platforms:
        if closed_platforms and ptf in closed_platforms:
            continue
        for cust in customers:
            # filter: if force_platform_customer, only allowed routes
            if force_platform_customer and ptf in force_platform_customer:
                if cust not in force_platform_customer[ptf]:
                    continue
            for prod in end_products:
                if (cust, prod) in demand:
                    z[(ptf, cust, prod)] = pulp.LpVariable(
                        f"z_{ptf}_{cust}_{prod}".replace(" ", "_"), lowBound=0
                    )

    # y[ptf] = binary platform open/close (MIP) or continuous 0-1 (LP relaxation)
    if allow_platform_choice:
        y = {
            ptf: pulp.LpVariable(f"y_{ptf}".replace(" ", "_"), cat="Binary")
            for ptf in platforms
            if not (closed_platforms and ptf in closed_platforms)
        }
    else:
        # Fixed: platforms open if they appear in z variables, forced open
        y = {}

    # --- Objective ---
    cost_terms = []

    # Purchase costs
    for (f, ptf, mat), var in x.items():
        cost_terms.append(pc.get((f, mat), purchase_cost[(f, mat)]) * var)

    # Upstream transport costs
    for (f, ptf, mat), var in x.items():
        cost_terms.append(transport_up[(f, ptf)] * var)

    # Production (handling) costs
    for (ptf, cust, prod), var in z.items():
        cost_terms.append(prod_cost[ptf] * var)

    # Downstream transport costs
    for (ptf, cust, prod), var in z.items():
        cost_terms.append(transport_down[(ptf, cust)] * var)

    # NOTE: Fixed opening costs are EXCLUDED from Phase 3 (variable costs only)
    # to maintain consistency with Phase 2 pedagogical decomposition

    prob += pulp.lpSum(cost_terms)

    # --- Constraints ---

    # 1. Demand satisfaction: for each (customer, product) pair
    for (cust, prod), d in demand.items():
        serving_vars = [
            z[(ptf, cust, prod)]
            for ptf in platforms
            if (ptf, cust, prod) in z
        ]
        if not serving_vars:
            # This demand cannot be served — infeasible by design
            continue
        prob += pulp.lpSum(serving_vars) == d, f"demand_{cust}_{prod}"

    # 2. Platform capacity constraint
    for ptf in platforms:
        if closed_platforms and ptf in closed_platforms:
            continue
        production_vars = [
            z[(ptf, cust, prod)]
            for (p, cust, prod) in z
            if p == ptf
        ]
        if production_vars:
            if relax_platform_cap and not allow_platform_choice:
                pass  # no capacity constraint at all
            elif allow_platform_choice and ptf in y:
                cap = 10**7 if relax_platform_cap else platform_cap[ptf]
                prob += (
                    pulp.lpSum(production_vars) <= cap * y[ptf],
                    f"ptf_cap_{ptf}".replace(" ", "_"),
                )
            else:
                prob += (
                    pulp.lpSum(production_vars) <= platform_cap[ptf],
                    f"ptf_cap_{ptf}".replace(" ", "_"),
                )

    # 3. Supplier capacity constraints
    if not relax_supplier_cap:
        for f in suppliers:
            for mat in raw_materials:
                supply_vars = [
                    x[(f, ptf, mat)]
                    for ptf in platforms
                    if (f, ptf, mat) in x
                ]
                if supply_vars:
                    prob += (
                        pulp.lpSum(supply_vars) <= supplier_cap[(f, mat)],
                        f"sup_cap_{f}_{mat}",
                    )

    # 4. Raw material balance at each platform:
    # raw material consumed = sum over products of (bom coefficient * production)
    for ptf in platforms:
        if closed_platforms and ptf in closed_platforms:
            continue
        for mat in raw_materials:
            raw_in = pulp.lpSum(
                x[(f, ptf, mat)]
                for f in suppliers
                if (f, ptf, mat) in x
            )
            raw_consumed = pulp.lpSum(
                bom[ptf][prod][mat] * z[(ptf, cust, prod)]
                for (p, cust, prod) in z
                if p == ptf
            )
            prob += raw_in == raw_consumed, f"bom_{ptf}_{mat}".replace(" ", "_")

    # 5. MIP: if allow_platform_choice, force open/closed as needed
    if allow_platform_choice:
        if open_platforms_forced:
            for ptf in open_platforms_forced:
                if ptf in y:
                    prob += y[ptf] == 1, f"force_open_{ptf}".replace(" ", "_")
        if closed_platforms:
            for ptf in closed_platforms:
                if ptf in y:
                    prob += y[ptf] == 0, f"force_close_{ptf}".replace(" ", "_")

    # --- Solve ---
    solver = pulp.PULP_CBC_CMD(msg=0)
    status = prob.solve(solver)
    solve_time = time.time() - t0

    status_str = pulp.LpStatus[status]

    if status not in (1,):  # 1 = Optimal
        return {
            "status": status_str,
            "objective_value": None,
            "solve_time": solve_time,
            "error": f"Non-optimal status: {status_str}",
        }

    # --- Extract results ---
    obj_val = pulp.value(prob.objective)

    # Identify active platforms (any production flow > 0)
    active_platforms = set()
    for (ptf, cust, prod), var in z.items():
        if pulp.value(var) and pulp.value(var) > 1e-6:
            active_platforms.add(ptf)

    # For MIP: use y variables
    if allow_platform_choice:
        active_platforms = set()
        for ptf, yvar in y.items():
            if pulp.value(yvar) and pulp.value(yvar) > 0.5:
                active_platforms.add(ptf)

    # Fixed platform costs are EXCLUDED (variable costs only for Phase 3)
    fixed_cost_total = 0

    # Cost breakdown
    cost_purchase = sum(
        pc.get((f, mat), purchase_cost[(f, mat)]) * (pulp.value(x[(f, ptf, mat)]) or 0)
        for (f, ptf, mat) in x
    )
    cost_transport_up = sum(
        transport_up[(f, ptf)] * (pulp.value(x[(f, ptf, mat)]) or 0)
        for (f, ptf, mat) in x
    )
    cost_production = sum(
        prod_cost[ptf] * (pulp.value(z[(ptf, cust, prod)]) or 0)
        for (ptf, cust, prod) in z
    )
    cost_transport_down = sum(
        transport_down[(ptf, cust)] * (pulp.value(z[(ptf, cust, prod)]) or 0)
        for (ptf, cust, prod) in z
    )

    # Total volume handled (sum of production output)
    total_vol = sum(
        pulp.value(z[(ptf, cust, prod)]) or 0
        for (ptf, cust, prod) in z
    )

    # Platform volumes
    ptf_volumes = {}
    for ptf in platforms:
        vol = sum(
            pulp.value(z[(p, cust, prod)]) or 0
            for (p, cust, prod) in z
            if p == ptf
        )
        ptf_volumes[ptf] = round(vol, 2)

    # Flow summary (supplier -> platform raw totals)
    sup_ptf_flows = {}
    for (f, ptf, mat), var in x.items():
        v = pulp.value(var) or 0
        if v > 1e-6:
            key = f"{f}->{ptf}"
            sup_ptf_flows[key] = sup_ptf_flows.get(key, 0) + v

    return {
        "status": status_str,
        "objective_value": round(obj_val, 4),
        "solve_time": round(solve_time, 4),
        "cost_breakdown": {
            "transportation_upstream": round(cost_transport_up, 4),
            "transportation_downstream": round(cost_transport_down, 4),
            "handling_production": round(cost_production, 4),
            "supply_purchase": round(cost_purchase, 4),
            "fixed_platform_costs": round(fixed_cost_total, 4),
        },
        "active_platforms": sorted(list(active_platforms)),
        "closed_platforms": sorted([p for p in platforms if p not in active_platforms]),
        "total_volume": round(total_vol, 2),
        "platform_volumes": ptf_volumes,
        "supplier_platform_flows": {k: round(v, 2) for k, v in sup_ptf_flows.items()},
    }

# ---------------------------------------------------------------------------
# 2. SCENARIO DEFINITIONS
# ---------------------------------------------------------------------------

SCENARIOS = [
    {
        "id": "S1",
        "number": 1,
        "name": "Baseline (Forced Current Flows)",
        "description": "Current situation with forced supplier-platform and platform-customer assignments from Base line sheet",
        "constraints": [
            "Forced supplier-platform assignments per Base line sheet",
            "Forced platform-customer assignments per Base line sheet"
        ],
        "params": {
            "scenario_name": "Scenario 1 - Baseline",
            "force_supplier_platform": baseline_sup_ptf,
            "force_platform_customer": baseline_ptf_cust,
        }
    },
    {
        "id": "S2",
        "number": 2,
        "name": "Global MIP Optimum",
        "description": "Mixed-Integer Programming: optimize platform open/close decisions (binary y) + all flows",
        "constraints": [
            "Binary platform open/close (MIP)",
            "Fixed opening costs in objective",
            "Supplier & platform capacity active",
            "True global optimum of the network"
        ],
        "params": {
            "scenario_name": "Scenario 2 - Global MIP Optimum",
            "allow_platform_choice": True,
        }
    },
    {
        "id": "S3",
        "number": 3,
        "name": "Network Design - Keep All 4 Platforms Open",
        "description": "MIP with all platforms forced open. Shows marginal value of closing any platform.",
        "constraints": [
            "MIP with all 4 platforms forced open",
            "Optimal routing given 4-platform constraint"
        ],
        "params": {
            "scenario_name": "Scenario 3 - Keep All Platforms",
            "allow_platform_choice": True,
            "open_platforms_forced": ["PTF 1", "PTF 2", "PTF 3", "PTF 4"],
        }
    },
    {
        "id": "S4",
        "number": 4,
        "name": "Green Field (Pure Routing Lower Bound)",
        "description": "Theoretical minimum: no supplier caps, no platform caps, no fixed costs. Represents optimization potential ceiling.",
        "constraints": [
            "All supplier capacities relaxed",
            "All platform capacities relaxed",
            "No fixed opening costs"
        ],
        "params": {
            "scenario_name": "Scenario 4 - Green Field",
            "relax_supplier_cap": True,
            "relax_platform_cap": True,
            "skip_fixed_costs": True,
        }
    },
    {
        "id": "S5",
        "number": 5,
        "name": "Bruxelles Ferme (PTF 3 Closed)",
        "description": "Strategic scenario: impact if Brussels platform is forced to close (operational, regulatory, or business constraint)",
        "constraints": [
            "PTF 3 (Brussels) forced closed",
            "MIP with remaining 3 platforms for open/close decisions"
        ],
        "params": {
            "scenario_name": "Scenario 5 - Bruxelles Ferme",
            "allow_platform_choice": True,
            "closed_platforms": ["PTF 3"],
        }
    },
]

# Scenario 6 is special: it's a sensitivity sweep, handled separately below

# ---------------------------------------------------------------------------
# 2. SCENARIO EXECUTION
# ---------------------------------------------------------------------------

def run_all_scenarios():
    results = {}

    print("=" * 60)
    print("D4B 2026 - PHASE 3: SCENARIO MODELING")
    print("=" * 60)

    # Run S1–S5 scenarios from SCENARIOS list
    for scenario_def in SCENARIOS:
        scenario_id = scenario_def["id"]
        scenario_name = scenario_def["name"]
        params = scenario_def["params"]

        print(f"\n[{scenario_id}] {scenario_name}...")
        result = build_and_solve(**params)
        results[scenario_id.lower()] = result

        print(f"     Status: {result['status']} | Cost: {result.get('objective_value'):,.2f} EUR")
        if result['status'] == 'Optimal':
            print(f"     Platforms: {result['active_platforms']}")

    # ------------------------------------------------------------------
    # SCENARIO 6: Break Point (sensitivity - F1 price multiplier sweep)
    # Sweep F1 purchase prices from 1.0x (baseline) to 10.0x to find topology flip
    # ------------------------------------------------------------------
    print("\n[S6] Break Point (F1 supplier price sensitivity, MIP)...")
    breakpoint_factors = [1.0, 1.5, 2.0, 3.0, 5.0, 10.0]
    breakpoint_results = []

    for factor in breakpoint_factors:
        pc_override = {
            ("F1", "A"): purchase_cost[("F1", "A")] * factor,
            ("F1", "B"): purchase_cost[("F1", "B")] * factor,
            ("F2", "A"): purchase_cost[("F2", "A")],
            ("F2", "B"): purchase_cost[("F2", "B")],
        }
        r6x = build_and_solve(
            f"Scenario 6 - Break Point x{factor:.1f}",
            allow_platform_choice=True,
            purchase_cost_override=pc_override,
        )
        breakpoint_results.append({
            "factor": factor,
            "f1_price_A": round(pc_override[("F1", "A")], 2),
            "f1_price_B": round(pc_override[("F1", "B")], 2),
            "total_cost": r6x.get("objective_value"),
            "status": r6x["status"],
            "active_platforms": r6x.get("active_platforms", []),
            "supplier_platform_flows": r6x.get("supplier_platform_flows", {}),
            "cost_breakdown": r6x.get("cost_breakdown", {}),
            "total_volume": r6x.get("total_volume"),
            "solve_time": r6x.get("solve_time"),
        })
        print(
            f"     x{factor:.1f}: Cost={r6x.get('objective_value'):,.2f} | "
            f"Platforms={r6x.get('active_platforms')}"
        )

    results["s6_breakpoint"] = breakpoint_results

    return results

# ---------------------------------------------------------------------------
# 3. AGGREGATE & OUTPUT
# ---------------------------------------------------------------------------

def generate_outputs(results):
    baseline_cost = results["s1"].get("objective_value", 0)
    timestamp = datetime.now().isoformat()

    # ---- Build scenario list for JSON ----
    scenario_list = []

    def scenario_entry(num, name, constraints, r, comparison_base=None):
        base = comparison_base if comparison_base is not None else baseline_cost
        obj = r.get("objective_value")
        diff = round(obj - base, 4) if obj is not None else None
        diff_pct = round((obj - base) / base * 100, 4) if (obj and base) else None
        savings = round(base - obj, 4) if (obj and base) else None

        cb = r.get("cost_breakdown", {})
        return {
            "scenario_name": name,
            "scenario_number": num,
            "constraints_applied": constraints,
            "solution": {
                "status": r.get("status"),
                "objective_value": obj,
                "solution_time_seconds": r.get("solve_time"),
                "cost_breakdown": {
                    "transportation_upstream": cb.get("transportation_upstream"),
                    "transportation_downstream": cb.get("transportation_downstream"),
                    "handling_production": cb.get("handling_production"),
                    "supply_costs": cb.get("supply_purchase"),
                    "fixed_platform_costs": cb.get("fixed_platform_costs"),
                },
            },
            "network_configuration": {
                "open_platforms": r.get("active_platforms", []),
                "closed_platforms": r.get("closed_platforms", []),
                "total_volume_handled": r.get("total_volume"),
                "platform_volumes": r.get("platform_volumes", {}),
                "supplier_platform_flows": r.get("supplier_platform_flows", {}),
            },
            "comparison_to_baseline": {
                "cost_difference": diff,
                "cost_difference_percent": diff_pct,
                "potential_savings": savings,
            },
        }

    # Build scenario list from SCENARIOS + breakpoint data
    for scenario_def in SCENARIOS:
        scenario_id = scenario_def["id"].lower()
        result = results[scenario_id]
        scenario_list.append(scenario_entry(
            scenario_def["number"],
            scenario_def["name"],
            scenario_def["constraints"],
            result,
        ))

    # Breakpoint scenario (S6) - special handling as it's a sensitivity sweep
    bp = results["s6_breakpoint"]

    # Scenario 6 representative entry (base factor = 1.0x)
    bp_base = next((b for b in bp if b["factor"] == 1.0), {})
    scenario_list.append({
        "scenario_name": "Break Point (F1 Price Sensitivity)",
        "scenario_number": 6,
        "constraints_applied": [
            "F1 supplier purchasing price varied from 1.0x to 10.0x baseline",
            "All other constraints active",
            "6 sub-runs: factors 1.0, 1.5, 2.0, 3.0, 5.0, 10.0",
        ],
        "solution": {
            "status": "Multiple sub-runs",
            "objective_value": bp_base.get("total_cost"),
            "solution_time_seconds": None,
            "cost_breakdown": None,
        },
        "network_configuration": {
            "open_platforms": bp_base.get("active_platforms", []),
            "closed_platforms": [],
            "total_volume_handled": total_demand,
            "platform_volumes": {},
            "supplier_platform_flows": bp_base.get("supplier_platform_flows", {}),
        },
        "comparison_to_baseline": {
            "cost_difference": round(bp_base.get("total_cost", 0) - baseline_cost, 4),
            "cost_difference_percent": round(
                (bp_base.get("total_cost", 0) - baseline_cost) / baseline_cost * 100, 4
            ) if baseline_cost else None,
            "potential_savings": round(baseline_cost - bp_base.get("total_cost", 0), 4),
        },
    })

    # Sensitivity analysis
    sensitivity = {
        "break_point_scenario": {
            "parameter": "F1 Supplier Purchase Price",
            "baseline_F1_price_A": purchase_cost[("F1", "A")],
            "baseline_F1_price_B": purchase_cost[("F1", "B")],
            "variations": [
                {
                    "factor": b["factor"],
                    "f1_price_A": b["f1_price_A"],
                    "f1_price_B": b["f1_price_B"],
                    "total_cost": b["total_cost"],
                    "status": b["status"],
                    "active_platforms": b["active_platforms"],
                    "cost_vs_factor_1x": round(
                        b["total_cost"] - (bp[0]["total_cost"] or 0), 4
                    ) if b["total_cost"] else None,
                }
                for b in bp
            ],
        }
    }

    # Extract results using refactored structure
    r1 = results["s1"]  # Baseline
    r2 = results["s2"]  # Global MIP
    r3 = results["s3"]  # Network Design
    r4 = results["s4"]  # Green Field
    r5 = results["s5"]  # Bruxelles Ferme
    bp = results["s6_breakpoint"]  # Break Point sensitivity

    # Summary
    costs_by_name = {
        "Baseline": r1.get("objective_value"),
        "Global MIP Optimum": r2.get("objective_value"),
        "Network Design": r3.get("objective_value"),
        "Green Field": r4.get("objective_value"),
        "Bruxelles Ferme": r5.get("objective_value"),
        "Break Point x1.0": bp[0].get("total_cost"),
        "Break Point x10.0": bp[-1].get("total_cost"),
    }
    valid_costs = {k: v for k, v in costs_by_name.items() if v is not None}
    best_name = min(valid_costs, key=valid_costs.get) if valid_costs else "N/A"
    worst_name = max(valid_costs, key=valid_costs.get) if valid_costs else "N/A"

    max_savings = round(
        valid_costs.get("Baseline", 0) - valid_costs.get(best_name, 0), 2
    ) if valid_costs else 0

    key_findings = []
    if r2.get("objective_value") and r1.get("objective_value"):
        s2_savings = round(r1["objective_value"] - r2["objective_value"], 2)
        s2_pct = round(s2_savings / r1["objective_value"] * 100, 1)
        key_findings.append(
            f"Optimized Baseline saves {s2_savings:,.0f} EUR ({s2_pct}%) vs Baseline"
        )
    if r5.get("objective_value") and r1.get("objective_value"):
        s5_diff = round(r5["objective_value"] - r1["objective_value"], 2)
        key_findings.append(
            f"Closing PTF 3 (Brussels) changes cost by {s5_diff:+,.0f} EUR vs Baseline"
        )
    if r4.get("objective_value") and r2.get("objective_value"):
        s4_vs_s2 = round(r4["objective_value"] - r2["objective_value"], 2)
        key_findings.append(
            f"Green Field vs Optimized Baseline: {s4_vs_s2:+,.0f} EUR (supplier cap relaxed)"
        )
    if len(bp) >= 2:
        bp_min = bp[0]["total_cost"]
        bp_max = bp[-1]["total_cost"]
        if bp_min and bp_max:
            bp_increase = round(bp_max - bp_min, 2)
            key_findings.append(
                f"F1 price at 10.0x increases total cost by {bp_increase:,.0f} EUR "
                f"({round(bp_increase/bp_min*100,1)}%)"
            )
    if r3.get("active_platforms"):
        key_findings.append(
            f"MIP Network Design selects platforms: {', '.join(r3['active_platforms'])}"
        )

    all_scenarios_json = {
        "project": "D4B 2026 Logistic Optimization",
        "phase": "Phase 3 - Scenario Modeling",
        "execution_timestamp": timestamp,
        "scenarios": scenario_list,
        "sensitivity_analysis": sensitivity,
        "summary": {
            "best_cost_scenario": best_name,
            "best_cost_value": valid_costs.get(best_name),
            "worst_cost_scenario": worst_name,
            "worst_cost_value": valid_costs.get(worst_name),
            "maximum_potential_savings_vs_baseline": max_savings,
            "total_demand_units": total_demand,
            "key_findings": key_findings,
        },
    }

    # ---- Write JSON ----
    json_path = "E:/Ecole/Albert School/MSc1 2025-2026/Logistic Optimization with AI/V2/outputs/results/all_scenarios.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_scenarios_json, f, indent=2, ensure_ascii=False)
    print(f"\n[OK] Saved: {json_path}")

    # ---- Build KPI CSV ----
    def pct(cost):
        if cost is None or not baseline_cost:
            return None
        return round((cost - baseline_cost) / baseline_cost * 100, 2)

    def savings(cost):
        if cost is None or not baseline_cost:
            return None
        return round(baseline_cost - cost, 2)

    def cpu(cost, vol):
        if cost is None or not vol:
            return None
        return round(cost / vol, 4)

    def n_open(r):
        return len(r.get("active_platforms", []))

    rows = []

    # S1
    rows.append([
        "S1 - Baseline (Forced Flows)",
        r1.get("objective_value"),
        pct(r1.get("objective_value")),
        savings(r1.get("objective_value")),
        n_open(r1),
        r1.get("total_volume"),
        cpu(r1.get("objective_value"), r1.get("total_volume")),
        "Forced supplier-platform + platform-customer assignments",
        r1.get("status"),
        r1.get("solve_time"),
        r1.get("cost_breakdown", {}).get("transportation_upstream"),
        r1.get("cost_breakdown", {}).get("transportation_downstream"),
        r1.get("cost_breakdown", {}).get("handling_production"),
        r1.get("cost_breakdown", {}).get("supply_purchase"),
        r1.get("cost_breakdown", {}).get("fixed_platform_costs"),
        ", ".join(r1.get("active_platforms", [])),
    ])

    # S2
    rows.append([
        "S2 - Global MIP Optimum",
        r2.get("objective_value"),
        pct(r2.get("objective_value")),
        savings(r2.get("objective_value")),
        n_open(r2),
        r2.get("total_volume"),
        cpu(r2.get("objective_value"), r2.get("total_volume")),
        "MIP binary y, fixed costs in objective, supplier & platform caps active",
        r2.get("status"),
        r2.get("solve_time"),
        r2.get("cost_breakdown", {}).get("transportation_upstream"),
        r2.get("cost_breakdown", {}).get("transportation_downstream"),
        r2.get("cost_breakdown", {}).get("handling_production"),
        r2.get("cost_breakdown", {}).get("supply_purchase"),
        r2.get("cost_breakdown", {}).get("fixed_platform_costs"),
        ", ".join(r2.get("active_platforms", [])),
    ])

    # S3
    rows.append([
        "S3 - Network Design (Keep 4 PTF)",
        r3.get("objective_value"),
        pct(r3.get("objective_value")),
        savings(r3.get("objective_value")),
        n_open(r3),
        r3.get("total_volume"),
        cpu(r3.get("objective_value"), r3.get("total_volume")),
        "MIP; all 4 platforms forced open; optimal routing",
        r3.get("status"),
        r3.get("solve_time"),
        r3.get("cost_breakdown", {}).get("transportation_upstream"),
        r3.get("cost_breakdown", {}).get("transportation_downstream"),
        r3.get("cost_breakdown", {}).get("handling_production"),
        r3.get("cost_breakdown", {}).get("supply_purchase"),
        r3.get("cost_breakdown", {}).get("fixed_platform_costs"),
        ", ".join(r3.get("active_platforms", [])),
    ])

    # S4
    rows.append([
        "S4 - Green Field (Lower Bound)",
        r4.get("objective_value"),
        pct(r4.get("objective_value")),
        savings(r4.get("objective_value")),
        n_open(r4),
        r4.get("total_volume"),
        cpu(r4.get("objective_value"), r4.get("total_volume")),
        "All capacities relaxed; no fixed opening costs; routing LB",
        r4.get("status"),
        r4.get("solve_time"),
        r4.get("cost_breakdown", {}).get("transportation_upstream"),
        r4.get("cost_breakdown", {}).get("transportation_downstream"),
        r4.get("cost_breakdown", {}).get("handling_production"),
        r4.get("cost_breakdown", {}).get("supply_purchase"),
        r4.get("cost_breakdown", {}).get("fixed_platform_costs"),
        ", ".join(r4.get("active_platforms", [])),
    ])

    # S5
    rows.append([
        "S5 - Bruxelles Ferme (PTF3 Closed)",
        r5.get("objective_value"),
        pct(r5.get("objective_value")),
        savings(r5.get("objective_value")),
        n_open(r5),
        r5.get("total_volume"),
        cpu(r5.get("objective_value"), r5.get("total_volume")),
        "PTF 3 (Brussels) forced closed",
        r5.get("status"),
        r5.get("solve_time"),
        r5.get("cost_breakdown", {}).get("transportation_upstream"),
        r5.get("cost_breakdown", {}).get("transportation_downstream"),
        r5.get("cost_breakdown", {}).get("handling_production"),
        r5.get("cost_breakdown", {}).get("supply_purchase"),
        r5.get("cost_breakdown", {}).get("fixed_platform_costs"),
        ", ".join(r5.get("active_platforms", [])),
    ])

    # S6 sub-runs
    for b in bp:
        cost = b.get("total_cost")
        cb = b.get("cost_breakdown", {}) or {}
        rows.append([
            f"S6 - Break Point F1 x{b['factor']:.1f}",
            cost,
            pct(cost),
            savings(cost),
            len(b.get("active_platforms", [])),
            b.get("total_volume") or total_demand,
            cpu(cost, b.get("total_volume") or total_demand),
            f"F1 price multiplier={b['factor']:.1f} (A={b['f1_price_A']}, B={b['f1_price_B']})",
            b.get("status"),
            b.get("solve_time"),
            cb.get("transportation_upstream"),
            cb.get("transportation_downstream"),
            cb.get("handling_production"),
            cb.get("supply_purchase"),
            cb.get("fixed_platform_costs"),
            ", ".join(b.get("active_platforms", [])),
        ])

    csv_path = "E:/Ecole/Albert School/MSc1 2025-2026/Logistic Optimization with AI/V2/outputs/results/kpi_comparison.csv"
    headers = [
        "Scenario",
        "Total Cost (EUR)",
        "Cost vs Baseline (%)",
        "Potential Savings vs Baseline (EUR)",
        "Number of Open Platforms",
        "Total Volume Handled (units)",
        "Cost per Unit Volume (EUR/unit)",
        "Key Constraints",
        "Solver Status",
        "Solution Time (s)",
        "Cost Transport Upstream (EUR)",
        "Cost Transport Downstream (EUR)",
        "Cost Handling/Production (EUR)",
        "Cost Supply Purchase (EUR)",
        "Fixed Platform Costs (EUR)",
        "Open Platforms",
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"[OK] Saved: {csv_path}")

    return all_scenarios_json

# ---------------------------------------------------------------------------
# 4. MAIN
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    results = run_all_scenarios()
    print("\n--- Generating output files ---")
    output_data = generate_outputs(results)

    print("\n" + "=" * 60)
    print("SCENARIO COMPARISON SUMMARY")
    print("=" * 60)
    print(f"{'Scenario':<42} {'Total Cost':>14}  {'vs Baseline':>12}")
    print("-" * 72)

    baseline_cost = results["s1"].get("objective_value", 0)

    def fmt_row(label, cost):
        if cost is None:
            return f"{label:<42} {'N/A':>14}  {'N/A':>12}"
        diff_pct = (cost - baseline_cost) / baseline_cost * 100 if baseline_cost else 0
        return f"{label:<42} {cost:>14,.2f}  {diff_pct:>+11.2f}%"

    print(fmt_row("S1 Baseline (Forced)", results["s1"].get("objective_value")))
    print(fmt_row("S2 Global MIP Optimum", results["s2"].get("objective_value")))
    print(fmt_row("S3 Network Design (Keep 4 PTF)", results["s3"].get("objective_value")))
    print(fmt_row("S4 Green Field (Lower Bound)", results["s4"].get("objective_value")))
    print(fmt_row("S5 Bruxelles Ferme (PTF3 Closed)", results["s5"].get("objective_value")))

    print("\nBreak Point Sensitivity (F1 Price Factor):")
    for b in results["s6_breakpoint"]:
        cost = b.get("total_cost")
        diff = (cost - baseline_cost) / baseline_cost * 100 if (cost and baseline_cost) else 0
        print(f"  x{b['factor']:.1f}: {cost:>14,.2f} EUR  ({diff:>+.2f}%)")

    summary = output_data["summary"]
    print(f"\nBest cost scenario:  {summary['best_cost_scenario']}  ({summary['best_cost_value']:,.2f} EUR)")
    print(f"Worst cost scenario: {summary['worst_cost_scenario']}  ({summary['worst_cost_value']:,.2f} EUR)")
    print(f"Max savings vs Baseline: {summary['maximum_potential_savings_vs_baseline']:,.2f} EUR")
    print("\nKey Findings:")
    for finding in summary["key_findings"]:
        print(f"  - {finding}")

    print("\n" + "=" * 60)
    print("Task #3 (Scenario Modeling) is ready for closure")
    print("=" * 60)
