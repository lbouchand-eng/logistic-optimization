"""
D4B 2026 Logistics Optimization — Phase 1: Enhanced KPIs
=========================================================
Computes two KPI sets not included in the base scenario output:

  1. km parcourus (volume × haversine distance, upstream + downstream)
     Comparison: S1 Baseline vs S2 Global MIP Optimum
     Useful for: CO2 footprint estimation, logistics intensity benchmarking

  2. cost-to-serve by (client, product)
     = downstream transport + production + allocated upstream supply cost
     Comparison: S1 Baseline vs S2 Global MIP Optimum

Outputs
-------
  outputs/results/kpi_km_parcourus.csv
  outputs/results/kpi_cost_to_serve.csv
  outputs/results/kpi_enhanced_report.txt
"""

import math
import os
import csv
import sys

# Windows-safe output encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Ensure we can import from project root
sys.path.insert(0, os.path.dirname(__file__))

from scenario_modeling import (
    suppliers, platforms, customers, end_products, raw_materials,
    demand, transport_down, transport_up, purchase_cost, prod_cost,
    supplier_cap, platform_cap, opening_cost, bom,
    baseline_sup_ptf, baseline_ptf_cust,
)
import pulp

BASE    = os.path.dirname(__file__)
OUT_DIR = os.path.join(BASE, "outputs", "results")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# GPS COORDINATES  (from "Site's location" sheet / phase4_report.py)
# ---------------------------------------------------------------------------
COORDS = {
    "F1":    (52.40638,  16.92517),   # Poznan, PL
    "F2":    (43.29648,   5.36978),   # Marseille, FR
    "PTF 1": (45.76404,   4.835659),  # Lyon, FR
    "PTF 2": (49.86936,   2.209222),  # Amiens, FR
    "PTF 3": (50.85000,   4.350000),  # Bruxelles, BE
    "PTF 4": (41.38506,   2.173404),  # Barcelone, ES
    "C1":    (50.62925,   3.057256),  # Lille
    "C2":    (48.11348,  -1.675708),  # Rennes
    "C3":    (49.89407,   2.295753),  # Amiens
    "C4":    (47.32205,   5.041480),  # Dijon
    "C5":    (45.18853,   5.724524),  # Grenoble
    "C6":    (47.39414,   0.684840),  # Tours
    "C7":    (51.05434,   3.717424),  # Gand, BE
    "C8":    (51.21945,   4.402464),  # Anvers, BE
    "C9":    (40.41677,  -3.703790),  # Madrid, ES
    "C10":   (44.93339,   4.892360),  # Valence
    "C11":   (43.60465,   1.444209),  # Toulouse
    "C12":   (44.83779,  -0.579180),  # Bordeaux
    "C13":   (42.69868,   2.895872),  # Perpignan
    "C14":   (37.38810,  -5.982330),  # Sevilla, ES
    "C15":   (48.29659,   4.074735),  # Troyes
}


def haversine_km(a: str, b: str) -> float:
    """Great-circle distance in km between two site names."""
    R = 6371.0
    lat1, lon1 = (math.radians(v) for v in COORDS[a])
    lat2, lon2 = (math.radians(v) for v in COORDS[b])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


# ---------------------------------------------------------------------------
# SOLVER WITH DETAILED FLOW EXTRACTION
# ---------------------------------------------------------------------------

