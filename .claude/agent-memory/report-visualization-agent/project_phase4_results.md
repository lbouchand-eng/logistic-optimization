---
name: D4B Phase 4 Results & Recommendation
description: Selected scenario, key metrics, cost drivers, and implementation details from Phase 4 reporting
type: project
---

## Selected Scenario: S3 – Network Design (MIP Platform Selection)

S3 achieves the lowest total annual cost of all scenarios by closing PTF 2 (Paris) and concentrating flows through PTF 1 (Lille), PTF 3 (Brussels), PTF 4 (Dijon).

**Why:** MIP binary platform selection eliminates PTF 2's €50,000 fixed cost and enables F1's cheap raw materials (A=€6, B=€7) to be routed to PTF 3 at high volume (2,190 units vs 671 in baseline).

**How to apply:** Any future re-run or updated scenario should benchmark against S3 as the current optimum.

## Key Financial Metrics

| Metric | Value |
|---|---|
| S1 Baseline Annual Cost | €1,931,047 |
| S3 Recommended Annual Cost | €1,378,533 |
| Annual Savings | €552,514 |
| Savings % | 28.6% |
| Total CAPEX | €65,000 |
| Payback Period | ~1.4 months |
| 5-Year NPV (8%) | ~€2,140,000 |

## Cost Driver Insights

- Dominant saving: upstream transport -€487,394 (routing F1 instead of F2 to more platforms)
- Fixed cost saving: -€50,000 (PTF 2 closure eliminates its opening cost)
- PTF 3 Brussels is the primary hub (2,975/3,000 capacity = 99.2% utilization — tight margin)

## Network Configuration (S3)

- Open: PTF 1 (Lille, 1,500 units), PTF 3 (Brussels, 2,975 units), PTF 4 (Dijon, 1,637 units)
- Closed: PTF 2 (Paris, 0 units)
- Upstream flows: F1→PTF3 (2,190), F2→PTF1 (838), F2→PTF4 (1,578)

## Sensitivity Analysis (F1 Price Break Point)

F1 price can be doubled (2.0x baseline) with only €14,075 additional cost (+1.0%). No network topology change occurs across the 1.0x–2.0x range. Recommendation is robust.

## Critical Assumptions

1. 2026 demand total: 6,112 units (Data2026.xlsx)
2. PTF 3 can absorb 2,975 units (99.2% of 3,000 cap)
3. Transport unit costs stable
4. F1 can fulfill 2,190 upstream units (vs 671 baseline)
5. PTF 2 lease terminable ≤ 6 months at ≤ €35,000

## 8-Month Implementation Timeline

- Phase 1 (M1-2): Planning, stakeholder alignment, WMS scoping
- Phase 2 (M3-4): Pilot parallel-run 20% → 60% volume
- Phase 3 (M5-6): Full migration, PTF 2 decommissioning
- Phase 4 (M7-8): Stabilization, post-implementation review

## Output Files Generated (2026-04-13)

Charts: cost_by_scenario.png, cost_breakdown.png, savings_vs_baseline.png, heatmap_demand.png, volume_by_platform.png, break_point_analysis.png

Maps: network_global.html, scenario_1_baseline.html through scenario_6_break_point.html

Reports: business_case_summary.txt, final_recommendation.json, manifest.txt
