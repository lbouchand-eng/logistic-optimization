---
name: Phase 3 Scenario Modeling Results
description: Completed scenario results, cost values, platform selections, and key insights for all 6 D4B 2026 scenarios
type: project
---

Phase 3 executed on 2026-04-13. All 6 scenarios solved to Optimality with PuLP CBC solver.

**Baseline used for comparison:** S1 Forced Baseline = 1,931,047.18 EUR (all 4 platforms open)

**Scenario Results:**
| # | Scenario | Total Cost (EUR) | vs S1 | Platforms Open |
|---|---|---|---|---|
| S1 | Baseline (Forced Flows) | 1,931,047.18 | 0.0% | PTF1, PTF2, PTF3, PTF4 |
| S2 | Optimized Baseline (Global LP) | 1,380,728.94 | -28.5% | PTF1, PTF2, PTF3, PTF4 |
| S3 | Network Design (MIP) | 1,378,532.97 | -28.6% | PTF1, PTF3, PTF4 |
| S4 | Green Field (No Supplier Cap) | 1,380,728.94 | -28.5% | PTF1, PTF2, PTF3, PTF4 |
| S5 | Bruxelles Ferme (PTF3 Closed) | 1,506,257.38 | -22.0% | PTF1, PTF2, PTF4 |
| S6 | Break Point x1.0 (baseline) | 1,380,728.94 | -28.5% | All 4 |
| S6 | Break Point x2.0 (F1 doubled) | 1,394,803.44 | -27.8% | All 4 |

**Key Findings:**
- Maximum savings vs Baseline: 552,514 EUR (S3 Network Design)
- MIP Network Design closes PTF 2 (Amiens, 50k EUR fixed cost) and routes its volume to PTF 3 + PTF 4
- Green Field = Optimized Baseline: supplier capacity is not the binding constraint (total supply 8,700 vs demand 6,112)
- PTF 3 closure (Bruxelles Ferme) costs +125,528 EUR vs Optimized Baseline — Brussels is valuable due to low transport cost to Belgian customers
- F1 price sensitivity is very low: doubling F1 price adds only 14,074 EUR (+1.0%) because F2 absorbs the demand shift
- Break point never forces a network topology change even at 2.0x F1 price — the system absorbs it through F2

**Why:** Critical to understand for Phase 4 recommendations — the main cost driver is not supplier prices but upstream transport routing. The baseline forced flows pay a massive 471k EUR transport penalty vs the optimum.

**How to apply:** Use S3 (Network Design) as the recommended scenario — closes PTF2, saves 552k EUR, leverages lowest-cost PTF4 (Barcelona, 2 EUR/unit production) and PTF3 (Brussels, 3 EUR/unit) cluster.
