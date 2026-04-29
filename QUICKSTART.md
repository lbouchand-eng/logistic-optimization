# Quick Start Guide (5 Minutes)

Get the project running in 5 minutes with this minimal setup guide.

---

## ⚡ TL;DR

```bash
# 1. Clone & enter project
git clone https://github.com/lbouchand-eng/logistic-optimization.git
cd logistic-optimization

# 2. Create & activate virtual environment
python -m venv venv
source venv/Scripts/activate    # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run all phases
python scenario_modeling.py          # 1-minute solver
python phase4_report.py              # Generate charts & maps

# 5. View results
# Open: outputs/results/business_case_summary.txt
# Or: outputs/maps/scenario_1_baseline.html
```

---

## 🎯 First Run: Understanding the Output

### Run Phase 3 (Core Solver)

```bash
python scenario_modeling.py
```

**Expected output** (console):
```
Solving S1 - Baseline (Forced Current Flows)... OPTIMAL ✓
Solving S2 - Global MIP Optimum... OPTIMAL ✓
Solving S3 - Network Design (Keep all 4 PTF)... OPTIMAL ✓
Solving S4 - Green Field (Lower Bound)... OPTIMAL ✓
Solving S5 - Bruxelles Fermée (PTF3 Closed)... OPTIMAL ✓
Solving S6 - Break Point Sensitivity... OPTIMAL ✓
```

**Check result:**
```bash
cat outputs/results/all_scenarios.json | head -50
# Should show S1 cost: 1811047.0
# Should show S2 cost: 1260729.0 (cheaper!)
```

### Run Phase 4 (Generate Visualizations)

```bash
python phase4_report.py
```

**Expected output:**
- 6 PNG charts in `outputs/charts/`
- 7 HTML interactive maps in `outputs/maps/`
- Business case summary in `outputs/results/`

**View an interactive map:**
```bash
# On Windows (from PowerShell):
start outputs/maps/network_global.html

# On macOS/Linux:
open outputs/maps/network_global.html
```

---

## 📊 Key Results You'll See

### Total Costs by Scenario

| Scenario | Cost | vs Baseline |
|----------|------|------------|
| S1 Baseline | €1,811,047 | — |
| **S2 Optimal ⭐** | **€1,260,729** | **-€550,318 (30.4%)** |
| S3 Network Design | €1,260,729 | -€550,318 (30.4%) |
| S4 Green Field | €1,259,168 | -€551,879 (30.5%) |

### KPIs Comparison

| Metric | S1 | S2 | Improvement |
|--------|----|----|-------------|
| Total km | 4,872,357 | 4,462,478 | -8.4% |
| Upstream km | 3,248,933 | 2,701,524 | -16.8% |
| Cost/km | €371.51 | €282.66 | -23.9% |

---

## 🔍 Understanding the 4 Phases

### Phase 1: KPI Computation (Optional for first run)
```bash
python phase1_kpi_enhanced.py
# Computes km parcourus (haversine distance) and cost-to-serve
# Takes: 30 seconds
```

### Phase 2: Decomposition Analysis (Optional for first run)
```bash
python phase2_subproblems.py
# Shows why joint optimization beats sequential optimization
# Takes: 20 seconds
# Key insight: €67K (5.1%) benefit from coupling
```

### Phase 3: Solve All 6 Scenarios ⭐ (MUST RUN)
```bash
python scenario_modeling.py
# Core solver: LP/MIP optimization
# Takes: 60 seconds
# Outputs: all_scenarios.json with complete solutions
```

### Phase 4: Generate Reports & Charts (MUST RUN)
```bash
python phase4_report.py
# Creates charts, maps, and business case narrative
# Takes: 45 seconds
# Outputs: 6 PNG charts + 7 HTML maps + summary.txt
```

---

## 📁 What Gets Generated

After running phases 3 & 4, you'll have:

```
outputs/
├── results/
│   ├── all_scenarios.json          # ← Main result file
│   ├── business_case_summary.txt   # ← Read this!
│   ├── kpi_comparison.csv          # ← Metrics table
│   └── ...
├── charts/
│   ├── cost_by_scenario.png        # ← Bar chart
│   ├── cost_breakdown.png          # ← Waterfall
│   ├── savings_vs_baseline.png
│   └── ...
└── maps/
    ├── network_global.html         # ← All sites
    ├── scenario_1_baseline.html    # ← Current state
    ├── scenario_2_optimized.html   # ← Optimal solution
    └── ...
```

---

## 🎓 Common First Questions

### Q: Why is S2 cheaper than S1?
**A:** S2 allows intelligent routing. Instead of F2→PTF1 (€269.50/unit), it uses F1→PTF3 (€114.92/unit), saving €155/unit × volume.

### Q: Does S2 require closing any platforms?
**A:** No! Both S1 and S2 keep all 4 platforms open. The savings come purely from re-routing, not from closures.

### Q: What's the "break point" (S6)?
**A:** It shows at what F1 price multiplier the optimal solution would change. Currently stable 1.0x–10.0x.

### Q: Can I modify scenarios?
**A:** Yes! Edit the `SCENARIOS` dict in `scenario_modeling.py` (lines 18–120) and re-run. It auto-solves all.

### Q: How do I use this for the presentation?
**A:** Use `presentation_outline.md` as your slide deck, and include the charts + maps as visuals.

---

## 🛠️ Common Tasks

### Task: Run only Phase 3 (fastest)
```bash
python scenario_modeling.py
# 1 minute ✓
```

### Task: Generate charts & maps only
```bash
python phase4_report.py
# 45 seconds ✓
```

### Task: Recompute all KPIs
```bash
python phase1_kpi_enhanced.py && python phase2_subproblems.py
# 50 seconds ✓
```

### Task: View the business case
```bash
cat outputs/results/business_case_summary.txt
# Read on terminal ✓
```

### Task: Export results to CSV
```bash
# Already created: outputs/results/kpi_comparison.csv
cat outputs/results/kpi_comparison.csv
```

---

## ❌ If Something Goes Wrong

### "ModuleNotFoundError"
```bash
source venv/Scripts/activate
pip install -r requirements.txt
```

### "Data2026.xlsx not found"
- Ensure `Data2026.xlsx` is in the project root
- Check you're running from correct directory: `cd logistic-optimization`

### Solver doesn't converge
- Rare. Try: `python scenario_modeling.py` (fresh run)
- If persists: check `Data2026.xlsx` isn't corrupted

---

## 📚 Next Steps

1. **Read the business case:** `cat outputs/results/business_case_summary.txt`
2. **Check the numbers:** `cat outputs/results/kpi_comparison.csv`
3. **Review architecture:** Read [ARCHITECTURE.md](ARCHITECTURE.md)
4. **Build presentation:** Use [presentation_outline.md](presentation_outline.md)

---

## 🎯 Success Checklist

- ✅ Python installed (`python --version` shows 3.8+)
- ✅ Virtual environment created & activated (`(venv)` visible in terminal)
- ✅ Dependencies installed (`pip list` shows pulp, pandas, etc.)
- ✅ Phase 3 runs without error (`scenario_modeling.py` completes)
- ✅ Phase 4 generates charts (`outputs/charts/` has 6 PNG files)
- ✅ Results viewable (`cat outputs/results/business_case_summary.txt` shows €550K savings)

---

**Estimated Total Time:** 5 minutes ⏱️  
**Status:** Ready to present! 🎉

For detailed documentation, see [README.md](README.md) or [SETUP.md](SETUP.md).
