# MCP Inspector Setup Guide for CI Agent API

## ✅ Prerequisites Installed
- ✓ Python 3.11.14
- ✓ Node.js 22.21.1
- ✓ MCP Inspector v0.18.0
- ✓ MCP Python SDK 1.25.0
- ✓ .NET 8.0 SDK

## 🎯 What to Add to MCP Inspector

### **Step 1: Open MCP Inspector**
MCP Inspector should be running at: `http://localhost:8274`

If not running, start it with:
```bash
npx @modelcontextprotocol/inspector
```

### **Step 2: Configure Connection in MCP Inspector UI**

#### **Transport Type:**
```
STDIO
```
*(Already selected in your screenshot)*

#### **Server Script Path:**
```
/path/to/ci-agent-api/mcp_server.py
```

#### **Script Arguments:**
```
(Leave blank - no arguments needed)
```

### **Step 3: Click "Connect"**

The MCP server will automatically:
- Connect to your Azure production API: `https://ci-agent.com`
- Use your API key: `YOUR_API_KEY_HERE`
- Expose all 37 pharmaceutical quality management endpoints

---

## 🛠️ Available Tools (37 Endpoints)

Once connected, you'll see these tools in MCP Inspector:

### **Core Data & Validation (2)**
1. `generate_manufacturing_data` - Generate ERP/MES/LIMS data
2. `validate_data_quality` - Validate GMP compliance

### **OOS Detection & Analysis (4)**
3. `analyze_oos` - Analyze Out-of-Specification cases
4. `scan_for_oos` - Scan SharePoint for OOS
5. `ai_root_cause_analysis` - AI root cause hypotheses
6. `analyze_ci_project` - Detailed CI project analysis

### **CI Project Management (4)**
7. `list_ci_projects` - List all CI projects
8. `get_ci_project_details` - Get project details
9. `get_ci_project_stats` - Get statistics/KPIs
10. `reload_ci_history` - Reload from SharePoint

### **System Health (1)**
11. `check_system_status` - System diagnostics

### **PDCA Workflow (11)**
12. `pdca_get_status` - Get PDCA phase status
13. `pdca_workflow_dashboard` - Full PDCA dashboard
14. `pdca_summary` - Quick PDCA summary
15. `initialize_plan_phase` - Initialize with AI tasks
16. `pdca_complete_plan` - Complete Plan phase
17. `pdca_complete_do` - Complete Do phase
18. `pdca_agent_check` - AI Check phase analysis
19. `get_check_report` - Get Check report
20. `update_check_report` - Update Check report
21. `pdca_check_decision` - Approve/Return decision
22. `pdca_complete_act` - Complete Act phase
23. `add_phase_note` - Add phase notes

### **Task Management (15)**
24. `get_project_tasks` - Get all tasks
25. `add_project_task` - Add new task
26. `update_project_task` - Update task
27. `complete_task` - Mark task complete
28. `cancel_task` - Cancel task
29. `submit_task_for_review` - Submit for QA
30. `review_task` - Approve/Reject task
31. `add_task_comment` - Add task comment
32. `bulk_update_tasks` - Bulk update
33. `get_pending_review_tasks` - Tasks pending review
34. `set_task_due_date` - Set due date
35. `extend_task_deadline` - Extend deadline
36. `get_overdue_tasks` - All overdue tasks
37. `get_my_overdue_tasks` - My overdue tasks
38. `check_overdue_tasks` - Check and notify

---

## 🧪 Testing Examples

### Example 1: Check System Status
```json
{
  "tool": "check_system_status",
  "arguments": {}
}
```

### Example 2: List CI Projects
```json
{
  "tool": "list_ci_projects",
  "arguments": {}
}
```

### Example 3: Get CI Project Details
```json
{
  "tool": "get_ci_project_details",
  "arguments": {
    "ci_id": "CI-2025-12-19_1234-001"
  }
}
```

### Example 4: AI Root Cause Analysis
```json
{
  "tool": "ai_root_cause_analysis",
  "arguments": {
    "ci_id": "CI-2025-12-19_1234-001"
  }
}
```

---

## 🔧 Troubleshooting

### If connection fails:

1. **Check Python path:**
   ```bash
   which python
   # Should show: /opt/homebrew/opt/python@3.11/libexec/bin/python
   ```

2. **Verify MCP server:**
   ```bash
   cd /path/to/ci-agent-api
   python test_mcp_local.py
   ```

3. **Check Azure API is running:**
   ```bash
   curl https://ci-agent.com/health
   ```

4. **View MCP Inspector logs:**
   Check the browser console (F12) for error messages

---

## 📊 Connection Status Indicators

- **🟢 Connected** - MCP server connected to Azure API
- **🟡 Connecting** - Establishing connection
- **🔴 Disconnected** - Connection failed (check logs)

---

## 🚀 Next Steps After Connecting

1. **Explore Tools** - Browse all 37 available endpoints
2. **Test Health Check** - Run `check_system_status`
3. **List Projects** - Run `list_ci_projects` to see existing CI projects
4. **Create Data** - Run `generate_manufacturing_data` to create test data
5. **Scan for OOS** - Run `scan_for_oos` to detect quality issues

---

## 📝 Notes

- All data is stored in SharePoint (Azure production)
- API uses HTTPS with API key authentication
- Full GMP compliance with audit trails
- Supports pharmaceutical PDCA workflow
- Real-time connection to production Azure environment

---

**Your CI Agent API is now accessible through MCP Inspector!** 🎉
