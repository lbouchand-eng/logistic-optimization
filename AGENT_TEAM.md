# Agent Team — D4B 2026 Logistics Optimization

## Team Structure

Four specialized agents work sequentially through the D4B project phases:

```
┌──────────────────────────────────────────────────────────────┐
│  Claude Code Agent Team — D4B Supply Chain Optimization      │
└──────────────────────────────────────────────────────────────┘

AGENT 1: DATA AGENT (Phase 1)
├─ Task: Load & validate Data2026.xlsx
├─ Input: Excel workbook
├─ Output: data_validation_report.txt
└─ Status: READY (no blockers)

         ↓ (depends on Agent 1 completion)

AGENT 2: BASELINE AGENT (Phase 2)
├─ Task: Build LP baseline & optimized models
├─ Input: data_validation_report.txt
├─ Output: baseline_results.json
└─ Status: BLOCKED (waiting on Agent 1)

         ↓ (depends on Agent 2 completion)

AGENT 3: SCENARIOS AGENT (Phase 3) **PARALLELIZABLE**
├─ Task: Run 6 scenarios
├─ Sub-agents:
│  ├─ Network Design Agent (MIP: 4 platforms)
│  ├─ Green Field Agent (no constraints)
│  ├─ Brussels Closed Agent (PTF3 forced)
│  └─ Break Point Agent (F1 price loop)
├─ Input: baseline_results.json
├─ Output: all_scenarios.json, kpi_comparison.csv
└─ Status: BLOCKED (waiting on Agent 2)

         ↓ (depends on Agent 3 completion)

AGENT 4: REPORT AGENT (Phase 4)
├─ Task: Generate charts, maps, business case
├─ Input: all_scenarios.json
├─ Output: /charts/, /maps/, business_case_summary.txt
└─ Status: BLOCKED (waiting on Agent 3)
```

---

## How to Run

### Quick Start: Sequential Mode (Safest)

```bash
# Step 1: View tasks
/list

# Step 2: Claim & run Phase 1
/task 1 assign @me
/agent Data Agent for D4B: Validate Data2026.xlsx

# Step 3: When Phase 1 completes, claim & run Phase 2
/task 2 assign @me
/agent Baseline Agent for D4B: Build LP models

# Step 4: When Phase 2 completes, claim & run Phase 3
/task 3 assign @me
/agent Scenarios Agent for D4B: Run 6 scenarios

# Step 5: When Phase 3 completes, claim & run Phase 4
/task 4 assign @me
/agent Report Agent for D4B: Generate reports & charts
```

### Advanced: Parallel Scenario Execution

Phase 3 can spawn multiple agents in parallel:

```bash
/task 3 assign @me

# Launch 3 agents in parallel (they all report to Task #3)
/agent Network Design Agent for D4B [blocking scenario]
/agent Green Field Agent for D4B [blocking scenario]
/agent Break Point Agent for D4B [blocking scenario]

# All 3 complete → Phase 4 unlocked
```

---

## Agent Descriptions (for /agent command)

Copy-paste any of these to spawn an agent:

### Agent 1: Data Validation
```
You are the Data Agent for the D4B 2026 Supply Chain Optimization project.
Location: E:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2

Your task (Phase 1):
1. Open Data2026.xlsx and examine all 8 sheets
2. Validate data structure:
   - Site's location: 2 suppliers, 4 platforms, ~10 clients
   - Product: 2 materials (A, B) + 3 finished products (P1, P2, P3)
   - Suppliers sheet: costs, capacities
   - Plateform sheet: costs, capacities, opening costs
   - Process sheet: BOM coefficients (materials per product)
   - Customers Demand: demand per client per product
   - Transport cost: platform→client unit costs
   - Base line: current network flows
3. Check for data quality issues (negatives, NaNs, inconsistencies)
4. Print a summary of findings
5. Save "data_validation_report.txt" to outputs/results/

When complete, indicate that Task #1 (Data Gathering & Validation) is ready for closure.
```

