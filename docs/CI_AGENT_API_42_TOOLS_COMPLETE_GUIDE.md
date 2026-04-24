# CI Agent API - Complete 42 Tools Integration Guide (Logical Workflow Order)

This document provides comprehensive details for all 42 tools in the CI Agent API, including request/response formats, Power Apps integration examples, and usage patterns. **Tools are organized in logical workflow order for easier understanding.**

**API Specification:** Swagger 2.0 (compatible with Power Apps Custom Connectors)

## Table of Contents
1. [SharePoint Data Storage Structure](#sharepoint-data-storage-structure) ⭐ NEW!
2. [System & Health Tools (2)](#1-system--health-tools)
3. [Data Generation & Validation Tools (2)](#2-data-generation--validation-tools)
4. [OOS Detection & Analysis Tools (3)](#3-oos-detection--analysis-tools)
5. [Project Views & Management Tools (4)](#4-project-views--management-tools)
6. [PDCA Phase Flow Tools (6)](#5-pdca-phase-flow-tools)
7. [Task Management Tools - Lifecycle Order (14)](#6-task-management-tools)
8. [Phase Documentation Tools (1)](#7-phase-documentation-tools)
9. [Extended OOS & Project Analysis (1)](#8-extended-oos--project-analysis) ⭐ NEW!
10. [Extended PDCA Monitoring & Reporting (5)](#9-extended-pdca-monitoring--reporting) ⭐ NEW!
11. [Vendor Document Search — DO-phase sub-agent (4)](#10-vendor-document-search--do-phase-sub-agent) ⭐ NEW!
12. [Power Apps Implementation Guide](#power-apps-implementation-guide)

## Base Configuration
```bash
API_URL="https://ci-agent.com"
API_KEY="YOUR_API_KEY_HERE"
```

---

## SharePoint Data Storage Structure

### Overview
All CI project data and tasks are automatically saved to SharePoint with a structured folder hierarchy for GMP compliance and audit trail requirements.

### Folder Structure
```
Data Exports/
├── Manufacturing/
│   └── {timestamp}/               # e.g., "2025-10-15_0945"
│       ├── lims_test_results.csv
│       ├── mes_batch_records.csv
│       └── production_orders.csv
│
├── CI Projects/
│   └── CI-{timestamp}-{number}.json  # e.g., "CI-2025-10-15_0945-098.json"
│
└── PDCA Reports/
    └── {timestamp}/               # e.g., "2025-10-15_0945"
        ├── Plan_Phase/
        │   ├── CI-{id}-plan-notes.json
        │   └── CI-{id}-plan-tasks.json  ⭐ TASKS STORED HERE
        ├── Do_Phase/
        │   ├── CI-{id}-do-notes.json
        │   └── CI-{id}-do-tasks.json    ⭐ TASKS STORED HERE
        ├── Check_Phase/
        │   ├── CI-{id}-check-notes.json
        │   ├── CI-{id}-check-tasks.json ⭐ TASKS STORED HERE
        │   └── CI-{id}-agent-report.json
        └── Act_Phase/
            ├── CI-{id}-act-notes.json
            └── CI-{id}-completion-summary.json
```

### Task Storage Naming Convention
**Pattern:** `CI-{timestamp}-{number}-{phase}-tasks.json`

**Examples:**
- `CI-2025-10-15_0945-098-plan-tasks.json`
- `CI-2025-10-15_0945-098-do-tasks.json`
- `CI-2025-10-15_0945-098-check-tasks.json`

### Task File Structure
```json
{
  "ci_id": "CI-2025-10-15_0945-098",
  "phase": "Do",
  "tasks": [
    {
      "task_id": "TSK-001",
      "title": "Review batch records",
      "status": "in_progress",
      "assigned_to": "engineer@company.com",
      "created_at": "2025-10-20T14:30:00Z",
      "due_date": "2025-10-25T17:00:00Z",
      "source": "AI",
      "history": [
        {
          "timestamp": "2025-10-20T14:30:00Z",
          "action": "created",
          "user": "system"
        }
      ],
      "comments": []
    }
  ],
  "last_updated": "2025-10-20T14:30:00Z"
}
```

### Key Benefits
1. **Separation of Concerns:** Tasks stored separately from CI project JSON
2. **Performance:** Lightweight CI project files (no embedded task arrays)
3. **Audit Trail:** Complete task history preserved in dedicated files
4. **GMP Compliance:** Immutable storage with full change tracking
5. **Easy Retrieval:** Predictable file paths for all phases

### When Tasks Are Saved
- **Tool 12 (InitializePlanPhase):** Creates initial AI-suggested tasks in Plan phase
- **Tool 13 (PDCACompletePlan):** Saves all Plan tasks and moves incomplete to Do phase
- **Tool 19 (AddProjectTask):** Saves new task to current phase folder
- **Tool 20 (UpdateProjectTask):** Updates and re-saves task file
- **Tool 23 (SubmitTaskForReview):** Updates task status and re-saves
- **Tool 24 (ReviewTask):** Updates task with approval/rejection and re-saves
- **Tool 26 (CompleteTask):** Updates task to completed and re-saves
- **Tool 28 (CancelTask):** Marks task as cancelled (soft delete) and re-saves

---

## 1. System & Health Tools

### Tool 1: CheckHealth
**Method:** GET  
**URL:** `/health`  
**Request:** No body  
**Response - Import from sample:**
```json
{
  "app": "CI Agent API",
  "status": "healthy",
  "timestamp": "2025-10-20T11:26:50.259611",
  "version": "1.0.0",
  "sharepoint_connected": true,
  "projects_loaded": 94
}
```
**Power Apps Usage:**
```powerapps
Set(varHealthStatus, CIAgentAPI.CheckHealth());
If(varHealthStatus.status = "healthy", 
   Notify("System is operational", Success),
   Notify("System issues detected", Error)
)
```

### Tool 2: ReloadCIHistory
**Method:** POST  
**URL:** `/ci/reload-history`  
**Request:** No body or empty object {}  
**Response - Import from sample:**
```json
{
  "status": "success",
  "projects_reloaded": 94,
  "message": "Successfully reloaded 94 CI projects from SharePoint",
  "reload_summary": {
    "new_projects": 3,
    "updated_projects": 15,
    "total_files_processed": 112,
    "source": "SharePoint CI Projects folder",
    "timestamp": "2025-10-20T15:00:00Z"
  }
}
```

---

## 2. Data Generation & Validation Tools

### Tool 3: GenerateManufacturingData
**Method:** POST  
**URL:** `/data/generate-manufacturing`  
**Request - Import from sample:**
```json
{
  "data_types": ["lims_test_results", "mes_batch_records", "production_orders"],
  "num_records": 10,
  "date_range": {
    "start": "2025-10-01",
    "end": "2025-10-20"
  }
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Generated 10 records for each data type",
  "files_created": [
    {
      "type": "lims_test_results",
      "filename": "lims_test_results_2025-10-20_1435.csv",
      "records": 10,
      "sharepoint_path": "/Data Exports/2025-10-20_1435/lims_test_results.csv"
    },
    {
      "type": "mes_batch_records", 
      "filename": "mes_batch_records_2025-10-20_1435.csv",
      "records": 10,
      "sharepoint_path": "/Data Exports/2025-10-20_1435/mes_batch_records.csv"
    }
  ],
  "data_source_folder": "2025-10-20_1435"
}
```

### Tool 4: ValidateDataQuality
**Method:** POST  
**URL:** `/validate-quality`  
**Request - Import from sample:**
```json
{
  "data_source": "lims_test_results",
  "validation_rules": ["completeness", "range_check", "format_validation"],
  "folder": "2025-10-20_1435"
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "validation_results": {
    "data_source": "lims_test_results",
    "total_records": 100,
    "valid_records": 95,
    "invalid_records": 5,
    "validation_errors": [
      {
        "row": 23,
        "field": "ph_level",
        "error": "Missing required value",
        "sample_id": "SAMPLE_223"
      },
      {
        "row": 45,
        "field": "temperature",
        "error": "Value 125.5 outside valid range (20-100)",
        "sample_id": "SAMPLE_245"
      }
    ],
    "validation_summary": {
      "completeness": "95%",
      "accuracy": "98%",
      "consistency": "97%"
    }
  }
}
```

---

## 3. OOS Detection & Analysis Tools

### Tool 5: ScanOOSSharePoint
**Method:** POST  
**URL:** `/ci/scan-oos-sharepoint`  
**Request - Import from sample:**
```json
{
  "force_scan": true,
  "folders_to_scan": ["2025-10-20_1435"],
  "severity_filter": ["Critical", "Major"]
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "scan_summary": {
    "folders_scanned": 1,
    "files_processed": 3,
    "oos_found": 3,
    "new_ci_projects_created": 2,
    "existing_projects_updated": 1
  },
  "projects": [
    {
      "ci_id": "CI-2025-10-20_1435-001",
      "test_name": "pH Level",
      "severity": "Critical",
      "sample_id": "SAMPLE_301",
      "status": "new",
      "pdca_status": "Plan"
    },
    {
      "ci_id": "CI-2025-10-20_1435-002",
      "test_name": "Viscosity",
      "severity": "Major",
      "sample_id": "SAMPLE_302",
      "status": "new",
      "pdca_status": "Plan"
    }
  ],
  "scan_timestamp": "2025-10-20T14:35:22Z"
}
```

### Tool 6: AnalyzeOOSCases
**Method:** POST  
**URL:** `/analyze-oos`  
**Request - Import from sample:**
```json
{
  "sample_id": "SAMPLE_300",
  "test_name": "Assay (Potency)",
  "include_history": true
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "oos_analysis": {
    "sample_id": "SAMPLE_300",
    "test_name": "Assay (Potency)",
    "test_failed": "Assay (Potency)",
    "expected_range": "95.0-105.0%",
    "actual_value": "92.0%",
    "deviation": "-3.16%",
    "severity": "Minor",
    "batch_id": "BATCH-2025-001",
    "product": "Aspirin 100mg",
    "historical_data": {
      "previous_tests": 5,
      "previous_failures": 0,
      "average_value": "99.8%"
    },
    "impact_assessment": "Single occurrence, low risk"
  }
}
```

### Tool 7: AnalyzeRootCause (AI Root Cause Analysis)
**Method:** POST  
**URL:** `/llm-root-cause`  
**Request - Import from sample:**
```json
{
  "test_name": "pH Level",
  "expected_range": "6.8-7.2",
  "actual_value": "8.5",
  "batch_id": "BATCH-2025-001",
  "product_name": "Aspirin 100mg",
  "additional_context": "Buffer preparation stage",
  "include_recommendations": true
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "analysis_id": "RCA-2025-10-20-001",
  "root_cause_analysis": {
    "most_likely_causes": [
      {
        "cause": "Incorrect buffer solution concentration",
        "probability": 0.75,
        "explanation": "pH deviation suggests excess base in buffer preparation"
      },
      {
        "cause": "Equipment calibration drift",
        "probability": 0.15,
        "explanation": "pH meter may require recalibration"
      },
      {
        "cause": "Operator error in pH adjustment",
        "probability": 0.10,
        "explanation": "Manual adjustment may have overcompensated"
      }
    ],
    "confidence_score": 0.85,
    "recommended_actions": [
      "Verify buffer preparation SOPs are followed",
      "Check pH meter calibration records",
      "Review operator training records",
      "Test retained buffer samples"
    ],
    "similar_incidents": 2,
    "ai_model_version": "gpt-4-turbo"
  }
}
```
**Note:** This tool now uses real OpenAI GPT-4 when OPENAI_API_KEY is configured. Without the API key, it falls back to rule-based pharmaceutical analysis.

---

## 4. Project Views & Management Tools

### Tool 8: ListCIProjects
**Method:** GET  
**URL:** `/ci/projects`  
**Request:** No body  
**Response - Import from sample:**
```json
{
  "status": "success",
  "total_projects": 94,
  "projects": [
    {
      "ci_id": "CI-2025-09-29_0949-094",
      "created_timestamp": "2025-09-29T09:55:28.024803",
      "data_source_folder": "2025-09-29_0949",
      "pdca_status": "Plan",
      "prioritization": 30,
      "priority_score": 30,
      "sample_id": "SAMPLE_300",
      "severity": "Minor",
      "test_name": "Assay (Potency)",
      "batch_id": "BATCH-2025-001",
      "product_name": "Aspirin 100mg",
      "assignee": "John Smith",
      "days_in_current_phase": 2
    }
  ],
  "filters_available": ["severity", "pdca_status", "assignee", "product_name"]
}
```
**Power Apps Gallery Binding:**
```powerapps
ClearCollect(colCIProjects, CIAgentAPI.ListCIProjects().projects);
// Gallery Items: colCIProjects
// Label1.Text: ThisItem.ci_id
// Label2.Text: ThisItem.test_name
// Label3.Text: ThisItem.pdca_status
```

### Tool 9: GetCIProjectDetails
**Method:** GET  
**URL:** `/ci/projects/{ci_id}`  
**Request:** No body (ci_id in URL)  
**Response - Import from sample:**
```json
{
  "status": "success",
  "project": {
    "ci_id": "CI-2025-09-29_0949-094",
    "created_timestamp": "2025-09-29T09:55:28.024803",
    "data_source_folder": "2025-09-29_0949",
    "pdca_status": "Do",
    "prioritization": 30,
    "priority_score": 30,
    "sample_id": "SAMPLE_300",
    "severity": "Minor",
    "test_name": "Assay (Potency)",
    "oos_details": {
      "expected_value": "95-105%",
      "actual_value": "92%",
      "deviation_percentage": -3.16,
      "batch_id": "BATCH-2025-001",
      "product_name": "Aspirin 100mg",
      "test_date": "2025-09-28",
      "lot_numbers": ["LOT-2025-001A", "LOT-2025-001B"]
    },
    "pdca_phases": {
      "plan_phase": {
        "start_date": "2025-09-29T09:55:28Z",
        "end_date": "2025-10-01T14:30:00Z",
        "duration_days": 2.2,
        "success_criteria": [
          "Identify root cause",
          "Review procedures",
          "Check training records"
        ],
        "notes": ["Initial assessment completed"]
      },
      "do_phase": {
        "start_date": "2025-10-01T14:30:00Z",
        "end_date": null,
        "duration_days": 19,
        "investigation_notes": ["Equipment check in progress"],
        "evidence_collected": ["Calibration records", "Batch records"]
      },
      "check_phase": null,
      "act_phase": null
    },
    "tasks": [
      {
        "id": "TSK-001",
        "title": "Review batch records",
        "status": "completed",
        "assignee": "John Smith",
        "completed_date": "2025-10-15"
      }
    ],
    "attachments": [
      {
        "name": "Batch_Record_BATCH-2025-001.pdf",
        "type": "pdf",
        "size": "2.3MB",
        "uploaded_date": "2025-10-02",
        "sharepoint_url": "https://sharepoint.com/..."
      }
    ],
    "audit_trail": [
      {
        "timestamp": "2025-09-29T09:55:28Z",
        "action": "Project Created",
        "user": "System",
        "details": "OOS detected via automated scan"
      }
    ]
  }
}
```

### Tool 10: GetProjectStats
**Method:** GET  
**URL:** `/ci/projects/stats`  
**Request:** No body  
**Response - Import from sample:**
```json
{
  "status": "success",
  "statistics": {
    "total_projects": 94,
    "by_status": {
      "Plan": 45,
      "Do": 30,
      "Check": 15,
      "Act": 4
    },
    "by_severity": {
      "Critical": 20,
      "Major": 50,
      "Minor": 24
    },
    "by_product": {
      "Aspirin 100mg": 25,
      "Ibuprofen 200mg": 18,
      "Acetaminophen 500mg": 15,
      "Others": 36
    },
    "trends": {
      "new_this_week": 12,
      "closed_this_week": 8,
      "average_resolution_days": 5.2,
      "overdue_projects": 6
    },
    "top_failure_modes": [
      {"test": "pH Level", "count": 15, "percentage": "16%"},
      {"test": "Assay", "count": 12, "percentage": "13%"},
      {"test": "Dissolution", "count": 10, "percentage": "11%"}
    ]
  },
  "last_updated": "2025-10-20T15:00:00Z"
}
```
**Power Apps Dashboard:**
```powerapps
Set(varStats, CIAgentAPI.GetCIStats().statistics);
// Card1: varStats.total_projects
// PieChart: varStats.by_severity
// ColumnChart: varStats.by_status
```

---

## 5. PDCA Phase Flow Tools

**PDCA Workflow:**
1. **Tool 12 (InitializePlanPhase)**: AI generates initial task list based on OOS type and severity
2. **Tool 13 (PDCACompletePlan)**: Human specialist reviews AI tasks, adds missing items, and completes Plan phase
3. **Tool 19 (AddProjectTask)**: During any phase, human can add more tasks if needed
4. **Tool 14 (PDCACompleteDo)**: Complete Do phase when all investigation tasks are done
5. **Tool 15 (PDCAAgentCheck)**: AI generates Check phase assessment report
6. **Tool 16 (PDCACheckDecision)**: Human reviews AI report and makes final approve/reject decision
7. **Tool 17 (PDCACompleteAct)**: System marks investigation as complete

### Tool 11: PDCAWorkflowManagement
**Method:** GET  
**URL:** `/pdca/workflow`  
**Request:** No body  
**Response - Import from sample:**
```json
{
  "status": "success",
  "workflow_overview": {
    "total_active_investigations": 90,
    "total_completed": 4,
    "by_phase": {
      "Plan": {
        "count": 45,
        "average_days": 2.1,
        "overdue": 3
      },
      "Do": {
        "count": 30,
        "average_days": 5.3,
        "overdue": 2
      },
      "Check": {
        "count": 15,
        "average_days": 1.5,
        "overdue": 1
      },
      "Act": {
        "count": 0,
        "average_days": 0.5,
        "overdue": 0
      }
    },
    "workflow_metrics": {
      "average_total_cycle_time_days": 9.4,
      "projects_completed_this_month": 12,
      "success_rate": "92%"
    },
    "bottlenecks": [
      {
        "phase": "Do",
        "issue": "Resource constraints",
        "impact": "5 projects delayed"
      }
    ]
  }
}
```

### Tool 12: InitializePlanPhase
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/initialize-plan`  
**Request:** No body or empty object {}  
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Plan phase initialized with AI-suggested tasks",
  "initialization_summary": {
    "ci_id": "CI-2025-09-29_0949-094",
    "tasks_created": 5,
    "ai_confidence": 0.92,
    "based_on": "OOS type: Assay (Potency), Severity: Minor"
  },
  "tasks": [
    {
      "id": "TSK-001",
      "title": "Review analytical method and calculations",
      "description": "Verify test method accuracy and calculation formulas",
      "priority": "high",
      "estimated_hours": 4,
      "ai_suggested": true
    },
    {
      "id": "TSK-002",
      "title": "Check reference standard potency",
      "description": "Verify reference standard certificate and storage conditions",
      "priority": "high",
      "estimated_hours": 2,
      "ai_suggested": true
    }
  ],
  "task_location": "/PDCA Reports/2025-09-29_0949/Plan_Phase/CI-2025-09-29_0949-094-plan-tasks.json"
}
```

### Tool 13: PDCACompletePlan
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/complete-plan`  
**Description:** After reviewing AI-suggested tasks from Tool 12 (InitializePlanPhase), the specialist can add **any number of additional tasks**, success criteria, and notes that the AI may have missed. This ensures the investigation plan is complete before moving to Do phase.  
**Request - Import from sample (example shows 2 additional tasks, but you can add as many as needed):**
```json
{
  "success_criteria": [
    "Identify root cause of pH deviation",
    "Verify buffer preparation procedures",
    "Review operator training records",
    "Check equipment calibration status",
    "Analyze retained samples"
  ],
  "human_added_notes": "CI Lead reviewed AI suggestions and added: Need to also check water system pH history for past 30 days and interview night shift operators who prepared the buffer.",
  "additional_tasks": [
    {
      "title": "Review water system pH logs for past 30 days",
      "description": "Check if there were any water quality deviations that could affect buffer pH",
      "priority": "high",
      "estimated_hours": 3
    },
    {
      "title": "Interview night shift operators",
      "description": "Talk to operators who prepared the buffer on the night shift",
      "priority": "medium",
      "estimated_hours": 4
    }
  ],
  "assigned_to": "Investigation Team A",
  "estimated_completion_days": 7
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Plan phase completed successfully. Human added 2 additional tasks (can add any number).",
  "phase_transition": {
    "ci_id": "CI-2025-09-29_0949-094",
    "previous_phase": "Plan",
    "current_phase": "Do",
    "transition_timestamp": "2025-10-20T15:30:00Z",
    "plan_summary": {
      "duration_days": 2,
      "success_criteria_count": 5,
      "ai_suggested_tasks": 5,
      "human_added_tasks": 2,
      "total_tasks": 7
    }
  },
  "next_steps": "Begin investigation in Do phase",
  "all_tasks": [
    {
      "id": "TSK-001",
      "title": "Identify root cause of pH deviation",
      "source": "AI",
      "due_date": "2025-10-22"
    },
    {
      "id": "TSK-002",
      "title": "Review water system pH logs for past 30 days",
      "source": "Human",
      "due_date": "2025-10-23"
    },
    {
      "id": "TSK-003",
      "title": "Interview night shift operators",
      "source": "Human",
      "due_date": "2025-10-24"
    }
  ],
  "human_notes_saved": true,
  "tasks_saved_to": {
    "plan_phase": "/PDCA Reports/2025-10-15_0945/Plan_Phase/CI-2025-10-15_0945-098-plan-tasks.json",
    "do_phase": "/PDCA Reports/2025-10-15_0945/Do_Phase/CI-2025-10-15_0945-098-do-tasks.json"
  }
}
```

### Tool 14: PDCACompleteDo
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/complete-do`  
**Description:** Complete Do phase when all investigation is done OR return to Plan phase if more tasks need to be added.  
**Request - Import from sample (Normal completion):**
```json
{
  "investigation_notes": "Root cause analysis completed. Equipment calibration drift identified as primary cause. pH meter was 0.3 units off calibration. Recalibration performed and verified.",
  "evidence_collected": [
    "pH meter calibration certificates",
    "Maintenance logs showing last calibration date",
    "Comparative analysis with backup pH meter"
  ],
  "corrective_actions_taken": [
    "Recalibrated primary pH meter",
    "Updated calibration frequency from monthly to bi-weekly",
    "Retrained operators on calibration procedures"
  ]
}
```
**Request - Import from sample (Return to Plan to add more tasks):**
```json
{
  "return_to_plan": true,
  "return_reason": "During investigation, we discovered additional areas that need investigation: water system history and supplier quality data review.",
  "user_email": "john.smith@company.com"
}
```
**Response - Import from sample (Normal completion):**
```json
{
  "status": "success",
  "message": "Do phase completed. All tasks verified as complete.",
  "phase_transition": {
    "ci_id": "CI-2025-09-29_0949-094",
    "previous_phase": "Do",
    "current_phase": "Check",
    "transition_timestamp": "2025-10-20T16:00:00Z",
    "do_summary": {
      "duration_days": 5,
      "tasks_completed": 5,
      "evidence_items": 3,
      "corrective_actions": 3
    }
  },
  "validation": {
    "all_tasks_complete": true,
    "evidence_sufficient": true,
    "ready_for_check": true
  },
  "next_action": "AI agent will generate verification report"
}
```
**Response - Import from sample (Return to Plan):**
```json
{
  "status": "success",
  "message": "Returned to Plan phase. You can now add additional tasks.",
  "phase_transition": {
    "ci_id": "CI-2025-09-29_0949-094",
    "previous_phase": "Do",
    "current_phase": "Plan",
    "transition_timestamp": "2025-10-20T16:00:00Z",
    "reason": "During investigation, we discovered additional areas that need investigation: water system history and supplier quality data review."
  },
  "next_steps": "Add additional tasks, then complete Plan phase again to return to Do phase",
  "audit_recorded": true
}
```

### Tool 15: PDCAAgentCheck
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/agent-check`  
**Request:** No body or empty object {}  
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "AI agent has generated Check phase assessment report",
  "agent_report": {
    "report_id": "PDCA-CHECK-CI-2025-09-29_0949-094-20251020",
    "generated_at": "2025-10-20T16:15:00Z",
    "ai_assessment": {
      "investigation_quality": "comprehensive",
      "root_cause_validity": "confirmed",
      "corrective_action_adequacy": "sufficient",
      "confidence_score": 0.94
    },
    "findings_summary": [
      "Equipment calibration drift confirmed as root cause",
      "Corrective actions appropriately address the issue",
      "Preventive measures implemented to avoid recurrence"
    ],
    "recommendation": "approve",
    "report_location": "/PDCA Reports/2025-09-29_0949/Check_Phase/agent-assessment.pdf"
  }
}
```
**Note:** This tool now uses real OpenAI GPT-4 when OPENAI_API_KEY is configured for intelligent assessment generation.

### Tool 16: PDCACheckDecision
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/check-decision`  
**Request - Import from sample:**
```json
{
  "decision": "approve",
  "notes": "Investigation thorough and complete. Root cause identified and addressed. Corrective actions appropriate. Recommend closure.",
  "verification_checklist": {
    "root_cause_identified": true,
    "corrective_actions_adequate": true,
    "preventive_actions_defined": true,
    "documentation_complete": true
  },
  "additional_requirements": []
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Check phase decision recorded. Project approved for completion.",
  "decision_summary": {
    "ci_id": "CI-2025-09-29_0949-094",
    "decision": "approve",
    "decided_by": "CI Lead",
    "decision_timestamp": "2025-10-20T16:30:00Z",
    "next_phase": "Act"
  },
  "project_status": {
    "current_phase": "Act",
    "ready_for_completion": true,
    "all_criteria_met": true
  },
  "audit_record": {
    "decision_id": "DEC-2025-10-20-001",
    "saved_to_sharepoint": true,
    "immutable_record": true
  }
}
```

### Tool 17: PDCACompleteAct
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/complete-act`  
**Request:** Empty body {} or no body  
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "CI investigation completed and closed successfully",
  "completion_summary": {
    "ci_id": "CI-2025-09-29_0949-094",
    "final_status": "Completed",
    "completion_timestamp": "2025-10-20T16:45:00Z",
    "total_investigation_days": 22,
    "phases_summary": {
      "Plan": {"days": 2, "status": "completed"},
      "Do": {"days": 18, "status": "completed"},
      "Check": {"days": 1.5, "status": "completed"},
      "Act": {"days": 0.5, "status": "completed"}
    }
  },
  "investigation_metrics": {
    "total_tasks": 5,
    "tasks_completed": 5,
    "success_rate": "100%",
    "on_time_completion": true
  },
  "final_report": {
    "sharepoint_location": "/PDCA Reports/2025-09-29_0949/Act_Phase/CI-2025-09-29_0949-094-final-report.pdf",
    "report_generated": true,
    "includes_all_phases": true
  },
  "lessons_learned": [
    "Implement bi-weekly calibration schedule",
    "Add redundant pH measurement step",
    "Update SOP for buffer preparation"
  ]
}
```

---

## 6. Task Management Tools - Lifecycle Order (14 Tools)

**Task Lifecycle Flow:**
1. **Tool 18 (GetProjectTasks)**: View all tasks
2. **Tool 19 (AddProjectTask)**: Create new task  
3. **Tool 20 (UpdateProjectTask)**: Update task details
4. **Tool 21 (SetTaskDueDate)**: Set due date
5. **Tool 22 (AddTaskComment)**: Add comments/feedback
6. **NEW Tool 23 (SubmitTaskForReview)**: Worker submits task for approval
7. **NEW Tool 24 (ReviewTask)**: Quality Lead approves or rejects
8. **NEW Tool 25 (GetPendingReviewTasks)**: View tasks awaiting review
9. **Tool 26 (CompleteTask)**: Mark task complete (direct, no review)
10. **Tool 27 (ExtendTaskDeadline)**: Extend due date with reason
11. **Tool 28 (CancelTask)**: Cancel task with audit trail
12. **Tool 29 (GetOverdueTasks)**: View all overdue tasks
13. **Tool 30 (GetMyOverdueTasks)**: View my overdue tasks
14. **Tool 31 (CheckOverdueTasks)**: Scheduled overdue check

### Tool 18: GetProjectTasks
**Method:** GET  
**URL:** `/ci/projects/{ci_id}/tasks`  
**Request:** No body  
**Response - Import from sample:**
```json
{
  "status": "success",
  "ci_id": "CI-2025-09-29_0949-094",
  "current_phase": "Do",
  "tasks": [
    {
      "id": "TSK-001",
      "title": "Review analytical method and calculations",
      "description": "Verify test method accuracy and calculation formulas",
      "status": "completed",
      "phase": "Do",
      "assignee": "John Smith",
      "priority": "high",
      "created_date": "2025-10-01T10:00:00Z",
      "due_date": "2025-10-03T17:00:00Z",
      "completed_date": "2025-10-02T15:30:00Z",
      "estimated_hours": 4,
      "actual_hours": 3.5,
      "completion_notes": "Method verified correct. No calculation errors found.",
      "comments": [
        {
          "timestamp": "2025-10-02T14:00:00Z",
          "author": "John Smith",
          "comment": "Reviewing SOP-LAB-001 for calculation verification"
        }
      ]
    },
    {
      "id": "TSK-002",
      "title": "Check reference standard potency",
      "status": "in_progress",
      "phase": "Do",
      "assignee": "Jane Doe",
      "priority": "high",
      "progress_percentage": 60,
      "blockers": []
    }
  ],
  "task_summary": {
    "total": 5,
    "completed": 1,
    "in_progress": 2,
    "pending": 2,
    "overdue": 0
  }
}
```

### Tool 19: AddProjectTask
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks`  
**Request - Import from sample:**
```json
{
  "title": "Interview operators from affected shift",
  "description": "Conduct interviews with all operators who worked on the affected batch to identify any deviations",
  "assignee": "Sarah Johnson",
  "priority": "medium",
  "estimated_hours": 6,
  "due_date": "2025-10-25",
  "phase": "Do",
  "category": "Investigation",
  "dependencies": ["TSK-003"]
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Task added successfully",
  "task": {
    "id": "TSK-006",
    "title": "Interview operators from affected shift",
    "status": "pending",
    "phase": "Do",
    "created_by": "CI Lead",
    "created_at": "2025-10-20T17:00:00Z",
    "task_number": 6,
    "sharepoint_updated": true
  },
  "project_update": {
    "total_tasks": 6,
    "phase_task_count": {
      "Plan": 0,
      "Do": 6,
      "Check": 0
    }
  },
  "task_saved_to": "/PDCA Reports/2025-10-15_0945/Do_Phase/CI-2025-10-15_0945-098-do-tasks.json"
}
```

### Tool 20: UpdateProjectTask
**Method:** PUT  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}`  
**Request - Import from sample:**
```json
{
  "status": "in_progress",
  "assignee": "Michael Brown",
  "progress_percentage": 40,
  "notes": "Started equipment verification. Found calibration certificate expired.",
  "blockers": ["Waiting for new calibration certificate from vendor"],
  "actual_hours": 2.5
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Task updated successfully",
  "task_update": {
    "task_id": "TSK-004",
    "fields_updated": ["status", "assignee", "progress_percentage", "notes", "blockers", "actual_hours"],
    "previous_status": "pending",
    "new_status": "in_progress",
    "updated_by": "CI Lead",
    "updated_at": "2025-10-20T17:15:00Z"
  },
  "validation": {
    "assignee_valid": true,
    "status_transition_valid": true
  }
}
```

### Tool 21: SetTaskDueDate
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}/set-due`  
**Request - Import from sample:**
```json
{
  "due_date": "2025-10-28",
  "due_time": "17:00:00",
  "reason": "Aligning with monthly audit schedule. Auditor availability confirmed.",
  "notify_assignee": true,
  "update_dependent_tasks": true
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Due date updated successfully",
  "due_date_update": {
    "task_id": "TSK-005",
    "previous_due_date": "2025-10-25",
    "new_due_date": "2025-10-28T17:00:00Z",
    "business_days_extended": 3,
    "reason_recorded": true
  },
  "notifications": {
    "assignee_notified": true,
    "notification_method": "email",
    "notification_sent_to": "jane.doe@company.com"
  },
  "dependent_tasks_updated": [
    {
      "task_id": "TSK-007",
      "new_due_date": "2025-10-30",
      "auto_adjusted": true
    }
  ]
}
```

### Tool 22: AddTaskComment
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}/comment`  
**Request - Import from sample:**
```json
{
  "comment": "Discussed with QA team. They confirmed buffer preparation SOP was followed correctly. Proceeding with equipment check.",
  "author": "John Smith",
  "notify_assignee": true,
  "attachment_urls": []
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Comment added successfully",
  "comment_details": {
    "comment_id": "CMT-001",
    "task_id": "TSK-003",
    "timestamp": "2025-10-20T18:00:00Z",
    "author": "John Smith",
    "comment_length": 112
  },
  "task_update": {
    "total_comments": 3,
    "last_activity": "2025-10-20T18:00:00Z",
    "assignee_notified": true
  }
}
```

### Tool 23: SubmitTaskForReview
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}/submit-for-review`  
**Description:** Worker submits completed task to Quality Lead or Manager for approval. Task status changes to `pending_review`. This is the NEW approval workflow step between task work and completion.  
**Request - Import from sample:**
```json
{
  "user_email": "j.kim@company.com",
  "completion_notes": "Baseline data collected. N=100 samples analyzed. Data file attached to SharePoint folder. All acceptance criteria met.",
  "actual_hours": 7.5,
  "evidence_attached": [
    "baseline_data.xlsx",
    "sampling_protocol.pdf",
    "statistical_analysis.pdf"
  ],
  "reviewer_role": "Quality Lead",
  "reviewer_email": "patel@company.com"
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Task submitted for review by Quality Lead",
  "task_submission": {
    "task_id": "TSK-001",
    "task_title": "Collect baseline data",
    "submitted_by": "j.kim@company.com",
    "submitted_at": "2025-10-20T18:30:00Z",
    "reviewer": "patel@company.com",
    "review_status": "awaiting_review",
    "completion_notes": "Baseline data collected. N=100 samples analyzed...",
    "actual_hours": 7.5,
    "evidence_count": 3
  },
  "next_steps": "Waiting for Quality Lead to approve or reject the task",
  "audit_recorded": true
}
```
**Power Apps Usage:**
```powerapps
// Submit button in task detail screen
CIAgentAPI.SubmitTaskForReview({
    ci_id: varSelectedProject.ci_id,
    task_id: varSelectedTask.id,
    user_email: User().Email,
    completion_notes: txtCompletionNotes.Text,
    actual_hours: Value(txtActualHours.Text),
    evidence_attached: colEvidenceFiles.name,
    reviewer_email: ddReviewer.Selected.Email
});
Notify("Task submitted for review", Success)
```

### Tool 24: ReviewTask
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}/review`  
**Description:** Quality Lead or Manager reviews submitted task and makes decision. **APPROVE** = task marked complete. **REJECT** = sent back to worker with feedback for rework. Tracks rejection count and history.  
**Request - Import from sample (APPROVE):**
```json
{
  "reviewer_email": "patel@company.com",
  "decision": "approve",
  "review_notes": "Data collection methodology is sound. Sample size adequate. Statistical analysis appropriate. All acceptance criteria met. Approved."
}
```
**Request - Import from sample (REJECT):**
```json
{
  "reviewer_email": "patel@company.com",
  "decision": "reject",
  "review_notes": "Sample size insufficient for statistical significance. Need N=150 minimum per SOP-QC-001.",
  "corrective_actions_needed": [
    "Collect additional 50 samples",
    "Re-run statistical analysis with N=150",
    "Update data file with complete dataset"
  ]
}
```
**Response - Import from sample (APPROVED):**
```json
{
  "status": "success",
  "message": "Task approved and marked as completed",
  "review_result": {
    "task_id": "TSK-001",
    "task_title": "Collect baseline data",
    "decision": "approve",
    "reviewed_by": "patel@company.com",
    "reviewed_at": "2025-10-20T19:15:00Z",
    "review_notes": "Data collection methodology is sound...",
    "new_task_status": "completed"
  },
  "next_steps": "Task is now complete",
  "audit_recorded": true
}
```
**Response - Import from sample (REJECTED):**
```json
{
  "status": "success",
  "message": "Task rejected and sent back for rework",
  "review_result": {
    "task_id": "TSK-001",
    "task_title": "Collect baseline data",
    "decision": "reject",
    "reviewed_by": "patel@company.com",
    "reviewed_at": "2025-10-20T19:15:00Z",
    "review_notes": "Sample size insufficient for statistical significance...",
    "new_task_status": "in_progress",
    "corrective_actions_needed": [
      "Collect additional 50 samples",
      "Re-run statistical analysis with N=150",
      "Update data file with complete dataset"
    ],
    "rejection_count": 1,
    "assigned_back_to": "j.kim@company.com"
  },
  "next_steps": "Worker (j.kim@company.com) must address feedback and resubmit",
  "audit_recorded": true
}
```
**Power Apps Usage:**
```powerapps
// Approve button
CIAgentAPI.ReviewTask({
    ci_id: varSelectedProject.ci_id,
    task_id: varPendingTask.task_id,
    reviewer_email: User().Email,
    decision: "approve",
    review_notes: txtReviewNotes.Text
});
Notify("Task approved", Success);

// Reject button
CIAgentAPI.ReviewTask({
    ci_id: varSelectedProject.ci_id,
    task_id: varPendingTask.task_id,
    reviewer_email: User().Email,
    decision: "reject",
    review_notes: txtReviewNotes.Text,
    corrective_actions_needed: colCorrectiveActions.action
});
Notify("Task rejected - sent back for rework", Warning);
```

### Tool 25: GetPendingReviewTasks
**Method:** GET  
**URL:** `/ci/projects/{ci_id}/tasks/pending-review`  
**Description:** Returns all tasks in `pending_review` status for a CI project. Shows tasks awaiting approval from Quality Lead or other reviewers. Use this to build a "Review Queue" screen.  
**Request:** No body (ci_id in URL)  
**Response - Import from sample:**
```json
{
  "status": "success",
  "ci_id": "CI-2025-09-29_0949-094",
  "pending_review_count": 2,
  "tasks": [
    {
      "task_id": "TSK-001",
      "title": "Collect baseline data",
      "submitted_by": "j.kim@company.com",
      "submitted_at": "2025-10-20T18:30:00Z",
      "reviewer": "patel@company.com",
      "completion_notes": "Baseline data collected. N=100 samples analyzed. Data file attached to SharePoint folder.",
      "actual_hours": 7.5,
      "evidence_count": 3,
      "phase": "Do"
    },
    {
      "task_id": "TSK-003",
      "title": "Root cause analysis",
      "submitted_by": "m.brown@company.com",
      "submitted_at": "2025-10-20T17:45:00Z",
      "reviewer": "Quality Lead (Patel)",
      "completion_notes": "Completed 5-Why analysis. Root cause identified as calibration drift.",
      "actual_hours": 4.0,
      "evidence_count": 2,
      "phase": "Do"
    }
  ]
}
```
**Power Apps Usage:**
```powerapps
// Review Queue Gallery
ClearCollect(
    colPendingReview,
    CIAgentAPI.GetPendingReviewTasks({
        ci_id: varSelectedProject.ci_id
    }).tasks
);

// Badge showing pending count
varPendingReviewCount = CountRows(colPendingReview)
```

### Tool 26: CompleteTask
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}/complete`  
**Request - Import from sample:**
```json
{
  "completion_notes": "Equipment verification completed. HPLC system found to be within specifications. Column efficiency was marginal but acceptable. Recommended column replacement within 30 days.",
  "actual_hours": 7.5,
  "findings": [
    "HPLC calibration valid until 2025-12-15",
    "System suitability passed all criteria",
    "Column showing signs of aging but still functional"
  ],
  "follow_up_required": true,
  "follow_up_action": "Schedule column replacement"
}
```  
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Task completed successfully",
  "completion_summary": {
    "task_id": "TSK-004",
    "title": "Analyze equipment performance",
    "completed_by": "Michael Brown",
    "completed_at": "2025-10-20T17:30:00Z",
    "duration": {
      "estimated_hours": 6,
      "actual_hours": 7.5,
      "variance_percentage": 25
    }
  },
  "project_impact": {
    "phase_tasks_remaining": 2,
    "phase_completion_percentage": 60,
    "can_complete_phase": false
  },
  "audit_trail_updated": true
}
```

### Tool 27: ExtendTaskDeadline
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}/extend-due`  
**Request - Import from sample:**
```json
{
  "extension_days": 5,
  "reason": "Waiting for vendor to provide calibration certificate. Expected delivery by end of week.",
  "notify_stakeholders": true
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Task deadline extended successfully",
  "extension_details": {
    "task_id": "TSK-004",
    "original_due_date": "2025-10-20",
    "new_due_date": "2025-10-25",
    "extension_days": 5,
    "extension_count": 1,
    "reason_logged": true
  },
  "project_impact": {
    "phase_completion_delayed": true,
    "estimated_phase_completion": "2025-10-27",
    "dependent_tasks_affected": 2
  },
  "notifications_sent": ["project.manager@company.com", "ci.lead@company.com"]
}
```

### Tool 28: CancelTask
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/tasks/{task_id}/cancel`  
**Description:** Marks task as cancelled (NOT deleted) with full audit trail. Records WHO cancelled, WHEN, and WHY for GMP compliance. Task data is preserved forever but hidden from active lists.  
**Request - Import from sample:**
```json
{
  "reason": "Task is duplicate of TSK-003. No longer needed after root cause confirmed.",
  "user_email": "ci_lead@company.com"
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Task cancelled and recorded in audit trail",
  "task_cancellation": {
    "task_id": "TSK-006",
    "task_title": "Interview operators from affected shift",
    "cancelled_by": "ci_lead@company.com",
    "cancelled_at": "2025-10-20T18:15:00Z",
    "reason": "Task is duplicate of TSK-003. No longer needed after root cause confirmed.",
    "audit_recorded": true
  },
  "important_note": "Task is NOT deleted - marked as cancelled for GMP audit trail compliance",
  "visibility": "Task will be hidden from active task lists but preserved in audit records"
}
```
**Note:** This ensures FDA/EMA compliance by maintaining complete audit trail. Tasks are NEVER actually deleted from the system.

### Tool 29: GetOverdueTasks
**Method:** GET  
**URL:** `/ci/tasks/overdue`  
**Request:** No body  
**Response - Import from sample:**
```json
{
  "status": "success",
  "overdue_summary": {
    "total_overdue": 3,
    "by_severity": {
      "critical": 1,
      "high": 1,
      "medium": 1,
      "low": 0
    },
    "average_days_overdue": 2.3
  },
  "overdue_tasks": [
    {
      "ci_id": "CI-2025-10-15_0945-089",
      "task_id": "TSK-003",
      "title": "Complete operator interviews",
      "assignee": "Robert Wilson",
      "assignee_email": "robert.wilson@company.com",
      "due_date": "2025-10-18T17:00:00Z",
      "days_overdue": 2,
      "priority": "critical",
      "phase": "Do",
      "project_details": {
        "test_name": "Endotoxin",
        "severity": "Critical",
        "product": "Injectable Solution A"
      },
      "escalation_status": "Manager notified"
    },
    {
      "ci_id": "CI-2025-10-10_1400-077",
      "task_id": "TSK-001",
      "title": "Review stability data",
      "assignee": "Lisa Chen",
      "assignee_email": "lisa.chen@company.com",
      "due_date": "2025-10-19T17:00:00Z",
      "days_overdue": 1,
      "priority": "high",
      "phase": "Plan",
      "last_update": "2025-10-17T10:00:00Z"
    }
  ],
  "recommended_actions": [
    "Immediate follow-up required for critical task TSK-003",
    "Resource reallocation may be needed"
  ]
}
```

### Tool 30: GetMyOverdueTasks
**Method:** GET  
**URL:** `/ci/tasks/my-overdue`  
**Request:** No body (uses API key to identify user)  
**Response - Import from sample:**
```json
{
  "status": "success",
  "user": "john.smith@company.com",
  "overdue_count": 2,
  "tasks": [
    {
      "ci_id": "CI-2025-10-15_0945-089",
      "task_id": "TSK-003",
      "title": "Complete operator interviews",
      "due_date": "2025-10-18T17:00:00Z",
      "days_overdue": 2,
      "priority": "critical",
      "phase": "Do",
      "project_test": "Endotoxin",
      "project_severity": "Critical",
      "last_comment": "Started interviews, 3 of 5 completed"
    },
    {
      "ci_id": "CI-2025-10-12_1100-082",
      "task_id": "TSK-005",
      "title": "Review equipment logs",
      "due_date": "2025-10-19T17:00:00Z",
      "days_overdue": 1,
      "priority": "high",
      "phase": "Plan",
      "project_test": "pH Level",
      "project_severity": "Major"
    }
  ],
  "summary": {
    "critical_overdue": 1,
    "high_overdue": 1,
    "oldest_overdue_days": 2,
    "total_assigned_tasks": 8
  }
}
```

### Tool 31: CheckOverdueTasks
**Method:** POST  
**URL:** `/ci/tasks/check-overdue`  
**Request - Import from sample:**
```json
{
  "send_notifications": true,
  "include_summary_report": true,
  "escalate_critical": true
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "check_timestamp": "2025-10-20T19:00:00Z",
  "overdue_found": 12,
  "notifications_sent": 8,
  "escalations": 3,
  "summary": {
    "total_overdue": 12,
    "by_phase": {
      "Plan": 3,
      "Do": 7,
      "Check": 2
    },
    "by_days_overdue": {
      "1_day": 5,
      "2_3_days": 4,
      "4_7_days": 2,
      "over_7_days": 1
    },
    "critical_items": [
      {
        "ci_id": "CI-2025-10-10_0800-075",
        "task": "Complete sterility testing",
        "days_overdue": 8,
        "assignee": "lab.tech@company.com",
        "escalated_to": "lab.manager@company.com"
      }
    ]
  },
  "actions_taken": [
    "Email notifications sent to 8 assignees",
    "3 critical tasks escalated to managers",
    "Daily overdue report generated"
  ]
}
```

---

## 7. Phase Documentation Tools

### Tool 32: AddPhaseNote
**Method:** POST  
**URL:** `/ci/projects/{ci_id}/add-note`  
**Request - Import from sample:**
```json
{
  "phase": "Do",
  "note_type": "observation",
  "note": "During equipment verification, noticed unusual wear pattern on HPLC column. This may have contributed to the OOS result. Recommend implementing monthly column inspection protocol.",
  "author": "John Smith",
  "attachments": [],
  "tags": ["equipment", "preventive_action", "HPLC"]
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "message": "Note added successfully",
  "note_details": {
    "note_id": "NOTE-2025-10-20-001",
    "ci_id": "CI-2025-09-29_0949-094",
    "phase": "Do",
    "timestamp": "2025-10-20T19:30:00Z",
    "author": "John Smith",
    "note_type": "observation"
  },
  "sharepoint_update": {
    "file_updated": true,
    "location": "/PDCA Reports/2025-09-29_0949/Do_Phase/CI-2025-09-29_0949-094-do-notes.json",
    "total_notes_in_phase": 4
  },
  "audit_trail_updated": true
}

---

## 8. Extended OOS & Project Analysis

### Tool 33: AnalyzeCIProject
**Method:** POST
**URL:** `/ci/projects/{ci_id}/analyze`
**Purpose:** Project-specific AI analysis that combines OOS context, task history, comments and vendor-doc excerpts into a deep-dive report for the assigned engineer.
**Request - Import from sample:**
```json
{
  "depth": "deep",
  "include_vendor_docs": true,
  "include_similar_projects": true,
  "focus_areas": ["root_cause", "compliance_gaps", "preventive_actions"]
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "ci_id": "CI-2025-09-29_0949-094",
  "analysis": {
    "summary": "pH deviation most likely caused by buffer preparation drift; two similar incidents in the last 90 days.",
    "confidence_score": 0.82,
    "root_cause_hypotheses": [
      { "cause": "Buffer SOP deviation", "probability": 0.68 },
      { "cause": "pH meter calibration drift", "probability": 0.22 }
    ],
    "compliance_gaps": ["Missing second-operator verification on buffer prep"],
    "recommended_preventive_actions": [
      "Add electronic witness step in MES",
      "Shorten pH calibration interval to 24 h"
    ],
    "similar_projects": ["CI-2025-08-04_1015-076", "CI-2025-07-11_0830-061"],
    "vendor_doc_citations": [
      { "document": "PRJ-7825_MASTER_PACK.pdf", "page": 1247, "snippet": "Buffer concentration tolerance ±2 %" }
    ],
    "ai_model_version": "gpt-4o"
  }
}
```
**Note:** Uses Azure OpenAI when `AZURE_OPENAI_API_KEY` is configured; falls back to heuristic scoring otherwise.

---

## 9. Extended PDCA Monitoring & Reporting

### Tool 34: GetCheckPhaseReport
**Method:** GET
**URL:** `/ci/projects/{ci_id}/check-report`
**Purpose:** Retrieve the AI-generated Check-phase report (root cause, corrective / preventive actions, compliance status) as structured JSON — used by Power Apps to render the review screen.
**Response - Import from sample:**
```json
{
  "status": "success",
  "ci_id": "CI-2025-09-29_0949-094",
  "report": {
    "report_id": "CHECK-2025-10-21-001",
    "generated_at": "2025-10-21T09:15:00Z",
    "root_cause_analysis": {
      "primary_cause": "Buffer preparation drift",
      "evidence": ["pH trend log", "Operator interview", "SOP revision history"],
      "confidence": 0.84
    },
    "corrective_actions": [
      "Reprocess affected batches under QA supervision",
      "Quarantine current buffer lot"
    ],
    "preventive_actions": [
      "Introduce electronic witness in MES",
      "Revise SOP-PH-014 v3.2 → v3.3"
    ],
    "compliance_status": {
      "21_cfr_part_211": "compliant",
      "ich_q10": "compliant_with_caveats",
      "gmp": "compliant"
    },
    "html_render": "<h2>Check Phase Report</h2>..."
  }
}
```

---

### Tool 35: UpdateCheckPhaseReport
**Method:** POST
**URL:** `/ci/projects/{ci_id}/check-report`
**Purpose:** Allow the reviewer to refine AI-generated fields (correct a root cause, add an action) before approval. Every change is audit-logged.
**Request - Import from sample:**
```json
{
  "edited_by": "qa.manager@company.com",
  "changes": {
    "corrective_actions": [
      "Reprocess affected batches under QA supervision",
      "Quarantine current buffer lot",
      "Perform retrospective review of last 10 batches"
    ],
    "reviewer_comment": "Added retrospective review — required by deviation DEV-2025-0142."
  }
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "report_updated": true,
  "version": 2,
  "audit_entry": {
    "timestamp": "2025-10-21T10:02:00Z",
    "editor": "qa.manager@company.com",
    "fields_changed": ["corrective_actions", "reviewer_comment"]
  },
  "sharepoint_update": {
    "file_updated": true,
    "location": "/PDCA Reports/2025-09-29_0949/Check_Phase/CI-2025-09-29_0949-094-agent-report.json"
  }
}
```

---

### Tool 36: PDCAGetStatus
**Method:** GET
**URL:** `/pdca/status`
**Query Parameters:** `ci_id` (optional — filter to one project)
**Purpose:** Lightweight status endpoint for polling — current phase, task counts, SLA flags. Designed for Power Apps timer refresh and Copilot Studio status replies.
**Response - Import from sample:**
```json
{
  "status": "success",
  "projects": [
    {
      "ci_id": "CI-2025-09-29_0949-094",
      "current_phase": "Do",
      "tasks_total": 12,
      "tasks_completed": 7,
      "tasks_overdue": 1,
      "sla_breach_risk": "medium",
      "last_activity": "2025-10-20T19:30:00Z"
    }
  ],
  "as_of": "2025-10-21T08:00:00Z"
}
```

---

### Tool 37: PDCADashboard
**Method:** GET
**URL:** `/pdca/dashboard`
**Purpose:** Aggregated KPI payload for the main Power Apps dashboard — phase distribution, throughput, AI-analysis adoption, overdue counts.
**Response - Import from sample:**
```json
{
  "status": "success",
  "kpis": {
    "active_projects": 94,
    "phase_distribution": { "Plan": 21, "Do": 38, "Check": 19, "Act": 16 },
    "avg_cycle_time_days": 18.4,
    "ai_analysis_adoption_pct": 87.2,
    "overdue_tasks": 14,
    "sla_breach_last_30d": 3
  },
  "charts": {
    "throughput_by_week": [6, 8, 9, 11, 10, 12],
    "root_cause_categories": {
      "Equipment": 34,
      "Process": 27,
      "Material": 19,
      "Human": 14
    }
  }
}
```

---

### Tool 38: PDCASummary
**Method:** GET
**URL:** `/pdca/summary`
**Query Parameters:** `from` (ISO date), `to` (ISO date), optional `ci_id`
**Purpose:** Executive-level narrative summary suitable for Copilot Studio answers and weekly e-mail digests. Combines KPIs with an AI-generated written summary.
**Response - Import from sample:**
```json
{
  "status": "success",
  "period": { "from": "2025-10-01", "to": "2025-10-21" },
  "summary_text": "During the period, 27 CI projects progressed through the PDCA cycle. 19 reached the Check phase with AI-generated reports; 3 triggered compliance escalations related to buffer preparation drift.",
  "highlights": [
    "Equipment-related root causes dropped 12 % week-over-week",
    "Average Do-phase duration improved from 9.1 to 7.4 days after Doc Assistant rollout"
  ],
  "attention_required": [
    { "ci_id": "CI-2025-10-11_0830-061", "reason": "Check decision pending > 5 days" }
  ]
}
```

---

## 10. Vendor Document Search — DO-phase sub-agent

> ⭐ **Paris focus** — these four tools ground every root-cause analysis in real vendor documentation.
> They run against files placed in `vendor_docs/` and are served over MCP so that Copilot Studio can call them through a VS Code Dev Tunnel.

### Tool 39: ListVendorDocuments
**Method:** GET
**URL:** `/vendor-docs/list`
**Purpose:** Enumerate all available vendor PDFs (manuals, SOPs, drawings) that can be queried.
**Response - Import from sample:**
```json
{
  "status": "success",
  "count": 1,
  "documents": [
    {
      "filename": "PRJ-7825_MASTER_PACK.pdf",
      "title": "PRJ-7825 Master Pack — Filling Line Manual",
      "size_mb": 7.45,
      "pages": 6482,
      "uploaded_at": "2026-04-22T13:00:00Z",
      "language": "en"
    }
  ]
}
```

---

### Tool 40: GetVendorDocumentInfo
**Method:** GET
**URL:** `/vendor-docs/info`
**Query Parameters:** `document` (filename, required)
**Purpose:** Return metadata about a single document — page count, size, table of contents, detected languages. Used before a deep search to set user expectations.
**Response - Import from sample:**
```json
{
  "status": "success",
  "document": "PRJ-7825_MASTER_PACK.pdf",
  "metadata": {
    "title": "PRJ-7825 Master Pack — Filling Line Manual",
    "pages": 6482,
    "size_mb": 7.45,
    "sections": [
      { "title": "1. Safety", "start_page": 14 },
      { "title": "2. Installation", "start_page": 108 },
      { "title": "3. Calibration", "start_page": 1204 },
      { "title": "4. Error Codes", "start_page": 3401 }
    ],
    "languages": ["en", "de"],
    "has_drawings": true,
    "has_ocr_layer": true
  }
}
```

---

### Tool 41: SearchVendorDocument
**Method:** POST
**URL:** `/vendor-docs/search`
**Purpose:** Keyword / part-number / error-code search across a document with page-level hits and context snippets. This is the primary DO-phase call from Copilot Studio.
**Request - Import from sample:**
```json
{
  "document": "PRJ-7825_MASTER_PACK.pdf",
  "query": "error code E-1107",
  "max_results": 5,
  "include_snippets": true
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "document": "PRJ-7825_MASTER_PACK.pdf",
  "query": "error code E-1107",
  "matches": [
    {
      "page": 3412,
      "snippet": "E-1107 — Filling head pressure out of range. Check servo calibration per section 3.4…",
      "score": 0.94,
      "section": "4. Error Codes"
    },
    {
      "page": 4120,
      "snippet": "Troubleshooting E-1107: if persistent, replace pressure sensor PT-204.",
      "score": 0.87,
      "section": "5. Troubleshooting"
    }
  ],
  "total_hits": 2,
  "elapsed_ms": 412
}
```
**Note:** Results include page numbers so the agent can deep-link back to the PDF in SharePoint.

---

### Tool 42: ExtractVendorDocumentPages
**Method:** POST
**URL:** `/vendor-docs/extract`
**Purpose:** Read a specific page range in full so the LLM (or the human) can quote procedures verbatim. Used after `SearchVendorDocument` has pinpointed the relevant area.
**Request - Import from sample:**
```json
{
  "document": "PRJ-7825_MASTER_PACK.pdf",
  "from_page": 3410,
  "to_page": 3415
}
```
**Response - Import from sample:**
```json
{
  "status": "success",
  "document": "PRJ-7825_MASTER_PACK.pdf",
  "from_page": 3410,
  "to_page": 3415,
  "pages": [
    {
      "page": 3410,
      "text": "4.3 Error codes E-1100 … E-1199 — pressure subsystem …"
    },
    {
      "page": 3411,
      "text": "E-1106 — Pressure spike during purge. Action: purge cycle abort, inspect valve V-12 …"
    },
    {
      "page": 3412,
      "text": "E-1107 — Filling head pressure out of range. Check servo calibration per section 3.4 …"
    }
  ],
  "has_drawings": true,
  "audit_trail_id": "VDOC-QUERY-2026-04-24-0007"
}
```
**Note:** Every extract call is audit-logged (GMP requirement) — the `audit_trail_id` ties the excerpt to the CI project that requested it.

---

## Power Apps Implementation Guide

### Gallery Implementation
```powerapps
// Load CI Projects into collection
ClearCollect(colProjects, CIAgentAPI.ListCIProjects().projects)

// Gallery.Items property
colProjects

// Status color coding for gallery items
If(
    ThisItem.pdca_status = "Plan", Color.Blue,
    ThisItem.pdca_status = "Do", Color.Orange,
    ThisItem.pdca_status = "Check", Color.Purple,
    ThisItem.pdca_status = "Act", Color.Green,
    ThisItem.pdca_status = "Completed", Color.DarkGray,
    Color.Gray
)

// Priority indicator
If(
    ThisItem.severity = "Critical", "🔴",
    ThisItem.severity = "Major", "🟠",
    ThisItem.severity = "Minor", "🟡",
    ""
)
```

### Form Implementation
```powerapps
// Submit button for Plan phase completion
Set(varResult, 
    CIAgentAPI.PDCACompletePlan({
        ci_id: varSelectedProject.ci_id,
        success_criteria: ForAll(
            colCriteria,
            {value: criteria_text}
        )
    })
);
If(varResult.status = "success",
    Notify("Plan phase completed successfully", Success);
    Navigate(DoPhaseScreen),
    Notify("Error: " & varResult.message, Error)
)

// Task creation form submit
CIAgentAPI.AddProjectTask({
    ci_id: varSelectedProject.ci_id,
    title: txtTaskTitle.Text,
    description: txtTaskDescription.Text,
    assignee: ddAssignee.Selected.DisplayName,
    priority: ddPriority.Selected.Value,
    estimated_hours: Value(txtEstimatedHours.Text),
    due_date: dpDueDate.SelectedDate,
    phase: varCurrentPhase
})
```

### Dashboard Charts
```powerapps
// Pie Chart for severity distribution
CIAgentAPI.GetCIStats().statistics.by_severity

// Column Chart for phase distribution
CIAgentAPI.GetCIStats().statistics.by_status

// Line Chart for trend analysis
ForAll(
    [1,2,3,4,5,6,7],
    {
        Day: Text(DateAdd(Today(), -Value, Days), "MM/DD"),
        Count: CIAgentAPI.GetCIStats().statistics.trends.daily_new[Value]
    }
)
```

### Error Handling Pattern
```powerapps
// Wrap API calls with error handling
With(
    {apiResult: CIAgentAPI.GetCIProjectDetails({ci_id: varSelectedCI})},
    If(
        IsError(apiResult),
        Notify("Failed to load project details", NotificationType.Error),
        Set(varProjectDetails, apiResult.project)
    )
)
```

### Refresh Pattern
```powerapps
// After any update operation
CIAgentAPI.PDCACompleteDo({
    ci_id: varSelectedProject.ci_id,
    investigation_notes: txtInvestigationNotes.Text
});
// Refresh the gallery
ClearCollect(colProjects, CIAgentAPI.ListCIProjects().projects)
```

### Task Management Gallery
```powerapps
// Load tasks for current project
ClearCollect(
    colTasks, 
    CIAgentAPI.GetProjectTasks({ci_id: varSelectedProject.ci_id}).tasks
)

// Task status indicator
Switch(
    ThisItem.status,
    "completed", Icon.Check,
    "in_progress", Icon.Sync,
    "pending", Icon.Clock,
    Icon.Warning
)

// Overdue indicator
If(
    DateDiff(Now(), ThisItem.due_date, Days) > 0 && ThisItem.status <> "completed",
    "⚠️ Overdue by " & DateDiff(Now(), ThisItem.due_date, Days) & " days",
    ""
)
```

---

## Common Integration Patterns

### 1. Authentication Setup
```powerapps
// In App.OnStart
Set(gblAPIKey, "YOUR_API_KEY_HERE");
Set(gblAPIBase, "https://ci-agent.com");
```

### 2. Loading Screen Pattern
```powerapps
// Show loading overlay
UpdateContext({locLoading: true});
// API call
Set(varData, CIAgentAPI.ListCIProjects());
// Hide loading
UpdateContext({locLoading: false});
```

### 3. Confirmation Dialog Pattern
```powerapps
// Before destructive action
UpdateContext({
    locShowConfirm: true,
    locConfirmMessage: "Are you sure you want to complete this phase?",
    locConfirmAction: "CompleteDo"
});

// In confirmation button
Switch(
    locConfirmAction,
    "CompleteDo", CIAgentAPI.PDCACompleteDo({...}),
    "Delete", CIAgentAPI.DeleteCIProjects({...})
);
UpdateContext({locShowConfirm: false});
```

### 4. Navigation with Context
```powerapps
// Navigate to detail screen with context
Navigate(
    ProjectDetailScreen,
    ScreenTransition.None,
    {
        SelectedProject: ThisItem,
        ReturnScreen: App.ActiveScreen
    }
)
```

### 5. Collection Management
```powerapps
// Initial load with caching
If(
    IsEmpty(colProjects) || DateDiff(gblLastRefresh, Now(), Minutes) > 5,
    ClearCollect(colProjects, CIAgentAPI.ListCIProjects().projects);
    Set(gblLastRefresh, Now())
)
```

---

## Testing Checklist

### API Connection
- [ ] Verify API key is correctly configured
- [ ] Test health check endpoint
- [ ] Confirm SharePoint connectivity

### PDCA Workflow
- [ ] Create new CI project from OOS scan
- [ ] Complete Plan phase with success criteria
- [ ] Complete Do phase with all tasks done
- [ ] Generate Check phase report
- [ ] Make Check phase decision
- [ ] Complete Act phase

### Task Management
- [ ] Initialize AI-suggested tasks
- [ ] Add manual tasks
- [ ] Update task status
- [ ] Complete tasks with notes
- [ ] Set and extend due dates
- [ ] View overdue tasks

### Data Integrity
- [ ] Verify data saves to SharePoint
- [ ] Check audit trail completeness
- [ ] Confirm task persistence
- [ ] Validate phase transitions

### Error Scenarios
- [ ] Handle network failures gracefully
- [ ] Display appropriate error messages
- [ ] Prevent invalid state transitions
- [ ] Validate required fields

---

## Troubleshooting Guide

### Common Issues

1. **404 Not Found Errors**
   - Verify endpoint URL matches exactly
   - Check API deployment status
   - Confirm API key header is included

2. **Authentication Failures**
   - Verify API key is correct
   - Check X-API-Key header format
   - Ensure no extra spaces in key

3. **Empty Responses**
   - Check SharePoint connectivity
   - Verify data exists in SharePoint
   - Reload projects from SharePoint

4. **Task Not Found**
   - Ensure task ID format is correct
   - Verify task exists in current phase
   - Check task hasn't been deleted

5. **Phase Transition Blocked**
   - Verify all tasks are complete
   - Check required fields are provided
   - Ensure correct phase sequence

### Debug Information

Enable debug mode in Power Apps:
```powerapps
// In App.OnStart
Set(gblDebugMode, true);

// Throughout app
If(gblDebugMode, 
    Trace("API Call: " & "ListCIProjects", 
          TraceSeverity.Information,
          {Response: varResult})
)
```

---

## Version History

- **v3.0** (2025-10-22): Confirmed Swagger 2.0 format + added task storage documentation
- **v2.2** (2025-10-20): Added Tool 23-25 (Task Review/Approval Workflow) + reorganized tools 26-32 in logical order
- **v2.1** (2025-10-20): Added Tool 28 (CancelTask) + "return to Plan" from Do phase
- **v2.0** (2025-10-20): Added task management system (12 new endpoints)
- **v1.5** (2025-10-15): Moved human decision to Check phase
- **v1.0** (2025-09-29): Initial 16-tool release

---

## Contact & Support

For issues or questions:
- API Documentation: This document
- Azure Portal: Check deployment logs
- SharePoint: Verify data integrity
- Power Apps: Use Monitor for debugging

---

*Last Updated: 2025-10-20*
