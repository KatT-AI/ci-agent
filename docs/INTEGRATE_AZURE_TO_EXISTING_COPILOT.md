# Integrate Azure CI Agent API into Existing Copilot Studio Agent

## 🎯 **Objective**
Add Azure CI Agent API capabilities to your existing **"CI Agent - Multi-Tool System"** Copilot Studio agent

## 🔍 **Current State Analysis**
You have:
- ✅ Existing "CI Agent - Multi-Tool System" in Copilot Studio
- ✅ Azure CI Agent API running at `https://ci-agent.com/`
- ✅ API Key: `YOUR_API_KEY_HERE`

## 🛠️ **Integration Strategy - REST API Tool Approach**

### **🎯 RECOMMENDED: Add Azure CI Agent as REST API Tool**

Based on Microsoft's official guidance, the best approach is to add your Azure Web App as a **REST API connection tool** in Copilot Studio. This creates a native integration that your agent can use automatically.

### **Step-by-Step: Add Azure CI Agent Tool**

#### **Step 1: Access Tools in Your Copilot Studio Agent**
In your existing **"CI Agent - Multi-Tool System"**:

1. Go to **Tools** tab (in left navigation)
2. Click **Add a tool** 
3. Select **New tool**
4. Choose **REST API** from the tool types

#### **Step 2: Configure Azure CI Agent REST API Connection**

**Base Configuration:**
```
Name: Azure CI Agent API
Description: Pharmaceutical manufacturing CI agent with timestamped data generation, quality analysis, and OOS detection
Base URL: https://ci-agent.com
Authentication: API Key
```

**Authentication Setup:**
```
Authentication Type: API Key
Key Name: X-API-Key
Key Value: YOUR_API_KEY_HERE
Location: Header
```

#### **Step 3: Add Data Generation Endpoint**

**Endpoint Configuration:**
```
Path: /generate-data
Method: POST
Name: Generate Manufacturing Data
Description: Generate timestamped pharmaceutical manufacturing data (ERP, MES, LIMS) with automatic SharePoint upload
```

**Request Body Schema:**
```json
{
  "upload_to_sharepoint": true,
  "version": "v01"
}
```

**Response Mapping:**
```
Status: status
Message: message
Data Folder: data_folder
Files Created: files_created
SharePoint Success Rate: sharepoint_upload.upload_success_rate
Quality Score: simulated_data.quality_score
OOS Cases: simulated_data.oos_cases
```

#### **Step 4: Add Quality Analysis Endpoint**

**Endpoint Configuration:**
```
Path: /analyze-oos
Method: POST
Name: Analyze Quality Issues
Description: Comprehensive analysis of out-of-specification cases with AI-powered insights
```

**Request Body Schema:**
```json
{
  "analysis_type": "comprehensive"
}
```

#### **Step 5: Add System Status Endpoint**

**Endpoint Configuration:**
```
Path: /agent-status
Method: GET
Name: Check System Status
Description: Monitor Azure CI Agent health and tool availability
```

**No Request Body Required** (GET request)

#### **Step 6: Test Your Tool Integration**

1. **Save** your REST API tool configuration
2. **Add to agent** to make it available for automatic orchestration
3. **Test** in the chat interface:
   - "Generate manufacturing data"
   - "Analyze quality issues" 
   - "Check system status"

---

## 🚀 **QUICK SETUP: Following Your Copilot Studio Interface**

### **What You See in Your Screenshot:**
You're in the **"Add tool"** dialog with these options:
- ⭐ **Featured** tools
- 🔌 **Connector** tools  
- 🛠️ **Tool** options
- ➕ **New tool** button

### **For Your Azure CI Agent, Click:**

#### **Option 1: Click "New tool" → "REST API"** ⭐ RECOMMENDED
```
1. Click "New tool" (bottom right)
2. Select "REST API" 
3. Enter your Azure details:
   Base URL: https://ci-agent.com
   Authentication: API Key (X-API-Key: YOUR_API_KEY_HERE)
4. Add endpoints: /generate-data, /analyze-oos, /agent-status
```

