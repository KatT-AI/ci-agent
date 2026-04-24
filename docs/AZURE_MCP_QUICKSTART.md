# 🚀 Quick Start: Deploy MCP Server to Azure

## ✅ **Files Created:**

- `mcp_server_http.py` - HTTP/SSE MCP server
- `Dockerfile` - Container image definition
- `.dockerignore` - Files to exclude from Docker build
- `azure-deploy-mcp.sh` - Automated deployment script

---

## 📦 **Step 1: Install Dependencies**

```bash
cd /path/to/ci-agent-api

# Install Python dependencies
pip install starlette uvicorn python-multipart
```

---

## 🧪 **Step 2: Test Locally**

```bash
# Start HTTP MCP server locally
python3.11 mcp_server_http.py
```

**Expected output:**
```
🚀 Starting CI Agent MCP HTTP Server
📡 Host: 0.0.0.0
🔌 Port: 8000
🌐 SSE endpoint: http://0.0.0.0:8000/sse
❤️  Health check: http://0.0.0.0:8000/health
🔗 Backend API: https://ci-agent.com
🛠️  Tools available: 37
```

**Test in another terminal:**
```bash
# Test health endpoint
curl http://localhost:8000/health

# Expected response:
{
  "status": "healthy",
  "server": "ci-agent-mcp-http",
  "version": "1.0.0",
  "timestamp": "2025-12-19T...",
  "ci_agent_url": "https://ci-agent.com",
  "tools_count": 37
}
```

---

## ☁️ **Step 3: Deploy to Azure**

### Option A: Automated Deployment (Recommended)

```bash
# Login to Azure
az login

# Run deployment script
./azure-deploy-mcp.sh
```

### Option B: Manual Deployment

```bash
# Set variables
RESOURCE_GROUP="ci-agent-rg"
ACR_NAME="ciagentacr"
CONTAINER_APP_NAME="ci-agent-mcp"

# Create resource group
az group create --name $RESOURCE_GROUP --location westeurope

# Create Azure Container Registry
az acr create --name $ACR_NAME --resource-group $RESOURCE_GROUP --sku Basic --admin-enabled true

# Build and push image
az acr build --registry $ACR_NAME --image ci-agent-mcp-http:latest --file Dockerfile .

# Create Container Apps environment
az containerapp env create --name ci-agent-env --resource-group $RESOURCE_GROUP --location westeurope

# Deploy Container App
az containerapp create \
  --name $CONTAINER_APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --environment ci-agent-env \
  --image ciagentacr.azurecr.io/ci-agent-mcp-http:latest \
  --target-port 8000 \
  --ingress external \
  --min-replicas 1 \
  --max-replicas 3 \
  --cpu 0.5 \
  --memory 1.0Gi \
  --env-vars CI_AGENT_URL=https://ci-agent.com \
  --secrets ci-agent-api-key=YOUR_API_KEY_HERE
```

---

## 🌐 **Step 4: Get Your MCP Server URL**

```bash
# Get the public URL
az containerapp show \
  --name ci-agent-mcp \
  --resource-group ci-agent-rg \
  --query properties.configuration.ingress.fqdn -o tsv
```

**Example output:**
```
ci-agent-mcp.nicehill-12345678.westeurope.azurecontainerapps.io
```

**Your MCP Server URLs:**
- **SSE Endpoint:** `https://ci-agent-mcp.nicehill-12345678.westeurope.azurecontainerapps.io/sse`
- **Health Check:** `https://ci-agent-mcp.nicehill-12345678.westeurope.azurecontainerapps.io/health`

---

## 🔗 **Step 5: Configure Custom Domain (Optional)**

```bash
# Add custom domain mcp.ci-agent.com
az containerapp hostname add \
  --hostname mcp.ci-agent.com \
  --resource-group ci-agent-rg \
  --name ci-agent-mcp

# Bind SSL certificate
az containerapp hostname bind \
  --hostname mcp.ci-agent.com \
  --resource-group ci-agent-rg \
  --name ci-agent-mcp \
  --environment ci-agent-env \
  --validation-method CNAME
```

