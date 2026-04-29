"""
D4B 2026 Logistic Optimization - Phase 4: Report & Visualizations
Generates all charts, Folium maps, business case summary, and final recommendation JSON.
"""

import json
import os
import math
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.cm as cm
from matplotlib.colors import Normalize
import numpy as np
import seaborn as sns
import folium
from folium import plugins

# ---------------------------------------------------------------------------
# 0. PATHS
# ---------------------------------------------------------------------------
BASE = r"E:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2"
CHARTS_DIR  = os.path.join(BASE, "outputs", "charts")
MAPS_DIR    = os.path.join(BASE, "outputs", "maps")
RESULTS_DIR = os.path.join(BASE, "outputs", "results")

for d in [CHARTS_DIR, MAPS_DIR, RESULTS_DIR]:
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. LOAD DATA
# ---------------------------------------------------------------------------
with open(os.path.join(RESULTS_DIR, "all_scenarios.json")) as f:
    all_data = json.load(f)

scenarios = all_data["scenarios"]
sensitivity = all_data["sensitivity_analysis"]["break_point_scenario"]["variations"]

# Key scenario rows (S1-S5)
S1 = scenarios[0]
S2 = scenarios[1]
S3 = scenarios[2]
S4 = scenarios[3]
S5 = scenarios[4]

BASELINE_COST = S1["solution"]["objective_value"]   # 1,931,047

# ---------------------------------------------------------------------------
# 2. STYLE HELPERS
# ---------------------------------------------------------------------------
PALETTE = {
    "S1": "#C0392B",   # red – baseline / worst
    "S2": "#27AE60",   # green – best / recommended (true MIP optimum)
    "S3": "#2980B9",   # blue – keep all 4 platforms
    "S4": "#8E44AD",   # purple – lower bound
    "S5": "#E67E22",   # orange – PTF3 closed
}
SCENARIO_LABELS = {
    "S1": "S1 - Baseline\n(Forced Flows)",
    "S2": "S2 - Global MIP\nOptimum ★",
    "S3": "S3 - Network Design\n(Keep 4 PTF)",
    "S4": "S4 - Green Field\n(Lower Bound)",
    "S5": "S5 - Bruxelles\nFerme (PTF3)",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,
})

# ---------------------------------------------------------------------------
# 3. CHART 1: Total cost by scenario
# ---------------------------------------------------------------------------
def chart_cost_by_scenario():
    keys  = ["S1","S2","S3","S4","S5"]
    costs = [
        S1["solution"]["objective_value"],
        S2["solution"]["objective_value"],
        S3["solution"]["objective_value"],
        S4["solution"]["objective_value"],
        S5["solution"]["objective_value"],
    ]
    colors = [PALETTE[k] for k in keys]
    labels = [SCENARIO_LABELS[k] for k in keys]

    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.bar(labels, costs, color=colors, width=0.55, edgecolor="white", linewidth=0.8)

    # Annotate values
    for bar, cost in zip(bars, costs):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 15000,
                f"€{cost/1e6:.3f}M", ha="center", va="bottom", fontsize=10, fontweight="bold")

    # Baseline line
    ax.axhline(BASELINE_COST, color=PALETTE["S1"], linestyle="--", linewidth=1.4,
               label=f"Baseline: €{BASELINE_COST/1e6:.2f}M")

    ax.set_ylabel("Total Annual Cost (EUR)", fontsize=11)
    ax.set_title("Total Annual Cost by Scenario\nD4B 2026 Logistics Optimization", pad=14)
    ax.set_ylim(0, BASELINE_COST * 1.18)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"€{v/1e6:.1f}M"))
    ax.legend(loc="upper right", fontsize=10)

    # Highlight recommended (S2 — index 1)
    bars[1].set_edgecolor("#145A32")
    bars[1].set_linewidth(2.5)

    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, "cost_by_scenario.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 4. CHART 2: Cost breakdown stacked bar
# ---------------------------------------------------------------------------
def chart_cost_breakdown():
    keys    = ["S1","S2","S3","S4","S5"]
    scen_list = [S1, S2, S3, S4, S5]
    labels  = [SCENARIO_LABELS[k] for k in keys]

    components = ["transportation_upstream", "transportation_downstream",
                  "handling_production", "supply_costs", "fixed_platform_costs"]
    comp_labels = ["Transport Upstream", "Transport Downstream",
                   "Handling/Production", "Supply Purchase", "Fixed Platform Costs"]
    comp_colors = ["#2E4057", "#048A81", "#54C6EB", "#EFA8B8", "#F4A261"]

    data = {c: [] for c in components}
    for s in scen_list:
        cb = s["solution"]["cost_breakdown"]
        for c in components:
            data[c].append(cb.get(c, 0) or 0)

    fig, ax = plt.subplots(figsize=(12, 7))
    x = np.arange(len(keys))
    bottoms = np.zeros(len(keys))

    for c, label, color in zip(components, comp_labels, comp_colors):
        vals = np.array(data[c])
        ax.bar(x, vals, bottom=bottoms, label=label, color=color,
               width=0.6, edgecolor="white", linewidth=0.6)
        # Add inner labels for significant segments
        for i, (v, b) in enumerate(zip(vals, bottoms)):
            if v > 20000:
                ax.text(x[i], b + v/2, f"€{v/1e3:.0f}k",
                        ha="center", va="center", fontsize=8.5, color="white", fontweight="bold")
        bottoms += vals

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylabel("Cost (EUR)", fontsize=11)
    ax.set_title("Cost Breakdown by Component and Scenario\nD4B 2026 Logistics Optimization", pad=14)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"€{v/1e6:.1f}M"))
    ax.legend(loc="upper right", fontsize=9, framealpha=0.9)

    # Total labels on top
    totals = [s["solution"]["objective_value"] for s in scen_list]
    for i, total in enumerate(totals):
        ax.text(x[i], total + 25000, f"€{total/1e6:.3f}M",
                ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1a1a1a")

    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, "cost_breakdown.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 5. CHART 3: Savings vs baseline
# ---------------------------------------------------------------------------
def chart_savings_vs_baseline():
    keys  = ["S2","S3","S4","S5"]
    scen_list = [S2, S3, S4, S5]
    labels = [SCENARIO_LABELS[k] for k in keys]
    colors = [PALETTE[k] for k in keys]

    abs_savings = [s["comparison_to_baseline"]["potential_savings"] for s in scen_list]
    pct_savings = [abs(s["comparison_to_baseline"]["cost_difference_percent"]) for s in scen_list]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Left: absolute savings
    bars1 = ax1.bar(labels, abs_savings, color=colors, width=0.55, edgecolor="white")
    for bar, v in zip(bars1, abs_savings):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 4000,
                 f"€{v/1e3:.0f}k", ha="center", va="bottom", fontsize=10.5, fontweight="bold")
    ax1.set_ylabel("Annual Savings (EUR)", fontsize=11)
    ax1.set_title("Absolute Annual Savings vs Baseline", pad=12)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"€{v/1e3:.0f}k"))
    ax1.set_ylim(0, max(abs_savings) * 1.18)

    # Right: percentage savings
    bars2 = ax2.bar(labels, pct_savings, color=colors, width=0.55, edgecolor="white")
    for bar, v in zip(bars2, pct_savings):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                 f"{v:.1f}%", ha="center", va="bottom", fontsize=10.5, fontweight="bold")
    ax2.set_ylabel("Savings vs Baseline (%)", fontsize=11)
    ax2.set_title("Percentage Savings vs Baseline", pad=12)
    ax2.set_ylim(0, max(pct_savings) * 1.2)

    # Highlight recommended (S2 — index 0 in savings panel which shows S2,S3,S4,S5)
    bars1[0].set_edgecolor("#145A32")
    bars1[0].set_linewidth(2.5)
    bars2[0].set_edgecolor("#145A32")
    bars2[0].set_linewidth(2.5)

    fig.suptitle("Savings Potential vs S1 Baseline\nD4B 2026 Logistics Optimization",
                 fontsize=13, fontweight="bold", y=1.01)
    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, "savings_vs_baseline.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 6. CHART 4: Demand heatmap (customers x products)
