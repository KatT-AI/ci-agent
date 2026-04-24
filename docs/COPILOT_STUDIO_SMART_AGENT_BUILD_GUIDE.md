# 🤖 Copilot Studio Smart Agent Build Guide

**Your Agent:** https://copilotstudio.microsoft.com/environments/Default-YOUR_TENANT_ID/bots/YOUR_BOT_ID/overview

## 📋 **Table of Contents**

1. [Foundation Setup](#1-foundation-setup)
2. [Topic 1: System Health & Status](#2-topic-1-system-health--status)
3. [Topic 2: Data Generation & Quality](#3-topic-2-data-generation--quality)
4. [Topic 3: OOS Detection & Analysis](#4-topic-3-oos-detection--analysis)
5. [Topic 4: CI Project Management](#5-topic-4-ci-project-management)
6. [Topic 5: PDCA Workflow Orchestration](#6-topic-5-pdca-workflow-orchestration)
7. [Topic 6: Task Management](#7-topic-6-task-management)
8. [Topic 7: Advanced Intelligence](#8-topic-7-advanced-intelligence)
9. [Power Automate Flow Patterns](#9-power-automate-flow-patterns)
10. [Testing & Validation](#10-testing--validation)

---

## 🎯 **Overview: Building Your Pharmaceutical CI Agent**

Your agent will have **7 intelligent topics** using **37 MCP tools** organized for pharmaceutical quality and continuous improvement workflows.

**Agent Personality:**
- Name: "CI Quality Assistant"
- Role: Pharmaceutical Continuous Improvement Expert
- Tone: Professional, GMP-compliant, data-driven
- Expertise: PDCA cycles, OOS investigations, root cause analysis, regulatory compliance

---

## 1. Foundation Setup

### Step 1.1: Configure Custom Connector

**Navigate:** Power Platform Admin → Custom Connectors → New Custom Connector → "Import from OpenAPI"

**OpenAPI Configuration:**
```yaml
openapi: 3.0.0
info:
  title: CI Agent API
  version: 1.0.0
  description: Pharmaceutical Continuous Improvement Agent with 37 Tools
servers:
  - url: https://ci-agent.com
security:
  - ApiKeyAuth: []
components:
  securitySchemes:
    ApiKeyAuth:
      type: apiKey
      in: header
      name: X-API-Key
```

**Security Configuration:**
- Authentication Type: **API Key**
- Parameter Label: `X-API-Key`
- Parameter Name: `X-API-Key`
- Parameter Location: **Header**
- Default Value: `YOUR_API_KEY_HERE`

### Step 1.2: Agent Settings

**In Copilot Studio:**
1. Navigate to your agent overview
2. Settings → Security → Authentication
   - Enable "Require users to sign in"
   - Authentication: **Microsoft Entra ID** (for employee access)
3. Settings → Advanced → Enable **Knowledge Sources** (for documentation)
4. Settings → Advanced → Enable **Generative Answers**

### Step 1.3: Knowledge Base Upload

**Upload these documents as Knowledge Sources:**
- `/docs/CI_AGENT_API_32_TOOLS_COMPLETE_GUIDE.md`
- `/docs/COPILOT_STUDIO_RESPONSE_TEMPLATES.md`
- `/docs/DATA_GENERATION_RULES.md`
- `/docs/COMPREHENSIVE_CI_AGENT_GUIDE.md`

---

## 2. Topic 1: System Health & Status

**Topic Name:** "Check System Status"

**Trigger Phrases:**
- "Is the system working?"
- "Check health"
- "System status"
- "Are we online?"
- "Health check"

### Topic Flow

**Node 1: Welcome Message**
```
I'll check the CI Agent system status for you. This includes:
✅ API connectivity
✅ SharePoint connection
✅ Active CI projects count
✅ System version

Checking now...
```

**Node 2: Call Action - CheckHealth**
- Action: Custom Connector → `GET /health`
- Save response as: `varHealthStatus`

**Node 3: Condition Node**
```
If varHealthStatus.status = "healthy":
```

**Node 4a: Success Response**
```
✅ **System Status: OPERATIONAL**

📊 **Details:**
- Status: {varHealthStatus.status}
- Version: {varHealthStatus.version}
- SharePoint: {If(varHealthStatus.sharepoint_connected, "✅ Connected", "❌ Disconnected")}
- Active Projects: {varHealthStatus.projects_loaded}
- Last Check: {varHealthStatus.timestamp}

All systems are running normally!
```

**Node 4b: Error Response**
```
⚠️ **System Issue Detected**

The CI Agent system is experiencing issues. Please:
1. Contact IT Support
2. Try again in a few minutes
3. Check Azure App Service status

Error Details: {varHealthStatus.message}
```

### Power Automate Flow (Optional Enhancement)

**Flow Name:** "Health Monitoring Alert"
- **Trigger:** Scheduled (every 5 minutes)
- **Action 1:** HTTP → GET /health
- **Condition:** If status ≠ "healthy"
- **Action 2:** Send Teams notification to DevOps channel

---

## 3. Topic 2: Data Generation & Quality

**Topic Name:** "Generate Manufacturing Data"

**Trigger Phrases:**
- "Generate data"
- "Create manufacturing data"
- "Need test data"
- "Process validation data"
- "Simulate production"

### Topic Flow

**Node 1: Requirements Gathering**
```
I'll generate comprehensive GMP-compliant manufacturing data for you.

First, let me understand your requirements:

**1. What manufacturing process?**
   A) Tablet Manufacturing
   B) Capsule Manufacturing
   C) Liquid/Solution Manufacturing
   D) Sterile Manufacturing
   E) Packaging Operations

Please select (A, B, C, D, or E):
```
- Save response as: `varProcessType`

**Node 2: Validation Phase**
```
**2. What validation phase?**
   A) IQ (Installation Qualification)
   B) OQ (Operational Qualification)
   C) PQ (Process Qualification)
   D) Continued Process Verification

Please select:
```
- Save response as: `varValidationPhase`

**Node 3: Data Volume**
```
**3. How many days of data?**

Recommended:
- IQ/OQ: 3-5 days
- PQ: 20-30 batches (5-10 days)
- CPV: 30+ days

Enter number of days (1-90):
```
- Save response as: `varDataDays`

**Node 4: Confirmation**
```
📋 **Data Generation Request Summary:**

- Process: {varProcessType}
- Phase: {varValidationPhase}
- Duration: {varDataDays} days
- Systems: ERP + MES + LIMS integrated
- Compliance: ICH Q10, GMP Annex 11

Generating data now... ⏳
```

**Node 5: Call Action - GenerateData**
- Action: Custom Connector → `POST /generate-data`
- Request Body:
```json
{
  "process_type": "{varProcessType}",
  "validation_phase": "{varValidationPhase}",
  "days": {varDataDays},
  "include_erp": true,
  "include_mes": true,
  "include_lims": true
}
```
- Save response as: `varDataGenResult`

**Node 6: Success Display**
```
✅ **Data Generation Complete!**

📊 **Generated Data:**
- ERP Records: {varDataGenResult.erp_records_count}
- MES Batches: {varDataGenResult.mes_batches_count}
- LIMS Samples: {varDataGenResult.lims_samples_count}
- LIMS Test Results: {varDataGenResult.lims_results_count}

📁 **SharePoint Storage:**
{varDataGenResult.sharepoint_url}

**Quality Metrics:**
- Data Integrity: ✅ Validated
- Foreign Keys: ✅ Consistent
- Timestamps: ✅ Sequential
- GMP Compliance: ✅ Verified

**Next Steps:**
1. Review data in SharePoint
2. Import to target system
3. Run validation scripts (if needed)

Would you like to:
A) Validate this data quality
B) Generate additional data
C) Done for now
```

**Node 7: Follow-up Options**
- If "A": → Call `POST /validate-data-quality`
- If "B": → Loop back to Node 1
- If "C": → End conversation

### Data Quality Validation Sub-Flow

**Node 7a: Call Validation Action**
- Action: Custom Connector → `POST /validate-data-quality`
- Save response as: `varQualityReport`

**Node 7b: Display Validation Results**
```
🔍 **Data Quality Validation Report**

✅ **Validation Results:**
- Uniqueness: {varQualityReport.uniqueness_check}
- Foreign Keys: {varQualityReport.foreign_key_check}
- Time Consistency: {varQualityReport.time_consistency_check}
- MES End Times: {varQualityReport.mes_endtime_check}

**Issues Found:** {varQualityReport.issues_count}

{If(varQualityReport.issues_count > 0, 
   "⚠️ Review issues in detailed report: " + varQualityReport.report_url,
   "✅ All validation checks passed!")}
```

---

## 4. Topic 3: OOS Detection & Analysis

**Topic Name:** "OOS Investigation Assistant"

**Trigger Phrases:**
- "OOS investigation"
- "Out of specification"
- "Quality deviation"
- "Test result failed"
- "Analyze OOS"

### Topic Flow

**Node 1: OOS Incident Capture**
```
I'll help you investigate this OOS (Out of Specification) result using systematic PDCA methodology.

**OOS Incident Details:**

1. **Product/Batch ID:** 
   (Example: "TAB-2025-001" or "LOT-12345")
```
- Save as: `varBatchID`

**Node 2: Test Information**
```
2. **What test failed?**
   A) Potency/Assay
   B) Dissolution
   C) Impurities/Degradation
   D) Physical Tests (Hardness, Friability, etc.)
   E) Microbiological
   F) Other

Select:
```
- Save as: `varTestType`

**Node 3: OOS Values**
```
3. **Specification Range:** (e.g., "95.0-105.0%")
```
- Save as: `varSpecRange`

```
4. **Actual Result:** (e.g., "92.3%")
```
- Save as: `varActualResult`

**Node 4: Initial Assessment**
```
📋 **OOS Summary:**
- Batch: {varBatchID}
- Test: {varTestType}
- Specification: {varSpecRange}
- Result: {varActualResult}
- Status: ⚠️ OUT OF SPECIFICATION

**Regulatory Context:**
This investigation follows:
- FDA Guidance on OOS Results
- ICH Q10 Pharmaceutical Quality System
- 21 CFR Part 211.192

**Investigation Phases:**
✅ Phase I: Laboratory investigation (started automatically)
⏳ Phase II: Manufacturing investigation (if needed)
⏳ CAPA: Corrective/Preventive Actions

Starting comprehensive analysis...
```

**Node 5: Call Action - AnalyzeOOS**
- Action: Custom Connector → `POST /analyze-oos`
- Request Body:
```json
{
  "batch_id": "{varBatchID}",
  "test_type": "{varTestType}",
  "spec_range": "{varSpecRange}",
  "actual_result": "{varActualResult}"
}
```
- Save response as: `varOOSAnalysis`

**Node 6: Display Analysis Results**
```
🔍 **OOS Analysis Complete**

**Historical Context:**
- Total OOS Cases: {varOOSAnalysis.total_oos_cases}
- Similar Cases (same test): {varOOSAnalysis.similar_cases_count}
- Trend: {varOOSAnalysis.trend_analysis}

**Statistical Analysis:**
- Severity Score: {varOOSAnalysis.severity_score}/10
- Impact Level: {varOOSAnalysis.impact_level}
- Investigation Priority: {varOOSAnalysis.priority}

**Phase I Investigation Checklist:**
{varOOSAnalysis.phase1_checklist}

**Recommended Next Steps:**
{varOOSAnalysis.recommended_actions}

Would you like to:
A) Get AI Root Cause Analysis
B) Create CI Project for this OOS
C) View detailed report
D) Export to SharePoint
```

**Node 7: Follow-up Actions**

### Option A: AI Root Cause Analysis

**Node 7a: Call AI Analysis**
- Action: Custom Connector → `POST /ai-root-cause-analysis`
- Request Body:
```json
{
  "ci_id": "{varOOSAnalysis.ci_id}",
  "batch_id": "{varBatchID}",
  "issue_description": "OOS - {varTestType} - {varActualResult}"
}
```
- Save response as: `varRootCause`

**Node 7b: Display Root Cause**
```
🤖 **AI Root Cause Analysis**

**Fishbone Analysis (Ishikawa Diagram):**

**1. Material Factors:**
{varRootCause.material_factors}

**2. Method Factors:**
{varRootCause.method_factors}

**3. Machine Factors:**
{varRootCause.machine_factors}

**4. Manpower Factors:**
{varRootCause.manpower_factors}

**5. Environment Factors:**
{varRootCause.environment_factors}

**6. Measurement Factors:**
{varRootCause.measurement_factors}

**Most Likely Root Causes (Ranked):**
{varRootCause.ranked_causes}

**Recommended Investigations:**
{varRootCause.investigation_steps}

**CAPA Suggestions:**
{varRootCause.capa_suggestions}

**Confidence Score:** {varRootCause.confidence}%

Ready to create a formal CI project for this investigation?
```

### Option B: Create CI Project

**Node 7c: Call CreateProject**
- Action: Custom Connector → `POST /ci/initialize-plan-phase`
- Request Body:
```json
{
  "ci_id": "CI-OOS-{varBatchID}-{Now()}",
  "problem_statement": "OOS Investigation - {varTestType} for batch {varBatchID}. Result: {varActualResult} (Spec: {varSpecRange})",
  "regulatory_context": "FDA OOS Guidance, ICH Q10",
  "data_sources": ["LIMS", "MES", "ERP"]
}
```
- Save response as: `varCIProject`

**Node 7d: Display CI Project**
```
✅ **CI Project Created**

**Project ID:** {varCIProject.ci_id}
**Status:** Plan Phase - In Progress
**PDCA Phase:** 🔵 PLAN

**AI-Generated Investigation Tasks:**
{ForAll(varCIProject.ai_suggested_tasks, 
   "□ " & ThisRecord.title & " (Due: " & ThisRecord.due_date & ")")}

**Task Assignment:**
- Total Tasks: {varCIProject.task_count}
- Auto-assigned: Yes (based on role matrix)
- Priority: {varCIProject.priority}

**Next Steps:**
1. Review and adjust AI tasks
2. Assign team members
3. Complete Plan phase
4. Move to Do phase

Open CI Project Dashboard?
```

---

## 5. Topic 4: CI Project Management

**Topic Name:** "CI Project Dashboard"

**Trigger Phrases:**
- "Show my CI projects"
- "Project status"
- "CI dashboard"
- "Active investigations"
- "Project list"

### Topic Flow

**Node 1: Call Action - ListProjects**
- Action: Custom Connector → `GET /ci/projects`
- Save response as: `varProjectList`

**Node 2: Display Projects**
```
📊 **CI Project Dashboard**

**Total Projects:** {varProjectList.total_count}

**By Status:**
- 🔵 Plan: {varProjectList.plan_count}
- 🟢 Do: {varProjectList.do_count}
- 🟡 Check: {varProjectList.check_count}
- 🟣 Act: {varProjectList.act_count}
- ✅ Completed: {varProjectList.completed_count}

**Active Projects (Last 10):**
{ForAll(varProjectList.projects, 
   varProjectList.ci_id & " | " & 
   varProjectList.status & " | " & 
   varProjectList.problem_statement & " | " & 
   "Tasks: " & varProjectList.task_progress)}

**Options:**
1. View specific project details
2. Get project statistics
3. Filter by phase/status
4. Create new project

What would you like to do?
```

**Node 3: User Selection**

### Option 1: View Project Details

**Node 3a: Get Project ID**
```
Enter the CI Project ID (e.g., CI-2025-10-15_0945-098):
```
- Save as: `varSelectedCIID`

**Node 3b: Call Action - GetProjectDetails**
- Action: Custom Connector → `GET /ci/projects/{varSelectedCIID}`
- Save response as: `varProjectDetails`

**Node 3c: Display Full Details**
```
📋 **CI Project: {varSelectedCIID}**

**Problem Statement:**
{varProjectDetails.problem_statement}

**Current Phase:** {varProjectDetails.current_phase}
**Status:** {varProjectDetails.status}
**Priority:** {varProjectDetails.priority}

**Timeline:**
- Created: {varProjectDetails.created_at}
- Last Updated: {varProjectDetails.updated_at}
- Target Completion: {varProjectDetails.target_date}

**Task Progress:**
- Total: {varProjectDetails.total_tasks}
- Completed: {varProjectDetails.completed_tasks}
- In Progress: {varProjectDetails.inprogress_tasks}
- Pending: {varProjectDetails.pending_tasks}
- Overdue: {varProjectDetails.overdue_tasks}

**Phase History:**
{ForAll(varProjectDetails.phase_history,
   "✅ " & ThisRecord.phase & " - " & ThisRecord.completion_date)}

**Team Members:**
{varProjectDetails.assigned_users}

**Actions:**
A) View tasks
B) Add task
C) View PDCA report
D) Export to SharePoint
```

### Option 2: Project Statistics

**Node 3d: Call Action - GetProjectStats**
- Action: Custom Connector → `GET /ci/project-stats`
- Save response as: `varStats`

**Node 3e: Display KPI Dashboard**
```
📈 **CI Program KPI Dashboard**

**Overall Performance:**
- Total Projects: {varStats.total_projects}
- Success Rate: {varStats.success_rate}%
- Avg Completion Time: {varStats.avg_completion_days} days
- On-Time Delivery: {varStats.ontime_percentage}%

**This Month:**
- New Projects: {varStats.new_this_month}
- Completed: {varStats.completed_this_month}
- Active: {varStats.active_this_month}

**Phase Distribution:**
{varStats.phase_distribution_chart}

**Root Cause Categories:**
{varStats.root_cause_categories}

**Quality Metrics:**
- OOS Rate: {varStats.oos_rate}%
- CAPA Effectiveness: {varStats.capa_effectiveness}%
- Recurrence Rate: {varStats.recurrence_rate}%

**Trend Analysis:**
{varStats.trend_chart}
```

---

## 6. Topic 5: PDCA Workflow Orchestration

**Topic Name:** "PDCA Cycle Manager"

**Trigger Phrases:**
- "Start PDCA"
- "PDCA workflow"
- "Plan Do Check Act"
- "Complete Plan phase"
- "Move to next phase"

### Topic Flow Structure

This topic uses **adaptive cards** and **branching logic** to guide users through each PDCA phase.

**Node 1: PDCA Status Check**
```
I'll help you manage your PDCA cycle.

First, let me check your current PDCA status...
```

**Node 2: Call Action - GetPDCAStatus**
- Action: Custom Connector → `GET /pdca/status`
- Save response as: `varPDCAStatus`

**Node 3: Display PDCA Dashboard**
```
🎯 **PDCA Workflow Dashboard**

**Your Active PDCA Projects:**

{ForAll(varPDCAStatus.active_pdca_projects,
   "📋 " & ThisRecord.ci_id & "
   Phase: " & ThisRecord.current_phase & "
   Progress: " & ThisRecord.phase_completion & "%
   Tasks: " & ThisRecord.completed_tasks & "/" & ThisRecord.total_tasks)}

**Phase-wise Summary:**
- 🔵 PLAN: {varPDCAStatus.plan_phase_count} projects
- 🟢 DO: {varPDCAStatus.do_phase_count} projects
- 🟡 CHECK: {varPDCAStatus.check_phase_count} projects
- 🟣 ACT: {varPDCAStatus.act_phase_count} projects

**What would you like to do?**
1. Work on existing project
2. Start new PDCA cycle
3. View PDCA summary report
```

**Node 4: User Selection**

### Option 1: Work on Existing Project

**Node 4a: Select Project**
```
Select CI Project ID:
```
- Save as: `varWorkingCIID`

**Node 4b: Check Current Phase**
- Condition: `varProjectDetails.current_phase`

### 🔵 PLAN Phase Workflow

**Node 5a: Plan Phase Manager**
```
🔵 **PLAN Phase - Define the Problem**

**Current Tasks:**
{ForAll(Filter(varProjectTasks, phase = "Plan"),
   If(status = "completed", "✅", "□") & " " & title & "
   Assigned: " & assigned_to & "
   Due: " & due_date)}

**Phase Completion:** {varProjectDetails.plan_completion}%

**Options:**
A) Add new Plan task
B) Update task status
C) Review AI suggestions
D) Complete Plan phase (requires 100%)
```

**Node 5b: Complete Plan Phase**
- Condition: `varProjectDetails.plan_completion >= 100`
- Action: Custom Connector → `POST /pdca/complete-plan`
- Request Body:
```json
{
  "ci_id": "{varWorkingCIID}",
  "plan_summary": "{varPlanSummary}",
  "identified_root_causes": "{varRootCauses}",
  "proposed_solutions": "{varSolutions}"
}
```
- Save response as: `varPlanCompletion`

**Node 5c: Plan Completion Confirmation**
```
✅ **PLAN Phase Completed**

**Summary:**
- Root Causes Identified: {varPlanCompletion.root_causes_count}
- Solutions Proposed: {varPlanCompletion.solutions_count}
- Tasks Completed: {varPlanCompletion.completed_tasks}/{varPlanCompletion.total_tasks}

**Transition to DO Phase:**
- Incomplete tasks moved: {varPlanCompletion.moved_tasks_count}
- New DO tasks created: {varPlanCompletion.new_do_tasks_count}

📁 **Plan Phase Report:** {varPlanCompletion.sharepoint_url}

**Next: 🟢 DO Phase - Implement Solutions**

Ready to start DO phase?
```

### 🟢 DO Phase Workflow

**Node 6a: Do Phase Manager**
```
🟢 **DO Phase - Implement Solutions**

**Implementation Tasks:**
{ForAll(Filter(varProjectTasks, phase = "Do"),
   If(status = "completed", "✅", "□") & " " & title & "
   Assigned: " & assigned_to & "
   Progress: " & progress & "%")}

**Implementation Progress:** {varProjectDetails.do_completion}%

**Critical Milestones:**
{varDoMilestones}

**Options:**
A) Add implementation task
B) Update task progress
C) Document implementation results
D) Complete DO phase (requires 100%)
```

**Node 6b: Complete Do Phase**
- Action: Custom Connector → `POST /pdca/complete-do`
- Request Body:
```json
{
  "ci_id": "{varWorkingCIID}",
  "implementation_summary": "{varDoSummary}",
  "solutions_implemented": "{varImplementedSolutions}",
  "implementation_challenges": "{varChallenges}",
  "lessons_learned": "{varLessons}"
}
```

**Node 6c: Do Completion Confirmation**
```
✅ **DO Phase Completed**

**Implementation Summary:**
- Solutions Implemented: {varDoCompletion.solutions_count}
- Tasks Completed: {varDoCompletion.completed_tasks}
- Duration: {varDoCompletion.duration_days} days

**Challenges Addressed:**
{varDoCompletion.challenges}

**Next: 🟡 CHECK Phase - Verify Results**

📁 **DO Phase Report:** {varDoCompletion.sharepoint_url}

Ready to start verification?
```

### 🟡 CHECK Phase Workflow

**Node 7a: Check Phase Manager**
```
🟡 **CHECK Phase - Verify Effectiveness**

**AI Agent Check Status:**
{varAgentCheckStatus}

**Verification Tasks:**
{ForAll(Filter(varProjectTasks, phase = "Check"),
   If(status = "completed", "✅", "□") & " " & title)}

**Options:**
A) Run AI Agent Check (automated verification)
B) View Agent Check Report
C) Add manual verification task
D) Make CHECK decision (approve/reject)
```

**Node 7b: Run AI Agent Check**
- Action: Custom Connector → `POST /pdca/agent-check`
- Request Body:
```json
{
  "ci_id": "{varWorkingCIID}"
}
```
- Save response as: `varAgentCheck`

**Node 7c: Display Agent Check Results**
```
🤖 **AI Agent Check Complete**

**Verification Results:**
- Overall Status: {varAgentCheck.overall_status}
- Confidence Score: {varAgentCheck.confidence_score}%

**Data Quality Checks:**
✅ Foreign Key Integrity: {varAgentCheck.fk_check}
✅ Time Consistency: {varAgentCheck.time_check}
✅ Uniqueness Validation: {varAgentCheck.uniqueness_check}
✅ MES End Time Logic: {varAgentCheck.mes_check}

**Statistical Analysis:**
- OOS Rate Improvement: {varAgentCheck.oos_improvement}%
- Process Capability (Cpk): {varAgentCheck.cpk_value}
- Trend Analysis: {varAgentCheck.trend}

**Effectiveness Score:** {varAgentCheck.effectiveness_score}/10

**Agent Recommendation:**
{varAgentCheck.recommendation}

📊 **Detailed Report:** {varAgentCheck.report_url}

Based on this analysis, should we:
A) APPROVE - Move to ACT phase (effectiveness proven)
B) REJECT - Return to DO phase (additional work needed)
```

**Node 7d: CHECK Decision**
- Action: Custom Connector → `POST /pdca/check-decision`
- Request Body:
```json
{
  "ci_id": "{varWorkingCIID}",
  "decision": "{varCheckDecision}",
  "decision_rationale": "{varRationale}",
  "effectiveness_score": {varEffectivenessScore}
}
```

### 🟣 ACT Phase Workflow

**Node 8a: Act Phase Manager**
```
🟣 **ACT Phase - Standardize & Share**

**Standardization Tasks:**
{ForAll(Filter(varProjectTasks, phase = "Act"),
   If(status = "completed", "✅", "□") & " " & title)}

**Required Actions:**
□ Update SOPs/Work Instructions
□ Train relevant personnel
□ Implement control plans
□ Share lessons learned
□ Close CAPA records

**Options:**
A) Add standardization task
B) Document lessons learned
C) Complete ACT phase (project closure)
```

**Node 8b: Complete Act Phase**
- Action: Custom Connector → `POST /pdca/complete-act`
- Request Body:
```json
{
  "ci_id": "{varWorkingCIID}",
  "standardization_summary": "{varActSummary}",
  "lessons_learned": "{varLessonsLearned}",
  "future_recommendations": "{varRecommendations}"
}
```

**Node 8c: Project Completion**
```
🎉 **PDCA Cycle Complete!**

**Project Summary:**
- CI ID: {varWorkingCIID}
- Total Duration: {varCompletion.total_duration} days
- Phases Completed: 4/4
- Total Tasks: {varCompletion.total_tasks}
- Team Members: {varCompletion.team_size}

**Results:**
- Root Causes Identified: {varCompletion.root_causes}
- Solutions Implemented: {varCompletion.solutions}
- Effectiveness Score: {varCompletion.effectiveness}/10
- OOS Reduction: {varCompletion.oos_reduction}%

**Knowledge Management:**
✅ SOPs Updated: {varCompletion.sop_updates_count}
✅ Training Completed: {varCompletion.trained_users}
✅ Documentation: {varCompletion.sharepoint_folder}

**Regulatory Compliance:**
✅ 21 CFR Part 211 compliance verified
✅ ICH Q10 PDCA methodology followed
✅ Complete audit trail maintained

📁 **Final Report Package:** {varCompletion.final_report_url}

Would you like to:
A) View final PDCA summary
B) Export to PDF
C) Start another PDCA cycle
D) Done
```

---

## 7. Topic 6: Task Management

**Topic Name:** "Task Manager"

**Trigger Phrases:**
- "My tasks"
- "Task list"
- "Add task"
- "Update task"
- "Overdue tasks"

### Topic Flow

**Node 1: Task Management Menu**
```
📋 **Task Management**

What would you like to do?

1. View my tasks
2. View project tasks
3. Add new task
4. Update task status
5. Submit task for review
6. Review pending tasks
7. Check overdue tasks

Select (1-7):
```

### Option 1: View My Tasks

**Node 2a: Get User Tasks**
- Action: Custom Connector → `GET /tasks/project/{ci_id}`
- Filter by: `assigned_to = User().Email`
- Save response as: `varMyTasks`

**Node 2b: Display Tasks**
```
📋 **Your Tasks**

**By Status:**
- 🔴 Overdue: {CountRows(Filter(varMyTasks, is_overdue = true))}
- 🟡 In Progress: {CountRows(Filter(varMyTasks, status = "in_progress"))}
- 🟢 Pending: {CountRows(Filter(varMyTasks, status = "pending"))}
- ⚪ Pending Review: {CountRows(Filter(varMyTasks, status = "pending_review"))}

**Task List:**
{ForAll(varMyTasks,
   If(is_overdue, "🔴", "○") & " " & 
   task_id & " | " & 
   title & " | " & 
   "Due: " & due_date & " | " & 
   ci_id)}

**Quick Actions:**
A) Complete a task
B) Update task progress
C) Request deadline extension
D) Add comment to task
```

### Option 3: Add New Task

**Node 3a: Task Creation Form**
```
➕ **Create New Task**

1. **CI Project ID:** (e.g., CI-2025-10-15_0945-098)
```
- Save as: `varNewTaskCIID`

```
2. **Task Title:** (Brief description)
```
- Save as: `varNewTaskTitle`

```
3. **Task Description:** (Detailed information)
```
- Save as: `varNewTaskDescription`

```
4. **Assign to:** (email address)
```
- Save as: `varNewTaskAssignee`

```
5. **Priority:**
   A) High
   B) Medium
   C) Low
```
- Save as: `varNewTaskPriority`

```
6. **Due Date:** (YYYY-MM-DD)
```
- Save as: `varNewTaskDueDate`

**Node 3b: Call Action - AddTask**
- Action: Custom Connector → `POST /tasks/add`
- Request Body:
```json
{
  "ci_id": "{varNewTaskCIID}",
  "title": "{varNewTaskTitle}",
  "description": "{varNewTaskDescription}",
  "assigned_to": "{varNewTaskAssignee}",
  "priority": "{varNewTaskPriority}",
  "due_date": "{varNewTaskDueDate}",
  "source": "manual"
}
```
- Save response as: `varTaskCreated`

**Node 3c: Confirmation**
```
✅ **Task Created Successfully**

**Task Details:**
- Task ID: {varTaskCreated.task_id}
- Title: {varTaskCreated.title}
- Assigned to: {varTaskCreated.assigned_to}
- Due Date: {varTaskCreated.due_date}
- Priority: {varTaskCreated.priority}
- Status: {varTaskCreated.status}

📁 **Saved to SharePoint:** {varTaskCreated.sharepoint_path}

**Email Notification:** ✅ Sent to {varTaskCreated.assigned_to}

Task added to project: {varNewTaskCIID}
```

### Option 7: Check Overdue Tasks

**Node 7a: Call Action - GetOverdueTasks**
- Action: Custom Connector → `GET /tasks/overdue`
- Save response as: `varOverdueTasks`

**Node 7b: Display Overdue Dashboard**
```
🔴 **Overdue Tasks Alert**

**Total Overdue:** {varOverdueTasks.total_count}

**By Project:**
{ForAll(varOverdueTasks.by_project,
   ThisRecord.ci_id & " - " & ThisRecord.overdue_count & " tasks")}

**Critical Overdue (>7 days):**
{ForAll(Filter(varOverdueTasks.tasks, days_overdue > 7),
   "🔴 " & task_id & " | " & title & " | " & 
   "Overdue by: " & days_overdue & " days | " & 
   "Assigned: " & assigned_to)}

**Actions:**
A) Send reminder emails
B) Escalate to managers
C) Extend deadlines
D) View task details
```

---

## 8. Topic 7: Advanced Intelligence

**Topic Name:** "AI Insights & Analytics"

**Trigger Phrases:**
- "AI analysis"
- "Show insights"
- "Predict trends"
- "What patterns do you see"
- "Analytics dashboard"

### Topic Flow

**Node 1: AI Analytics Menu**
```
🤖 **AI-Powered Insights**

I can provide intelligent analysis across your pharmaceutical operations:

**Available Analytics:**
1. OOS Trend Prediction
2. Root Cause Pattern Analysis
3. CI Project Success Prediction
4. Resource Optimization
5. Risk Assessment
6. Quality Metrics Forecasting

What analysis would you like?
```

### Example: OOS Trend Prediction

**Node 2: Call Multiple APIs**
```
Analyzing your OOS trends... 🔍
```

**Action Sequence:**
1. `GET /ci/project-stats` → Overall metrics
2. `POST /scan-for-oos` → Current OOS detection
3. `GET /ci/projects` → Active investigations

**Node 3: AI Processing (Power Automate)**
- Flow: "AI Trend Analysis"
- Input: Combined API responses
- AI Model: Azure OpenAI GPT-4
- Prompt: "Analyze pharmaceutical OOS trends and predict future risk areas"

**Node 4: Display Insights**
```
📊 **OOS Trend Analysis**

**Current State:**
- OOS Rate: {varCurrentOOSRate}%
- YoY Change: {varYoYChange}%
- Most Common Tests: {varCommonTests}

**Predicted Trends (Next 3 Months):**
{varAIPrediction}

**Risk Areas:**
🔴 High Risk: {varHighRiskAreas}
🟡 Medium Risk: {varMediumRiskAreas}
🟢 Low Risk: {varLowRiskAreas}

**Recommended Actions:**
{varAIRecommendations}

**Confidence Score:** {varConfidence}%
```

---

## 9. Power Automate Flow Patterns

### Flow 1: Email Notifications

**Flow Name:** "CI Agent - Task Assignment Notification"

**Trigger:** When a task is created (`POST /tasks/add`)

**Actions:**
1. Parse JSON (task details)
2. Get user profile (assignee)
3. Send email:
```
Subject: New Task Assigned - {task_title}

Body:
Hello {assignee_name},

You have been assigned a new task in the CI Agent system.

Task Details:
- Task ID: {task_id}
- Title: {task_title}
- CI Project: {ci_id}
- Priority: {priority}
- Due Date: {due_date}

Description:
{description}

View in SharePoint: {sharepoint_url}

Please confirm receipt and start working on this task.

Best regards,
CI Agent System
```

### Flow 2: Scheduled Health Monitoring

**Flow Name:** "CI Agent - Daily Health Check"

**Trigger:** Recurrence (Daily at 8:00 AM)

**Actions:**
1. HTTP → `GET /health`
2. Condition: If status ≠ "healthy"
3. Send Teams notification to DevOps channel
4. Create incident ticket (if integrated)

### Flow 3: Overdue Task Escalation

**Flow Name:** "CI Agent - Overdue Task Escalation"

**Trigger:** Recurrence (Daily at 9:00 AM)

**Actions:**
1. HTTP → `GET /tasks/overdue`
2. For each overdue task:
   - If days_overdue > 3: Email reminder to assignee
   - If days_overdue > 7: Email escalation to manager
   - If days_overdue > 14: Teams notification to director

### Flow 4: PDCA Phase Completion Celebration

**Flow Name:** "CI Agent - PDCA Success Notification"

**Trigger:** When PDCA phase is completed

**Actions:**
1. Parse completion data
2. Send Teams adaptive card:
```json
{
  "type": "AdaptiveCard",
  "body": [
    {
      "type": "TextBlock",
      "text": "🎉 PDCA Phase Completed!",
      "size": "Large",
      "weight": "Bolder"
    },
    {
      "type": "FactSet",
      "facts": [
        {"title": "CI Project:", "value": "{ci_id}"},
        {"title": "Phase:", "value": "{phase}"},
        {"title": "Duration:", "value": "{duration} days"},
        {"title": "Team:", "value": "{team_members}"}
      ]
    }
  ]
}
```

---

## 10. Testing & Validation

### Test Scenario 1: System Health Check
```
User: "Is the system working?"
Expected: Agent calls /health and displays status
Validation: ✅ Pass if status shown correctly
```

### Test Scenario 2: OOS Investigation Flow
```
User: "We have an OOS result"
Expected: Agent guides through capture → analysis → CI creation
Validation: ✅ Pass if CI project created with tasks
```

### Test Scenario 3: PDCA Full Cycle
```
User: "Start PDCA for batch deviation"
Expected: Plan → Do → Check → Act completion
Validation: ✅ Pass if all 4 phases completed with SharePoint artifacts
```

### Test Scenario 4: Task Management
```
User: "Show my overdue tasks"
Expected: Agent calls /tasks/overdue and displays filtered list
Validation: ✅ Pass if user-specific tasks shown
```

### Test Scenario 5: Error Handling
```
User: "Check status of CI-INVALID-ID"
Expected: Agent handles 404 error gracefully
Validation: ✅ Pass if friendly error message shown
```

---

## 🎯 **Implementation Roadmap**

### Week 1: Foundation (Topics 1-2)
- ✅ Configure custom connector
- ✅ Create Topic 1: System Health
- ✅ Create Topic 2: Data Generation
- ✅ Test basic flows

### Week 2: Core Intelligence (Topics 3-4)
- ✅ Create Topic 3: OOS Investigation
- ✅ Create Topic 4: CI Project Management
- ✅ Add Power Automate flows

### Week 3: PDCA Workflow (Topic 5)
- ✅ Create Topic 5: PDCA Orchestration
- ✅ Build all 4 phase workflows
- ✅ Test complete PDCA cycle

### Week 4: Task & Analytics (Topics 6-7)
- ✅ Create Topic 6: Task Management
- ✅ Create Topic 7: AI Insights
- ✅ Final testing & refinement

### Week 5: Deployment & Training
- ✅ User acceptance testing
- ✅ Training documentation
- ✅ Go-live preparation

---

## 📚 **Additional Resources**

**Your Existing Documentation:**
- `/docs/CI_AGENT_API_32_TOOLS_COMPLETE_GUIDE.md` - Complete API reference
- `/docs/COPILOT_STUDIO_RESPONSE_TEMPLATES.md` - Response examples
- `/docs/COPILOT_STUDIO_TOPIC_EXAMPLES.md` - More conversation flows
- `/docs/DATA_GENERATION_RULES.md` - Data generation logic

**Microsoft Resources:**
- Copilot Studio Documentation
- Power Automate Connector Guide
- Adaptive Cards Designer

---

## 🎓 **Best Practices**

1. **Always validate user input** before calling APIs
2. **Use adaptive cards** for rich interactive experiences
3. **Implement error handling** for all API calls
4. **Log conversation data** for analytics
5. **Test with real users** from different roles (QA, Engineering, Management)
6. **Keep responses concise** - use "Show more" options for details
7. **Use emojis strategically** for visual guidance
8. **Maintain GMP compliance** in all responses
9. **Provide context** - explain WHY, not just WHAT
10. **Enable feedback** - let users improve the agent

---

**Your agent is now ready to become an intelligent pharmaceutical CI assistant! 🚀**

Next step: Start with Topic 1 (System Health) in your Copilot Studio environment.
