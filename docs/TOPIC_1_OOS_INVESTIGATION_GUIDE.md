# Topic 1: Complete OOS Investigation - Step-by-Step Setup

## Overview
This Topic provides a **guaranteed workflow** for OOS (Out-of-Specification) investigations using PDCA methodology.

---

## Step 1: Create New Topic

1. **Open Copilot Studio** → Your Agent
2. **Click "Topics"** in left sidebar
3. **Click "+ Add a topic"** → **"From blank"**
4. **Name:** `OOS Investigation Workflow`

---

## Step 2: Add Trigger Phrases

Click on **"Phrases"** at the top of the Topic and add these triggers:

```
Start OOS investigation
New OOS case
Investigate out of spec
OOS workflow
Help with OOS
Begin OOS investigation
OOS investigation for
Investigate OOS
Start investigation
Quality investigation
```

---

## Step 3: Build the Conversation Flow

### Node 1: Welcome Message

**Add Node:** Message

```
🔬 **OOS Investigation Workflow**

I'll guide you through a complete Out-of-Specification investigation using the PDCA (Plan-Do-Check-Act) methodology.

This workflow ensures:
✅ Proper phase sequencing
✅ Required documentation
✅ AI-assisted root cause analysis
✅ GMP compliance

Let's start by identifying the CI project.
```

---

### Node 2: Ask for CI Project ID

**Add Node:** Question

- **Question text:** 
```
What is the **CI Project ID** you want to investigate?

💡 Format: `CI-YYYY-MM-DD_HHmm-XXX` (e.g., CI-2025-09-23_1558-293)

If you don't have a project ID yet, type "scan" to scan for OOS cases.
```

- **Identify:** User's entire response
- **Save as:** `Topic.ci_id` (create new variable)

---

### Node 3: Condition - Check for "scan"

**Add Node:** Condition

- **Condition:** `Topic.ci_id` equals `scan`

**If YES branch:** → Go to Scan Flow (Node 3A)
**If NO branch:** → Continue to Node 4

---

### Node 3A: Scan for OOS (Optional Branch)

**Add Node:** Call an action → Select MCP tool: `scan_for_oos`

**Add Node:** Message
```
🔍 Scanning SharePoint for OOS cases...

{Topic.scan_result}

Would you like to investigate one of these projects?
```

**Add Node:** Question
- **Question:** "Enter the CI Project ID from the list above:"
- **Save as:** `Topic.ci_id`

→ Continue to Node 4

---

### Node 4: Get Project Details

**Add Node:** Call an action

- **Action:** Select `get_ci_project_details` from MCP tools
- **Input:** `ci_id` = `Topic.ci_id`
- **Save response as:** `Topic.project_details`

---

### Node 5: Condition - Project Found?

**Add Node:** Condition

Check if project was found (response contains error or not)

**If ERROR branch:**
```
❌ **Project Not Found**

CI Project ID `{Topic.ci_id}` was not found in the system.

Please verify:
- The ID format is correct (CI-YYYY-MM-DD_HHmm-XXX)
- The project exists in SharePoint

Would you like to try another ID?
```
→ Loop back to Node 2

**If SUCCESS branch:** → Continue to Node 6

---

### Node 6: Display Project Information

**Add Node:** Message

```
📋 **Project Found: {Topic.ci_id}**

**Test Type:** {Topic.project_details.test_type}
**Product:** {Topic.project_details.product_name}
**Batch:** {Topic.project_details.batch_id}

**Deviation Details:**
- Actual Value: {Topic.project_details.actual_value}
- Specification: {Topic.project_details.spec_range}
- Deviation: {Topic.project_details.deviation_percent}%

**Priority Score:** {Topic.project_details.priority_score}
```

---

### Node 7: Get PDCA Status

**Add Node:** Call an action

- **Action:** Select `pdca_get_status` from MCP tools
- **Input:** `ci_id` = `Topic.ci_id`
- **Save response as:** `Topic.pdca_status`

---

### Node 8: Display Current Phase

**Add Node:** Message

```
📊 **Current PDCA Status**

**Phase:** {Topic.pdca_status.current_phase}
**Status:** {Topic.pdca_status.phase_status}

{Topic.pdca_status.phase_description}
```

---

### Node 9: Route Based on Phase

**Add Node:** Condition (Multiple branches)

Check `Topic.pdca_status.current_phase`:

| Phase Value | Action |
|-------------|--------|
| `Plan` | Go to Plan Phase Flow |
| `Do` | Go to Do Phase Flow |
| `Check` | Go to Check Phase Flow |
| `Act` | Go to Act Phase Flow |
| `Completed` | Show Completed Message |

---

### Node 10A: Plan Phase Branch

**Add Node:** Message
```
📝 **PLAN PHASE**

You're in the Planning phase. In this step you will:
1. Review the deviation details
2. Define your investigation approach
3. Set success criteria

Ready to start planning?
```

