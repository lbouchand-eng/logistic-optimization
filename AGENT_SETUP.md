# Claude Code Agent Team Setup — D4B 2026 Logistics Optimization

## Overview

This guide explains how to use **Claude Code's agent infrastructure** to coordinate work on the D4B supply chain optimization project. Four agents work sequentially through the 4 phases.

---

## Task Structure

```
Phase 1: Data Gathering & Validation [Task #1]
    ↓ (blockedBy: nothing)
    
Phase 2: Digital Twin - Baseline & Optimized Models [Task #2]
    ↓ (blockedBy: Task #1)
    
Phase 3: Scenario Modeling & Analysis [Task #3]
    ↓ (blockedBy: Task #2)
    
Phase 4: Recommendation & Presentation Assets [Task #4]
    (blockedBy: Task #3)
```

## Agent Roles

| Agent | Phase | Responsibility | Inputs | Outputs |
|-------|-------|-----------------|--------|---------|
| **Data Agent** | 1 | Load & validate Data2026.xlsx | Excel file | Validated data summary |
| **Baseline Agent** | 2 | Build LP models (baseline, optimized) | Data summary | Baseline & optimized results |
| **Scenarios Agent** | 3 | Run 6 scenarios (Network Design, Green Field, Break Point) | Baseline results | KPI comparison table |
| **Report Agent** | 4 | Generate charts, maps, business case | Scenario results | Charts, maps, JSON export |

---

## How to Use with Claude Code

### Option A: Sequential Agent Spawning (Recommended)

When you claim **Task #1**, launch the Data Agent:

```
/agent
You are the Data Agent for D4B Logistics Optimization.
Your task is to validate the supply chain data in Data2026.xlsx.

Steps:
1. Check the data structure (8 sheets, 2 suppliers, 4 platforms, ~10 clients)
2. Validate that demand is non-negative
3. Validate transport costs and supplier capacities
4. Print a summary of what you found
5. Save a file "data_validation_report.txt" in outputs/results/

When done, mark Task #1 complete.
```

When you claim **Task #2**, launch the Baseline Agent:

```
/agent
You are the Baseline Agent for D4B.
Previous agent validated the data. Now build LP models.

Steps:
1. Build the baseline LP (forced current flows from Data2026 sheet)
2. Build the global optimized LP
3. Compare costs and potential savings
4. Print the baseline cost breakdown
5. Save results to "baseline_results.json" in outputs/results/

When done, mark Task #2 complete.
```

Similarly for Tasks #3 and #4.

---

### Option B: Parallel Agents (Advanced)

If you want agents to run in parallel with handoff points:

```python
# In Claude Code settings or a coordination script:

# Spawn Phase 1 agent immediately
Agent(description="Data Agent — Phase 1", ...)

# When Phase 1 completes, spawn Phase 2
Agent(description="Baseline Agent — Phase 2", ...)

# Phases 2 and 3 can run in parallel for different scenarios
Agent(description="Network Design Scenario", ...)
Agent(description="Green Field Scenario", ...)
Agent(description="Break Point Analysis", ...)

# Final Phase 4 agent aggregates all results
Agent(description="Report Agent — Phase 4", ...)
```

---

### Option C: Scheduled / Recurring Agents

Use the `/schedule` skill to run agents on a recurring basis (e.g., re-optimize daily as new data arrives):

```
/schedule
Schedule a recurring agent every morning at 9am:
- Run Phase 1 (data validation)
- If valid, trigger Phase 2-4 automatically
- Export results to outputs/results/
```

---

## Workflow: Start Here

### Step 1: View Your Tasks
```
/list
```
You'll see the 4 phase tasks in dependency order.

### Step 2: Claim Task #1
```
/task 1 assign @me
```

### Step 3: Launch Data Agent
```
/agent
You are the Data Agent for the D4B 2026 supply chain project.

Instructions:
1. Open E:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2\Data2026.xlsx
2. Validate the structure:
   - Site's location: 2 suppliers, 4 platforms, ~10 clients
   - Product: 2 materials (A, B) + 3 finished goods (P1, P2, P3)
   - Suppliers: purchase costs and capacities
   - Plateform: production costs, capacities, opening costs
   - Process: BOM coefficients
   - Customers Demand: demand per product per client
   - Transport cost: platform→client costs
   - Base line: current flows
3. Print summary of what you found
4. Report any issues (missing columns, negative values, etc.)
5. Mark Task #1 complete when done.
```

