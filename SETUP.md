# Setup & Installation Guide

Complete step-by-step guide to get the project running on your machine.

---

## 📋 Prerequisites

- **Python 3.8+** installed ([download](https://www.python.org/downloads/))
- **Git** for cloning the repository
- **Terminal/Command Prompt** access
- ~500 MB disk space (including virtual environment)

### Check Your Python Version

```bash
python --version
# Should show Python 3.8.x or higher
```

---

## 🔧 Installation Steps

### Step 1: Clone the Repository

```bash
git clone https://github.com/lbouchand-eng/logistic-optimization.git
cd logistic-optimization
```

### Step 2: Create Virtual Environment

A virtual environment isolates this project's dependencies from your system Python.

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

After activation, your terminal prompt should show `(venv)` prefix.

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- **PuLP 2.7.0** — Linear/mixed-integer programming solver
- **pandas** — Data manipulation
- **numpy** — Numerical computing
- **matplotlib** — Chart generation
- **folium** — Interactive maps
- **openpyxl** — Excel file reading
- **scipy** — Scientific computing

### Step 4: Verify Installation

```bash
python -c "import pulp; import pandas; import folium; print('✅ All dependencies installed!')"
```

If you see `✅ All dependencies installed!`, you're ready to go.

---

## 🚀 Running the Project

### Activate Virtual Environment (Every Session)

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### Run All Phases (5 minutes)

```bash
python phase1_kpi_enhanced.py        # KPI computation
python phase2_subproblems.py         # Decomposition analysis
python scenario_modeling.py          # Solve 6 scenarios
python phase4_report.py              # Generate visualizations
```

### Run Individual Phases

**Phase 1: KPIs**
```bash
python phase1_kpi_enhanced.py
# Outputs: 
#   - outputs/results/kpi_km_parcourus.csv
#   - outputs/results/kpi_cost_to_serve.csv
#   - outputs/results/kpi_enhanced_report.txt
```

**Phase 2: Decomposition**
```bash
python phase2_subproblems.py
# Outputs:
#   - outputs/results/phase2_subproblems.json
```

**Phase 3: Scenario Modeling** ⭐ (Core solver)
```bash
python scenario_modeling.py
# Outputs:
#   - outputs/results/all_scenarios.json
#   - outputs/results/kpi_comparison.csv
```

**Phase 4: Reports & Visualizations**
```bash
python phase4_report.py
# Outputs:
#   - outputs/results/business_case_summary.txt
#   - outputs/charts/*.png (6 charts)
#   - outputs/maps/*.html (7 interactive maps)
```

---

## 📂 Output Files

After running all phases, check `outputs/` for:

### Results Directory (`outputs/results/`)
| File | Purpose |
|------|---------|
| `all_scenarios.json` | Complete solution for all 6 scenarios |
| `kpi_comparison.csv` | Side-by-side KPI metrics |
| `business_case_summary.txt` | Full business case narrative |
| `kpi_km_parcourus.csv` | Distance-based KPIs |
| `kpi_cost_to_serve.csv` | Cost allocation by customer-product |
| `final_recommendation.json` | Structured recommendation |

### Charts Directory (`outputs/charts/`)
- `cost_by_scenario.png`
- `cost_breakdown.png`
- `savings_vs_baseline.png`
- `heatmap_demand.png`
- `volume_by_platform.png`
- `break_point_analysis.png`

### Maps Directory (`outputs/maps/`)
- `network_global.html` — All sites overview
- `scenario_1_baseline.html` through `scenario_6_break_point.html` — Per-scenario flows

---

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'pulp'"

**Solution:** Make sure virtual environment is activated:
```bash
source venv/Scripts/activate    # Windows
source venv/bin/activate        # macOS/Linux
pip install -r requirements.txt
```

### Issue: "Python command not found"

**Solution:** 
- Ensure Python is in your PATH
- Try `python3` instead of `python`
- On Windows, use full path: `C:\Python311\python.exe`

### Issue: "Permission denied" on macOS/Linux

**Solution:**
```bash
chmod +x phase*.py scenario*.py
python phase1_kpi_enhanced.py
```

### Issue: Excel file not found

**Solution:** 
- Ensure `Data2026.xlsx` is in the project root directory
- Check that the file isn't corrupted (open it manually)
- Verify file path in scripts if moved

### Issue: Solver not finding optimization solution

**Solution:**
- Check that data values in `Data2026.xlsx` are reasonable
- Verify no demand exceeds total supplier capacity
- Check console output for specific solver errors
- Try a fresh run: `rm -rf outputs && python scenario_modeling.py`

---

## 💡 Development Tips

### Creating a Fresh Virtual Environment

If your environment gets corrupted:

```bash
# Remove old environment
rm -rf venv

# Create new one
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
```

### Viewing Python Environment Details

```bash
pip list              # Show installed packages
pip show pulp         # Details on specific package
python -m pip freeze  # All packages + versions
```

### Adding New Dependencies

```bash
pip install package_name
pip freeze > requirements.txt  # Update requirements file
```

### Running in Jupyter Notebook (Optional)

```bash
pip install jupyter
jupyter notebook

# Then in a notebook cell:
import pulp
import pandas as pd
# ... your code here
```

---

## 🔄 Deactivating Virtual Environment

When done:

```bash
deactivate
```

Your terminal prompt will return to normal (no `(venv)` prefix).

---

## 📖 Next Steps

1. ✅ **Complete this setup**
2. 📖 **Read [QUICKSTART.md](QUICKSTART.md)** — Run your first scenario
3. 🏗️ **Read [ARCHITECTURE.md](ARCHITECTURE.md)** — Understand the pipeline
4. 🎯 **Modify and extend** — Add your own scenarios

---

## 🆘 Still Stuck?

- Check the **[README.md](README.md)** for project overview
- Review **[QUICKSTART.md](QUICKSTART.md)** for common tasks
- Check `requirements.txt` version compatibility with your Python version
- Open an issue on GitHub with error message + environment details

---

**Last Updated:** April 29, 2026