def solve_with_flows(
    scenario_name,
    force_sup_ptf=None,
    force_ptf_cust=None,
    allow_platform_choice=False,
    closed_platforms=None,
):
    """
    Build & solve the supply chain LP/MIP; return raw decision variable values.

    Returns
    -------
    x_flows : dict  {(supplier, platform, material): float}
    z_flows : dict  {(platform, customer, product): float}
    obj_val : float  (total cost including fixed platform costs)
    """
    prob = pulp.LpProblem(scenario_name.replace(" ", "_"), pulp.LpMinimize)

    # Upstream variables x[f, ptf, mat]
    x = {}
    for f in suppliers:
        for ptf in platforms:
            if force_sup_ptf and f in force_sup_ptf:
                if ptf not in force_sup_ptf[f]:
                    continue
            for mat in raw_materials:
                x[(f, ptf, mat)] = pulp.LpVariable(
                    f"x_{f}_{ptf}_{mat}".replace(" ", "_"), lowBound=0
                )

    # Downstream variables z[ptf, cust, prod]
    z = {}
    for ptf in platforms:
        if closed_platforms and ptf in closed_platforms:
            continue
        for cust in customers:
            if force_ptf_cust and ptf in force_ptf_cust:
                if cust not in force_ptf_cust[ptf]:
                    continue
            for prod in end_products:
                if (cust, prod) in demand:
                    z[(ptf, cust, prod)] = pulp.LpVariable(
                        f"z_{ptf}_{cust}_{prod}".replace(" ", "_"), lowBound=0
                    )

    # MIP binary platform variables
    y = {}
    if allow_platform_choice:
        for ptf in platforms:
            if not (closed_platforms and ptf in closed_platforms):
                y[ptf] = pulp.LpVariable(f"y_{ptf}".replace(" ", "_"), cat="Binary")

    # Objective
    cost_terms = []
    for (f, ptf, mat), var in x.items():
        cost_terms.append((purchase_cost[(f, mat)] + transport_up[(f, ptf)]) * var)
    for (ptf, cust, prod), var in z.items():
        cost_terms.append((prod_cost[ptf] + transport_down[(ptf, cust)]) * var)
    for ptf, yvar in y.items():
        cost_terms.append(opening_cost[ptf] * yvar)
    prob += pulp.lpSum(cost_terms)

    # Demand satisfaction
    for (cust, prod), d in demand.items():
        serving = [z[(ptf, cust, prod)] for ptf in platforms if (ptf, cust, prod) in z]
        if serving:
            prob += pulp.lpSum(serving) == d

    # Platform capacity
    for ptf in platforms:
        if closed_platforms and ptf in closed_platforms:
            continue
        prod_vars = [z[(p, c, r)] for (p, c, r) in z if p == ptf]
        if prod_vars:
            if ptf in y:
                prob += pulp.lpSum(prod_vars) <= platform_cap[ptf] * y[ptf]
            else:
                prob += pulp.lpSum(prod_vars) <= platform_cap[ptf]

    # Supplier capacity
    for f in suppliers:
        for mat in raw_materials:
            supply_vars = [x[(f, ptf, mat)] for ptf in platforms if (f, ptf, mat) in x]
            if supply_vars:
                prob += pulp.lpSum(supply_vars) <= supplier_cap[(f, mat)]

    # Raw material balance at each platform
    for ptf in platforms:
        if closed_platforms and ptf in closed_platforms:
            continue
        for mat in raw_materials:
            raw_in  = pulp.lpSum(x[(f, ptf, mat)] for f in suppliers if (f, ptf, mat) in x)
            raw_req = pulp.lpSum(
                bom[ptf][prod][mat] * z[(ptf, cust, prod)]
                for (p, cust, prod) in z if p == ptf
            )
            prob += raw_in == raw_req

    solver = pulp.PULP_CBC_CMD(msg=0)
    status = prob.solve(solver)
    if pulp.LpStatus[status] != "Optimal":
        raise RuntimeError(f"Solver non-optimal: {pulp.LpStatus[status]}")

    obj = pulp.value(prob.objective)
    # For LP without MIP: fixed costs added post-solve (same logic as scenario_modeling.py)
    if not allow_platform_choice:
        active_ptf = {p for (p, c, r) in z if (pulp.value(z[(p, c, r)]) or 0) > 1e-6}
        obj += sum(opening_cost[ptf] for ptf in active_ptf)

    x_flows = {k: (pulp.value(v) or 0.0) for k, v in x.items()}
    z_flows = {k: (pulp.value(v) or 0.0) for k, v in z.items()}
    return x_flows, z_flows, round(obj, 4)


# ---------------------------------------------------------------------------
# KPI 1: KM PARCOURUS
# ---------------------------------------------------------------------------

