# 🚀 Deploy MCP Server for Copilot Studio Integration

## 📋 **Overview**

This guide shows how to convert your STDIO-based `mcp_server.py` to an **HTTP-based MCP server** that works with Copilot Studio using the Model Context Protocol (MCP) integration.

**Current Architecture:**
```
mcp_server.py (STDIO) → Works with: MCP Inspector, Claude Desktop
```

**Target Architecture:**
```
mcp_server_http.py (HTTP/SSE) → Dev Tunnel → Copilot Studio
```

---

## 🔄 **Step 1: Create HTTP-Based MCP Server**

Create a new file `mcp_server_http.py` that uses **Streamable HTTP** instead of STDIO:

```python
#!/usr/bin/env python3
"""
HTTP-based MCP Server for Copilot Studio Integration
Exposes CI Agent API through Model Context Protocol over HTTP with SSE
"""
import os
import sys
import json
import asyncio
from typing import Any, Dict, List, Optional
import requests
from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import Tool, TextContent
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import Response
import uvicorn

# CI Agent API configuration
CI_AGENT_URL = os.getenv("CI_AGENT_URL", "https://ci-agent.com")
CI_AGENT_API_KEY = os.getenv("CI_AGENT_API_KEY", "YOUR_API_KEY_HERE")

# Initialize MCP server
mcp_server = Server("ci-agent-mcp")

def call_ci_agent_api(endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any]:
    """Call CI Agent API with authentication"""
    url = f"{CI_AGENT_URL}{endpoint}"
    headers = {
        "X-API-Key": CI_AGENT_API_KEY,
        "Content-Type": "application/json"
    }
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=30)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data or {}, timeout=60)
        else:
            return {"error": f"Unsupported method: {method}"}
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}

@mcp_server.list_tools()
async def list_tools() -> List[Tool]:
    """List all 37 available CI Agent API endpoints"""
    return [
        # Core Data Generation & Validation (Tools 1-2)
        Tool(
            name="generate_manufacturing_data",
            description="Generate pharmaceutical manufacturing data (ERP, MES, LIMS) with automatic SharePoint upload",
            inputSchema={
                "type": "object",
                "properties": {
                    "num_products": {"type": "number", "description": "Number of products to generate (default: 10)"},
                    "num_batches": {"type": "number", "description": "Number of production batches (default: 20)"}
                }
            }
        ),
        Tool(
            name="validate_data_quality",
            description="Validate data quality with GMP compliance checks",
            inputSchema={"type": "object", "properties": {}}
        ),
        
        # OOS Detection & Analysis (Tools 3-6)
        Tool(
            name="analyze_oos",
            description="Analyze Out-of-Specification cases from LIMS data",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="scan_for_oos",
            description="Scan SharePoint for Out-of-Specification cases and create CI projects",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="ai_root_cause_analysis",
            description="Generate AI-powered root cause hypotheses for quality failures",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        Tool(
            name="analyze_ci_project",
            description="Detailed AI-powered root cause analysis for specific CI project",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        
        # CI Project Management (Tools 7-10)
        Tool(
            name="list_ci_projects",
            description="List all Continuous Improvement projects with status and priority",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="get_ci_project_details",
            description="Get detailed information about a specific CI project",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        Tool(
            name="get_ci_project_stats",
            description="Get CI project statistics and KPIs",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="reload_ci_history",
            description="Reload CI project data from SharePoint",
            inputSchema={"type": "object", "properties": {}}
        ),
        
        # System Health (Tool 11)
        Tool(
            name="check_system_status",
            description="Check system health including API, SharePoint, and AI engine status",
            inputSchema={"type": "object", "properties": {}}
        ),
        
        # PDCA Workflow Management (Tools 12-23)
        Tool(
            name="pdca_get_status",
            description="Get PDCA workflow status for a CI project",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        Tool(
            name="pdca_workflow_dashboard",
            description="Get PDCA workflow dashboard with all project phases",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="pdca_summary",
            description="Get quick PDCA summary for all projects",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="initialize_plan_phase",
            description="Initialize Plan phase with AI-suggested tasks",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        Tool(
            name="pdca_complete_plan",
            description="Complete Plan phase and transition to Do phase",
            inputSchema={
                "type": "object",
                "properties": {
                    "ci_id": {"type": "string", "description": "CI project ID"},
                    "human_notes": {"type": "string", "description": "Investigation plan notes"},
                    "success_criteria": {"type": "array", "items": {"type": "string"}, "description": "Success criteria"}
                },
                "required": ["ci_id", "human_notes", "success_criteria"]
            }
        ),
        Tool(
            name="pdca_complete_do",
            description="Complete Do phase with investigation findings",
            inputSchema={
                "type": "object",
                "properties": {
                    "ci_id": {"type": "string", "description": "CI project ID"},
                    "human_notes": {"type": "string", "description": "Investigation execution notes"},
                    "investigation_findings": {"type": "string", "description": "Findings from investigation"}
                },
                "required": ["ci_id", "human_notes"]
            }
        ),
        Tool(
            name="pdca_agent_check",
            description="Trigger AI agent analysis in Check phase",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        Tool(
            name="get_check_report",
            description="Get Check phase AI-generated report",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        Tool(
            name="update_check_report",
            description="Update Check phase report with human edits",
            inputSchema={
                "type": "object",
                "properties": {
                    "ci_id": {"type": "string", "description": "CI project ID"},
                    "agent_report": {"type": "object", "description": "Updated report data"}
                },
                "required": ["ci_id", "agent_report"]
            }
        ),
        Tool(
            name="pdca_check_decision",
            description="Make decision to approve or return investigation",
            inputSchema={
                "type": "object",
                "properties": {
                    "ci_id": {"type": "string", "description": "CI project ID"},
                    "decision": {"type": "string", "enum": ["approve", "return_to_do"], "description": "Decision"},
                    "human_notes": {"type": "string", "description": "Decision notes"}
                },
                "required": ["ci_id", "decision", "human_notes"]
            }
        ),
        Tool(
            name="pdca_complete_act",
            description="Complete Act phase and finalize CI project",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        Tool(
            name="add_phase_note",
            description="Add note to current PDCA phase",
            inputSchema={
                "type": "object",
                "properties": {
                    "ci_id": {"type": "string", "description": "CI project ID"},
                    "note": {"type": "string", "description": "Note text"},
                    "author": {"type": "string", "description": "Author name"}
                },
                "required": ["ci_id", "note", "author"]
            }
        ),
        
        # Task Management (Tools 24-37) - Shortened for brevity, add all 14 tasks
        Tool(
            name="get_project_tasks",
            description="Get all tasks for a CI project",
            inputSchema={
                "type": "object",
                "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
                "required": ["ci_id"]
            }
        ),
        # ... Add remaining 13 task management tools here ...
    ]

@mcp_server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Execute tool by calling appropriate CI Agent API endpoint"""
    
    # Tool name to endpoint mapping
    endpoint_map = {
        "generate_manufacturing_data": ("/generate-data", "POST"),
        "validate_data_quality": ("/validate-quality", "POST"),
        "analyze_oos": ("/analyze-oos", "POST"),
        "scan_for_oos": ("/ci/scan-oos-sharepoint", "POST"),
        "ai_root_cause_analysis": (lambda args: f"/llm-root-cause", "POST"),
        "analyze_ci_project": (lambda args: f"/ci/projects/{args.get('ci_id')}/analyze", "POST"),
        "list_ci_projects": ("/ci/projects", "GET"),
        "get_ci_project_details": (lambda args: f"/ci/projects/{args.get('ci_id')}", "GET"),
        "get_ci_project_stats": ("/ci/projects/stats", "GET"),
        "reload_ci_history": ("/ci/projects/reload", "POST"),
        "check_system_status": ("/check-system-status", "GET"),
        "pdca_get_status": (lambda args: f"/ci/projects/{args.get('ci_id')}/pdca-status", "GET"),
        "pdca_workflow_dashboard": ("/pdca/workflow", "GET"),
        "pdca_summary": ("/pdca/summary", "GET"),
        "initialize_plan_phase": (lambda args: f"/ci/projects/{args.get('ci_id')}/initialize-plan", "POST"),
        "pdca_complete_plan": (lambda args: f"/ci/projects/{args.get('ci_id')}/complete-plan", "POST"),
        "pdca_complete_do": (lambda args: f"/ci/projects/{args.get('ci_id')}/complete-do", "POST"),
        "pdca_agent_check": (lambda args: f"/ci/projects/{args.get('ci_id')}/agent-check", "POST"),
        "get_check_report": (lambda args: f"/ci/projects/{args.get('ci_id')}/check-report", "GET"),
        "update_check_report": (lambda args: f"/ci/projects/{args.get('ci_id')}/update-check-report", "POST"),
        "pdca_check_decision": (lambda args: f"/ci/projects/{args.get('ci_id')}/check-decision", "POST"),
        "pdca_complete_act": (lambda args: f"/ci/projects/{args.get('ci_id')}/complete-act", "POST"),
        "add_phase_note": (lambda args: f"/ci/projects/{args.get('ci_id')}/add-note", "POST"),
        "get_project_tasks": (lambda args: f"/ci/projects/{args.get('ci_id')}/tasks", "GET"),
        # Add remaining task endpoints...
    }
    
    if name not in endpoint_map:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]
    
    endpoint_info = endpoint_map[name]
    if callable(endpoint_info[0]):
        endpoint = endpoint_info[0](arguments)
        method = endpoint_info[1]
    else:
        endpoint, method = endpoint_info
    
    # Call the API
    result = call_ci_agent_api(endpoint, method, arguments if method == "POST" else None)
    
    # Return formatted response
    return [TextContent(
        type="text",
        text=json.dumps(result, indent=2)
    )]

# Create Starlette app with SSE transport
async def handle_sse(request):
    """Handle SSE requests from Copilot Studio"""
    async with SseServerTransport("/message") as transport:
        await mcp_server.run(
            transport.read_stream,
            transport.write_stream,
            mcp_server.create_initialization_options()
        )

async def handle_messages(request):
    """Handle message endpoint for MCP protocol"""
    async with SseServerTransport("/message") as transport:
        await mcp_server.run(
            transport.read_stream,
            transport.write_stream,
            mcp_server.create_initialization_options()
        )

# Health check endpoint
async def health_check(request):
    """Health check endpoint"""
    return Response(
        content=json.dumps({
            "status": "healthy",
            "server": "ci-agent-mcp-http",
            "version": "1.0.0"
        }),
        media_type="application/json"
    )

# Create Starlette application
app = Starlette(
    routes=[
        Route("/", health_check),
        Route("/health", health_check),
        Route("/sse", handle_sse),
        Route("/message", handle_messages),
    ]
)

if __name__ == "__main__":
    # Run with uvicorn
    port = int(os.getenv("PORT", "47002"))
    print(f"🚀 Starting CI Agent MCP HTTP Server on port {port}")
    print(f"📡 SSE endpoint: http://localhost:{port}/sse")
    print(f"💬 Message endpoint: http://localhost:{port}/message")
    print(f"❤️ Health check: http://localhost:{port}/health")
    
    uvicorn.run(app, host="0.0.0.0", port=port)
```

