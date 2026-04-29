# PowerShell script to push D4B 2026 project to GitHub
# Usage: .\PUSH_TO_GITHUB.ps1 -RepoURL "https://github.com/lbouchand-eng/logistic-optimization.git"

param(
    [string]$RepoURL = "https://github.com/lbouchand-eng/logistic-optimization.git"
)

Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "   Pushing D4B 2026 Logistics Optimization to GitHub" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "Repository URL: $RepoURL" -ForegroundColor Yellow
Write-Host ""

# Check if git is installed
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Git is not installed. Please install Git from https://git-scm.com" -ForegroundColor Red
    exit 1
}

# Initialize git if not already done
if (-not (Test-Path .git)) {
    Write-Host "✓ Initializing git repository..." -ForegroundColor Green
    git init
} else {
    Write-Host "✓ Git repository already initialized" -ForegroundColor Green
}

# Check .gitignore
if (Test-Path .gitignore) {
    Write-Host "✓ .gitignore configured" -ForegroundColor Green
} else {
    Write-Host "⚠ Warning: .gitignore not found" -ForegroundColor Yellow
}

# Add all files
Write-Host "✓ Adding files..." -ForegroundColor Green
git add .

# Show what will be committed
Write-Host ""
Write-Host "Files to commit:" -ForegroundColor Cyan
git diff --cached --name-only | Select-Object -First 20

Write-Host ""
$response = Read-Host "Continue with commit? (y/n)"
if ($response -ne "y" -and $response -ne "Y") {
    Write-Host "Aborted." -ForegroundColor Yellow
    exit 1
}

# Create commit
Write-Host "✓ Creating commit..." -ForegroundColor Green
git commit -m "Initial commit: D4B 2026 Logistics Optimization project

Complete supply chain optimization solution with:
- Phase 1: Data validation and KPI computation (km parcourus, cost-to-serve)
- Phase 2: Digital Twin methodology (decomposition analysis)
- Phase 3: Scenario modeling (6 LP/MIP scenarios)
- Phase 4: Reporting and visualization (charts, maps, business case)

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
Write-Host "✓ Setting main branch..." -ForegroundColor Green
git branch -M main

# Add remote
Write-Host "✓ Adding remote repository..." -ForegroundColor Green
git remote rm origin 2>$null
git remote add origin $RepoURL

# Verify remote
Write-Host "✓ Verifying remote..." -ForegroundColor Green
git remote -v

# Push to GitHub
Write-Host ""
Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "   Ready to push. Enter your GitHub credentials when prompted." -ForegroundColor Cyan
Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Green
    Write-Host "   ✅ SUCCESS! Project pushed to GitHub" -ForegroundColor Green
    Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Green
    Write-Host ""
    Write-Host "Repository: $RepoURL" -ForegroundColor Yellow
    Write-Host "Branch: main" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Share with team:" -ForegroundColor Cyan
    Write-Host "  → $($RepoURL.Replace('.git', ''))" -ForegroundColor White
    Write-Host ""
    Write-Host "Tell them to start with:" -ForegroundColor Cyan
    Write-Host "  → README.md (5 min overview)" -ForegroundColor White
    Write-Host "  → QUICKSTART.md (5 min setup)" -ForegroundColor White
    Write-Host "  → Run: python scenario_modeling.py" -ForegroundColor White
} else {
    Write-Host ""
    Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Red
    Write-Host "   ❌ FAILED - Could not push to GitHub" -ForegroundColor Red
    Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "  1. Verify GitHub repo exists: $RepoURL" -ForegroundColor White
    Write-Host "  2. Check your GitHub credentials" -ForegroundColor White
    Write-Host "  3. Try: git push -u origin main (manually)" -ForegroundColor White
}
