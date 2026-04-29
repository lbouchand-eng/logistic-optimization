#!/bin/bash
# Script to push D4B 2026 project to GitHub
# Usage: ./PUSH_TO_GITHUB.sh https://github.com/lbouchand-eng/logistic-optimization.git

REPO_URL=${1:-"https://github.com/lbouchand-eng/logistic-optimization.git"}

echo "════════════════════════════════════════════════════════════"
echo "   Pushing D4B 2026 Logistics Optimization to GitHub"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "Repository URL: $REPO_URL"
echo ""

# Initialize git if not already done
if [ ! -d .git ]; then
    echo "✓ Initializing git repository..."
    git init
else
    echo "✓ Git repository already initialized"
fi

# Check .gitignore
if [ -f .gitignore ]; then
    echo "✓ .gitignore configured"
else
    echo "✗ Warning: .gitignore not found"
fi

# Add all files
echo "✓ Adding files..."
git add .

# Show what will be committed
echo ""
echo "Files to commit:"
git diff --cached --name-only | head -20
echo ""

# Ask for confirmation
read -p "Continue with commit? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 1
fi

# Create commit
echo "✓ Creating commit..."
git commit -m "Initial commit: D4B 2026 Logistics Optimization project

Complete supply chain optimization solution with:
- Phase 1: Data validation & KPI computation (km parcourus, cost-to-serve)
- Phase 2: Digital Twin methodology (decomposition analysis)
- Phase 3: Scenario modeling (6 LP/MIP scenarios)
- Phase 4: Reporting & visualization (charts, maps, business case)

Key Results:
- 30.4% cost reduction (€550K/year)
- 8.4% logistics intensity improvement
- Complete documentation for team handoff
- Ready for production and presentation

Deliverables:
- 4 optimized Python scripts
- 8 comprehensive documentation files
- Input data (8 Excel sheets)
- Presentation outline (14 Marp slides)"

# Set main branch
echo "✓ Setting main branch..."
git branch -M main

# Add remote
echo "✓ Adding remote repository..."
git remote remove origin 2>/dev/null || true
git remote add origin "$REPO_URL"

# Verify remote
echo "✓ Verifying remote..."
git remote -v

# Push to GitHub
echo ""
echo "════════════════════════════════════════════════════════════"
echo "   Ready to push. Enter your GitHub credentials when prompted."
echo "════════════════════════════════════════════════════════════"
echo ""

git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "════════════════════════════════════════════════════════════"
    echo "   ✅ SUCCESS! Project pushed to GitHub"
    echo "════════════════════════════════════════════════════════════"
    echo ""
    echo "Repository: $REPO_URL"
    echo "Branch: main"
    echo ""
    echo "Share with team:"
    echo "  → ${REPO_URL%.git}"
    echo ""
    echo "Tell them to start with:"
    echo "  → README.md (5 min overview)"
    echo "  → QUICKSTART.md (5 min setup)"
    echo "  → Run: python scenario_modeling.py"
else
    echo ""
    echo "════════════════════════════════════════════════════════════"
    echo "   ❌ FAILED - Could not push to GitHub"
    echo "════════════════════════════════════════════════════════════"
    echo ""
    echo "Troubleshooting:"
    echo "  1. Verify GitHub repo exists: $REPO_URL"
    echo "  2. Check your GitHub credentials"
    echo "  3. Try: git push -u origin main (manually)"
fi
