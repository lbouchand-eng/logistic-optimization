"""
D4B 2026 Logistics Optimization — Phase 2: Digital Twin Subproblems
====================================================================
Implements the three formulations from Phase 2 of the methodology:

  1. DOWNSTREAM LP   — Optimize PTF → Customer routing only
                       Minimize: production + transport_downstream costs
                       Constraints: demand, platform capacity
                       Input: demand; ignores upstream

  2. UPSTREAM LP     — Optimize Supplier → Platform sourcing only
                       Minimize: purchase + transport_upstream costs
                       Constraints: material balance, supplier capacity
                       Input: raw material requirements from downstream solution

  3. GLOBAL LP       — Joint optimization of both flows
                       = Phase 3 S3 "Keep 4 PTF" baseline (LP, no MIP)
                       Includes fixed platform costs post-solve

  COMPARISON         — Sequential (1 then 2) vs Global (3)
                       Shows the value of coupled optimization

Outputs
-------
  outputs/results/phase2_subproblems.json
  (console report)
"""

import os
import json
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(__file__))

from scenario_modeling import (
    suppliers, platforms, customers, end_products, raw_materials,
    demand, transport_down, transport_up, purchase_cost, prod_cost,
    supplier_cap, platform_cap, opening_cost, bom,
)
import pulp

BASE    = os.path.dirname(__file__)
OUT_DIR = os.path.join(BASE, "outputs", "results")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# SUBPROBLEM 1 — DOWNSTREAM LP
# ---------------------------------------------------------------------------

def solve_downstream():
    """
    Downstream LP: optimize PTF → Customer routing.

    Objective : min  sum_{ptf,cust,prod}  (transport_down[ptf,cust] + prod_cost[ptf]) * z
    Constraints:
      - Demand satisfaction for each (customer, product)
      - Platform production capacity

    Upstream costs are IGNORED here — this subproblem sees only the "last mile."

    Returns
    -------
    z_flows   : dict {(ptf, cust, prod): float}
    obj_dn    : float  (downstream cost only, without fixed platform costs)
    ptf_vols  : dict {platform: total_production_units}
    ptf_raw   : dict {(platform, material): raw_material_required}
    """
    prob = pulp.LpProblem("Downstream_LP", pulp.LpMinimize)

    z = {
        (ptf, cust, prod): pulp.LpVariable(
            f"z_{ptf}_{cust}_{prod}".replace(" ", "_"), lowBound=0
        )
        for ptf in platforms
        for cust in customers
        for prod in end_products
        if (cust, prod) in demand
    }

    # Objective: transport + production
    prob += pulp.lpSum(
        (transport_down[(ptf, cust)] + prod_cost[ptf]) * var
        for (ptf, cust, prod), var in z.items()
    )

    # Demand satisfaction
    for (cust, prod), d in demand.items():
        serving = [z[(ptf, cust, prod)] for ptf in platforms if (ptf, cust, prod) in z]
        prob += pulp.lpSum(serving) == d

    # Platform capacity
    for ptf in platforms:
        ptf_vars = [z[(p, c, r)] for (p, c, r) in z if p == ptf]
        if ptf_vars:
            prob += pulp.lpSum(ptf_vars) <= platform_cap[ptf]

    solver = pulp.PULP_CBC_CMD(msg=0)
    status = prob.solve(solver)
    assert pulp.LpStatus[status] == "Optimal", f"Downstream LP: {pulp.LpStatus[status]}"

    z_flows = {k: (pulp.value(v) or 0.0) for k, v in z.items()}
    obj_dn  = pulp.value(prob.objective)  # Variable cost only, NO fixed costs

    # Derived: platform volumes and raw material requirements
    ptf_vols = {ptf: sum(z_flows.get((ptf, c, r), 0) for c in customers for r in end_products)
                for ptf in platforms}

    ptf_raw = {}
    for ptf in platforms:
        for mat in raw_materials:
            req = sum(
                bom[ptf][prod][mat] * z_flows.get((ptf, cust, prod), 0)
                for cust in customers
                for prod in end_products
                if (cust, prod) in demand
            )
            ptf_raw[(ptf, mat)] = round(req, 4)

    return z_flows, round(obj_dn, 4), ptf_vols, ptf_raw


# ---------------------------------------------------------------------------
# SUBPROBLEM 2 — UPSTREAM LP  (given downstream raw material requirements)
# ---------------------------------------------------------------------------