---

## 📦 **Step 2: Install Additional Dependencies**

The HTTP server needs `starlette` and `uvicorn`:

```bash
cd /path/to/ci-agent-api
pip install starlette uvicorn
```

Update `requirements.txt`:
```bash
echo "starlette>=0.37.2" >> requirements.txt
echo "uvicorn>=0.27.0" >> requirements.txt
```

---

## 🔧 **Step 3: Test HTTP MCP Server Locally**

```bash
# Start the HTTP MCP server
python3.11 mcp_server_http.py
```

You should see:
```
🚀 Starting CI Agent MCP HTTP Server on port 47002
📡 SSE endpoint: http://localhost:47002/sse
💬 Message endpoint: http://localhost:47002/message
❤️ Health check: http://localhost:47002/health
```

Test health check:
```bash
curl http://localhost:47002/health
```

---

## 🌐 **Step 4: Install and Configure Dev Tunnel**

Following the Microsoft guide, you need to expose your local server:

### Install Dev Tunnel

```bash
# macOS installation
brew install --cask devtunnel

# Or download from: https://aka.ms/devtunnels/download
```

### Login to Dev Tunnel

```bash
devtunnel user login
```

This will open a browser for authentication.

### Create and Host Tunnel

```bash
# Create tunnel (use unique name, e.g., ci-agent-katya)
devtunnel create ci-agent-mcp -a --host-header unchanged

# Expose port 47002
devtunnel port create ci-agent-mcp -p 47002

# Start hosting
devtunnel host ci-agent-mcp
```