#### **Option 2: Search for "REST" in the search box**
```
1. Type "REST" in the search box
2. Select "REST API connection"
3. Follow same configuration steps
```

### **Your Azure CI Agent API Endpoints:**
```
🌐 Base URL: https://ci-agent.com

📊 /generate-data (POST) → Generate timestamped manufacturing data
🔬 /analyze-oos (POST) → Analyze quality and OOS cases  
⚡ /agent-status (GET) → Check system health
🔍 /validate-quality (POST) → Validate data quality
🤖 /llm-root-cause (POST) → AI root cause analysis
```

### **Authentication Required:**
```
Header Name: X-API-Key
Header Value: YOUR_API_KEY_HERE
```

#### **Step 2: Enhanced Topic Integration**

**Modify your existing "Generate Data" topic:**
```
Original flow:
User: "Generate manufacturing data"
Bot: [Current response]

Enhanced flow:
User: "Generate manufacturing data"
Bot: "I can generate data in two ways:
     1. 📊 Local generation (current method)
     2. ☁️ Azure cloud generation (new timestamped method)
     
     Which would you prefer?"

If user chooses Azure:
Action: GenerateAzureData
Message: "✅ Azure Data Generated!
         📁 Folder: {GenerateAzureData.data_folder}
         📊 Files: {GenerateAzureData.files_created}
         ☁️ SharePoint: {GenerateAzureData.sharepoint_upload.upload_success_rate}
         
         Your timestamped data is ready!"
```

#### **Step 3: Add Azure Quality Analysis**

Create new action:
```json
{
  "name": "AzureQualityAnalysis",
  "description": "Analyze quality via Azure CI Agent",
  "url": "https://ci-agent.com/analyze-oos",
  "method": "POST",
  "headers": {
    "X-API-Key": "YOUR_API_KEY_HERE",
    "Content-Type": "application/json"
  },
  "body": {
    "analysis_type": "comprehensive"
  }
}
```

**Enhance existing quality analysis topic:**
```
User: "Analyze quality issues"
Bot: "I'll run comprehensive quality analysis using our Azure CI system..."

Action: AzureQualityAnalysis
Message: "🔬 Azure Quality Analysis Complete:
         ⚠️ OOS Cases: {AzureQualityAnalysis.oos_cases_found}
         📊 Analysis: {AzureQualityAnalysis.analysis_results}
         
         Advanced cloud-based analysis complete!"
```

### **Option 2: Create Hybrid Workflows**

#### **Enhanced Multi-Tool Workflow**
```
User: "Run complete CI analysis"

Bot: "Starting comprehensive CI analysis across all systems...

🔄 Step 1: Local data preparation...
[Existing local actions]

🔄 Step 2: Azure cloud generation...
Action: GenerateAzureData

🔄 Step 3: Azure quality analysis...
Action: AzureQualityAnalysis

🔄 Step 4: Project creation...
[Existing CI project actions]

✅ Complete multi-system analysis finished!

📊 Local Results: [existing results]
☁️ Azure Results: {AzureQualityAnalysis.analysis_results}
🎯 Projects Created: [project count]"
```

### **Option 3: Add Azure Commands to Existing Topics**

#### **Modify Your Existing System Status Topic**
```
Current: "Check system status"
Enhanced: "Check system status"

Response:
"🔍 CI Agent Multi-Tool System Status:

🖥️ Local Tools: [existing status check]
☁️ Azure CI Agent: Checking...

Action: CheckAzureStatus (new)

☁️ Azure Status: {CheckAzureStatus.status}
🕐 Last Update: {CheckAzureStatus.timestamp}
🛠️ Azure Tools: Online

✅ All systems operational!"
```

## 🚀 **Implementation Steps**

### **Phase 1: Add Azure Actions (5 minutes)**

1. **Open your existing CI Agent in Copilot Studio**
2. **Go to Actions tab**
3. **Add these 3 new actions:**