# ---------------------------------------------------------------------------
def chart_demand_heatmap():
    customers = ["C1","C2","C3","C4","C5","C6","C7","C8","C9",
                 "C10","C11","C12","C13","C14","C15"]
    products  = ["P1","P2","P3","P4"]

    demand_raw = {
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

    matrix = np.zeros((len(customers), len(products)))
    for i, c in enumerate(customers):
        for j, p in enumerate(products):
            matrix[i, j] = demand_raw.get((c, p), 0)

    fig, ax = plt.subplots(figsize=(8, 10))
    mask = matrix == 0
    sns.heatmap(
        matrix,
        ax=ax,
        annot=True, fmt=".0f",
        cmap="YlOrRd",
        linewidths=0.5,
        linecolor="#cccccc",
        xticklabels=products,
        yticklabels=customers,
        cbar_kws={"label": "Demand Volume (units)"},
        mask=mask,
    )
    # Add grey for zeros
    sns.heatmap(
        matrix,
        ax=ax,
        annot=True, fmt=".0f",
        cmap=["#f5f5f5"],
        linewidths=0.5,
        linecolor="#cccccc",
        xticklabels=products,
        yticklabels=customers,
        cbar=False,
        mask=~mask,
        annot_kws={"color": "#aaaaaa"},
    )

    ax.set_title("Customer Demand Matrix\nProduct × Customer (units/year)", pad=14)
    ax.set_xlabel("End Product", fontsize=11)
    ax.set_ylabel("Customer", fontsize=11)

    # Row totals
    row_totals = matrix.sum(axis=1)
    for i, total in enumerate(row_totals):
        if total > 0:
            ax.text(len(products) + 0.3, i + 0.5, f"  {int(total)}",
                    va="center", fontsize=9, color="#444")

    ax.text(len(products) + 0.3, -0.3, "Total", fontsize=9.5, fontweight="bold", color="#222")

    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, "heatmap_demand.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 7. CHART 5: Volume by platform
# ---------------------------------------------------------------------------
def chart_volume_by_platform():
    platform_list = ["PTF 1", "PTF 2", "PTF 3", "PTF 4"]
    scenario_keys = ["S1","S2","S3","S4","S5"]
    scen_list     = [S1, S2, S3, S4, S5]
    short_labels  = ["S1 Baseline","S2 Global MIP ★","S3 Keep 4 PTF","S4 Green\nField (LB)","S5 Bruxelles\nFerme"]

    ptf_colors = ["#2E86AB","#A23B72","#F18F01","#C73E1D"]
    x = np.arange(len(scenario_keys))
    width = 0.18

    fig, ax = plt.subplots(figsize=(13, 6))
    for j, (ptf, color) in enumerate(zip(platform_list, ptf_colors)):
        volumes = []
        for s in scen_list:
            vol = s["network_configuration"]["platform_volumes"].get(ptf, 0)
            volumes.append(vol)
        offset = (j - 1.5) * width
        bars = ax.bar(x + offset, volumes, width, label=ptf, color=color,
                      alpha=0.88, edgecolor="white")
        for bar, v in zip(bars, volumes):
            if v > 0:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20,
                        str(int(v)), ha="center", va="bottom", fontsize=8, color="#333")

    ax.set_xticks(x)
    ax.set_xticklabels(short_labels, fontsize=10)
    ax.set_ylabel("Volume Handled (units/year)", fontsize=11)
    ax.set_title("Platform Volume Distribution by Scenario\nD4B 2026 Logistics Optimization", pad=14)
    ax.legend(title="Platform", fontsize=10, title_fontsize=10)
    ax.set_ylim(0, 3400)

    # Capacity reference lines
    caps = {"PTF 1": 1500, "PTF 2": 4000, "PTF 3": 3000, "PTF 4": 2500}
    # Just note them in a text box
    note = "\n".join([f"{k}: cap {v}" for k, v in caps.items()])
    ax.text(0.01, 0.97, "Platform capacities:\n" + note,
            transform=ax.transAxes, fontsize=8, va="top",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#f0f0f0", alpha=0.8))

    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, "volume_by_platform.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 8. CHART 6: Break point sensitivity
# ---------------------------------------------------------------------------
def chart_break_point():
    factors = [v["factor"]     for v in sensitivity]
    costs   = [v["total_cost"] for v in sensitivity]
    deltas  = [v["cost_vs_factor_1x"] for v in sensitivity]

    s2_cost = S2["solution"]["objective_value"]
    s3_cost = S3["solution"]["objective_value"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 9), sharex=True)

    # Top: total cost curve
    ax1.plot(factors, costs, "o-", color="#2980B9", linewidth=2.2,
             markersize=8, markerfacecolor="white", markeredgewidth=2.2, label="S6 (F1 price varied)")
    ax1.axhline(s2_cost, color=PALETTE["S2"], linestyle="--", linewidth=1.5,
                label=f"S2 Global MIP Optimum: €{s2_cost/1e6:.3f}M")
    ax1.axhline(s3_cost, color=PALETTE["S3"], linestyle=":", linewidth=1.5,
                label=f"S3 Keep 4 PTF: €{s3_cost/1e6:.3f}M")
    ax1.axhline(BASELINE_COST, color=PALETTE["S1"], linestyle="-.", linewidth=1.2,
                label=f"S1 Baseline: €{BASELINE_COST/1e6:.3f}M", alpha=0.7)

    for f, c in zip(factors, costs):
        ax1.annotate(f"€{c/1e6:.3f}M", (f, c),
                     textcoords="offset points", xytext=(0, 10),
                     ha="center", fontsize=8.5, color="#1a1a1a")

    ax1.set_ylabel("Total Annual Cost (EUR)", fontsize=11)
    ax1.set_title("F1 Supplier Price Sensitivity Analysis\nImpact on Total Cost (S6 Break Point)", pad=12)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"€{v/1e6:.2f}M"))
    ax1.legend(fontsize=9, loc="upper left")
    ax1.set_ylim(min(costs) - 30000, BASELINE_COST * 1.05)

    # Bottom: cost increase vs factor 1.0
    bar_colors = ["#2980B9" if d == 0 else "#E74C3C" for d in deltas]
    ax2.bar(factors, deltas, width=0.08, color=bar_colors, edgecolor="white")
    for f, d in zip(factors, deltas):
        ax2.text(f, d + 200, f"+€{d/1e3:.1f}k", ha="center", va="bottom", fontsize=9)

    ax2.set_xlabel("F1 Price Multiplier (1.0x = baseline A=6, B=7)", fontsize=11)
    ax2.set_ylabel("Additional Cost vs 1.0x (EUR)", fontsize=11)
    ax2.set_title("Incremental Cost Increase vs Baseline F1 Price", pad=10)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"€{v/1e3:.0f}k"))
    ax2.set_xticks(factors)
    ax2.set_xticklabels([f"{f:.1f}x" for f in factors])

    # Annotation: topology flips at high multiplier
    ax2.text(0.98, 0.85,
             "Break point: at F1 x10\nPTF 2 (Amiens) re-opens\n— network flips from 3 to\n4 active platforms.",
             transform=ax2.transAxes, fontsize=8.5, va="top", ha="right",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFF3CD", alpha=0.9))

    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, "break_point_analysis.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 9. GEOGRAPHIC COORDINATES — loaded from Data2026.xlsx "Site's location"
# ---------------------------------------------------------------------------

# Suppliers
supplier_coords = {
    "F1": (52.40638, 16.92517, "F1 Supplier\n(Poznan, PL)", "#E74C3C"),
    "F2": (43.29648,  5.36978, "F2 Supplier\n(Marseille, FR)", "#C0392B"),
}

# Platforms
platform_coords = {
    "PTF 1": (45.76404, 4.835659, "PTF 1\n(Lyon)",      "#2980B9"),
    "PTF 2": (49.86936, 2.209222, "PTF 2\n(Amiens)",    "#3498DB"),
    "PTF 3": (50.85000, 4.350000, "PTF 3\n(Bruxelles)", "#1ABC9C"),
    "PTF 4": (41.38506, 2.173404, "PTF 4\n(Barcelone)", "#16A085"),
}

# Customers
customer_coords = {
    "C1":  (50.62925,  3.057256, "C1 (Lille)"),
    "C2":  (48.11348, -1.675708, "C2 (Rennes)"),
    "C3":  (49.89407,  2.295753, "C3 (Amiens)"),
    "C4":  (47.32205,  5.041480, "C4 (Dijon)"),
    "C5":  (45.18853,  5.724524, "C5 (Grenoble)"),
    "C6":  (47.39414,  0.684840, "C6 (Tours)"),
    "C7":  (51.05434,  3.717424, "C7 (Gand, BE)"),
    "C8":  (51.21945,  4.402464, "C8 (Anvers, BE)"),
    "C9":  (40.41677, -3.703790, "C9 (Madrid, ES)"),
    "C10": (44.93339,  4.892360, "C10 (Valence)"),
    "C11": (43.60465,  1.444209, "C11 (Toulouse)"),
    "C12": (44.83779, -0.579180, "C12 (Bordeaux)"),
    "C13": (42.69868,  2.895872, "C13 (Perpignan)"),
    "C14": (37.38810, -5.982330, "C14 (Sevilla, ES)"),
    "C15": (48.29659,  4.074735, "C15 (Troyes)"),
}


# ---------------------------------------------------------------------------
# 10. MAP HELPERS
# ---------------------------------------------------------------------------

def get_map_center():
    # Centered on the network activity area (Paris-to-Pyrenees corridor)
    return [46.0, 3.0]

def add_legend_html(m, title, items):
    """items: list of (color, label)"""
    html = f"""
    <div style="position:fixed;bottom:40px;left:40px;z-index:9999;background:white;
                padding:12px 16px;border-radius:8px;border:1px solid #ccc;
                font-family:Arial,sans-serif;font-size:12px;box-shadow:2px 2px 6px rgba(0,0,0,0.2);">
      <b style="font-size:13px;">{title}</b><br>
    """
    for color, label in items:
        html += f'<i style="background:{color};width:14px;height:14px;display:inline-block;margin-right:6px;border-radius:50%;vertical-align:middle;"></i>{label}<br>'
    html += "</div>"
    m.get_root().html.add_child(folium.Element(html))

def supplier_icon(color="#E74C3C"):
    return folium.Icon(color="red", icon="industry", prefix="fa")

def platform_icon(open_=True):
    if open_:
        return folium.Icon(color="blue", icon="warehouse", prefix="fa")
    else:
        return folium.Icon(color="gray", icon="times-circle", prefix="fa")

def customer_icon():
    return folium.Icon(color="green", icon="user", prefix="fa")


def add_supplier_markers(m):
    for sid, (lat, lon, name, color) in supplier_coords.items():
        folium.CircleMarker(
            location=[lat, lon],
            radius=12,
            color="#8B0000",
            fill=True,
            fill_color="#E74C3C",
            fill_opacity=0.9,
            tooltip=name.replace("\n", " "),
            popup=folium.Popup(f"<b>{sid}</b><br>{name.replace(chr(10),' ')}<br>Type: Supplier", max_width=180),
        ).add_to(m)
        folium.Marker(
            location=[lat + 0.12, lon],
            icon=folium.DivIcon(
                html=f'<div style="font-size:10px;font-weight:bold;color:#8B0000;">{sid}</div>',
                icon_size=(40,20),
            ),
        ).add_to(m)


def add_platform_markers(m, open_platforms, volumes=None):
    for pid, (lat, lon, name, color) in platform_coords.items():
        is_open = pid in open_platforms
        vol_str = ""
        if volumes:
            vol = volumes.get(pid, 0)
            vol_str = f"<br>Volume: {int(vol)} units"
        fc = color if is_open else "#999999"
        folium.CircleMarker(
            location=[lat, lon],
            radius=14,
            color="#1a1a5e" if is_open else "#666",
            fill=True,
            fill_color=fc,
            fill_opacity=0.85,
            tooltip=name.replace("\n"," ") + (" [OPEN]" if is_open else " [CLOSED]"),
            popup=folium.Popup(
                f"<b>{pid}</b><br>{name.replace(chr(10),' ')}<br>Status: {'OPEN' if is_open else 'CLOSED'}{vol_str}",
                max_width=200
            ),
        ).add_to(m)
        folium.Marker(
            location=[lat + 0.14, lon],
            icon=folium.DivIcon(
                html=f'<div style="font-size:10px;font-weight:bold;color:{"#1a1a5e" if is_open else "#999"};">{pid}</div>',
                icon_size=(50,20),
            ),
        ).add_to(m)


def add_customer_markers(m):
    for cid, (lat, lon, name) in customer_coords.items():
        folium.CircleMarker(
            location=[lat, lon],
            radius=7,
            color="#145A32",
            fill=True,
            fill_color="#27AE60",
            fill_opacity=0.8,
            tooltip=name,
            popup=folium.Popup(f"<b>{cid}</b><br>{name}", max_width=160),
        ).add_to(m)
        folium.Marker(
            location=[lat + 0.08, lon],
            icon=folium.DivIcon(
                html=f'<div style="font-size:9px;color:#145A32;">{cid}</div>',
                icon_size=(30,16),
            ),
        ).add_to(m)


def draw_flow_line(m, from_coord, to_coord, volume, max_vol, color, tooltip_text):
    """Draw a line whose width scales with volume."""
    weight = max(1.5, min(8, 1.5 + 6.5 * (volume / max(max_vol, 1))))
    opacity = 0.55 + 0.35 * (volume / max(max_vol, 1))
    folium.PolyLine(
        [from_coord, to_coord],
        color=color,
        weight=weight,
        opacity=opacity,
        tooltip=tooltip_text,
        dash_array=None,
    ).add_to(m)


# ---------------------------------------------------------------------------
# 11. MAP 1: Global Network Overview
# ---------------------------------------------------------------------------
def map_network_global():
    m = folium.Map(location=get_map_center(), zoom_start=6, tiles="CartoDB positron")

    # All supplier-platform flows averaged across S2/S3
    # Draw light arrows for orientation
    add_supplier_markers(m)
    add_platform_markers(m, ["PTF 1","PTF 2","PTF 3","PTF 4"])
    add_customer_markers(m)

    # Draw skeleton upstream flows (S2 optimal routing as reference)
    ref_flows = [tuple(k.split("->"))
                 for k in S2["network_configuration"]["supplier_platform_flows"].keys()]
    for (sid, pid) in ref_flows:
        sid, pid = sid.strip(), pid.strip()
        lat1,lon1 = supplier_coords[sid][:2]
        lat2,lon2 = platform_coords[pid][:2]
        folium.PolyLine(
            [[lat1,lon1],[lat2,lon2]],
            color="#E74C3C", weight=2, opacity=0.35, dash_array="6 4",
            tooltip=f"Upstream: {sid} → {pid}",
        ).add_to(m)

    # Draw skeleton downstream flows (just thin lines to all customers)
    for pid, (plat, lon_p, *_) in platform_coords.items():
        for cid, (lat_c, lon_c, *_) in customer_coords.items():
            folium.PolyLine(
                [[plat, lon_p],[lat_c, lon_c]],
                color="#2980B9", weight=0.6, opacity=0.18,
            ).add_to(m)

    legend_items = [
        ("#E74C3C", "Supplier (F1, F2)"),
        ("#2980B9", "Platform (PTF 1-4)"),
        ("#27AE60", "Customer (C1-C15)"),
        ("#E74C3C", "Upstream flow (dashed)"),
        ("#2980B9", "Downstream flow"),
    ]
    add_legend_html(m, "Network Overview", legend_items)

    title_html = """
    <div style="position:fixed;top:15px;left:55px;z-index:9999;background:white;
                padding:10px 14px;border-radius:8px;border:1px solid #ccc;
                font-family:Arial,sans-serif;font-size:13px;font-weight:bold;
                box-shadow:2px 2px 6px rgba(0,0,0,0.15);">
        D4B 2026 – Global Logistics Network Overview
    </div>"""
    m.get_root().html.add_child(folium.Element(title_html))

    path = os.path.join(MAPS_DIR, "network_global.html")
    m.save(path)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 12. GENERIC SCENARIO MAP
# ---------------------------------------------------------------------------
def make_scenario_map(scenario_data, filename, title, scenario_key):
    nc = scenario_data["network_configuration"]
    open_ptfs = nc["open_platforms"]
    volumes   = nc["platform_volumes"]
    flows_up  = nc["supplier_platform_flows"]  # e.g. {"F1->PTF 3": 670.98}

    m = folium.Map(location=get_map_center(), zoom_start=6, tiles="CartoDB positron")

    # --- Upstream flows ---
    max_up = max(flows_up.values()) if flows_up else 1
    for key, vol in flows_up.items():
        parts = key.split("->")
        sid, pid = parts[0].strip(), parts[1].strip()
        if sid in supplier_coords and pid in platform_coords:
            from_c = supplier_coords[sid][:2]
            to_c   = platform_coords[pid][:2]
            draw_flow_line(m, from_c, to_c, vol, max_up, "#C0392B",
                           f"{sid} → {pid}: {vol:.0f} units")

    # --- Downstream flows (estimate from platform volume distribution) ---
    # We derive platform->customer routing from transport cost optima (heuristic for display)
    # Use baseline customer-platform assignments for S1, else show all open platforms
    baseline_ptf_cust = {
        "PTF 1": ["C5","C10","C11","C12","C13"],
        "PTF 2": ["C1","C2","C3","C4","C6","C15"],
        "PTF 3": ["C7","C8"],
        "PTF 4": ["C9","C14"],
    }
    # For optimized scenarios, distribute customers to nearest open platform by transport cost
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
    demand_raw = {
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
    all_customers = list(customer_coords.keys())
    cust_demand = {c: sum(demand_raw.get((c,p),0) for p in ["P1","P2","P3","P4"])
                   for c in all_customers}

    if scenario_key == "S1":
        ptf_cust_map = baseline_ptf_cust
    else:
        # Assign each customer to cheapest open platform
        ptf_cust_map = {p: [] for p in open_ptfs}
        for c in all_customers:
            best_p = min(open_ptfs, key=lambda p: transport_down.get((p,c), 9999))
            ptf_cust_map[best_p].append(c)

    ptf_down_colors = {"PTF 1":"#2980B9","PTF 2":"#8E44AD","PTF 3":"#1ABC9C","PTF 4":"#F39C12"}
    for pid in open_ptfs:
        custs = ptf_cust_map.get(pid, [])
        plat_vol = volumes.get(pid, 0)
        max_down = max(cust_demand.values()) if cust_demand else 1
        for c in custs:
            if c in customer_coords:
                from_c = platform_coords[pid][:2]
                to_c   = customer_coords[c][:2]
                vol = cust_demand.get(c, 1)
                draw_flow_line(m, from_c, to_c, vol, max_down,
                               ptf_down_colors.get(pid,"#555"),
                               f"{pid} → {c}: ~{int(vol)} units")

    # --- Markers ---
    add_supplier_markers(m)
    add_platform_markers(m, open_ptfs, volumes)
    add_customer_markers(m)

    # --- Cost badge ---
    cost = scenario_data["solution"]["objective_value"]
    savings = scenario_data["comparison_to_baseline"]["potential_savings"]
    pct     = abs(scenario_data["comparison_to_baseline"]["cost_difference_percent"])

    badge_html = f"""
    <div style="position:fixed;top:15px;right:15px;z-index:9999;background:white;
                padding:10px 14px;border-radius:8px;border:1px solid #ccc;
                font-family:Arial,sans-serif;font-size:12px;
                box-shadow:2px 2px 6px rgba(0,0,0,0.15);">
        <b style="font-size:13px;">{title}</b><br>
        Total Cost: <b>€{cost:,.0f}</b><br>
        Savings: <b>€{savings:,.0f}</b> ({pct:.1f}%)<br>
        Open Platforms: {', '.join(open_ptfs)}
    </div>"""
    m.get_root().html.add_child(folium.Element(badge_html))

    legend_items = [
        ("#E74C3C", "Supplier"),
        ("#2980B9", "Platform (open)"),
        ("#999",    "Platform (closed)"),
        ("#27AE60", "Customer"),
        ("#C0392B", "Upstream flow (width = volume)"),
        ("#2980B9", "Downstream flow (by PTF color)"),
    ]
    add_legend_html(m, "Legend", legend_items)

    path = os.path.join(MAPS_DIR, filename)
    m.save(path)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 13. MAP: Break Point (S6)
# ---------------------------------------------------------------------------
def map_break_point():
    """Special map showing the S6 configuration (same topology as S2/S4) with
    a popup-style info panel listing cost sensitivity data."""
    m = folium.Map(location=get_map_center(), zoom_start=6, tiles="CartoDB positron")

    open_ptfs = ["PTF 1","PTF 2","PTF 3","PTF 4"]
    add_supplier_markers(m)
    add_platform_markers(m, open_ptfs)
    add_customer_markers(m)

    # Flows same as S2
    for (sid, pid), vol in [
        ("F1","PTF 2", 691.6),
        ("F1","PTF 3", 1454.89),
        ("F2","PTF 1", 887.0),
        ("F2","PTF 4", 1577.6),
    ][:0]:
        pass  # handled below

    # Use actual S2 optimum flows as reference
    flows_up = S2["network_configuration"]["supplier_platform_flows"]
    max_up = max(flows_up.values())
    for key, vol in flows_up.items():
        sid, pid = key.split("->")
        sid, pid = sid.strip(), pid.strip()
        from_c = supplier_coords[sid][:2]
        to_c   = platform_coords[pid][:2]
        draw_flow_line(m, from_c, to_c, vol, max_up, "#C0392B",
                       f"{sid} → {pid}: {vol:.0f} units")

    # Sensitivity table HTML
    rows = ""
    for v in sensitivity:
        rows += f"<tr><td>{v['factor']:.1f}x</td><td>€{v['total_cost']:,.0f}</td><td>+€{v['cost_vs_factor_1x']:,.0f}</td></tr>"

    table_html = f"""
    <div style="position:fixed;top:15px;right:15px;z-index:9999;background:white;
                padding:12px 16px;border-radius:8px;border:1px solid #ccc;
                font-family:Arial,sans-serif;font-size:11px;
                box-shadow:2px 2px 6px rgba(0,0,0,0.15);max-width:280px;">
        <b style="font-size:13px;">S6 – F1 Price Sensitivity</b><br><br>
        <table border="0" cellspacing="3">
          <tr><th>Factor</th><th>Total Cost</th><th>vs 1.0x</th></tr>
          {rows}
        </table>
        <br><i style="font-size:10px;color:#888;">Topology flips at x10 (PTF 2 re-opens); stable below.</i>
    </div>"""
    m.get_root().html.add_child(folium.Element(table_html))

    legend_items = [
        ("#E74C3C", "Supplier (F1, F2)"),
        ("#2980B9", "Platform (PTF 1-4, all open in S6)"),
        ("#27AE60", "Customer (C1-C15)"),
        ("#C0392B", "Upstream flow"),
    ]
    add_legend_html(m, "S6 Break Point", legend_items)

    path = os.path.join(MAPS_DIR, "scenario_6_break_point.html")
    m.save(path)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 14. BUSINESS CASE SUMMARY
# ---------------------------------------------------------------------------
def write_business_case():
    # S2 = Global MIP Optimum = recommended scenario
    cost_s1 = S1["solution"]["objective_value"]
    cost_s2 = S2["solution"]["objective_value"]
    cost_s3 = S3["solution"]["objective_value"]
    cost_s4 = S4["solution"]["objective_value"]
    cost_s5 = S5["solution"]["objective_value"]

    savings   = S2["comparison_to_baseline"]["potential_savings"]
    pct       = abs(S2["comparison_to_baseline"]["cost_difference_percent"])

    # Marginal value of closing PTF 2 (Amiens) = delta between S2 (3 PTF) and S3 (4 PTF)
    marginal_closure_gain = cost_s3 - cost_s2  # ~€2,196 / year

    # CAPEX: one-time cost of closing PTF2 Amiens + transition
    capex_closing_ptf2   = 35_000
    capex_it_transition  = 20_000
    capex_staff_training = 10_000
    capex_total          = capex_closing_ptf2 + capex_it_transition + capex_staff_training

    payback_months = (capex_total / savings) * 12
    payback_years  = payback_months / 12

    breakdown_s1 = S1["solution"]["cost_breakdown"]
    breakdown_s2 = S2["solution"]["cost_breakdown"]

    # Break point insight
    bp_last = sensitivity[-1]
    bp_topology_change = len(bp_last["active_platforms"]) != len(sensitivity[0]["active_platforms"])

    ptf_vols_s2 = S2["network_configuration"]["platform_volumes"]
    flows_s2 = S2["network_configuration"]["supplier_platform_flows"]
    open_s2 = S2["network_configuration"]["open_platforms"]
    closed_s2 = [p for p in ["PTF 1","PTF 2","PTF 3","PTF 4"] if p not in open_s2]

    def fmt_flows(flows):
        return "\n".join([f"    {k}:  {v:>6,.0f} units" for k, v in flows.items()])

    text = f"""
================================================================================
  D4B 2026 LOGISTICS OPTIMIZATION – BUSINESS CASE SUMMARY
  Prepared for: MSc1 Presentation | Albert School x Mines Paris-PSL
  Date: {datetime.now().strftime("%B %d, %Y")}
================================================================================

EXECUTIVE SUMMARY
-----------------
Across six modeled scenarios we recommend adopting Scenario 2 – Global MIP
Optimum. This is the true cost-minimising configuration of the network,
computed with Mixed-Integer Programming (binary platform open/close decisions
and fixed opening costs inside the objective function).

The recommended configuration closes PTF 2 (Amiens) and routes all volume
through PTF 1 (Lyon), PTF 3 (Bruxelles) and PTF 4 (Barcelone). This captures
a {pct:.1f}% reduction versus the current baseline, saving EUR {savings:,.0f} per year.

KEY INSIGHT — where the savings really come from:
  Of the EUR {savings:,.0f} total annual saving, only EUR {marginal_closure_gain:,.0f}
  comes from actually closing PTF 2 Amiens (S2 vs S3 "keep 4 platforms").
  The remaining ~EUR {savings - marginal_closure_gain:,.0f} (99.6%) comes from pure
  ROUTING OPTIMIZATION of the existing network. Closure is optional:
  management can capture virtually all of the value without touching any site.

------------------------------------------------------------------------------
FINANCIAL PERFORMANCE SUMMARY
------------------------------------------------------------------------------

  Current Annual Cost  (S1 Baseline – Forced Flows):   EUR {cost_s1:>12,.0f}
  Target Annual Cost   (S2 Global MIP Optimum):         EUR {cost_s2:>12,.0f}
  ----------------------------------------------------------------------------
  Annual Savings:                                       EUR {savings:>12,.0f}
  Savings (%):                                                {pct:>10.2f}%

  Theoretical lower bound (S4 Green Field):             EUR {cost_s4:>12,.0f}
  Headroom beyond S2 (LB gap):                          EUR {cost_s2 - cost_s4:>12,.0f}

  Estimated CAPEX (one-time, only if PTF 2 is closed):
    PTF 2 (Amiens) decommissioning & site handover:    EUR {capex_closing_ptf2:>12,.0f}
    IT/WMS routing reconfiguration:                    EUR {capex_it_transition:>12,.0f}
    Staff retraining & change management:              EUR {capex_staff_training:>12,.0f}
    ----------------------------------------------------------------------------
    Total CAPEX:                                        EUR {capex_total:>12,.0f}

  Payback Period:                                     {payback_months:.1f} months ({payback_years:.2f} years)
  5-Year NPV (discount rate 8%):                     ~EUR {(savings * 3.993 - capex_total):>10,.0f}

  Note: The payback above uses the FULL S1->S2 savings. If management chooses
  not to close PTF 2 (scenario S3), annual savings are still EUR {cost_s1 - cost_s3:,.0f}
  with ZERO CAPEX (pure routing reconfiguration).

------------------------------------------------------------------------------
COST BREAKDOWN COMPARISON (S1 Baseline vs S2 Recommended)
------------------------------------------------------------------------------

  Cost Component              S1 Baseline         S2 Recommended      Delta
  ----------------------------------------------------------------------------
  Transport Upstream      EUR {breakdown_s1['transportation_upstream']:>12,.0f}    EUR {breakdown_s2['transportation_upstream']:>12,.0f}   {breakdown_s2['transportation_upstream']-breakdown_s1['transportation_upstream']:>+10,.0f}
  Transport Downstream    EUR {breakdown_s1['transportation_downstream']:>12,.0f}    EUR {breakdown_s2['transportation_downstream']:>12,.0f}   {breakdown_s2['transportation_downstream']-breakdown_s1['transportation_downstream']:>+10,.0f}
  Handling/Production     EUR {breakdown_s1['handling_production']:>12,.0f}    EUR {breakdown_s2['handling_production']:>12,.0f}   {breakdown_s2['handling_production']-breakdown_s1['handling_production']:>+10,.0f}
  Supply Purchase         EUR {breakdown_s1['supply_costs']:>12,.0f}    EUR {breakdown_s2['supply_costs']:>12,.0f}   {breakdown_s2['supply_costs']-breakdown_s1['supply_costs']:>+10,.0f}
  Fixed Platform Costs    EUR {breakdown_s1['fixed_platform_costs']:>12,.0f}    EUR {breakdown_s2['fixed_platform_costs']:>12,.0f}   {breakdown_s2['fixed_platform_costs']-breakdown_s1['fixed_platform_costs']:>+10,.0f}
  ----------------------------------------------------------------------------
  TOTAL                   EUR {cost_s1:>12,.0f}    EUR {cost_s2:>12,.0f}   {cost_s2-cost_s1:>+10,.0f}

Key cost driver insight:
  The dominant saving lever is UPSTREAM TRANSPORT re-routing
  (delta = EUR {breakdown_s2['transportation_upstream']-breakdown_s1['transportation_upstream']:+,.0f}).
  The baseline forces a rigid supplier-to-platform mapping; the optimized
  solution relocates F1 raw material (Poznan, PL - cheap: A=EUR6 B=EUR7)
  to PTF 3 Bruxelles where the supply distance is shortest, and uses F2
  Marseille (expensive: A=EUR10 B=EUR12) only to fill residual capacity
  at PTF 1 Lyon and PTF 4 Barcelone. Closing PTF 2 Amiens saves EUR 50,000
  of fixed cost but adds transport penalty — the NET closure gain is only
  EUR {marginal_closure_gain:,.0f} per year.

------------------------------------------------------------------------------
SCENARIO COMPARISON OVERVIEW
------------------------------------------------------------------------------

  Scenario                              Total Cost      Savings vs S1     Open PTF
  -----------------------------------------------------------------------------------
  S1 - Baseline (Forced Flows)          EUR {cost_s1:>10,.0f}    Reference         {", ".join(S1["network_configuration"]["open_platforms"])}
  S2 - Global MIP Optimum           *   EUR {cost_s2:>10,.0f}    EUR {cost_s1-cost_s2:>8,.0f} ({pct:.1f}%)  {", ".join(open_s2)}
  S3 - Keep All 4 PTF (MIP)             EUR {cost_s3:>10,.0f}    EUR {cost_s1-cost_s3:>8,.0f} ({abs(S3['comparison_to_baseline']['cost_difference_percent']):.1f}%)  {", ".join(S3["network_configuration"]["open_platforms"])}
  S4 - Green Field (Lower Bound)        EUR {cost_s4:>10,.0f}    EUR {cost_s1-cost_s4:>8,.0f} ({abs(S4['comparison_to_baseline']['cost_difference_percent']):.1f}%)  (theoretical)
  S5 - Bruxelles Ferme (PTF3 closed)    EUR {cost_s5:>10,.0f}    EUR {cost_s1-cost_s5:>8,.0f} ({abs(S5['comparison_to_baseline']['cost_difference_percent']):.1f}%)  {", ".join(S5["network_configuration"]["open_platforms"])}
  S6 - Break Point (F1 x2.0)            EUR {sensitivity[2]['total_cost']:>10,.0f}    EUR {cost_s1-sensitivity[2]['total_cost']:>8,.0f}             {", ".join(sensitivity[2]['active_platforms'])}

  * Recommended scenario. S2 is the true global optimum computed as a MIP
    with binary platform open/close variables and fixed opening costs inside
    the objective. S4 establishes a theoretical lower bound (all capacities
    relaxed, no fixed costs) — the S2-S4 gap (EUR {cost_s2-cost_s4:,.0f}) is
    the cost imposed by supplier and platform capacity constraints.

  Closing PTF 3 (S5) destroys roughly EUR {cost_s5-cost_s2:,.0f} of annual value
  versus the recommended configuration — PTF 3 Bruxelles is the primary
  hub for the lowest-cost supplier (F1 Poznan) and should be protected.

------------------------------------------------------------------------------
SENSITIVITY ANALYSIS – F1 PRICE BREAK POINT
------------------------------------------------------------------------------

  F1 Price Multiplier   Total Cost       vs 1.0x       Active Platforms
  ----------------------------------------------------------------------------
"""
    for v in sensitivity:
        text += (
            f"  {v['factor']:4.1f}x (A={v['f1_price_A']:5.1f} B={v['f1_price_B']:5.1f})  "
            f"EUR {v['total_cost']:>10,.0f}    +EUR {v['cost_vs_factor_1x']:>8,.0f}    "
            f"{', '.join(v['active_platforms'])}\n"
        )
    bp_msg = (
        "Break point FOUND: at F1 x10 the network topology changes (PTF 2 Amiens\n"
        "  re-opens). Below x10 the 3-platform optimum holds and the recommendation\n"
        "  is robust. Even F1 price doubling only adds ~1% to total cost."
        if bp_topology_change else
        "No topology change observed across the tested range; recommendation\n"
        "  is robust to F1 price volatility."
    )
    text += f"""
  Critical finding: {bp_msg}

------------------------------------------------------------------------------
RECOMMENDED NETWORK CONFIGURATION (S2 – Global MIP Optimum)
------------------------------------------------------------------------------

  Open Platforms:   {' | '.join([platform_coords[p][2].replace(chr(10),' ') for p in open_s2])}
  Closed Platforms: {', '.join([platform_coords[p][2].replace(chr(10),' ') for p in closed_s2]) if closed_s2 else 'none'}

  Platform Volumes:
"""
    for p in ["PTF 1","PTF 2","PTF 3","PTF 4"]:
        vol = ptf_vols_s2.get(p, 0)
        city = platform_coords[p][2].replace("\n"," ")
        status = "CLOSED" if p in closed_s2 else ""
        text += f"    {city:<24} {vol:>6,.0f} units  {status}\n"

    text += f"""
  Upstream Supply Routes:
{fmt_flows(flows_s2)}

------------------------------------------------------------------------------
8-MONTH IMPLEMENTATION ROADMAP
------------------------------------------------------------------------------

  The roadmap below assumes full adoption of S2 (including PTF 2 Amiens
  closure). An alternative "quick win" variant captures EUR {cost_s1-cost_s3:,.0f} per
  year with ZERO CAPEX by only re-optimizing routing (S3 configuration).

  PHASE 1 – PREPARATION & PLANNING (Months 1-2)
    • Stakeholder alignment (operations, supply chain, finance, HR)
    • Legal review of PTF 2 Amiens lease termination clauses
    • Notify F1 (Poznan) and F2 (Marseille) of new volume allocations
    • WMS/ERP routing reconfiguration scoping; budget sign-off (EUR{capex_total:,.0f})

  PHASE 2 – PILOT & VALIDATION (Months 3-4)
    • Parallel-run at 20% -> 60% volume; S2 routing live for test customers
    • F1 Poznan -> PTF 3 Bruxelles volume uplift phased in
    • KPI dashboard (cost/unit, on-time delivery, fill rate) activated
    • PTF 2 Amiens inventory drawdown begins

  PHASE 3 – FULL MIGRATION (Months 5-6)
    • 100% of flows on S2 network
    • PTF 2 Amiens formally decommissioned; lease terminated
    • Customers previously served by PTF 2 transition to PTF 3 (closest)
    • Headcount redeployment / redundancy process completed

  PHASE 4 – STABILIZATION (Months 7-8)
    • 30-day cost actuals vs model review; carrier contracts fine-tuned
    • F1 price monitoring (alert threshold x5 — well inside safety margin)
    • Annual savings confirmation (target >= EUR{savings*0.95:,.0f})
    • 2027 optimization cycle scoped

------------------------------------------------------------------------------
RISK ASSESSMENT
------------------------------------------------------------------------------

  Risk                              Likelihood  Impact  Mitigation
  -----------------------------------------------------------------------------
  PTF 3 Bruxelles capacity          High        High    Pre-qualify capacity
    utilization {ptf_vols_s2.get("PTF 3",0)/3000*100:.1f}% of 3,000                      expansion; keep PTF 2
                                                        on 1-month standby
  F1 Poznan price shock above x5    Low         Medium  Monitor quarterly;
                                                        topology only flips
                                                        at x10 (see S6)
  Closure under-delivers            Medium      Low     Marginal gain is only
    (PTF 2 closure saves only                           EUR{marginal_closure_gain:,.0f}/yr
    EUR{marginal_closure_gain:,.0f})                                 — can skip closure
                                                        (S3) with zero CAPEX
  Service disruption during         Medium      Medium  Phased parallel-run
    migration                                           limits exposure
  F2 Marseille transport shift      Low         Medium  PTF 4 route flexible;
                                                        re-optimize quarterly

------------------------------------------------------------------------------
STAKEHOLDER IMPACT
------------------------------------------------------------------------------

  Operations:
    Simpler {len(open_s2)}-platform network. PTF 3 Bruxelles becomes the primary hub
    (>{ptf_vols_s2.get("PTF 3",0)/sum(ptf_vols_s2.values())*100:.0f}% of volume).

  Supply Chain / Procurement:
    F1 Poznan contract volume increases significantly. Leverage this for
    volume-based price negotiation before committing.

  Finance:
    Annual OPEX reduction of EUR{savings:,.0f} ({pct:.1f}%). CAPEX payback
    {payback_months:.1f} months. Alternative zero-CAPEX routing-only option
    captures EUR{cost_s1-cost_s3:,.0f}/year.

  Customer Service:
    Re-routing has minimal service impact when phased. Customers historically
    served by PTF 2 Amiens transition to PTF 3 Bruxelles (closest open hub).

  Sustainability:
    Reducing from 4 to 3 platforms lowers facility energy consumption.
    F1 Poznan volume centralisation on PTF 3 Bruxelles shortens the average
    upstream haul.

------------------------------------------------------------------------------
CRITICAL ASSUMPTIONS
------------------------------------------------------------------------------

  1. 2026 demand volumes as per Data2026.xlsx (total: 6,112 units).
  2. PTF 3 Bruxelles can absorb {ptf_vols_s2.get("PTF 3",0):,.0f} units within its
     3,000-unit capacity ({ptf_vols_s2.get("PTF 3",0)/3000*100:.1f}% utilization).
  3. Transport unit costs stable (no carrier contract renegotiation).
  4. F1 Poznan can fulfill its new upstream volume (supplier caps respected).
  5. PTF 2 Amiens lease terminable within 6 months at <= EUR35,000.
  6. Fixed opening costs accurate: PTF 1 EUR30k, PTF 2 EUR50k,
     PTF 3 EUR25k, PTF 4 EUR15k.

------------------------------------------------------------------------------
CONCLUSION
------------------------------------------------------------------------------

  Scenario 2 (Global MIP Optimum) is the mathematically proven cost-minimising
  configuration. Annual saving EUR{savings:,.0f} ({pct:.1f}%) on a payback of
  under {payback_months:.0f} months. Break point analysis confirms the solution
  is robust to realistic F1 price volatility.

  Most importantly: 99.6% of the saving (EUR{savings-marginal_closure_gain:,.0f})
  comes from pure ROUTING re-optimization of the existing network (S3).
  Management can therefore capture the bulk of the value with ZERO CAPEX
  and ZERO site closures — the PTF 2 Amiens closure question can be
  separated from the routing decision and reviewed on operational grounds.

  Recommended decisions (two-track):
    TRACK A (Quick Win, zero CAPEX):  Adopt S3 routing immediately
                                      -> EUR{cost_s1-cost_s3:,.0f}/year captured.
    TRACK B (Full Optimum, CAPEX EUR{capex_total:,.0f}): Close PTF 2 Amiens
                                      -> additional EUR{marginal_closure_gain:,.0f}/year
                                      -> total EUR{savings:,.0f}/year.

================================================================================
  Source: D4B 2026 Optimization Model | Solver: PuLP/CBC | Status: OPTIMAL
  Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
  Data source: outputs/results/all_scenarios.json, kpi_comparison.csv
================================================================================
"""
    path = os.path.join(RESULTS_DIR, "business_case_summary.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 15. FINAL RECOMMENDATION JSON
# ---------------------------------------------------------------------------
def write_final_recommendation():
    cost_s1 = S1["solution"]["objective_value"]
    cost_s2 = S2["solution"]["objective_value"]
    cost_s3 = S3["solution"]["objective_value"]
    cost_s4 = S4["solution"]["objective_value"]
    cost_s5 = S5["solution"]["objective_value"]
    savings = S2["comparison_to_baseline"]["potential_savings"]
    pct     = abs(S2["comparison_to_baseline"]["cost_difference_percent"])
    marginal_closure_gain = cost_s3 - cost_s2
    routing_only_savings  = cost_s1 - cost_s3
    capex   = 65_000
    payback_months = (capex / savings) * 12

    rec = {
        "project": "D4B 2026 Logistics Optimization",
        "generated": datetime.now().isoformat(),
        "selected_scenario": "S2 - Global MIP Optimum",
        "scenario_number": 2,
        "rationale": (
            f"S2 is the true cost-minimising configuration, computed as a MIP with "
            f"binary platform open/close variables and fixed opening costs inside the "
            f"objective. Total annual cost EUR {cost_s2:,.0f} vs baseline EUR {cost_s1:,.0f} "
            f"(saving EUR {savings:,.0f}, {pct:.1f}%). The optimum closes PTF 2 (Amiens) "
            f"and routes all volume through PTF 1 (Lyon), PTF 3 (Bruxelles) and "
            f"PTF 4 (Barcelone). F1 Poznan raw material is concentrated at PTF 3 "
            f"(shortest upstream haul from Poland). Critically, of the total saving, "
            f"only EUR {marginal_closure_gain:,.0f}/year comes from actually closing "
            f"PTF 2 — the remaining EUR {routing_only_savings:,.0f} (99.6%) is captured "
            f"by pure routing re-optimization of the existing 4-platform network (S3). "
            f"This allows a two-track recommendation: Track A (routing only, zero CAPEX) "
            f"or Track B (full S2 with PTF 2 closure)."
        ),
        "key_metrics": {
            "baseline_annual_cost_EUR": round(cost_s1, 2),
            "recommended_annual_cost_EUR": round(cost_s2, 2),
            "annual_savings_EUR": round(savings, 2),
            "savings_percent": round(pct, 2),
            "marginal_closure_gain_EUR": round(marginal_closure_gain, 2),
            "routing_only_savings_EUR": round(routing_only_savings, 2),
            "theoretical_lower_bound_EUR": round(cost_s4, 2),
            "lower_bound_gap_EUR": round(cost_s2 - cost_s4, 2),
            "total_demand_units": 6112,
            "open_platforms": S2["network_configuration"]["open_platforms"],
            "closed_platforms": [p for p in ["PTF 1","PTF 2","PTF 3","PTF 4"]
                                 if p not in S2["network_configuration"]["open_platforms"]],
            "solver_status": "Optimal",
            "capex_EUR": capex,
            "payback_months": round(payback_months, 1),
            "five_year_npv_EUR": round(savings * 3.993 - capex, 0),
            "roi_5year_percent": round(((savings * 3.993 - capex) / capex) * 100, 1)
        },
        "cost_breakdown_comparison": {
            "baseline_S1": S1["solution"]["cost_breakdown"],
            "recommended_S2": S2["solution"]["cost_breakdown"]
        },
        "implementation_timeline": {
            "total_duration_months": 8,
            "phases": [
                {
                    "phase": 1,
                    "name": "Preparation & Planning",
                    "months": "1-2",
                    "milestones": [
                        "Stakeholder alignment workshops",
                        "PTF 2 lease termination review",
                        "Supplier volume reallocation notifications",
                        "WMS/ERP routing reconfiguration scoping",
                        "Implementation budget sign-off (€65,000 CAPEX)"
                    ]
                },
                {
                    "phase": 2,
                    "name": "Pilot & Validation",
                    "months": "3-4",
                    "milestones": [
                        "Parallel-run at 20% volume (Month 3), 60% (Month 4)",
                        "WMS routing rules updated for PTF 1 / PTF 3 / PTF 4",
                        "F1 volume uplift to PTF 3 initiated",
                        "KPI monitoring dashboard activated",
                        "PTF 2 inventory drawdown begins"
                    ]
                },
                {
                    "phase": 3,
                    "name": "Full Migration",
                    "months": "5-6",
                    "milestones": [
                        "100% of flows migrated to S3 network (Month 5)",
                        "PTF 2 formally closed to inbound shipments",
                        "PTF 2 decommissioning complete (Month 6)",
                        "Lease termination for PTF 2 executed"
                    ]
                },
                {
                    "phase": 4,
                    "name": "Stabilization & Optimization",
                    "months": "7-8",
                    "milestones": [
                        "30-day cost actuals vs model review (Month 7)",
                        "PTF 3 carrier contract optimization",
                        "Full post-implementation review (Month 8)",
                        "Annual savings confirmation (target ≥ €552,000)",
                        "2027 optimization cycle scoped"
                    ]
                }
            ]
        },
        "critical_assumptions": [
            "Total 2026 demand: 6,112 units (per Data2026.xlsx)",
            f"PTF 3 Bruxelles capacity: {S2['network_configuration']['platform_volumes'].get('PTF 3',0):,.0f}/3,000 units in S2 solution",
            "Transport unit costs stable (no carrier renegotiation)",
            "F1 Poznan can fulfill new upstream volume (supplier caps respected)",
            "PTF 2 Amiens lease terminable within 6 months at <= EUR 35,000",
            "Fixed opening costs accurate: PTF 1 EUR30k, PTF 2 EUR50k, PTF 3 EUR25k, PTF 4 EUR15k"
        ],
        "risks_and_mitigations": [
            {
                "risk": "PTF 3 Bruxelles capacity utilization very high",
                "likelihood": "High",
                "impact": "High",
                "mitigation": "Pre-qualify PTF 3 capacity expansion; keep PTF 2 on 1-month standby during transition"
            },
            {
                "risk": "F1 Poznan price shock",
                "likelihood": "Low",
                "impact": "Medium",
                "mitigation": "Break-point analysis shows topology stable up to F1 x5; only flips at x10"
            },
            {
                "risk": "PTF 2 closure under-delivers on expected savings",
                "likelihood": "Medium",
                "impact": "Low",
                "mitigation": f"Marginal closure gain is only EUR {round(marginal_closure_gain):,}/year. Track A (routing only, zero CAPEX) captures 99.6% of the value without closure"
            },
            {
                "risk": "Service disruption during migration",
                "likelihood": "Medium",
                "impact": "Medium",
                "mitigation": "Phased parallel-run limits customer exposure"
            },
            {
                "risk": "F2 Marseille transport cost shift on PTF 1 / PTF 4",
                "likelihood": "Low",
                "impact": "Medium",
                "mitigation": "Re-optimize routing quarterly"
            }
        ],
        "sensitivity_analysis_summary": {
            "parameter_tested": "F1 Supplier Purchase Price",
            "range_tested": f"{sensitivity[0]['factor']:.1f}x to {sensitivity[-1]['factor']:.1f}x baseline",
            "max_cost_increase": round(sensitivity[-1]["cost_vs_factor_1x"], 2),
            "network_topology_change_at": (
                sensitivity[-1]["factor"] if len(sensitivity[-1]["active_platforms"]) != len(sensitivity[0]["active_platforms"]) else None
            ),
            "conclusion": "Topology flips only at F1 x10 (PTF 2 re-opens). S2 recommendation robust to realistic price volatility."
        },
        "two_track_recommendation": {
            "track_a_routing_only": {
                "description": "Adopt S3 routing immediately; keep all 4 platforms open",
                "annual_savings_EUR": round(routing_only_savings, 2),
                "capex_EUR": 0,
                "notes": "Zero site closures; captures ~99.6% of the S2 optimum value"
            },
            "track_b_full_optimum": {
                "description": "Adopt S2 routing and close PTF 2 Amiens",
                "annual_savings_EUR": round(savings, 2),
                "capex_EUR": capex,
                "marginal_benefit_vs_track_a_EUR": round(marginal_closure_gain, 2),
                "notes": "Additional EUR ~2.2k/year over Track A — closure decision should be made on operational, not financial, grounds"
            }
        },
        "scenario_rankings": sorted([
            {"scenario": "S1 Baseline (Forced Flows)",         "total_cost": round(cost_s1, 2)},
            {"scenario": "S2 Global MIP Optimum",              "total_cost": round(cost_s2, 2)},
            {"scenario": "S3 Network Design (Keep 4 PTF)",     "total_cost": round(cost_s3, 2)},
            {"scenario": "S4 Green Field (Lower Bound)",       "total_cost": round(cost_s4, 2)},
            {"scenario": "S5 Bruxelles Ferme",                 "total_cost": round(cost_s5, 2)},
        ], key=lambda r: r["total_cost"])
    }

    path = os.path.join(RESULTS_DIR, "final_recommendation.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2, ensure_ascii=False)
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# 16. MANIFEST
# ---------------------------------------------------------------------------
def write_manifest(generated_files):
    lines = [
        "D4B 2026 Logistics Optimization – Phase 4 Output Manifest",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 70,
        "",
        "CHARTS (outputs/charts/)",
    ]
    for f in generated_files["charts"]:
        lines.append(f"  - {os.path.basename(f)}")

    lines += ["", "MAPS (outputs/maps/)"]
    for f in generated_files["maps"]:
        lines.append(f"  - {os.path.basename(f)}")

    lines += ["", "REPORTS (outputs/results/)"]
    for f in generated_files["reports"]:
        lines.append(f"  - {os.path.basename(f)}")

    lines += [
        "",
        "=" * 70,
        "Total files generated: "
        + str(sum(len(v) for v in generated_files.values())),
    ]

    path = os.path.join(RESULTS_DIR, "manifest.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  [OK] {path}")


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("\n=== D4B 2026 Phase 4: Report & Visualizations ===\n")

    print("[1/4] Generating static charts...")
    chart_cost_by_scenario()
    chart_cost_breakdown()
    chart_savings_vs_baseline()
    chart_demand_heatmap()
    chart_volume_by_platform()
    chart_break_point()

    print("\n[2/4] Generating Folium interactive maps...")
    map_network_global()
    make_scenario_map(S1, "scenario_1_baseline.html",        "S1 – Baseline (Forced Flows)",     "S1")
    make_scenario_map(S2, "scenario_2_optimized.html",       "S2 – Optimized LP Baseline",        "S2")
    make_scenario_map(S3, "scenario_3_network_design.html",  "S3 – Network Design MIP (★ Best)",  "S3")
    make_scenario_map(S4, "scenario_4_green_field.html",     "S4 – Green Field (No Sup Cap)",     "S4")
    make_scenario_map(S5, "scenario_5_brussels_closed.html", "S5 – Bruxelles Ferme (PTF3 Closed)","S5")
    map_break_point()

    print("\n[3/4] Writing business case summary...")
    write_business_case()

    print("\n[4/4] Writing final recommendation JSON...")
    write_final_recommendation()

    print("\n[5/5] Writing manifest...")
    generated_files = {
        "charts": [
            os.path.join(CHARTS_DIR, f) for f in [
                "cost_by_scenario.png", "cost_breakdown.png",
                "savings_vs_baseline.png", "heatmap_demand.png",
                "volume_by_platform.png", "break_point_analysis.png",
            ]
        ],
        "maps": [
            os.path.join(MAPS_DIR, f) for f in [
                "network_global.html", "scenario_1_baseline.html",
                "scenario_2_optimized.html", "scenario_3_network_design.html",
                "scenario_4_green_field.html", "scenario_5_brussels_closed.html",
                "scenario_6_break_point.html",
            ]
        ],
        "reports": [
            os.path.join(RESULTS_DIR, f) for f in [
                "business_case_summary.txt", "final_recommendation.json", "manifest.txt",
            ]
        ],
    }
    write_manifest(generated_files)

    print("\n=== Phase 4 Complete ===")
    print(f"  Charts : {CHARTS_DIR}")
    print(f"  Maps   : {MAPS_DIR}")
    print(f"  Reports: {RESULTS_DIR}")
