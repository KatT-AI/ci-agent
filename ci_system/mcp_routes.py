"""
Simplified MCP Server Routes for Flask App
No external MCP SDK dependencies - just Flask and requests
Uses file-based session management to support multi-worker environments (Azure App Service)
"""

import json
import os
import requests
import uuid
import time
import glob
from flask import Blueprint, Response, jsonify, request
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Create Blueprint for MCP routes
mcp_bp = Blueprint('mcp', __name__, url_prefix='/mcp')

# CI Agent API configuration
CI_AGENT_URL = os.getenv("CI_AGENT_URL", "http://localhost:5001")
CI_AGENT_API_KEY = os.getenv("CI_AGENT_API_KEY", "")

# Session directory configuration - Use /tmp for Azure read-only filesystem compatibility
import tempfile
SESSION_DIR = os.path.join(tempfile.gettempdir(), 'mcp_sessions')
os.makedirs(SESSION_DIR, exist_ok=True)

# SINGLE USER MODE: Use a constant session ID to bypass URL/Routing issues
# This ensures that even if Copilot Studio strips the ID, we map to the same session.
DEFAULT_SESSION_ID = "default-session"

# Define all 37 tools inline
TOOLS = [
    # Core Data Generation & Validation (Tools 1-2)
    {
        "name": "generate_manufacturing_data",
        "description": "Generate pharmaceutical manufacturing data (ERP, MES, LIMS) with automatic SharePoint upload",
        "inputSchema": {
            "type": "object",
            "properties": {
                "num_products": {"type": "number", "description": "Number of products to generate (default: 10)"},
                "num_batches": {"type": "number", "description": "Number of production batches (default: 20)"}
            }
        }
    },
    {
        "name": "validate_data_quality",
        "description": "Validate data quality with GMP compliance checks",
        "inputSchema": {"type": "object", "properties": {}}
    },
    
    # OOS Detection & Analysis (Tools 3-6)
    {
        "name": "analyze_oos",
        "description": "Analyze Out-of-Specification cases from LIMS data",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "scan_for_oos",
        "description": "Scan SharePoint for Out-of-Specification cases and create CI projects",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "ai_root_cause_analysis",
        "description": "Generate AI-powered root cause hypotheses for quality failures",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "analyze_ci_project",
        "description": "Detailed AI-powered root cause analysis for specific CI project",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    
    # CI Project Management (Tools 7-10)
    {
        "name": "list_ci_projects",
        "description": "List all Continuous Improvement projects with status and priority",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_ci_project_details",
        "description": "Get detailed information about a specific CI project",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "get_ci_project_stats",
        "description": "Get CI project statistics and KPIs",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "reload_ci_history",
        "description": "Reload CI project data from SharePoint",
        "inputSchema": {"type": "object", "properties": {}}
    },
    
    # System Health (Tool 11)
    {
        "name": "check_system_status",
        "description": "Check system health including API, SharePoint, and AI engine status",
        "inputSchema": {"type": "object", "properties": {}}
    },
    
    # PDCA Workflow Management (Tools 12-21)
    {
        "name": "pdca_get_status",
        "description": "Get PDCA workflow status for a CI project",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "pdca_workflow_dashboard",
        "description": "Get PDCA workflow dashboard with all project phases",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "pdca_summary",
        "description": "Get quick PDCA summary for all projects",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "initialize_plan_phase",
        "description": "Initialize Plan phase with AI-suggested tasks",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "pdca_complete_plan",
        "description": "Complete Plan phase and transition to Do phase",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "human_notes": {"type": "string", "description": "Investigation plan notes"},
                "success_criteria": {"type": "array", "items": {"type": "string"}, "description": "Success criteria"}
            },
            "required": ["ci_id", "human_notes", "success_criteria"]
        }
    },
    {
        "name": "pdca_complete_do",
        "description": "Complete Do phase with investigation findings",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "human_notes": {"type": "string", "description": "Investigation execution notes"},
                "investigation_findings": {"type": "string", "description": "Findings from investigation"}
            },
            "required": ["ci_id", "human_notes"]
        }
    },
    {
        "name": "pdca_agent_check",
        "description": "Trigger AI agent analysis in Check phase",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "get_check_report",
        "description": "Get Check phase AI-generated report",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "update_check_report",
        "description": "Update Check phase report with human edits",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "agent_report": {"type": "object", "description": "Updated report data"}
            },
            "required": ["ci_id", "agent_report"]
        }
    },
    {
        "name": "pdca_check_decision",
        "description": "Make decision to approve or return investigation to Plan phase",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "decision": {"type": "string", "enum": ["approve", "return_to_plan"], "description": "Decision: approve to Act or return_to_plan for replanning"},
                "human_notes": {"type": "string", "description": "Decision notes"}
            },
            "required": ["ci_id", "decision", "human_notes"]
        }
    },
    {
        "name": "pdca_complete_act",
        "description": "Complete Act phase and finalize CI project",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "add_phase_note",
        "description": "Add note to current PDCA phase",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "note": {"type": "string", "description": "Note text"},
                "author": {"type": "string", "description": "Author name"}
            },
            "required": ["ci_id", "note", "author"]
        }
    },
    
    # Task Management (Tools 22-37)
    {
        "name": "get_project_tasks",
        "description": "Get all tasks for a CI project",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "add_project_task",
        "description": "Add new task to CI project",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "title": {"type": "string", "description": "Task title"},
                "description": {"type": "string", "description": "Task description"},
                "assignee": {"type": "string", "description": "Assignee name"},
                "priority": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
                "estimated_hours": {"type": "number", "description": "Estimated hours"}
            },
            "required": ["ci_id", "title"]
        }
    },
    {
        "name": "update_project_task",
        "description": "Update existing task",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "status": {"type": "string", "enum": ["pending", "in_progress", "completed", "cancelled"]},
                "assignee": {"type": "string", "description": "New assignee"}
            },
            "required": ["ci_id", "task_id"]
        }
    },
    {
        "name": "complete_task",
        "description": "Mark task as completed",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "completion_notes": {"type": "string", "description": "Completion notes"},
                "actual_hours": {"type": "number", "description": "Actual hours spent"}
            },
            "required": ["ci_id", "task_id"]
        }
    },
    {
        "name": "cancel_task",
        "description": "Cancel task with reason",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "reason": {"type": "string", "description": "Cancellation reason"}
            },
            "required": ["ci_id", "task_id", "reason"]
        }
    },
    {
        "name": "submit_task_for_review",
        "description": "Submit task for QA review",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "completion_notes": {"type": "string", "description": "Completion notes"}
            },
            "required": ["ci_id", "task_id"]
        }
    },
    {
        "name": "review_task",
        "description": "Review and approve/reject task",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "decision": {"type": "string", "enum": ["approve", "reject", "request_revision"]},
                "review_notes": {"type": "string", "description": "Review notes"}
            },
            "required": ["ci_id", "task_id", "decision"]
        }
    },
    {
        "name": "add_task_comment",
        "description": "Add comment to task",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "comment": {"type": "string", "description": "Comment text"},
                "author": {"type": "string", "description": "Author name"}
            },
            "required": ["ci_id", "task_id", "comment", "author"]
        }
    },
    {
        "name": "bulk_update_tasks",
        "description": "Update multiple tasks at once",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "updates": {"type": "array", "description": "Array of task updates"}
            },
            "required": ["ci_id", "updates"]
        }
    },
    {
        "name": "get_pending_review_tasks",
        "description": "Get tasks pending review",
        "inputSchema": {
            "type": "object",
            "properties": {"ci_id": {"type": "string", "description": "CI project ID"}},
            "required": ["ci_id"]
        }
    },
    {
        "name": "set_task_due_date",
        "description": "Set task due date",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "due_date": {"type": "string", "description": "Due date (ISO format)"}
            },
            "required": ["ci_id", "task_id", "due_date"]
        }
    },
    {
        "name": "extend_task_deadline",
        "description": "Extend task deadline",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ci_id": {"type": "string", "description": "CI project ID"},
                "task_id": {"type": "string", "description": "Task ID"},
                "extension_hours": {"type": "number", "description": "Hours to extend"},
                "reason": {"type": "string", "description": "Extension reason"}
            },
            "required": ["ci_id", "task_id", "extension_hours", "reason"]
        }
    },
    {
        "name": "get_overdue_tasks",
        "description": "Get all overdue tasks across projects",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_my_overdue_tasks",
        "description": "Get overdue tasks for specific user",
        "inputSchema": {
            "type": "object",
            "properties": {"assignee": {"type": "string", "description": "Assignee name"}},
            "required": ["assignee"]
        }
    },
    {
        "name": "check_overdue_tasks",
        "description": "Check and notify about overdue tasks",
        "inputSchema": {"type": "object", "properties": {}}
    },

    # Vendor Document Reader — DO phase (Tools 38-41)
    {
        "name": "list_vendor_documents",
        "description": "List all vendor PDF documents available locally for DO phase investigation (machine manuals, technical specs, etc.)",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_vendor_document_info",
        "description": "Get metadata for a vendor PDF: number of pages, title, file size. Use this first to understand the document before searching.",
        "inputSchema": {
            "type": "object",
            "properties": {"filename": {"type": "string", "description": "PDF filename (from list_vendor_documents)"}},
            "required": ["filename"],
        },
    },
    {
        "name": "search_vendor_document",
        "description": "Search for a keyword or phrase inside a vendor PDF. Returns matching page numbers with context snippets. Useful for finding relevant sections in large 2000-7000 page manuals.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "PDF filename"},
                "query": {"type": "string", "description": "Keyword or phrase to search for"},
                "max_results": {"type": "number", "description": "Max matches to return (default 20)"},
            },
            "required": ["filename", "query"],
        },
    },
    {
        "name": "extract_vendor_document_pages",
        "description": "Extract and read text from a specific page range of a vendor PDF. Use after search_vendor_document to read the full content of relevant pages.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "PDF filename"},
                "start_page": {"type": "number", "description": "First page to extract (1-based)"},
                "end_page": {"type": "number", "description": "Last page to extract (max 20 pages at a time recommended)"},
            },
            "required": ["filename", "start_page", "end_page"],
        },
    },
]