**Action 1: Azure Data Generation**
- Name: `AzureGenerateData`
- URL: `https://ci-agent.com/generate-data`
- Method: POST
- Header: `X-API-Key: YOUR_API_KEY_HERE`

**Action 2: Azure Status Check**
- Name: `AzureStatusCheck` 
- URL: `https://ci-agent.com/agent-status`
- Method: GET
- Header: `X-API-Key: YOUR_API_KEY_HERE`

**Action 3: Azure Quality Analysis**
- Name: `AzureQualityCheck`
- URL: `https://ci-agent.com/analyze-oos`
- Method: POST
- Header: `X-API-Key: YOUR_API_KEY_HERE`

### **Phase 2: Enhance Existing Topics (10 minutes)**

#### **Find and modify these existing topics:**

1. **Data Generation Topic**
   - Add option for Azure generation
   - Include timestamped file benefits

2. **System Status Topic**
   - Add Azure system status check
   - Show both local and cloud status

3. **Quality Analysis Topic**
   - Add Azure comprehensive analysis
   - Show both local and Azure results

### **Phase 3: Add New Azure-Specific Topics (5 minutes)**

**New Topic: "Azure Cloud Generation"**
```
Trigger: "Generate Azure data", "Cloud generation", "Timestamped data"

Response:
"🌩️ Generating data via Azure CI Agent...

Action: AzureGenerateData

✅ Azure Cloud Generation Complete!
📁 {AzureGenerateData.data_folder}
📊 {AzureGenerateData.files_created} timestamped files
☁️ {AzureGenerateData.sharepoint_upload.upload_success_rate} upload success

Your unique timestamped data is ready in SharePoint!"
```

## 🎯 **Enhanced User Experience**

### **Before Integration:**
```
User: "Generate data"
Bot: [Local generation only]
```

### **After Integration:**
```
User: "Generate data"
Bot: "I can generate data using:
     🖥️ Local CI tools (immediate)
     ☁️ Azure CI Agent (timestamped, cloud-stored)
     
     Which would you prefer?"

User: "Azure"
Bot: "🌩️ Generating via Azure...
     ✅ Complete! 15 timestamped files created
     📁 Data Exports/2025-08-14 0044
     ☁️ 100% uploaded to SharePoint"
```

## 🔧 **Configuration Details**

### **Azure API Endpoints to Add:**
```
Base URL: https://ci-agent.com
API Key: YOUR_API_KEY_HERE

Endpoints:
- /generate-data (POST) - Timestamped data generation
- /agent-status (GET) - System health check
- /analyze-oos (POST) - Quality analysis
- /dashboard/metrics (GET) - Real-time metrics
- /versions (GET) - Data version history
```

### **Response Mapping:**
```
GenerateData response:
- data_folder → Show user the timestamped folder name
- files_created → Show number of files generated
- sharepoint_upload.upload_success_rate → Show upload success

StatusCheck response:
- status → Overall system health
- timestamp → Last update time
- tools → Individual tool status
```

## 🎉 **Expected Results**

After integration, your CI Agent will have:

✅ **Dual Generation**: Local + Azure cloud generation  
✅ **Timestamped Files**: No more duplicate naming issues  
✅ **Cloud Storage**: Automatic SharePoint integration  
✅ **Enhanced Analysis**: Azure-powered quality analysis  
✅ **System Monitoring**: Both local and cloud status  
✅ **Unified Experience**: One agent, multiple backends  

## 🆘 **Testing Your Integration**

**Test Commands:**
1. "Generate Azure data" → Should create timestamped files
2. "Check Azure status" → Should show cloud system health  
3. "Analyze quality with Azure" → Should run cloud analysis
4. "Show system status" → Should show both local and Azure

**Success Indicators:**
- ✅ Azure actions respond in 30-60 seconds
- ✅ Timestamped folders created (YYYYMMDD_HHMM format)
- ✅ Files uploaded to SharePoint automatically
- ✅ No duplicate file naming issues

Your existing CI Agent Multi-Tool System is now supercharged with Azure cloud capabilities! 🚀
