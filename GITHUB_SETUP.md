# GitHub Repository Setup Instructions

This guide explains how to initialize and push the D4B 2026 project to GitHub.

---

## 🚀 Initialize the GitHub Repository

### Step 1: Create Repository on GitHub

1. Go to **[github.com/new](https://github.com/new)**
2. **Repository name:** `logistic-optimization`
3. **Description:** "MSc1 supply chain optimization project using LP/MIP — Albert School"
4. **Visibility:** Public (for team access)
5. **Initialize:** Do NOT initialize with README (we have our own)
6. Click **"Create repository"**

### Step 2: Initialize Local Git Repository

```bash
# Navigate to project directory
cd "e:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2"

# Initialize git
git init

# Add all files
git add .

# Verify what will be committed
git status
# Should show: phase1_kpi_enhanced.py, scenario_modeling.py, etc.
# Should NOT show: venv/, __pycache__, outputs/**/*.json, etc. (all in .gitignore)

# Create initial commit
git commit -m "Initial commit: D4B 2026 Logistics Optimization project

- Phase 1: Data validation & KPI computation (km parcourus, cost-to-serve)
- Phase 2: Digital Twin methodology (decomposition analysis)
- Phase 3: Scenario modeling (6 LP/MIP scenarios)
- Phase 4: Reporting & visualization (charts, maps, business case)
- 30.4% cost savings identified (€550K/year)
- Ready for team handoff"
```

### Step 3: Connect to GitHub

```bash
# Add remote (replace USERNAME and REPO with actual values)
git remote add origin https://github.com/lbouchand-eng/logistic-optimization.git

# Verify remote is set
git remote -v
# Should show:
#   origin  https://github.com/lbouchand-eng/logistic-optimization.git (fetch)
#   origin  https://github.com/lbouchand-eng/logistic-optimization.git (push)

# Set default branch
git branch -M main

# Push to GitHub
git push -u origin main
# First time: will prompt for GitHub credentials
```

---

## 📋 Pre-Push Checklist

Before pushing to GitHub, verify:

### Documentation Files
- ✅ `README.md` (overview, quick start, results)
- ✅ `SETUP.md` (installation instructions)
- ✅ `QUICKSTART.md` (5-minute guide)
- ✅ `ARCHITECTURE.md` (deep technical dive)
- ✅ `CONTRIBUTING.md` (contribution guidelines)
- ✅ `presentation_outline.md` (slide deck)
- ✅ `.gitignore` (properly configured)

### Python Scripts
- ✅ `scenario_modeling.py` (Phase 3, core solver)
- ✅ `phase1_kpi_enhanced.py` (Phase 1, KPIs)
- ✅ `phase2_subproblems.py` (Phase 2, decomposition)
- ✅ `phase4_report.py` (Phase 4, visualization)
- ✅ `requirements.txt` (dependencies)

### Data Files
- ✅ `Data2026.xlsx` (input data)

### Output Structure (empty, will populate on first run)
- ✅ `outputs/results/.gitkeep`
- ✅ `outputs/charts/.gitkeep`
- ✅ `outputs/maps/.gitkeep`

### Verification

```bash
# Run all phases locally to ensure everything works
python phase1_kpi_enhanced.py
python phase2_subproblems.py
python scenario_modeling.py
python phase4_report.py

# Verify canonical costs
grep "objective_value" outputs/results/all_scenarios.json | head -15
# Should show S1: ~1811047, S2: ~1260729, etc.

# Verify no secrets in code
grep -r "password\|secret\|key\|token" *.py outputs/results/
# Should return nothing

# Check .gitignore is working
git status
# Should show NO venv/, __pycache__, or generated output files
```

---

## ✅ Files to Commit

```bash
# These SHOULD be committed
✅ README.md
✅ SETUP.md
✅ QUICKSTART.md
✅ ARCHITECTURE.md
✅ CONTRIBUTING.md
✅ GITHUB_SETUP.md
✅ presentation_outline.md
✅ scenario_modeling.py
✅ phase1_kpi_enhanced.py
✅ phase2_subproblems.py
✅ phase4_report.py
✅ requirements.txt
✅ Data2026.xlsx
✅ .gitignore
✅ outputs/results/.gitkeep
✅ outputs/charts/.gitkeep
✅ outputs/maps/.gitkeep

# These should NOT be committed (handled by .gitignore)
❌ venv/
❌ __pycache__/
❌ *.pyc
❌ .vscode/
❌ .idea/
❌ outputs/results/*.json (generated)
❌ outputs/results/*.csv (generated)
❌ outputs/charts/*.png (generated)
❌ outputs/maps/*.html (generated)
```

---

## 🔐 Security Check

Before pushing, ensure no sensitive data:

```bash
# Check for secrets
grep -r "password\|email\|key\|token\|credential" . --include="*.py" --exclude-dir=venv

# Check for hardcoded URLs (private systems)
grep -r "http://localhost\|192.168\|internal\." . --include="*.py"

# Verify Data2026.xlsx doesn't contain sensitive customer data
# (It's anonymized as C1-C15, should be safe)
```

---

## 📚 GitHub Repository Configuration

### After First Push

**1. Add Description**
- Go to repo Settings → About
- Add description: "MSc1 supply chain optimization using LP/MIP"
- Add topics: `optimization`, `supply-chain`, `pulp`, `linear-programming`, `mip`

**2. Add Topics (Tags)**
```
optimization
supply-chain
pulp
linear-programming
mixed-integer-programming
operations-research
education
python
```

**3. Configure Pages (Optional)**
- Go to Settings → Pages
- Source: main branch / root directory
- Creates `github.io` site with your docs

**4. Add Collaborators**
- Settings → Collaborators
- Invite teammates: enter GitHub usernames
- Set permissions: Write (allows commits)

---

## 🤝 For Teammates: First Time Cloning

Once repo is on GitHub, teammates can set up locally:

```bash
# 1. Clone repository
git clone https://github.com/lbouchand-eng/logistic-optimization.git
cd logistic-optimization

# 2. Create virtual environment
python -m venv venv
source venv/Scripts/activate    # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run all phases (takes ~5 minutes)
python scenario_modeling.py
python phase4_report.py

# 5. Verify results
cat outputs/results/business_case_summary.txt
```

---

## 📊 Repository Structure on GitHub

After pushing, your repo will look like:

```
logistic-optimization/
├── README.md
├── SETUP.md
├── QUICKSTART.md
├── ARCHITECTURE.md
├── CONTRIBUTING.md
├── GITHUB_SETUP.md
├── presentation_outline.md
├── .gitignore
├── requirements.txt
├── Data2026.xlsx
├── scenario_modeling.py
├── phase1_kpi_enhanced.py
├── phase2_subproblems.py
├── phase4_report.py
└── outputs/
    ├── results/.gitkeep
    ├── charts/.gitkeep
    └── maps/.gitkeep
```

---

## 🔄 Common GitHub Workflows

### Make Changes & Push

```bash
# After making changes:
git add scenario_modeling.py
git commit -m "Add S7 CO2 minimization scenario"
git push origin main
```

### Pull Latest Changes

```bash
# When teammates push new work:
git pull origin main
pip install -r requirements.txt  # In case dependencies changed
python scenario_modeling.py      # Test locally
```

### Create a Branch for Large Features

```bash
# For major additions (new phase, major refactor):
git checkout -b feature/new-phase
# ... make changes ...
git push origin feature/new-phase
# Then create Pull Request on GitHub for team review
```

---

## 📖 Useful GitHub Features

### Issue Tracking
- GitHub → Issues → New Issue
- Use for: bugs, feature requests, questions
- Link to commits: `Fixes #123` in commit message

### Pull Requests
- Create for: team review of major changes
- Add description of changes
- Request reviews from teammates
- Merge only after review passes

### Wiki (Optional)
- GitHub → Wiki
- Add team meeting notes, implementation logs
- Shared knowledge base

### Discussions (Optional)
- GitHub → Discussions
- For questions, brainstorming, announcements
- Less formal than Issues

---

## ⚠️ Important Notes

### Protecting Main Branch (Optional)

Go to Settings → Branches → "Add rule":
- Branch name pattern: `main`
- ✅ Require pull request reviews before merging
- ✅ Dismiss stale PR approvals
- ✅ Require status checks to pass

This ensures quality control before any changes to main.

### Keeping Data Fresh

When running locally after pulling:

```bash
# Fresh install of dependencies
pip install --upgrade -r requirements.txt

# Clean old outputs
rm -rf outputs/results/*.json outputs/charts/*.png outputs/maps/*.html

# Regenerate
python scenario_modeling.py
python phase4_report.py

# Verify before committing
git status  # Should show generated files NOT staged (per .gitignore)
```

---

## 🚀 Next Steps

1. ✅ **Complete this setup** — Repo initialized on GitHub
2. 📖 **Share repo link with team** — `https://github.com/lbouchand-eng/logistic-optimization`
3. 👥 **Add collaborators** — Settings → Collaborators
4. 📋 **Create initial issues** — Document next tasks
5. 🎯 **Set expectations** — Branches, commit messages, PR process

---

## 📞 Troubleshooting

### "fatal: not a git repository"
```bash
git init
git remote add origin https://github.com/lbouchand-eng/logistic-optimization.git
```

### "Permission denied (publickey)"
- Use HTTPS instead of SSH: `https://github.com/lbouchand-eng/logistic-optimization.git`
- Or setup SSH keys: [GitHub Docs](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)

### "rejected master → master"
```bash
# GitHub renamed default branch to 'main'
git branch -M main
git push -u origin main
```

### ".gitignore not working"
```bash
# Files already tracked?
git rm --cached filename.py
git commit -m "Remove filename from tracking"
```

---

**Last Updated:** April 29, 2026  
**Status:** Ready to push to GitHub! 🎉