**Add Node:** Question (Yes/No)
- **If Yes:** Redirect to **Topic 2: PDCA Plan Phase**
- **If No:** End with "Come back when ready!"

**Redirect Node:** Topic redirect → `PDCA Plan Phase`
- Pass variable: `Topic.ci_id`

---

### Node 10B: Do Phase Branch

**Add Node:** Message
```
🔧 **DO PHASE**

You're in the Investigation Execution phase. In this step you will:
1. Execute your investigation plan
2. Get AI-powered root cause analysis
3. Document your findings

Ready to proceed with the investigation?
```

**Add Node:** Question (Yes/No)
- **If Yes:** Redirect to **Topic 3: PDCA Do Phase**

**Redirect Node:** Topic redirect → `PDCA Do Phase`
- Pass variable: `Topic.ci_id`

---

### Node 10C: Check Phase Branch

**Add Node:** Message
```
✅ **CHECK PHASE**

You're in the AI Assessment phase. In this step:
1. AI will analyze your investigation
2. You'll review the assessment
3. Make approve/return decision

Ready for AI assessment?
```

**Add Node:** Question (Yes/No)
- **If Yes:** Redirect to **Topic 4: PDCA Check Phase**

**Redirect Node:** Topic redirect → `PDCA Check Phase`
- Pass variable: `Topic.ci_id`

---

### Node 10D: Act Phase Branch

**Add Node:** Message
```
🎯 **ACT PHASE**

You're in the Final Decision phase. In this step:
1. Review complete investigation
2. Make batch disposition decision
3. Close the CI project

Ready for final disposition?
```

**Add Node:** Question (Yes/No)
- **If Yes:** Redirect to **Topic 5: PDCA Act Phase**

**Redirect Node:** Topic redirect → `PDCA Act Phase`
- Pass variable: `Topic.ci_id`

---

### Node 10E: Completed Branch

**Add Node:** Message
```
✅ **INVESTIGATION COMPLETED**

This CI project has been completed!

**Final Status:** {Topic.pdca_status.final_disposition}
**Completed Date:** {Topic.pdca_status.completed_date}

Would you like to:
```

**Add Node:** Question with choices
- "View full investigation report"
- "Start new investigation"
- "Return to dashboard"

---

## Step 4: Create Variables

In the Topic Variables section, create:

| Variable Name | Type | Description |
|---------------|------|-------------|
| `ci_id` | String | CI Project ID |
| `project_details` | Object | Project information from API |
| `pdca_status` | Object | PDCA status from API |
| `scan_result` | Object | OOS scan results |

---

## Step 5: Test the Topic

### Test Case 1: Known Project ID
1. Type: "Start OOS investigation"
2. Enter: "CI-2025-09-23_1558-293"
3. Verify: Shows project details and current phase
4. Verify: Routes to correct phase Topic

### Test Case 2: Scan for OOS
1. Type: "Start OOS investigation"
2. Enter: "scan"
3. Verify: Calls scan_for_oos
4. Verify: Shows OOS cases list

### Test Case 3: Invalid Project ID
1. Type: "Start OOS investigation"
2. Enter: "invalid-id"
3. Verify: Shows error and asks to retry

---

## Visual Flow Diagram

```
[Trigger: "Start OOS investigation"]
           │
           ▼
[Message: Welcome]
           │
           ▼
[Question: Enter CI Project ID]
           │
           ├──► "scan" ──► [MCP: scan_for_oos] ──► [Question: Pick ID]
           │                                              │
           ▼                                              │
[MCP: get_ci_project_details] ◄───────────────────────────┘
           │
           ├──► Error? ──► [Message: Not Found] ──► Loop back
           │
           ▼
[Message: Project Details]
           │
           ▼
[MCP: pdca_get_status]
           │
           ▼
[Message: Current Phase]
           │
           ▼
[Condition: Which Phase?]
           │
           ├──► Plan ────► [Redirect: Topic 2]
           ├──► Do ──────► [Redirect: Topic 3]
           ├──► Check ───► [Redirect: Topic 4]
           ├──► Act ─────► [Redirect: Topic 5]
           └──► Completed ► [Message: Done!]
```

---

## MCP Tools Used in This Topic

| Tool | Purpose |
|------|---------|
| `scan_for_oos` | Find OOS cases in SharePoint |
| `get_ci_project_details` | Get project information |
| `pdca_get_status` | Get current PDCA phase |

---

## Next: Create Topics 2-5

After this Topic works, create:
- **Topic 2:** PDCA Plan Phase
- **Topic 3:** PDCA Do Phase  
- **Topic 4:** PDCA Check Phase
- **Topic 5:** PDCA Act Phase

These Topics will be redirected from Topic 1 based on current phase.
