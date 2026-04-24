# Comprehensive CI Agent Guide
**Complete Setup, Deployment, and Usage Guide**

## 📋 **Document Information**
- **Purpose**: Complete guide for CI Agent system setup, deployment, and usage
- **Date**: January 27, 2025
- **Status**: Complete and Ready
- **Focus**: End-to-end CI Agent system from Azure setup to API usage

---

## 🏗️ **System Overview**

The CI Agent is a comprehensive manufacturing data management system that:
- Generates synthetic pharmaceutical manufacturing data (ERP, MES, LIMS)
- Validates data quality and detects Out-of-Specification (OOS) cases
- Uploads data to SharePoint with version control
- Provides REST API endpoints for integration
- Supports both local development and Azure production deployment

---

## 🚀 **Quick Start (Choose Your Path)**

### **Option A: Local Development (Port 5001)**
```bash
# Clone and setup
git clone <your-repo>
cd ci_system
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python ci_agent.py
```

### **Option B: Azure Production with SharePoint**
Follow the complete setup guide below for production deployment.

---

## 🔧 **Part 1: Azure Infrastructure Setup**

### **1.1 Create Entra ID App Registration**

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Microsoft Entra ID** → **App registrations**
3. Click **New registration**
4. Fill in the details:
   - **Name**: `CI-Agent-SharePoint` (or your preferred name)
   - **Supported account types**: `Accounts in this organizational directory only`
   - **Redirect URI**: Leave blank (we're using client credentials flow)
5. Click **Register**

**Copy these values:**
- **Application (client) ID**: `your-client-id-here`
- **Directory (tenant) ID**: `your-tenant-id-here`

### **1.2 Create Client Secret**

1. In your app registration, go to **Certificates & secrets**
2. Click **New client secret**
3. Add a description (e.g., "SharePoint Integration")
4. Choose expiration (recommend 24 months)
5. Click **Add**

**IMPORTANT**: Copy the **Value** field, NOT the Secret ID. Store this securely.

### **1.3 Configure Graph API Permissions**

1. In your app registration, go to **API permissions**
2. Click **Add a permission**
3. Select **Microsoft Graph**
4. Choose **Application permissions**
5. Add these permissions:
   - `Sites.Selected` (recommended for least privilege)
   - `Sites.ReadWrite.All` (alternative if you need access to all sites)
6. Click **Grant admin consent for [Your Organization]**

### **1.4 Grant Site-Specific Access (Sites.Selected)**

If you used `Sites.Selected`, grant access to your SharePoint site:

```bash
# Get your site ID
curl -H "Authorization: Bearer <ACCESS_TOKEN>" \
     "https://graph.microsoft.com/v1.0/sites/your-tenant.sharepoint.com:/sites/YourSiteName?$select=id"

# Grant write permission
curl -X POST \
     -H "Authorization: Bearer <ACCESS_TOKEN>" \
     -H "Content-Type: application/json" \
     "https://graph.microsoft.com/v1.0/sites/{SITE_ID}/permissions" \
     -d '{
       "roles": ["write"],
       "grantedToIdentities": [
         {
           "application": {
             "id": "your-client-id-here",
             "displayName": "CI-Agent-SharePoint"
           }
         }
       ]
     }'
```

---

## ☁️ **Part 2: Azure App Service Deployment**

### **2.1 Deploy to Azure App Service**

```bash
# Build and deploy
cd ci_system
zip -r ../ci-agent-deploy.zip .
az webapp deploy --resource-group ci-agent-rg --name ci-agent-api --src-path ../ci-agent-deploy.zip
```

### **2.2 Configure Environment Variables**

1. Go to your Azure App Service
2. Navigate to **Settings** → **Configuration**
3. Add these **Application settings**:

| Name | Value | Example |
|------|-------|---------|
| `AZURE_TENANT_ID` | Your tenant ID | `your-tenant-id-here` |
| `SHAREPOINT_CLIENT_ID` | Your app's client ID | `your-client-id-here` |
| `SHAREPOINT_CLIENT_SECRET` | Your client secret value | `your-client-secret-value-here` |
| `SHAREPOINT_SITE_URL` | Your SharePoint site URL | `https://your-tenant.sharepoint.com/sites/YourSiteName` |
| `SHAREPOINT_DOCUMENT_LIBRARY` | Document library name | `Shared Documents` |
| `SHAREPOINT_UPLOAD_ENABLED` | Enable uploads | `true` |
| `SHAREPOINT_UPLOAD_MODE` | Use Graph API | `graph` |
| `API_KEY` | Your chosen API key | `your-api-key-here` |

4. Click **Save** and **Restart** your App Service

---

## 🔑 **Part 3: Authentication & Security**

### **3.1 API Key Authentication**

All endpoints require the `X-API-Key` header:

```bash
curl -H "X-API-Key: your-api-key-here" \
     -H "Content-Type: application/json" \
     "https://your-app-name.azurewebsites.net/endpoint"
```

### **3.2 Security Best Practices**

- **Least Privilege**: Use `Sites.Selected` instead of `Sites.ReadWrite.All`
- **Secret Management**: Rotate client secrets every 12-24 months
- **API Key Protection**: Store `API_KEY` in App Service environment variables
- **Never commit secrets** to source control

---

## 📊 **Part 4: API Endpoints & Usage**

### **Base URLs**
- **Local Development**: `http://localhost:5001`
- **Azure Production**: `https://your-app-name.azurewebsites.net`

### **4.1 Data Generation & Upload**

#### **Generate Manufacturing Data**
```bash
POST /generate-data
Headers: X-API-Key: your-api-key-here
Body: {
  "date": "2025-08-11",
  "upload_to_sharepoint": true,
  "version": "v1"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Data generated and uploaded successfully!",
  "files_created": [
    "bill-of-materials.csv",
    "materials.csv",
    "metadata.json",
    "production-orders.csv",
    "products.csv",
    "lims-samples.csv",
    "lims-test-results.csv",
    "mes-batch-execution-log.csv",
    "mes-electronic-batch-records.csv"
  ],
  "sharepoint_upload": {
    "status": "success",
    "files_uploaded": 9,
    "total_files": 9
  }
}
```

#### **Reload Existing Data**
```bash
POST /reload-data
Headers: X-API-Key: your-api-key-here
Body: {
  "date": "2025-08-11",
  "upload_to_sharepoint": true
}
```

### **4.2 Data Validation & Quality**

#### **Validate Data Quality**
```bash
POST /validate-quality
Headers: X-API-Key: your-api-key-here
Body: {
  "validation_type": "comprehensive",
  "data_sources": ["ERP", "MES", "LIMS"]
}
```

**Response:**
```json
{
  "status": "success",
  "validation_results": {
    "data_quality_score": 98.5,
    "foreign_key_consistency": 100,
    "uniqueness_check": 100,
    "time_consistency": 95,
    "recommendations": [
      "Review time stamps in MES data",
      "Verify operator comments format"
    ]
  }
}
```

### **4.3 OOS Analysis**

#### **Analyze Out-of-Specification Cases**
```bash
POST /analyze-oos
Headers: X-API-Key: your-api-key-here
Body: {
  "analysis_type": "comprehensive",
  "include_patterns": true
}
```

**Response:**
```json
{
  "status": "success",
  "oos_analysis": {
    "total_cases": 15,
    "critical_cases": 3,
    "patterns_detected": [
      "Batch temperature variations",
      "Operator shift patterns"
    ],
    "recommendations": [
      "Review temperature control procedures",
      "Implement shift handover protocols"
    ]
  }
}
```

### **4.4 Dashboard & Metrics**

#### **Get System Metrics**
```bash
GET /dashboard/metrics
Headers: X-API-Key: your-api-key-here
```

**Response:**
```json
{
  "status": "success",
  "metrics": {
    "total_data_files": 45,
    "data_quality_score": 98.5,
    "sharepoint_uploads_today": 12,
    "system_health": "excellent"
  }
}
```

### **4.5 Debug & Testing**

#### **Test Array Lengths**
```bash
GET /test-arrays
Headers: X-API-Key: your-api-key-here
```

#### **Simple Data Generation**
```bash
POST /generate-simple-data
Headers: X-API-Key: your-api-key-here
Body: {
  "date": "2025-08-11"
}
```

---

## 📁 **Part 5: SharePoint Integration**

### **5.1 File Structure**

Data is automatically organized in SharePoint:
```
Shared Documents/
└── Data Exports/
    ├── 2025-08-11/
    │   ├── ERP-products/v1/
    │   │   ├── bill-of-materials.csv
    │   │   ├── materials.csv
    │   │   ├── metadata.json
    │   │   ├── production-orders.csv
    │   │   └── products.csv
    │   ├── LIMS-samples/batch-001/
    │   │   ├── LIMS-samples.csv
    │   │   └── LIMS-test-results.csv
    │   └── MES-ebr/run-001/
    │       ├── MES-batch-execution-log.csv
    │       └── MES-electronic-batch-records.csv
    └── 2025-08-05/
        └── ci-results/v1/
            ├── OOS-consolidated-report.json
            └── OOS-lims-rows.csv
```

### **5.2 Version Control**

- **Auto-increment**: `v1`, `v2`, `v3` per day
- **Manual override**: Specify version in API call
- **Version history**: Tracked in metadata.json

### **5.3 Data Types Generated**

- **ERP Data**: Products, materials, bill of materials, production orders
- **LIMS Data**: Sample tracking, test results
- **MES Data**: Batch execution logs, electronic batch records
- **Quality Data**: OOS analysis, validation reports

---

## 🐍 **Part 6: Code Examples**

### **6.1 Python Integration**

```python
import requests
import json

# Configuration
base_url = "https://your-app-name.azurewebsites.net"
api_key = "your-api-key-here"
headers = {
    "X-API-Key": api_key,
    "Content-Type": "application/json"
}

# Generate and upload data
response = requests.post(
    f"{base_url}/generate-data",
    headers=headers,
    json={
        "date": "2025-08-11",
        "upload_to_sharepoint": True,
        "version": "v1"
    }
)

if response.status_code == 200:
    result = response.json()
    print(f"Success! Uploaded {result['sharepoint_upload']['files_uploaded']} files")
else:
    print(f"Error: {response.status_code} - {response.text}")

# Get dashboard metrics
response = requests.get(f"{base_url}/dashboard/metrics", headers=headers)
if response.status_code == 200:
    metrics = response.json()
    print(f"Data quality score: {metrics['metrics']['data_quality_score']}%")
```

### **6.2 cURL Examples**

```bash
# Generate data with SharePoint upload
curl -s -X POST "https://your-app-name.azurewebsites.net/generate-data" \
     -H "Content-Type: application/json" \
     -H "X-API-Key: your-api-key-here" \
     -d '{"date":"2025-08-11","upload_to_sharepoint":true}' | jq .

# Get system metrics
curl -s -H "X-API-Key: your-api-key-here" \
     "https://your-app-name.azurewebsites.net/dashboard/metrics" | jq .

# Test arrays (debug)
curl -s -H "X-API-Key: your-api-key-here" \
     "https://your-app-name.azurewebsites.net/test-arrays" | jq .
```

---

## 🚨 **Part 7: Troubleshooting**

### **7.1 Common Errors**

#### **AADSTS7000215 Invalid client secret**
**Cause**: Using secret ID instead of secret value, or secret expired
**Solution**: 
1. Go to App Registration → Certificates & secrets
2. Create new client secret
3. Copy the **Value** (not Secret ID)
4. Update App Service environment variable
5. Restart App Service

#### **403 Forbidden on SharePoint upload**
**Cause**: Insufficient permissions to the SharePoint site
**Solution**:
1. Ensure `Sites.Selected` permission is granted to your specific site
2. Verify the POST to `/sites/{siteId}/permissions` was successful
3. Check that "write" role was assigned

#### **Drive not found**
**Cause**: Incorrect document library name
**Solution**:
1. Verify `SHAREPOINT_DOCUMENT_LIBRARY` matches exactly
2. Common names: "Documents", "Shared Documents", "Site Assets"

#### **All arrays must be of the same length**
**Cause**: Data generation logic inconsistency
**Solution**: Use the `/generate-simple-data` endpoint or check `/test-arrays` for debugging

### **7.2 Debug Endpoints**

- **`/test-arrays`**: Check array lengths in data generation
- **`/generate-simple-data`**: Simplified data generation (guaranteed to work)
- **Azure App Service logs**: Check for detailed error information

---

## 📈 **Part 8: Performance & Monitoring**

### **8.1 Response Times**
- **Data Generation**: < 30 seconds
- **SharePoint Upload**: < 60 seconds (depends on file size)
- **API Endpoints**: < 2 seconds
- **Dashboard**: < 0.5 seconds

### **8.2 Monitoring**
- **Azure App Service**: Built-in monitoring and logging
- **SharePoint**: Track upload success/failure
- **API Health**: Use `/dashboard/metrics` endpoint

---

## 🔄 **Part 9: Local Development**

### **9.1 Standalone SharePoint Uploader**

For testing SharePoint connections locally:

```bash
cd sp_simple_uploader
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` file:
```env
TENANT_ID=your-tenant-id-here
CLIENT_ID=your-client-id-here
CLIENT_SECRET=your-client-secret-value-here
SHAREPOINT_SITE_URL=https://your-tenant.sharepoint.com/sites/YourSiteName
SHAREPOINT_LIBRARY_RELATIVE_URL=Shared Documents
```

Run:
```bash
python main.py
```

### **9.2 Local API Development**

```bash
cd ci_system
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python ci_agent.py
```

Access at: `http://localhost:5001`

---

## 📚 **Part 10: Best Practices**

### **10.1 Development Workflow**
1. **Local Development**: Test with local API and standalone uploader
2. **Azure Deployment**: Deploy to App Service for production testing
3. **SharePoint Integration**: Verify uploads and folder structure
4. **API Testing**: Test all endpoints with real data

### **10.2 Security Checklist**
- [ ] API key is set in App Service environment variables
- [ ] Client secret is the actual value, not the secret ID
- [ ] Graph API permissions are granted with admin consent
- [ ] Site-specific permissions are configured (if using Sites.Selected)
- [ ] All sensitive values are in environment variables

### **10.3 Data Management**
- [ ] Version control is working correctly
- [ ] SharePoint folder structure is organized
- [ ] Data quality validation is running
- [ ] OOS detection is functioning
- [ ] Audit trails are being created

---

## 🎯 **Next Steps**

1. **Test the complete system** with a data generation run
2. **Verify SharePoint uploads** are working correctly
3. **Monitor performance** and response times
4. **Set up alerts** for system health
5. **Document any customizations** for your team

---

## 📞 **Support & Resources**

- **Azure Portal**: Monitor App Service performance
- **SharePoint**: Verify file uploads and permissions
- **API Documentation**: Use this guide for endpoint reference
- **Error Logs**: Check Azure App Service logs for debugging

---

**This comprehensive guide covers everything from initial Azure setup to daily API usage, providing a complete reference for your CI Agent system.**

**Last Updated**: 2025-01-27  
**Version**: 1.0  
**Author**: CI Agent Development Team