def compute_km_parcourus(x_flows, z_flows):
    """
    Total tonne-km (volume × haversine distance) for upstream and downstream.

    Returns
    -------
    upstream_km    : float  (sum of x_flow * dist(supplier, platform))
    downstream_km  : float  (sum of z_flow * dist(platform, customer))
    route_details  : list of dicts  (for CSV export)
    """
    upstream_km   = 0.0
    downstream_km = 0.0
    details       = []

    for (f, ptf, mat), qty in x_flows.items():
        if qty > 1e-6:
            dist = haversine_km(f, ptf)
            tkm  = qty * dist
            upstream_km += tkm
            details.append({
                "direction": "upstream",
                "from": f,
                "to":   ptf,
                "material_product": mat,
                "volume_units": round(qty, 2),
                "distance_km":  round(dist, 1),
                "tonne_km":     round(tkm, 1),
            })

    for (ptf, cust, prod), qty in z_flows.items():
        if qty > 1e-6:
            dist = haversine_km(ptf, cust)
            tkm  = qty * dist
            downstream_km += tkm
            details.append({
                "direction": "downstream",
                "from": ptf,
                "to":   cust,
                "material_product": prod,
                "volume_units": round(qty, 2),
                "distance_km":  round(dist, 1),
                "tonne_km":     round(tkm, 1),
            })

    return upstream_km, downstream_km, details


# ---------------------------------------------------------------------------
# KPI 2: COST-TO-SERVE PER (CLIENT, PRODUCT)
# ---------------------------------------------------------------------------