def call_ci_agent_api(endpoint: str, method: str = "GET", data: dict = None) -> dict:
    """Call CI Agent API"""
    try:
        url = f"{CI_AGENT_URL}{endpoint}"
        headers = {"X-API-Key": CI_AGENT_API_KEY, "Content-Type": "application/json"}
        
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=30)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data or {}, timeout=60)
        else:
            return {"error": f"Unsupported method: {method}"}
        
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logger.error(f"API call failed: {e}")
        return {"error": str(e)}


# API Key validation for MCP endpoints
def require_mcp_api_key(f):
    """Decorator to require API key for MCP endpoints"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key') or request.headers.get('x-api-key')
        if not api_key or api_key != CI_AGENT_API_KEY:
            return jsonify({
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32001,
                    "message": "Unauthorized: Invalid or missing API key. Include X-API-Key header."
                }
            }), 401
        return f(*args, **kwargs)
    return decorated_function


@mcp_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint (no auth required for monitoring)"""
    return jsonify({
        "status": "healthy",
        "server": "CI Agent Pharma Local",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "ci_agent_url": CI_AGENT_URL,
        "tools_count": len(TOOLS),
        "transport": "streamable-http",
        "endpoints": {
            "mcp": "/mcp",
            "sse": "/mcp/sse",
            "health": "/mcp/health",
            "tools": "/mcp/tools"
        }
    })