**DNS Configuration (in your domain registrar):**
```
Type: CNAME
Name: mcp
Value: ci-agent-mcp.nicehill-12345678.westeurope.azurecontainerapps.io
TTL: 3600
```

After DNS propagation, your MCP server will be available at:
- **https://mcp.ci-agent.com/sse**

---

## 🤖 **Step 6: Connect to Copilot Studio**

1. Open Copilot Studio: https://copilotstudio.microsoft.com
2. Navigate to your agent
3. Go to **Tools** → **+ Add a tool** → **Model Context Protocol** → **+ New tool**
4. Fill in the MCP dialog:

```
Server name: CI Agent MCP Server
Description: Pharmaceutical CI Agent with 37 tools
Server URL: https://mcp.ci-agent.com/sse
(or https://ci-agent-mcp.XXXXX.azurecontainerapps.io/sse)
Authentication: None
```

5. Click **Create** → **Connect**
6. Test: Click **List Tools** → You should see all 37 tools!

---

## ✅ **Verification Checklist**

- [ ] Local test successful (`curl http://localhost:8000/health`)
- [ ] Azure deployment complete
- [ ] Health endpoint accessible from internet
- [ ] Custom domain configured (optional)
- [ ] Connected to Copilot Studio
- [ ] Tools listed in Copilot Studio (37 tools)
- [ ] Test tool execution in Copilot Studio

---

## 🐛 **Troubleshooting**

### Local Test Fails

```bash
# Check if port 8000 is already in use
lsof -i :8000

# Try a different port
PORT=8080 python3.11 mcp_server_http.py
```

### Azure Deployment Fails

```bash
# Check Azure CLI version
az version

# Update Azure CLI
brew upgrade azure-cli

# Check subscription
az account show
```

### Copilot Studio Can't Connect

```bash
# Test SSE endpoint directly
curl https://mcp.ci-agent.com/sse

# Check Container App logs
az containerapp logs show \
  --name ci-agent-mcp \
  --resource-group ci-agent-rg \
  --follow
```

### Tools Not Showing in Copilot Studio

1. Verify health endpoint returns `tools_count: 37`
2. Check MCP Inspector connection first
3. Review Copilot Studio connection settings
4. Ensure SSE endpoint URL is correct (includes `/sse`)

---

## 📊 **Monitoring & Logs**

```bash
# View real-time logs
az containerapp logs show \
  --name ci-agent-mcp \
  --resource-group ci-agent-rg \
  --follow

# View metrics
az monitor metrics list \
  --resource ci-agent-mcp \
  --resource-group ci-agent-rg \
  --resource-type Microsoft.App/containerApps \
  --metric-names Requests

# Scale manually
az containerapp update \
  --name ci-agent-mcp \
  --resource-group ci-agent-rg \
  --min-replicas 2 \
  --max-replicas 5
```

---

## 🔄 **Update Deployment**

```bash
# Rebuild and deploy new version
az acr build --registry ciagentacr --image ci-agent-mcp-http:latest --file Dockerfile .

# Restart container app
az containerapp revision restart \
  --name ci-agent-mcp \
  --resource-group ci-agent-rg
```

---

## 💰 **Cost Estimation**

**Azure Container Apps:**
- Compute: ~$15-30/month (0.5 vCPU, 1 GB RAM, 1-3 replicas)
- Bandwidth: ~$5/month
- ACR: ~$5/month (Basic tier)

**Total: ~$25-40/month**

---

## 🎯 **Next Steps**

1. Test local deployment ✅
2. Deploy to Azure ✅
3. Connect to Copilot Studio ✅
4. Build Copilot Studio topics (see `/docs/COPILOT_STUDIO_SMART_AGENT_BUILD_GUIDE.md`)
5. Add more tools as needed

---

**Your MCP server is ready to power your Copilot Studio agent! 🚀**