### Step 4: Wait for Task #1 Completion
Task #2 will unlock automatically once Task #1 is marked complete.

### Step 5: Claim & Run Subsequent Tasks
Repeat for Tasks #2, #3, #4 in order.

---

## Coordination Between Agents

### Handoff Pattern: Files

Each agent writes its outputs to a known location:

| Agent | Output File | Location |
|-------|------------|----------|
| Data Agent | `data_validation_report.txt` | `outputs/results/` |
| Baseline Agent | `baseline_results.json` | `outputs/results/` |
| Scenarios Agent | `all_scenarios.json` | `outputs/results/` |
| Report Agent | `all_charts/`, `all_maps/` | `outputs/charts/`, `outputs/maps/` |

Downstream agents read these files as their input.

### Handoff Pattern: Task Descriptions

When you mark a task complete, include a summary:
```
Task #1 complete ✓
Report: Validated 8 sheets, 2 suppliers, 4 platforms, 10 clients. 
No data issues found. Data ready for Phase 2.
```

The next agent reads this summary in the task description.

---

## Parallel Scenario Execution (Phase 3)

Phase 3 runs 6 scenarios. You can parallelize them:

```
Spawn 3 agents in parallel:
1. "Network Design Agent" — MIP: select 4 best platforms
2. "Green Field Agent" — no supplier constraints
3. "Break Point Agent" — F1 price sensitivity (1.0x → 2.0x)

All report back to Phase 3 task. 
When all 3 complete → Phase 4 unlocked.
```

---

## Monitoring & Debugging

Use `/list` to check task status:
```
Task #1 [COMPLETED] Data Gathering & Validation
Task #2 [IN_PROGRESS] Digital Twin - Baseline & Optimized Models
Task #3 [PENDING] Scenario Modeling & Analysis (blocked by #2)
Task #4 [PENDING] Recommendation & Presentation Assets (blocked by #3)
```

If an agent gets stuck:
1. Check the task description for error messages
2. Review the output files in `outputs/results/`
3. Ask the agent to re-run with `--debug` flag
4. Mark task as incomplete, investigate, then re-claim

---

## Quick Commands

| Command | Purpose |
|---------|---------|
| `/list` | View all 4 phase tasks and their status |
| `/task 1 assign @me` | Claim Task #1 |
| `/task 1 complete` | Mark Task #1 done |
| `/task 1 show` | View Task #1 details & any agent notes |
| `/agent <description>` | Spawn a new agent for the current task |
| `/schedule` | Set up recurring/scheduled agents |

---

## Example: Full Run

```
You: /list
[Shows 4 tasks, #1 ready to start]

You: /task 1 assign @me
[Task #1 assigned to you]

You: /agent
You are the Data Agent. Validate Data2026.xlsx...
[Claude spawns and runs the agent]

Agent: Data validation complete. 8 sheets OK. No issues.
[Agent completes]

You: /task 1 complete
[Task #1 marked complete]

You: /list
[Task #2 now unlocked]

You: /task 2 assign @me
You: /agent
You are the Baseline Agent. Build LP models...
[Repeat for remaining phases]
```

---

## Tips

- **Reuse agents**: If you need to re-run Phase 2, just claim Task #2 again and spawn a fresh Baseline Agent.
- **Parallel execution**: Phases 2 and 3 can run in parallel if you spawn multiple agents. Phase 1 must complete first (data dependency).
- **Incremental development**: Develop and test one phase at a time. Don't skip validation (Phase 1).
- **Output files**: All agents should save results as JSON/CSV to `outputs/results/` for easy downstream handoff.
- **Error handling**: If an agent fails, the task stays incomplete. Fix the issue and re-claim the task.

---

## Next Steps

1. Review the task list: `/list`
2. Claim Task #1: `/task 1 assign @me`
3. Spawn the Data Agent to validate the project data
4. When complete, advance to Phase 2

Good luck with the D4B project! 🚀
