# Azure → SharePoint Connection Guide

## Overview
This guide covers setting up a secure connection between Azure App Service and SharePoint Online using Microsoft Graph API with App-only authentication (client ID + client secret). This approach provides least-privilege access and works reliably in both Azure App Service and local development environments.

## Prerequisites
- Azure subscription with Microsoft Entra ID (formerly Azure AD)
- SharePoint Online site with admin access
- Azure App Service (or local development environment)

## Step 1: Create the Entra ID App Registration

### 1.1 Create New App Registration
1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Microsoft Entra ID** → **App registrations**
3. Click **New registration**
4. Fill in the details:
   - **Name**: `CI-Agent-SharePoint` (or your preferred name)
   - **Supported account types**: `Accounts in this organizational directory only`
   - **Redirect URI**: Leave blank (we're using client credentials flow)
5. Click **Register**

### 1.2 Copy Essential IDs
After registration, copy these values:
- **Application (client) ID**: `your-client-id-here`
- **Directory (tenant) ID**: `your-tenant-id-here`

## Step 2: Create Client Secret

### 2.1 Generate New Client Secret
1. In your app registration, go to **Certificates & secrets**
2. Click **New client secret**
3. Add a description (e.g., "SharePoint Integration")
4. Choose expiration (recommend 24 months)
5. Click **Add**

### 2.2 Copy the Secret Value
**IMPORTANT**: Copy the **Value** field, NOT the Secret ID. The value looks like:
```
your-client-secret-value-here
```

**⚠️ Security Note**: Store this securely. You won't be able to see it again after leaving this page.

## Step 3: Configure Graph API Permissions

### 3.1 Add Required Permissions
1. In your app registration, go to **API permissions**
2. Click **Add a permission**
3. Select **Microsoft Graph**
4. Choose **Application permissions**
5. Add these permissions:
   - `Sites.Selected` (recommended for least privilege)
   - `Sites.ReadWrite.All` (alternative if you need access to all sites)

### 3.2 Grant Admin Consent
1. Click **Grant admin consent for [Your Organization]**
2. Confirm the permissions

## Step 4: Grant Site-Specific Access (Sites.Selected)

If you used `Sites.Selected`, you need to explicitly grant access to your SharePoint site:

### 4.1 Get Your Site ID
```bash
# Replace with your actual values
curl -H "Authorization: Bearer <ACCESS_TOKEN>" \
     "https://graph.microsoft.com/v1.0/sites/your-tenant.sharepoint.com:/sites/YourSiteName?$select=id"
```

### 4.2 Grant Write Permission
```bash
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

## Step 5: Configure Azure App Service

### 5.1 Set Environment Variables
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
| `API_KEY` | Your chosen API key | `YOUR_API_KEY_HERE` |

### 5.2 Save and Restart
1. Click **Save**
2. **Restart** your App Service (required for new environment variables)

## Step 6: Test the Connection

### 6.1 Generate Data and Upload to SharePoint
```bash
curl -s -X POST "https://your-app-name.azurewebsites.net/generate-data" \
     -H "Content-Type: application/json" \
     -H "X-API-Key: your-api-key-here" \
     -d '{"date":"2025-08-11","upload_to_sharepoint":true}' | jq .
```

### 6.2 Expected Response
```json
{
  "status": "success",
  "message": "Data generated and uploaded successfully!",
  "files_created": [...],
  "sharepoint_upload": {
    "status": "success",
    "files_uploaded": 8,
    "total_files": 8
  }
}
```

## Step 7: Local Development (Optional)

### 7.1 Use the Standalone Uploader
The project includes `sp_simple_uploader/` for local testing:

```bash
cd sp_simple_uploader
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 7.2 Create `.env` File
```bash
cp .env.example .env
```

Edit `.env` with your values:
```env
TENANT_ID=your-tenant-id-here
CLIENT_ID=your-client-id-here
CLIENT_SECRET=your-client-secret-value-here
SHAREPOINT_SITE_URL=https://your-tenant.sharepoint.com/sites/YourSiteName
SHAREPOINT_LIBRARY_RELATIVE_URL=Shared Documents
```

### 7.3 Run Local Test
```bash
python main.py
```

## Troubleshooting Common Errors

### Error: AADSTS7000215 Invalid client secret
**Cause**: Using secret ID instead of secret value, or secret expired
**Solution**: 
1. Go to App Registration → Certificates & secrets
2. Create new client secret
3. Copy the **Value** (not Secret ID)
4. Update App Service environment variable
5. Restart App Service

### Error: 403 Forbidden on upload
**Cause**: Insufficient permissions to the SharePoint site
**Solution**:
1. Ensure `Sites.Selected` permission is granted to your specific site
2. Verify the POST to `/sites/{siteId}/permissions` was successful
3. Check that "write" role was assigned

### Error: Drive not found
**Cause**: Incorrect document library name
**Solution**:
1. Verify `SHAREPOINT_DOCUMENT_LIBRARY` matches exactly
2. Common names: "Documents", "Shared Documents", "Site Assets"
3. The integration now auto-falls back to default drive if needed

### Error: 401 Unauthorized (token scope)
**Cause**: Incorrect Graph API permissions or missing admin consent
**Solution**:
1. Ensure scope is `https://graph.microsoft.com/.default`
2. Verify admin consent was granted for Graph permissions
3. Check that required permissions are added

## Security Best Practices

### 1. Least Privilege Access
- Use `Sites.Selected` instead of `Sites.ReadWrite.All`
- Grant access only to specific sites that need it

### 2. Secret Management
- Rotate client secrets regularly (every 12-24 months)
- Store secrets securely in Azure Key Vault (for production)
- Never commit secrets to source control

### 3. API Key Protection
- Use strong, unique API keys
- Store `API_KEY` in App Service environment variables
- Rotate API keys periodically

## File Structure in SharePoint

After successful upload, your data will be organized as:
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

## Version Control

The system supports multiple versions per day:
- **Auto-increment**: `v1`, `v2`, `v3`...
- **Manual override**: Specify version in API call
- **Version history**: Tracked in metadata.json

## API Endpoints

### Generate and Upload Data
```bash
POST /generate-data
Headers: X-API-Key: your-api-key-here
Body: {"date": "2025-08-11", "upload_to_sharepoint": true, "version": "v2"}
```

### Reload Existing Data
```bash
POST /reload-data
Headers: X-API-Key: your-api-key-here
Body: {"date": "2025-08-11", "upload_to_sharepoint": true}
```

### Test Arrays (Debug)
```bash
GET /test-arrays
Headers: X-API-Key: your-api-key-here
```

## What to Share with Your Team

### Essential Information
- **App Registration Name**: CI-Agent-SharePoint
- **Client ID**: `YOUR_SHAREPOINT_CLIENT_ID`
- **Tenant ID**: `YOUR_AZURE_TENANT_ID`
- **SharePoint Site**: `https://your-tenant.sharepoint.com/sites/YOUR_SITE`
- **API Base URL**: `https://ci-agent.com`
- **API Key**: `YOUR_API_KEY_HERE`

### Documentation
- This guide
- API endpoint specifications
- SharePoint folder structure
- Troubleshooting steps

## Next Steps

1. **Test the connection** with a simple data generation
2. **Verify file uploads** in SharePoint
3. **Set up monitoring** for upload success/failure
4. **Implement error handling** for production use
5. **Add logging** for audit trails

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all environment variables are set correctly
3. Ensure App Service has been restarted after configuration changes
4. Check Azure App Service logs for detailed error information

---

**Last Updated**: 2025-01-27  
**Version**: 1.0  
**Author**: CI Agent Development Team
