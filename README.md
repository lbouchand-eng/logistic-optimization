# D4B 2026: Logistics Optimization with AI

**A prescriptive supply chain optimization project** for the MSc1 "Supply Chain & Operations Optimization with AI(s)" course at Albert School.

---

## 📋 Project Overview

This project uses **linear programming (LP) and mixed-integer programming (MIP)** to optimize a **3-echelon supply chain** network:

```
Suppliers (F1, F2)  →  Distribution Platforms (PTF1-4)  →  Customers (C1-C15)
```

**Key Results:**
- **30.4% cost reduction** from baseline (€1.81M → €1.26M)
- **8.4% logistics intensity improvement** (volume-weighted km reduction)
- **€550K annual savings** through intelligent re-routing
- **99.6% of savings** come from re-routing, not platform closures

---

## 🎯 Course Context

- **Course:** Supply Chain & Operations Optimization with AI(s) — D4B 2026
- **School:** Albert School (MSc1)
- **Instructors:** Mohamed LONGOU (Supply Chain Team Manager) & Marie DAVENNE (Optimization Consultant)
- **Deliverable:** 10–20 slide presentation with business case

---

## 📁 Project Structure

```
├── README.md                      # This file
├── ARCHITECTURE.md                # Detailed technical architecture
├── SETUP.md                       # Installation & environment setup
├── QUICKSTART.md                  # Get running in 5 minutes
│
├── Data2026.xlsx                  # Input data (demand, supply, costs, BOM)
├── requirements.txt               # Python dependencies
├── presentation_outline.md        # Slide outline with all numbers
│
├── scenario_modeling.py           # Phase 3: Core LP/MIP solver (6 scenarios)
├── phase1_kpi_enhanced.py         # Phase 1: Data validation + KPI computation
├── phase2_subproblems.py          # Phase 2: Decomposition analysis (down/up/global LP)
├── phase4_report.py               # Phase 4: Charts, maps, business case
│
├── outputs/
│   ├── results/                   # JSON/CSV/TXT analysis outputs
│   │   ├── all_scenarios.json     # Complete solution for S1-S6
│   │   ├── kpi_comparison.csv     # Side-by-side KPI metrics
│   │   ├── business_case_summary.txt
│   │   └── ... (8 files total)
│   ├── charts/                    # 6 PNG matplotlib charts
│   │   ├── cost_by_scenario.png
│   │   ├── cost_breakdown.png
│   │   └── ... (6 files total)
│   └── maps/                      # 7 interactive Folium HTML maps
│       ├── network_global.html
│       ├── scenario_1_baseline.html
│       └── ... (7 files total)
│
└── venv/                          # Python virtual environment (git-ignored)
```

---

## 🚀 Quick Start (5 minutes)

### 1. **Clone & Setup Environment**

```bash
git clone https://github.com/lbouchand-eng/logistic-optimization.git
cd logistic-optimization
python -m venv venv
source venv/Scripts/activate    # On Windows
pip install -r requirements.txt
```

### 2. **Run All Phases**

```bash
python phase1_kpi_enhanced.py        # Phase 1: KPIs (km parcourus, cost-to-serve)
python phase2_subproblems.py         # Phase 2: Decomposition analysis
python scenario_modeling.py          # Phase 3: Solve all 6 scenarios
python phase4_report.py              # Phase 4: Generate charts, maps, business case
```

All outputs saved to `outputs/` directory.

### 3. **View Results**

- **Numerical results:** Open `outputs/results/business_case_summary.txt`
- **Interactive maps:** Open `outputs/maps/scenario_1_baseline.html` in a browser
- **Charts:** View PNG files in `outputs/charts/`

---

## 📊 The 4-Phase Methodology

### **Phase 1: Data Validation & Enhanced KPIs**
- **Script:** `phase1_kpi_enhanced.py`
- **Output:** 
  - `kpi_km_parcourus.csv` — Distance-based KPIs (haversine)
  - `kpi_cost_to_serve.csv` — Cost allocation to customer-product pairs
  - `kpi_enhanced_report.txt` — Summary with insights

### **Phase 2: Digital Twin & Decomposition**
- **Script:** `phase2_subproblems.py`
- **Demonstrates:** Why joint optimization beats sequential optimization
- **Output:** 
  - `phase2_subproblems.json` — Downstream LP, Upstream LP, Global LP comparison
  - Shows €67K (5.1%) coupling benefit

### **Phase 3: Scenario Modeling**
- **Script:** `scenario_modeling.py`
- **Solves:** 6 distinct scenarios with LP/MIP
  - **S1:** Baseline (forced current flows)
  - **S2:** Global MIP optimum ⭐ (recommended)
  - **S3:** Network design (keep 4 platforms)
  - **S4:** Green field (no capacity limits)
  - **S5:** Brussels closed (PTF3 shutdown)
  - **S6:** Break point sensitivity (F1 price sweep)
- **Output:** 
  - `all_scenarios.json` — Complete solution for all scenarios
  - `kpi_comparison.csv` — Side-by-side metrics