**Save the "Connect via browser" URL!** It will look like:
```
https://XXXXX-47002.euw.devtunnels.ms
```

---

## 🧪 **Step 5: Test with MCP Inspector**

```bash
# In a new terminal, start MCP Inspector
npx @modelcontextprotocol/inspector
```

In the MCP Inspector UI:
1. **Transport type:** Streamable HTTP
2. **URL:** `https://XXXXX-47002.euw.devtunnels.ms/sse` (your dev tunnel URL + /sse)
3. Click **Connect**
4. Click **List Tools** → You should see all 37 tools!

---

## 🤖 **Step 6: Connect to Copilot Studio**

Now you can use the MCP dialog in Copilot Studio:

### Fill the Dialog:

**Server name:**
```
CI Agent MCP Server
```

**Server description:**
```
Pharmaceutical Continuous Improvement Agent with 37 tools for OOS investigation, PDCA workflows, task management, and data generation
```

**Server URL:**
```
https://XXXXX-47002.euw.devtunnels.ms/sse
```
(Replace with your actual dev tunnel URL + `/sse` endpoint)

**Authentication:**
- Select: **None** (authentication is handled internally by the API key to Azure)

Click **Create** → Connect → Test!

---

## 📝 **Step 7: Test in Copilot Studio**

After connecting, test these prompts:

1. **"Check system status"** → Should call `check_system_status`
2. **"List all CI projects"** → Should call `list_ci_projects`
3. **"Generate manufacturing data"** → Should call `generate_manufacturing_data`

---

## 🚀 **Step 8: Deploy to Azure (Production)**

For production, deploy `mcp_server_http.py` to Azure:

### Option A: Azure Container Apps (Recommended)

```bash
# Build Docker image
docker build -t ci-agent-mcp-http .

# Push to Azure Container Registry
az acr build --registry <your-acr> --image ci-agent-mcp-http:latest .

# Deploy to Container Apps
az containerapp create \
  --name ci-agent-mcp-http \
  --resource-group <your-rg> \
  --image <your-acr>.azurecr.io/ci-agent-mcp-http:latest \
  --target-port 47002 \
  --ingress external \
  --env-vars CI_AGENT_URL=https://ci-agent.com \
             CI_AGENT_API_KEY=YOUR_API_KEY_HERE
```

### Option B: Azure App Service

```bash
# Create App Service Plan
az appservice plan create --name ci-agent-mcp-plan --resource-group <your-rg> --sku B1 --is-linux

# Create Web App
az webapp create --name ci-agent-mcp --plan ci-agent-mcp-plan --resource-group <your-rg> --runtime "PYTHON:3.11"

# Deploy code
az webapp up --name ci-agent-mcp --resource-group <your-rg>
```

Then update Copilot Studio URL to:
```
https://ci-agent-mcp.azurewebsites.net/sse
```

---

## 🔐 **Security Considerations**

### Add Authentication to MCP Server (Optional)

If you want to add authentication between Copilot Studio and your MCP server:

```python
# Add to mcp_server_http.py
from starlette.middleware import Middleware
from starlette.middleware.authentication import AuthenticationMiddleware

MCP_SERVER_TOKEN = os.getenv("MCP_SERVER_TOKEN", "your-secret-token")

async def verify_token(request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or auth_header != f"Bearer {MCP_SERVER_TOKEN}":
        return Response("Unauthorized", status_code=401)
    return None

# Update routes to include authentication
```

Then in Copilot Studio, select **API key** authentication and provide the token.

---

## 📊 **Architecture Comparison**

### Current (STDIO - for testing):
```
MCP Inspector → mcp_server.py (STDIO) → Azure CI Agent API
```

### New (HTTP - for Copilot Studio):
```
Copilot Studio → Dev Tunnel/Azure → mcp_server_http.py (HTTP/SSE) → Azure CI Agent API
```

---

## 🎯 **Quick Start Commands**

```bash
# Terminal 1: Start HTTP MCP Server
cd /path/to/ci-agent-api
python3.11 mcp_server_http.py

# Terminal 2: Start Dev Tunnel
devtunnel host ci-agent-mcp

# Terminal 3: Test with MCP Inspector (optional)
npx @modelcontextprotocol/inspector
```

---

## ✅ **Success Checklist**

- [ ] Created `mcp_server_http.py` with SSE transport
- [ ] Installed `starlette` and `uvicorn` dependencies
- [ ] Tested HTTP server locally on port 47002
- [ ] Installed and configured dev tunnel
- [ ] Tested connection with MCP Inspector
- [ ] Connected MCP server to Copilot Studio
- [ ] Tested tools in Copilot Studio agent
- [ ] (Optional) Deployed to Azure for production

---

## 🐛 **Troubleshooting**

### Error: "Cannot connect to MCP server"
- Check dev tunnel is running: `devtunnel list`
- Verify URL includes `/sse` endpoint
- Check HTTP server logs for errors

### Error: "Tools not showing in Copilot Studio"
- Verify MCP Inspector can connect and list tools
- Check `list_tools()` method returns valid Tool objects
- Review Copilot Studio connection settings

### Error: "API calls failing"
- Verify Azure CI Agent API is accessible
- Check API key is correct in environment variables
- Review HTTP server logs for API errors

---

**Ready to deploy! Start with Step 1 to create the HTTP MCP server.** 🚀