@mcp_bp.route('/', methods=['GET', 'POST'])
@mcp_bp.route('', methods=['GET', 'POST'])
def streamable_mcp_endpoint():
    """
    Streamable HTTP MCP endpoint for Copilot Studio
    Supports both POST (send messages) and GET (SSE stream) as per MCP spec
    https://modelcontextprotocol.io/specification/2025-03-26/basic/transports#streamable-http
    """
    
    if request.method == 'GET':
        # GET request - return SSE stream for server-to-client messages
        accept = request.headers.get('Accept', '')
        if 'text/event-stream' not in accept:
            return jsonify({"error": "Accept header must include text/event-stream"}), 406
        
        def generate_sse():
            # Send initial keepalive
            yield ": connected\n\n"
            
            # Keep connection open for server-initiated messages
            try:
                while True:
                    yield ": keepalive\n\n"
                    time.sleep(15)
            except GeneratorExit:
                pass
        
        return Response(
            generate_sse(),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'X-Accel-Buffering': 'no',
                'Connection': 'keep-alive'
            }
        )
    
    # POST request - handle JSON-RPC messages
    try:
        data = request.get_json()
        logger.info(f"Streamable MCP Request: {json.dumps(data)}")
        
        # Process the request synchronously
        response = process_mcp_request(data)
        
        if response is None:
            # For notifications, return 202 Accepted with no body
            return '', 202
        
        # Check Accept header to determine response format
        accept = request.headers.get('Accept', 'application/json')
        
        # For Streamable HTTP, we can return JSON or SSE
        # Default to JSON for simpler responses
        if 'text/event-stream' in accept and request.headers.get('X-Request-SSE'):
            # Return as SSE if explicitly requested
            def generate_sse():
                yield f"data: {json.dumps(response)}\n\n"
            
            return Response(
                generate_sse(),
                mimetype='text/event-stream',
                headers={
                    'Cache-Control': 'no-cache',
                    'X-Accel-Buffering': 'no'
                }
            )
        else:
            # Return as JSON (default)
            return Response(
                json.dumps(response),
                mimetype='application/json',
                headers={
                    'Content-Type': 'application/json',
                    'X-Accel-Buffering': 'no'
                }
            )
        
    except Exception as e:
        logger.error(f"Streamable MCP error: {e}", exc_info=True)
        error_response = {
            "jsonrpc": "2.0",
            "id": data.get('id') if 'data' in dir() and data else None,
            "error": {
                "code": -32603,
                "message": str(e)
            }
        }
        return jsonify(error_response), 500