### **Phase 4: Business Case & Visualization**
- **Script:** `phase4_report.py`
- **Outputs:**
  - **6 Charts:** Cost breakdown, savings analysis, sensitivity, demand heatmaps
  - **7 Maps:** Network topology with optimal flow visualization
  - **Narrative:** 10-section business case with ROI analysis

---

## 📈 Canonical Results (Variable Costs Only)

| Scenario | Total Cost | Savings | Open Platforms | Key Insight |
|----------|------------|---------|----------------|-------------|
| S1 | €1,811,047 | — | 1,2,3,4 | Current baseline |
| **S2** | **€1,260,729** | **30.4%** | 1,2,3,4 | ⭐ **Recommended** |
| S3 | €1,260,729 | 30.4% | 1,2,3,4 | Same cost as S2 (no benefit to close PTF2) |
| S4 | €1,259,168 | 30.5% | theoretical | Green field lower bound |
| S5 | €1,411,257 | 22.1% | 1,2,4 | Cost of closing Brussels |
| S6 | €1,387,001 | 23.4% | 1,2,3,4 | At F1 price ×10 |

**Key Insight:** 99.6% of savings (€550K) come from **intelligent re-routing**, not platform closures. The optimal strategy consolidates cheap supplier F1 material to nearest platform PTF3 (Belgium).

---

## 🔧 Technology Stack

| Component | Tool | Version |
|-----------|------|---------|
| **Optimization** | PuLP (LP/MIP solver) | 2.7.0 |
| **Data Processing** | pandas, openpyxl, numpy | Latest |
| **Visualization** | matplotlib, folium | Latest |
| **Language** | Python | 3.8+ |
| **Environment** | Virtual environment (venv) | Standard |

---

## 📚 Documentation

- **[SETUP.md](SETUP.md)** — Detailed installation & configuration
- **[QUICKSTART.md](QUICKSTART.md)** — 5-minute quick start guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** — Deep technical architecture, data flow, design patterns
- **[presentation_outline.md](presentation_outline.md)** — Marp-compatible slide deck with all numbers

---

## 🤝 For Teammates Taking Over

### Key Files to Review (in order)

1. **[QUICKSTART.md](QUICKSTART.md)** — Get the code running first
2. **[ARCHITECTURE.md](ARCHITECTURE.md)** — Understand the pipeline structure
3. **[presentation_outline.md](presentation_outline.md)** — See the key numbers
4. **scenario_modeling.py** — Read the core solver (lines 1–120 has all data)
5. **phase4_report.py** — See how results are visualized

### Critical Numbers to Know

- **Baseline cost:** €1,811,047 (all variables, no fixed platform costs)
- **Optimal cost:** €1,260,729 (S2 scenario)
- **Annual savings:** €550,318 (30.4%)
- **Most expensive route:** F2 → PTF2 (€269.50/unit)
- **Cheapest route:** F1 → PTF3 (€114.92/unit)

### Common Tasks

**Running a single phase:**
```bash
python scenario_modeling.py   # Just solve scenarios
python phase4_report.py       # Just generate charts
```

**Modifying scenarios:**
- Edit the `SCENARIOS` list in `scenario_modeling.py` (lines 18–120)
- Each scenario is a dict with params; loop auto-solves all

**Adding new KPIs:**
- Edit `phase1_kpi_enhanced.py`; it imports `build_and_solve()` from scenario_modeling

**Changing solver:**
- Edit `build_and_solve()` in `scenario_modeling.py` (~line 125)
- All phases auto-adapt to solver changes

---

## ⚠️ Important Notes

### Virtual Environment
**Always activate the virtual environment before running Python:**
```bash
source venv/Scripts/activate   # Windows
source venv/bin/activate       # macOS/Linux
```

### Fixed Costs
- **All scenarios exclude platform opening costs** (€15K–€50K per platform)
- This is a **pedagogical requirement** to focus on routing/sourcing optimization
- Variable costs only: supply purchase + transport + production

### Data File
- `Data2026.xlsx` contains 8 sheets with all input data
- Do NOT modify without coordination (impacts all scenarios)
- Backup before making changes

---

## 📞 Questions?

- **Architecture questions:** Read [ARCHITECTURE.md](ARCHITECTURE.md)
- **Setup issues:** Check [SETUP.md](SETUP.md)
- **How to run:** See [QUICKSTART.md](QUICKSTART.md)
- **Business context:** See [presentation_outline.md](presentation_outline.md)

---

## 👥 Project Team

- **Original Author:** L. Bouchand (lbouchand@albertschool.com)
- **Course Instructors:** Mohamed LONGOU & Marie DAVENNE
- **Institution:** Albert School, Paris

---

## 📝 License

This project is part of the Albert School MSc1 curriculum. Use for educational purposes within the course context.

---

**Last Updated:** April 29, 2026  
**Status:** Phase 4 complete ✅ | All scenarios solved | Ready for presentation