### Agent 2: Baseline Modeling
```
You are the Baseline Agent for the D4B 2026 project.
Location: E:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2

Previous agent (Data Agent) validated the data. Your task (Phase 2):
1. Build an LP model of the baseline (current) supply chain
   - Use the flows from the "Base line" sheet as constraints
   - Solve and report the baseline cost
2. Build an LP model of the global optimum (unconstrained)
   - No flow constraints
   - Solve and report the optimized cost
3. Compare: potential savings = baseline_cost - optimized_cost
4. Print cost breakdown:
   - Transport downstream (platform→client)
   - Production costs
   - Transport upstream (supplier→platform)
   - Purchase costs
5. Save "baseline_results.json" to outputs/results/ with both scenarios

When complete, indicate that Task #2 (Digital Twin) is ready for closure.
```

### Agent 3: Scenario Modeling
```
You are the Scenarios Agent for the D4B 2026 project.
Location: E:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2

Previous agent completed the baseline models. Your task (Phase 3):
Run all 6 scenarios and compare:

1. Baseline (forced current flows)
2. Optimized Baseline (global optimum, no constraints)
3. Network Design (MIP: find 4 best platforms out of 4 candidates)
4. Green Field (no supplier capacity constraints)
5. Bruxelles Fermé (PTF 3 forced closed)
6. Break Point (sensitivity: vary F1 price from 1.0x to 2.0x)

For each scenario:
- Solve the LP/MIP
- Record: total cost, cost breakdown, open platforms, volumes
- Compare: cost vs baseline, potential savings

Create a KPI comparison table (CSV format) with all scenarios.
Save "all_scenarios.json" and "kpi_comparison.csv" to outputs/results/

When complete, indicate that Task #3 (Scenario Modeling) is ready for closure.
```

### Agent 4: Report & Visualization
```
You are the Report Agent for the D4B 2026 project.
Location: E:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2

All scenario modeling complete. Your task (Phase 4):
1. Select the best feasible scenario (lowest cost that is optimal)
2. Generate visualizations:
   - Cost breakdown bar chart (all scenarios)
   - Savings vs baseline chart
   - Demand heatmap (product × client)
   - Volume by platform chart
   - Break point sensitivity chart (F1 price)
3. Generate interactive Folium maps:
   - Network overview (all sites)
   - One map per scenario showing flows
4. Print business case:
   - Current annual cost
   - Target annual cost
   - Annual savings (EUR and %)
   - Estimated CAPEX (opening costs for new platforms)
   - Payback period
   - Deployment roadmap (8-month timeline)
5. Save all outputs to:
   - outputs/charts/ (PNG files)
   - outputs/maps/ (HTML Folium maps)
   - outputs/results/ (business_case_summary.txt, final_recommendation.json)

When complete, indicate that Task #4 (Recommendation & Presentation) is complete.
```

---

## Status Check

At any point, run:
```
/list
```

You'll see something like:
```
#1 [COMPLETED] Phase 1: Data Gathering & Validation
#2 [IN_PROGRESS] Phase 2: Digital Twin - Baseline & Optimized Models
#3 [PENDING] Phase 3: Scenario Modeling & Analysis (blocked by #2)
#4 [PENDING] Phase 4: Recommendation & Presentation Assets (blocked by #3)
```

---

## File Handoff Flow

```
Data2026.xlsx
     ↓ (Agent 1)
data_validation_report.txt
     ↓ (Agent 2)
baseline_results.json
     ↓ (Agent 3)
all_scenarios.json
kpi_comparison.csv
     ↓ (Agent 4)
charts/
maps/
business_case_summary.txt
final_recommendation.json
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Task X is blocked" | Previous task hasn't completed. Check `/task X-1 show` |
| Agent can't find Excel file | Verify path: E:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2\Data2026.xlsx |
| Agent fails partway | Mark task incomplete, investigate error, re-claim task & retry |
| Need to re-run a phase | Mark the task incomplete (e.g., `/task 2 incomplete`), then re-claim it |
| Want to restart entire project | `/task 1-4 reset` (marks all pending again) |

---

## Next Step

**Run this now to get started:**
```
/task 1 assign @me
```

Then read AGENT_SETUP.md for detailed workflow instructions.

Good luck! 🚀