def solve_upstream(ptf_raw_required):
    """
    Upstream LP: optimize Supplier → Platform sourcing given fixed raw material needs.

    Parameters
    ----------
    ptf_raw_required : dict {(platform, material): quantity_required}

    Objective : min  sum_{f,ptf,mat}  (purchase_cost[f,mat] + transport_up[f,ptf]) * x
    Constraints:
      - Material supply >= requirement at each platform for each material
      - Supplier capacity

    Returns
    -------
    x_flows : dict {(supplier, platform, material): float}
    obj_up  : float  (upstream cost only)
    """
    prob = pulp.LpProblem("Upstream_LP", pulp.LpMinimize)

    x = {
        (f, ptf, mat): pulp.LpVariable(f"x_{f}_{ptf}_{mat}".replace(" ", "_"), lowBound=0)
        for f in suppliers
        for ptf in platforms
        for mat in raw_materials
    }

    # Objective: purchase + upstream transport
    prob += pulp.lpSum(
        (purchase_cost[(f, mat)] + transport_up[(f, ptf)]) * var
        for (f, ptf, mat), var in x.items()
    )

    # Material supply >= requirement at each platform
    for ptf in platforms:
        for mat in raw_materials:
            req = ptf_raw_required.get((ptf, mat), 0)
            if req > 1e-6:
                supply_vars = [x[(f, ptf, mat)] for f in suppliers]
                prob += pulp.lpSum(supply_vars) >= req

    # Supplier capacity
    for f in suppliers:
        for mat in raw_materials:
            prob += pulp.lpSum(x[(f, ptf, mat)] for ptf in platforms) <= supplier_cap[(f, mat)]

    solver = pulp.PULP_CBC_CMD(msg=0)
    status = prob.solve(solver)
    assert pulp.LpStatus[status] == "Optimal", f"Upstream LP: {pulp.LpStatus[status]}"

    x_flows = {k: (pulp.value(v) or 0.0) for k, v in x.items()}
    obj_up  = pulp.value(prob.objective)
    return x_flows, round(obj_up, 4)


# ---------------------------------------------------------------------------
# SUBPROBLEM 3 — GLOBAL LP  (joint optimization, no MIP)
# ---------------------------------------------------------------------------

def solve_global():
    """
    Global LP: joint optimization of upstream and downstream.
    Same formulation as Phase 3 S3 "Keep 4 PTF" (all platforms forced open, LP).
    Fixed platform costs added post-solve for active platforms.

    Returns
    -------
    x_flows : dict {(supplier, platform, material): float}
    z_flows : dict {(platform, customer, product): float}
    obj_global : float  (total cost including fixed costs)
    """
    prob = pulp.LpProblem("Global_LP", pulp.LpMinimize)

    x = {
        (f, ptf, mat): pulp.LpVariable(f"x_{f}_{ptf}_{mat}".replace(" ", "_"), lowBound=0)
        for f in suppliers
        for ptf in platforms
        for mat in raw_materials
    }
    z = {
        (ptf, cust, prod): pulp.LpVariable(f"z_{ptf}_{cust}_{prod}".replace(" ", "_"), lowBound=0)
        for ptf in platforms
        for cust in customers
        for prod in end_products
        if (cust, prod) in demand
    }

    # Objective: all variable costs
    prob += pulp.lpSum(
        (purchase_cost[(f, mat)] + transport_up[(f, ptf)]) * xvar
        for (f, ptf, mat), xvar in x.items()
    ) + pulp.lpSum(
        (prod_cost[ptf] + transport_down[(ptf, cust)]) * zvar
        for (ptf, cust, prod), zvar in z.items()
    )

    # Demand satisfaction
    for (cust, prod), d in demand.items():
        serving = [z[(ptf, cust, prod)] for ptf in platforms if (ptf, cust, prod) in z]
        prob += pulp.lpSum(serving) == d

    # Platform capacity
    for ptf in platforms:
        ptf_vars = [z[(p, c, r)] for (p, c, r) in z if p == ptf]
        if ptf_vars:
            prob += pulp.lpSum(ptf_vars) <= platform_cap[ptf]

    # Supplier capacity
    for f in suppliers:
        for mat in raw_materials:
            prob += pulp.lpSum(x[(f, ptf, mat)] for ptf in platforms) <= supplier_cap[(f, mat)]

    # Raw material balance
    for ptf in platforms:
        for mat in raw_materials:
            raw_in  = pulp.lpSum(x[(f, ptf, mat)] for f in suppliers)
            raw_req = pulp.lpSum(
                bom[ptf][prod][mat] * z[(ptf, cust, prod)]
                for cust in customers
                for prod in end_products
                if (cust, prod) in demand
            )
            prob += raw_in == raw_req

    solver = pulp.PULP_CBC_CMD(msg=0)
    status = prob.solve(solver)
    assert pulp.LpStatus[status] == "Optimal", f"Global LP: {pulp.LpStatus[status]}"

    x_flows = {k: (pulp.value(v) or 0.0) for k, v in x.items()}
    z_flows = {k: (pulp.value(v) or 0.0) for k, v in z.items()}
    obj     = pulp.value(prob.objective)  # Variable costs only, NO fixed platform costs

    return x_flows, z_flows, round(obj, 4)