def compute_cost_to_serve(x_flows, z_flows):
    """
    Allocate total cost to each (client, product) pair.

    Method
    ------
    Downstream direct cost  = (transport_down[ptf, cust] + prod_cost[ptf]) × qty
    Upstream allocated cost = sum_mat  bom[ptf][prod][mat] × qty × avg_upstream_unit_cost(ptf, mat)

    where avg_upstream_unit_cost(ptf, mat) is the volume-weighted average of
    (purchase_cost[f, mat] + transport_up[f, ptf]) across all active suppliers f.

    Returns
    -------
    dict {(client, product): {
        "transport_downstream", "production", "supply_upstream", "total_cost",
        "demand_qty", "cost_per_unit"
    }}
    """
    # Weighted-average upstream cost per (platform, material)
    avg_up = {}
    for ptf in platforms:
        for mat in raw_materials:
            pairs = [
                (x_flows.get((f, ptf, mat), 0), purchase_cost[(f, mat)] + transport_up[(f, ptf)])
                for f in suppliers
                if x_flows.get((f, ptf, mat), 0) > 1e-6
            ]
            if pairs:
                total_q = sum(q for q, _ in pairs)
                avg_up[(ptf, mat)] = sum(q * c for q, c in pairs) / total_q
            else:
                avg_up[(ptf, mat)] = 0.0

    result = {}
    for (ptf, cust, prod), qty in z_flows.items():
        if qty < 1e-6:
            continue
        key = (cust, prod)
        if key not in result:
            result[key] = {
                "transport_downstream": 0.0,
                "production":           0.0,
                "supply_upstream":      0.0,
            }
        result[key]["transport_downstream"] += transport_down[(ptf, cust)] * qty
        result[key]["production"]            += prod_cost[ptf] * qty
        upstream_alloc = sum(
            bom[ptf][prod][mat] * qty * avg_up.get((ptf, mat), 0.0)
            for mat in raw_materials
        )
        result[key]["supply_upstream"] += upstream_alloc

    # Add demand qty and per-unit cost
    for key, vals in result.items():
        cust, prod = key
        vals["total_cost"]   = vals["transport_downstream"] + vals["production"] + vals["supply_upstream"]
        vals["demand_qty"]   = demand.get(key, 0)
        vals["cost_per_unit"] = (
            vals["total_cost"] / vals["demand_qty"] if vals["demand_qty"] > 0 else 0
        )

    return result


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("  D4B 2026 — Phase 1 Enhanced KPIs")
    print("=" * 70)

    # ── Scenario S1: Baseline (forced flows) ──────────────────────────────
    print("\n[S1] Solving baseline (forced flows)…")
    x1, z1, cost1 = solve_with_flows(
        "S1_Baseline",
        force_sup_ptf  = baseline_sup_ptf,
        force_ptf_cust = baseline_ptf_cust,
    )
    print(f"     Total cost: €{cost1:,.0f}")

    # ── Scenario S2: Global MIP Optimum ───────────────────────────────────
    print("[S2] Solving Global MIP Optimum…")
    x2, z2, cost2 = solve_with_flows(
        "S2_GlobalMIP",
        allow_platform_choice=True,
    )
    print(f"     Total cost: €{cost2:,.0f}")

    # ── KPI 1: km parcourus ───────────────────────────────────────────────
    up1, dn1, det1 = compute_km_parcourus(x1, z1)
    up2, dn2, det2 = compute_km_parcourus(x2, z2)

    total1 = up1 + dn1
    total2 = up2 + dn2
    delta_km = total2 - total1

    # ── KPI 2: cost-to-serve ──────────────────────────────────────────────
    cts1 = compute_cost_to_serve(x1, z1)
    cts2 = compute_cost_to_serve(x2, z2)

    # ── Print report ──────────────────────────────────────────────────────
    print()
    print("─" * 70)
    print("  KPI 1 — km parcourus (volume × haversine distance)")
    print("─" * 70)
    header = f"  {'Segment':<22} {'S1 Baseline':>16} {'S2 MIP Optimum':>16} {'Delta':>12}"
    print(header)
    print("  " + "─" * 68)
    print(f"  {'Upstream (Sup → PTF)':<22} {up1:>16,.0f} {up2:>16,.0f} {up2 - up1:>+12,.0f}")
    print(f"  {'Downstream (PTF → C)':<22} {dn1:>16,.0f} {dn2:>16,.0f} {dn2 - dn1:>+12,.0f}")
    print(f"  {'TOTAL':<22} {total1:>16,.0f} {total2:>16,.0f} {delta_km:>+12,.0f}")
    print(f"\n  Unit: km (volume-weighted haversine distance per material/product unit)")
    pct = delta_km / total1 * 100 if total1 else 0
    print(f"  Change: {pct:+.1f}%  ({'reduction' if pct < 0 else 'increase'} in logistics intensity)")

    print()
    print("─" * 70)
    print("  KPI 2 — Top 10 cost-to-serve (S1 Baseline, cost per unit)")
    print("─" * 70)
    all_keys = sorted(
        [k for k in cts1 if k in cts2],
        key=lambda k: cts1[k]["cost_per_unit"],
        reverse=True,
    )
    print(f"  {'Client':<6} {'Product':<6} {'S1 €/unit':>12} {'S2 €/unit':>12} {'Delta':>10}")
    print("  " + "─" * 50)
    for cust, prod in all_keys[:10]:
        c1 = cts1[(cust, prod)]["cost_per_unit"]
        c2 = cts2.get((cust, prod), {}).get("cost_per_unit", 0)
        print(f"  {cust:<6} {prod:<6} {c1:>12.2f} {c2:>12.2f} {c2 - c1:>+10.2f}")

    # ── Write CSV: km parcourus ───────────────────────────────────────────
    km_path = os.path.join(OUT_DIR, "kpi_km_parcourus.csv")
    with open(km_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "scenario", "direction", "from", "to", "material_product",
            "volume_units", "distance_km", "tonne_km"
        ])
        writer.writeheader()
        for row in det1:
            writer.writerow({"scenario": "S1_Baseline", **row})
        for row in det2:
            writer.writerow({"scenario": "S2_MIP_Optimum", **row})
    print(f"\n  [saved] {km_path}")

    # ── Write CSV: cost-to-serve ──────────────────────────────────────────
    cts_path = os.path.join(OUT_DIR, "kpi_cost_to_serve.csv")
    all_pairs = sorted(set(cts1.keys()) | set(cts2.keys()))
    with open(cts_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "client", "product", "demand_qty",
            "s1_transport_downstream", "s1_production", "s1_supply_upstream",
            "s1_total_cost", "s1_cost_per_unit",
            "s2_transport_downstream", "s2_production", "s2_supply_upstream",
            "s2_total_cost", "s2_cost_per_unit",
            "delta_cost_per_unit",
        ])
        writer.writeheader()
        for (cust, prod) in all_pairs:
            d  = demand.get((cust, prod), 0)
            r1 = cts1.get((cust, prod), {})
            r2 = cts2.get((cust, prod), {})
            c1_u = r1.get("cost_per_unit", 0)
            c2_u = r2.get("cost_per_unit", 0)
            writer.writerow({
                "client":  cust,
                "product": prod,
                "demand_qty": d,
                "s1_transport_downstream": round(r1.get("transport_downstream", 0), 2),
                "s1_production":           round(r1.get("production", 0), 2),
                "s1_supply_upstream":      round(r1.get("supply_upstream", 0), 2),
                "s1_total_cost":           round(r1.get("total_cost", 0), 2),
                "s1_cost_per_unit":        round(c1_u, 2),
                "s2_transport_downstream": round(r2.get("transport_downstream", 0), 2),
                "s2_production":           round(r2.get("production", 0), 2),
                "s2_supply_upstream":      round(r2.get("supply_upstream", 0), 2),
                "s2_total_cost":           round(r2.get("total_cost", 0), 2),
                "s2_cost_per_unit":        round(c2_u, 2),
                "delta_cost_per_unit":     round(c2_u - c1_u, 2),
            })
    print(f"  [saved] {cts_path}")

    # ── Write text report ─────────────────────────────────────────────────
    report_path = os.path.join(OUT_DIR, "kpi_enhanced_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("  D4B 2026 — ENHANCED KPI REPORT\n")
        f.write("=" * 70 + "\n\n")

        f.write("SCENARIO COSTS (re-solved for flow extraction)\n")
        f.write(f"  S1 Baseline (forced flows) : €{cost1:,.0f}\n")
        f.write(f"  S2 Global MIP Optimum      : €{cost2:,.0f}\n")
        f.write(f"  Savings (S1 → S2)          : €{cost1 - cost2:,.0f} ({(cost1-cost2)/cost1*100:.1f}%)\n\n")

        f.write("KPI 1 — KM PARCOURUS (volume × haversine km)\n")
        f.write(f"  S1: upstream {up1:,.0f} + downstream {dn1:,.0f} = {total1:,.0f} km\n")
        f.write(f"  S2: upstream {up2:,.0f} + downstream {dn2:,.0f} = {total2:,.0f} km\n")
        f.write(f"  Delta: {delta_km:+,.0f} km ({pct:+.1f}%)\n\n")

        f.write("KPI 2 — COST-TO-SERVE BY (CLIENT, PRODUCT)\n")
        f.write("See kpi_cost_to_serve.csv for full breakdown.\n\n")

        # Highest and lowest cost-to-serve clients (S2)
        sorted_cts2 = sorted(
            [(k, v["cost_per_unit"]) for k, v in cts2.items()],
            key=lambda t: t[1], reverse=True
        )
        f.write("  Most expensive to serve (S2, €/unit):\n")
        for (cust, prod), cpu in sorted_cts2[:5]:
            f.write(f"    {cust} / {prod}: €{cpu:.2f}\n")
        f.write("  Least expensive to serve (S2, €/unit):\n")
        for (cust, prod), cpu in sorted_cts2[-5:]:
            f.write(f"    {cust} / {prod}: €{cpu:.2f}\n")

        f.write("\n" + "=" * 70 + "\n")
        f.write("  Source: D4B 2026 Optimization Model | Solver: PuLP/CBC\n")
        f.write("=" * 70 + "\n")

    print(f"  [saved] {report_path}")
    print("\nDone.")


if __name__ == "__main__":
    main()
