# 📚 Documentation Index

**Complete navigation guide for the D4B 2026 Logistics Optimization project.**

Start here to find what you're looking for!

---

## 🎯 Quick Navigation

### **I just cloned the repo. Where do I start?**
1. Read [README.md](README.md) (5 min) — Project overview
2. Follow [QUICKSTART.md](QUICKSTART.md) (5 min) — Get code running
3. View [presentation_outline.md](presentation_outline.md) — See results

### **I want to understand the technical architecture**
1. [ARCHITECTURE.md](ARCHITECTURE.md) (30 min) — Deep dive into all 4 phases

### **I want to extend or modify the project**
1. [CONTRIBUTING.md](CONTRIBUTING.md) (20 min) — Contribution guidelines
2. [ARCHITECTURE.md](ARCHITECTURE.md) (reference) — Code structure

### **I'm setting up my local environment**
1. [SETUP.md](SETUP.md) (10 min) — Step-by-step installation

### **I'm pushing this to GitHub**
1. [GITHUB_SETUP.md](GITHUB_SETUP.md) (15 min) — GitHub initialization

### **I'm looking for a specific file or function**
Jump to [File Directory](#-file-directory) section below

---

## 📖 Documentation by Purpose

### Getting Started (First Time Users)

| Document | Time | Purpose |
|----------|------|---------|
| [README.md](README.md) | 5 min | Project overview, key results, tech stack |
| [QUICKSTART.md](QUICKSTART.md) | 5 min | Run code in 5 minutes |
| [SETUP.md](SETUP.md) | 10 min | Detailed installation & troubleshooting |

### Understanding the Project

| Document | Time | Purpose |
|----------|------|---------|
| [presentation_outline.md](presentation_outline.md) | 10 min | Slide deck with all numbers |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 30 min | Deep technical dive, data flow, algorithms |
| [logistics_optimization_projet.md](logistics_optimization_projet.md) | 5 min | Project context (course info) |

### Contributing & Extending

| Document | Time | Purpose |
|----------|------|---------|
| [CONTRIBUTING.md](CONTRIBUTING.md) | 20 min | How to add scenarios, KPIs, fix bugs |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 30 min | Code patterns, variable naming, structure |

### Repository Management

| Document | Time | Purpose |
|----------|------|---------|
| [GITHUB_SETUP.md](GITHUB_SETUP.md) | 15 min | Initialize GitHub, team setup, workflows |
| [.gitignore](.gitignore) | — | Files to exclude from git |

---

## 📁 File Directory

### 📄 Documentation Files

| File | Purpose | Key Sections |
|------|---------|--------------|
| **README.md** | Project overview & quick start | Overview, 4 phases, canonical results, tech stack |
| **SETUP.md** | Installation & environment | Python setup, dependencies, troubleshooting |
| **QUICKSTART.md** | 5-minute quick start | TL;DR, first run, common tasks |
| **ARCHITECTURE.md** | Technical deep dive | All 4 phases, data flow, optimization models |
| **CONTRIBUTING.md** | Contribution guidelines | Add scenarios, fix bugs, code quality, workflow |
| **GITHUB_SETUP.md** | GitHub initialization | Create repo, push code, team onboarding |
| **INDEX.md** | This file | Navigation guide |
| **presentation_outline.md** | Slide deck | 14 slides with all numbers (Marp format) |
| **logistics_optimization_projet.md** | Course context | Project background, requirements |

### 🐍 Python Scripts (Phases 1–4)

| File | Phase | Purpose | Lines | Key Function |
|------|-------|---------|-------|--------------|
| **scenario_modeling.py** | Phase 3 | Core LP/MIP solver (6 scenarios) | ~350 | `build_and_solve()` at line ~125 |
| **phase1_kpi_enhanced.py** | Phase 1 | Data validation + KPI computation | ~250 | `solve_with_flows()` |
| **phase2_subproblems.py** | Phase 2 | Decomposition analysis (down/up/global LP) | ~300 | `solve_downstream()`, `solve_upstream()`, `solve_global()` |
| **phase4_report.py** | Phase 4 | Charts, maps, business case | ~400 | Chart generation + map creation + narrative |

### 📊 Input Data

| File | Purpose | Sheets | Key Info |
|------|---------|--------|----------|
| **Data2026.xlsx** | Input data for optimization | 8 | Demand, supply costs, BOM, transport costs, capacities |

### 📋 Configuration Files

| File | Purpose |
|------|---------|
| **requirements.txt** | Python dependencies (PuLP, pandas, matplotlib, folium, etc.) |
| **.gitignore** | Files excluded from git (venv, outputs, etc.) |

### 📁 Output Directories (Generated on First Run)

| Directory | Contents | Purpose |
|-----------|----------|---------|
| **outputs/results/** | JSON, CSV, TXT files | Scenario solutions, KPIs, business case |
| **outputs/charts/** | PNG images | 6 matplotlib charts |
| **outputs/maps/** | HTML files | 7 interactive Folium maps |

---

## 🎯 Common Questions & Answers

### Q: Where are the canonical costs?
**A:** [README.md](README.md) line ~120, also in [presentation_outline.md](presentation_outline.md)

### Q: How do I add a new scenario?
**A:** [CONTRIBUTING.md](CONTRIBUTING.md) → "Task 1: Add a New Scenario"

### Q: What's the mathematical formulation?
**A:** [ARCHITECTURE.md](ARCHITECTURE.md) → "Phase 3: Scenario Modeling" section

### Q: How do I run just Phase 3?
**A:** [QUICKSTART.md](QUICKSTART.md) → "Common Tasks" section

### Q: What are the 4 phases?
**A:** [README.md](README.md) → "The 4-Phase Methodology" section

### Q: Why is cost different from my run?
**A:** Check [ARCHITECTURE.md](ARCHITECTURE.md) → "Fixed Costs Treatment" (variable costs only)

### Q: How do I set up GitHub?
**A:** [GITHUB_SETUP.md](GITHUB_SETUP.md) (complete step-by-step guide)

### Q: Where's the code explanation?
**A:** [ARCHITECTURE.md](ARCHITECTURE.md) (all 4 phases with code snippets)

### Q: How do I debug a broken phase?
**A:** [SETUP.md](SETUP.md) → "Troubleshooting" section

### Q: Can I modify Data2026.xlsx?
**A:** Yes, but notify team first (affects all scenarios) — see [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📚 Reading Paths by Role

### 👨‍💻 New Developer

1. [README.md](README.md) — Overview (5 min)
2. [QUICKSTART.md](QUICKSTART.md) — Get running (5 min)
3. [ARCHITECTURE.md](ARCHITECTURE.md) — Understand structure (30 min)
4. [CONTRIBUTING.md](CONTRIBUTING.md) — Learn to extend (20 min)
5. Try: Add a new scenario (follow CONTRIBUTING.md Task 1)

### 👔 Project Manager / Stakeholder

1. [README.md](README.md) — Overview (5 min)
2. [presentation_outline.md](presentation_outline.md) — Results (5 min)
3. [ARCHITECTURE.md](ARCHITECTURE.md) → "4-Phase Methodology" section only (10 min)

### 🎓 Course Instructor / Reviewer

1. [README.md](README.md) — Full overview (5 min)
2. [presentation_outline.md](presentation_outline.md) — Deliverable (10 min)
3. [ARCHITECTURE.md](ARCHITECTURE.md) → "Canonical Results" section (5 min)
4. Run phases locally & verify results match canonical costs

### 👥 Teammate Taking Over

1. [README.md](README.md) — Overview (5 min)
2. [QUICKSTART.md](QUICKSTART.md) — Get running (5 min)
3. [ARCHITECTURE.md](ARCHITECTURE.md) — Full deep dive (45 min)
4. [CONTRIBUTING.md](CONTRIBUTING.md) — Understand workflow (20 min)
5. Try: Modify a scenario, commit, and push

### 🚀 DevOps / GitHub Setup

1. [GITHUB_SETUP.md](GITHUB_SETUP.md) — Initialize repo (15 min)
2. [.gitignore](.gitignore) — Review exclusions
3. Push to GitHub following step-by-step guide

---

## 🔍 Find by Topic

### Optimization & Math
- **LP/MIP formulation:** [ARCHITECTURE.md](ARCHITECTURE.md) Phase 3
- **Data flow & decomposition:** [ARCHITECTURE.md](ARCHITECTURE.md) Phase 2
- **Haversine distance:** [ARCHITECTURE.md](ARCHITECTURE.md) Phase 1
- **Canonical results:** [README.md](README.md) line ~120

### Code & Implementation
- **Main solver function:** `scenario_modeling.py` line ~125
- **Data dictionaries:** `scenario_modeling.py` lines 18–120
- **KPI computation:** `phase1_kpi_enhanced.py`
- **Chart generation:** `phase4_report.py` line ~450
- **Map creation:** `phase4_report.py` line ~650

### Setup & Installation
- **Virtual environment:** [SETUP.md](SETUP.md) Step 2
- **Dependencies:** [requirements.txt](requirements.txt)
- **Troubleshooting:** [SETUP.md](SETUP.md) → "Troubleshooting" section
- **IDE setup:** [SETUP.md](SETUP.md) → "Development Tips"

### Contribution & Extension
- **Add scenario:** [CONTRIBUTING.md](CONTRIBUTING.md) Task 1
- **Add KPI:** [CONTRIBUTING.md](CONTRIBUTING.md) Task 2
- **Fix bug:** [CONTRIBUTING.md](CONTRIBUTING.md) Task 4
- **Code quality:** [CONTRIBUTING.md](CONTRIBUTING.md) → "Code Quality Standards"
- **Git workflow:** [CONTRIBUTING.md](CONTRIBUTING.md) → "Workflow for Changes"

### Business Context
- **Course info:** [logistics_optimization_projet.md](logistics_optimization_projet.md)
- **Key metrics:** [README.md](README.md) line ~120 or [presentation_outline.md](presentation_outline.md)
- **Implementation roadmap:** [ARCHITECTURE.md](ARCHITECTURE.md) Phase 4
- **Stakeholder impact:** [ARCHITECTURE.md](ARCHITECTURE.md) Phase 4

### GitHub & Collaboration
- **Initialize repo:** [GITHUB_SETUP.md](GITHUB_SETUP.md)
- **Clone for teammates:** [GITHUB_SETUP.md](GITHUB_SETUP.md) → "For Teammates: First Time Cloning"
- **Team workflows:** [CONTRIBUTING.md](CONTRIBUTING.md) → "Workflow for Changes"
- **Branching strategy:** [CONTRIBUTING.md](CONTRIBUTING.md) → "Workflow for Changes"

---

## ⏱️ Reading Time Summary

| Audience | Documents | Total Time |
|----------|-----------|-----------|
| Busy stakeholder | README.md + presentation_outline.md | 10 min |
| New developer | README.md + QUICKSTART.md + ARCHITECTURE.md | 40 min |
| Teammate taking over | README.md + QUICKSTART.md + ARCHITECTURE.md + CONTRIBUTING.md | 60 min |
| Complete mastery | All docs | 2–3 hours |

---

## 🎯 Typical User Journeys

### Journey 1: "I just cloned the repo"
```
README.md (5 min)
  ↓
QUICKSTART.md (5 min)
  ↓
python scenario_modeling.py (1 min)
  ↓
View outputs/results/business_case_summary.txt
  ↓
Done! You have results ✓
```

### Journey 2: "I want to understand everything"
```
README.md (5 min)
  ↓
QUICKSTART.md (5 min)
  ↓
ARCHITECTURE.md (30 min)
  ↓
Run all phases locally (5 min)
  ↓
You understand the system ✓
```

### Journey 3: "I want to add a new scenario"
```
CONTRIBUTING.md Task 1 (20 min)
  ↓
Edit SCENARIOS dict in scenario_modeling.py
  ↓
python scenario_modeling.py
  ↓
Verify results
  ↓
git commit & push
  ↓
New scenario live ✓
```

### Journey 4: "I want to set up GitHub"
```
GITHUB_SETUP.md (15 min)
  ↓
Follow step-by-step instructions
  ↓
git push origin main
  ↓
Repo on GitHub ✓
```

---

## 📞 When Stuck

1. **Check this INDEX** — Search for topic above
2. **Search ARCHITECTURE.md** — Most questions answered there
3. **Check CONTRIBUTING.md** — Common tasks documented
4. **Search git history** — `git log --grep="keyword"`
5. **Ask on GitHub Issues** — Create issue with context

---

## 📋 Document Checklist

- ✅ README.md — Project overview
- ✅ SETUP.md — Installation guide
- ✅ QUICKSTART.md — 5-minute start
- ✅ ARCHITECTURE.md — Technical deep dive
- ✅ CONTRIBUTING.md — Contribution guidelines
- ✅ GITHUB_SETUP.md — GitHub initialization
- ✅ INDEX.md — This file
- ✅ presentation_outline.md — Slide deck
- ✅ requirements.txt — Dependencies
- ✅ .gitignore — Git exclusions

**All documentation complete! ✅**

---

**Last Updated:** April 29, 2026  
**Status:** Project fully documented and ready for team handoff! 🎉