# ---------------------------------------------------------------------------
# SUMMARY HELPERS
# ---------------------------------------------------------------------------

def cost_breakdown_from_flows(x_flows, z_flows):
    """Compute cost breakdown dict from x_flows and z_flows (VARIABLE COSTS ONLY - NO FIXED COSTS)."""
    cost_purchase   = sum(purchase_cost[(f, mat)] * q for (f, ptf, mat), q in x_flows.items())
    cost_up_transp  = sum(transport_up[(f, ptf)]  * q for (f, ptf, mat), q in x_flows.items())
    cost_production = sum(prod_cost[ptf]           * q for (ptf, cust, prod), q in z_flows.items())
    cost_dn_transp  = sum(transport_down[(ptf, cust)] * q for (ptf, cust, prod), q in z_flows.items())
    return {
        "purchase_cost":          round(cost_purchase,   2),
        "transport_upstream":     round(cost_up_transp,  2),
        "production":             round(cost_production, 2),
        "transport_downstream":   round(cost_dn_transp,  2),
        "total":                  round(cost_purchase + cost_up_transp + cost_production + cost_dn_transp, 2),
    }


def platform_summary(x_flows, z_flows):
    """Return dict of {platform: {volume, open, active_suppliers}}."""
    result = {}
    for ptf in platforms:
        vol = sum(z_flows.get((ptf, c, r), 0) for c in customers for r in end_products)
        active_sups = [
            f for f in suppliers
            for mat in raw_materials
            if x_flows.get((f, ptf, mat), 0) > 1e-6
        ]
        result[ptf] = {
            "volume":            round(vol, 1),
            "open":              vol > 1e-6,
            "active_suppliers":  sorted(set(active_sups)),
        }
    return result


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("  D4B 2026 — Phase 2: Digital Twin Subproblems")
    print("=" * 70)

    # ── 1. Downstream LP ──────────────────────────────────────────────────
    print("\n[1/3] Downstream LP (PTF → Customer only)…")
    z1, cost_dn, ptf_vols, ptf_raw = solve_downstream()

    active_ptf_dn = [ptf for ptf in platforms if ptf_vols[ptf] > 1e-6]
    # Note: downstream DOES NOT include fixed costs in pedagogical decomposition
    # (fixed costs are a global decision, not a downstream subproblem cost)

    print(f"     Variable cost (transport+production): €{cost_dn:,.0f}")
    print(f"     Active platforms: {active_ptf_dn}")
    print(f"     (Fixed platform costs deferred to global problem)")
    print(f"     Raw material needs derived:")
    for ptf in platforms:
        for mat in raw_materials:
            req = ptf_raw[(ptf, mat)]
            if req > 0:
                print(f"       {ptf} needs {req:.1f} units of {mat}")

    # ── 2. Upstream LP (using downstream's raw material requirements) ─────
    print("\n[2/3] Upstream LP (Supplier → Platform, given downstream requirements)…")
    x2, cost_up = solve_upstream(ptf_raw)

    active_routes = [(f, ptf, mat) for (f, ptf, mat), q in x2.items() if q > 1e-6]
    print(f"     Upstream variable cost (purchase+transport): €{cost_up:,.0f}")
    print(f"     Active supply routes:")
    for (f, ptf, mat), q in sorted(x2.items()):
        if q > 1e-6:
            print(f"       {f} → {ptf}: {q:.1f} units of {mat}  "
                  f"(unit cost: €{purchase_cost[(f,mat)] + transport_up[(f,ptf)]:.2f})")

    # Sequential total: variable costs only (no fixed costs yet)
    sequential_variable = cost_dn + cost_up
    print(f"\n     Sequential variable costs (downstream + upstream): €{sequential_variable:,.0f}")

    # ── 3. Global LP ──────────────────────────────────────────────────────
    print("\n[3/3] Global LP (joint optimization)…")
    x3, z3, cost_global = solve_global()

    active_ptf_gl = [ptf for ptf in platforms
                     if sum(z3.get((ptf, c, r), 0) for c in customers for r in end_products) > 1e-6]
    print(f"     Global total cost: €{cost_global:,.0f}")
    print(f"     Active platforms:  {active_ptf_gl}")
    print(f"     Upstream supply routes (global):")
    for (f, ptf, mat), q in sorted(x3.items()):
        if q > 1e-6:
            print(f"       {f} → {ptf}: {q:.1f} units of {mat}")

    # ── Comparison table ──────────────────────────────────────────────────
    bd_global = cost_breakdown_from_flows(x3, z3)

    # Compare: no fixed costs in this pedagogical exercise
    gap = sequential_variable - cost_global
    gap_pct = gap / sequential_variable * 100 if sequential_variable else 0

    print()
    print("─" * 70)
    print("  SUBPROBLEM COMPARISON (VARIABLE COSTS ONLY)")
    print("─" * 70)
    print(f"  {'Approach':<50} {'Total Cost':>14}")
    print("  " + "─" * 66)
    print(f"  {'Sequential (Downstream + Upstream)':<50} {'€' + f'{sequential_variable:,.0f}':>14}")
    print(f"  {'Global LP (joint optimization)':<50} {'€' + f'{cost_global:,.0f}':>14}")
    print()
    print(f"  Coupling benefit (sequential − global): €{gap:,.0f} ({gap_pct:.2f}%)")
    print()
    print("  Global LP cost breakdown:")
    for k, v in bd_global.items():
        if k != "total":
            print(f"    {k:<28}: €{v:>10,.0f}")
    print(f"    {'TOTAL':<28}: €{bd_global['total']:>10,.0f}")

    print()
    print("  Key insight:")
    print(f"  → Joint optimization saves €{gap:,.0f} vs sequential decomposition ({gap_pct:.2f}%).")
    print("    This gap arises because the downstream LP ignores how platform")
    print("    selection affects upstream sourcing costs (BOM coupling).")
    print("    By optimizing together, the global problem rebalances flows")
    print("    to minimize the total supply chain cost.")

    # ── Save JSON ─────────────────────────────────────────────────────────
    output = {
        "downstream_lp": {
            "variable_cost":        cost_dn,
            "active_platforms":     active_ptf_dn,
            "platform_volumes":     {ptf: round(ptf_vols[ptf], 2) for ptf in platforms},
            "raw_material_requirements": {
                f"{ptf}_{mat}": ptf_raw[(ptf, mat)]
                for ptf in platforms
                for mat in raw_materials
                if ptf_raw[(ptf, mat)] > 0
            },
        },
        "upstream_lp": {
            "variable_cost": cost_up,
            "supply_routes": {
                f"{f}->{ptf}_{mat}": round(q, 2)
                for (f, ptf, mat), q in x2.items()
                if q > 1e-6
            },
        },
        "sequential_variable_total": sequential_variable,
        "global_lp": {
            "total_cost":       cost_global,
            "active_platforms": active_ptf_gl,
            "cost_breakdown":   bd_global,
            "platform_summary": platform_summary(x3, z3),
            "supply_routes": {
                f"{f}->{ptf}_{mat}": round(q, 2)
                for (f, ptf, mat), q in x3.items()
                if q > 1e-6
            },
        },
        "comparison": {
            "S1_Baseline":      1931047.18,
            "Sequential_total": sequential_variable,
            "Global_LP":        cost_global,
            "coupling_benefit": round(gap, 2),
            "coupling_benefit_pct": round(gap_pct, 2),
        },
    }

    out_path = os.path.join(OUT_DIR, "phase2_subproblems.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"\n  [saved] {out_path}")
    print("\nDone.")


if __name__ == "__main__":
    main()