@mcp_bp.route('/tools', methods=['GET'])
def list_tools_endpoint():
    """List all available tools"""
    return jsonify({
        "tools": TOOLS,
        "count": len(TOOLS)
    })


@mcp_bp.route('/sse', methods=['GET', 'POST'])
def sse_endpoint():
    """MCP SSE endpoint - Establishes connection"""
    if request.method == 'POST':
        return handle_messages()

    # Always use the default session ID in single-user mode
    session_id = DEFAULT_SESSION_ID
    session_file = os.path.join(SESSION_DIR, f"{session_id}.jsonl")
    
    # Create/Reset session file
    with open(session_file, 'w') as f:
        pass
        
    logger.info(f"New SSE session established: {session_id}")
    
    def generate_stream():
        # Send the endpoint event first
        base_url = CI_AGENT_URL.rstrip('/')
        message_endpoint = f"{base_url}/mcp/messages/{session_id}"
        logger.info(f"Sending endpoint event: {message_endpoint}")
        yield f"event: endpoint\ndata: {message_endpoint}\n\n"
        
        # Keep track of file position
        current_pos = 0
        
        try:
            while True:
                # Check if file exists (it might be cleaned up)
                if not os.path.exists(session_file):
                    break
                    
                # Read new lines
                with open(session_file, 'r') as f:
                    f.seek(current_pos)
                    lines = f.readlines()
                    current_pos = f.tell()
                
                if lines:
                    for line in lines:
                        if line.strip():
                            logger.info(f"Sending SSE message to {session_id}")
                            yield f"data: {line.strip()}\n\n"
                else:
                    # Send keepalive comment
                    yield ": keepalive\n\n"
                    time.sleep(1)
                    
        except GeneratorExit:
            logger.info(f"SSE session closed: {session_id}")
            # Optional: cleanup file
            # if os.path.exists(session_file):
            #    os.remove(session_file)
        except Exception as e:
            logger.error(f"SSE stream error: {e}")

    return Response(
        generate_stream(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive'
        }
    )


@mcp_bp.route('/messages/<session_id>', methods=['POST'])
@mcp_bp.route('/messages', methods=['POST'])
def handle_messages(session_id=None):
    """Handle incoming MCP JSON-RPC messages"""
    # Try to get session_id from query param if not in path
    if not session_id:
        session_id = request.args.get('session_id')
    
    # Fallback: Use default session ID if none provided
    if not session_id:
        session_id = DEFAULT_SESSION_ID
        logger.info(f"Using default session_id: {session_id}")

    session_file = os.path.join(SESSION_DIR, f"{session_id}.jsonl")
    if not os.path.exists(session_file):
        # If default session file is missing, create it (auto-recover)
        if session_id == DEFAULT_SESSION_ID:
            logger.warning("Default session file missing, recreating...")
            with open(session_file, 'w') as f:
                pass
        else:
            return jsonify({"error": "Session not found or expired", "session_id": session_id}), 404
        
    try:
        data = request.get_json()
        logger.info(f"MCP Request [{session_id}]: {json.dumps(data)}")
        
        # Process the request
        response = process_mcp_request(data)
        
        # Append response to session file
        if response:
            with open(session_file, 'a') as f:
                f.write(json.dumps(response) + "\n")
            
        return jsonify({"status": "accepted"}), 202
        
    except Exception as e:
        logger.error(f"Message handling error: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500


def process_mcp_request(data):
    """Process JSON-RPC request and return response"""
    try:
        # Handle batch requests (take first item if list)
        if isinstance(data, list):
            if not data: return None
            data = data[0]

        method = data.get('method')
        msg_id = data.get('id')
        
        # Ignore requests without method (unless they have ID, then error)
        if not method:
            if msg_id:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32600, "message": "Invalid Request: method missing"}
                }
            return None
        
        if method == 'initialize':
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "protocolVersion": "2025-03-26",
                    "serverInfo": {
                        "name": "CI Agent Pharma Local",
                        "version": "2.0.0"
                    },
                    "capabilities": {
                        "tools": {},
                        "resources": {}
                    }
                }
            }
            
        elif method == 'notifications/initialized':
            # No response needed for notifications
            return None
        
        elif method == 'resources/list':
            # Copilot Studio requests resources list - return empty (we only have tools)
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "resources": []
                }
            }
            
        elif method == 'tools/list':
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "tools": TOOLS
                }
            }
            
        elif method == 'tools/call':
            params = data.get('params', {})
            tool_name = params.get('name')
            arguments = params.get('arguments', {})
            
            # Complete tool-to-endpoint mapping for all 37 tools
            # Format: "tool_name": ("endpoint_path", "HTTP_METHOD")
            endpoint_map = {
                # Core Data Generation & Validation
                "generate_manufacturing_data": ("/generate-data", "POST"),
                "validate_data_quality": ("/validate-quality", "POST"),
                
                # OOS Detection & Analysis
                "analyze_oos": ("/analyze-oos", "POST"),
                "scan_for_oos": ("/ci/scan-oos-sharepoint", "POST"),
                "ai_root_cause_analysis": ("/llm-root-cause", "POST"),
                "analyze_ci_project": ("/ci/projects/{ci_id}/analyze", "POST"),
                
                # CI Project Management
                "list_ci_projects": ("/ci/projects", "GET"),
                "get_ci_project_details": ("/ci/projects/{ci_id}", "GET"),
                "get_ci_project_stats": ("/ci/projects/stats", "GET"),
                "reload_ci_history": ("/ci/projects/reload", "POST"),
                
                # System Health
                "check_system_status": ("/check-system-status", "GET"),
                
                # PDCA Workflow Management
                "pdca_get_status": ("/ci/projects/{ci_id}/pdca-status", "GET"),
                "pdca_workflow_dashboard": ("/pdca/workflow", "GET"),
                "pdca_summary": ("/pdca/summary", "GET"),
                "initialize_plan_phase": ("/ci/projects/{ci_id}/initialize-plan", "POST"),
                "pdca_complete_plan": ("/ci/projects/{ci_id}/complete-plan", "POST"),
                "pdca_complete_do": ("/ci/projects/{ci_id}/complete-do", "POST"),
                "pdca_agent_check": ("/ci/projects/{ci_id}/agent-check", "POST"),
                "get_check_report": ("/ci/projects/{ci_id}/check-report", "GET"),
                "update_check_report": ("/ci/projects/{ci_id}/update-check-report", "POST"),
                "pdca_check_decision": ("/ci/projects/{ci_id}/check-decision", "POST"),
                "pdca_complete_act": ("/ci/projects/{ci_id}/complete-act", "POST"),
                "add_phase_note": ("/ci/projects/{ci_id}/add-note", "POST"),
                
                # Task Management
                "get_project_tasks": ("/ci/projects/{ci_id}/tasks", "GET"),
                "add_project_task": ("/ci/projects/{ci_id}/tasks", "POST"),
                "update_project_task": ("/ci/projects/{ci_id}/tasks/{task_id}", "PUT"),
                "complete_task": ("/ci/projects/{ci_id}/tasks/{task_id}/complete", "POST"),
                "cancel_task": ("/ci/projects/{ci_id}/tasks/{task_id}/cancel", "POST"),
                "submit_task_for_review": ("/ci/projects/{ci_id}/tasks/{task_id}/submit-for-review", "POST"),
                "review_task": ("/ci/projects/{ci_id}/tasks/{task_id}/review", "POST"),
                "add_task_comment": ("/ci/projects/{ci_id}/tasks/{task_id}/comment", "POST"),
                "bulk_update_tasks": ("/ci/projects/{ci_id}/tasks/bulk-update", "POST"),
                "get_pending_review_tasks": ("/ci/projects/{ci_id}/tasks/pending-review", "GET"),
                "set_task_due_date": ("/ci/projects/{ci_id}/tasks/{task_id}/set-due", "POST"),
                "extend_task_deadline": ("/ci/projects/{ci_id}/tasks/{task_id}/extend-due", "POST"),
                "get_overdue_tasks": ("/ci/tasks/overdue", "GET"),
                "get_my_overdue_tasks": ("/ci/tasks/my-overdue", "GET"),
                "check_overdue_tasks": ("/ci/tasks/check-overdue", "POST"),

                # Vendor document reader (DO phase)
                "list_vendor_documents": ("/docs/list", "GET"),
                "get_vendor_document_info": ("/docs/info/{filename}", "GET"),
                "search_vendor_document": ("/docs/search", "POST"),
                "extract_vendor_document_pages": ("/docs/extract", "POST"),
            }
            
            if tool_name not in endpoint_map:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}
                }

            endpoint_template, method = endpoint_map[tool_name]
            
            # Format URL with arguments
            try:
                endpoint = endpoint_template.format(**arguments)
            except KeyError as e:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32602, "message": f"Missing required argument: {e}"}
                }

            # Call API
            result = call_ci_agent_api(endpoint, method, arguments)
            
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, indent=2)
                        }
                    ]
                }
            }
        
        else:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }
            
    except Exception as e:
        logger.error(f"Error processing request: {e}", exc_info=True)
        return {
            "jsonrpc": "2.0",
            "id": data.get('id'),
            "error": {
                "code": -32603,
                "message": str(e)
            }
        }


__all__ = ['mcp_bp']
