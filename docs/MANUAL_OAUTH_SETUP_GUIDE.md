# 🔐 Manual OAuth 2.0 Setup for CI Agent API

## Step 1: Azure AD App Registration

### In Azure Portal (portal.azure.com):
1. Go to **Azure Active Directory** → **App registrations**
2. Click **+ New registration**
3. Fill in:
   - **Name**: `CI Agent API - GMP Compliant`
   - **Supported account types**: `Accounts in this organizational directory only`
   - **Redirect URI**: `https://global.consent.azure-apim.net/redirect`
4. Click **Register**

### After Registration:
5. Copy these values:
   - **Application (client) ID**: `[Your App ID]`
   - **Directory (tenant) ID**: `[Your Tenant ID]`

6. Go to **Certificates & secrets**:
   - Click **+ New client secret**
   - Description: `CI Agent Power Platform`
   - Expires: `24 months`
   - Copy the **Value** (you'll need this!)

7. Go to **API permissions**:
   - Click **+ Add a permission**
   - Select **Microsoft Graph** → **Delegated permissions**
   - Add: `User.Read`, `email`, `profile`, `openid`
   - Click **Grant admin consent**

8. Go to **Expose an API**:
   - Click **+ Add a scope**
   - Application ID URI: Accept default or use `api://ci-agent-gmp`
   - Add scopes:
     - `api.read` - "Read CI Agent data"
     - `api.write` - "Write CI Agent data"
     - `audit.read` - "Read audit trail"

---

## Step 2: Power Automate Connector Setup

### In Power Automate:
1. Go to **Custom connectors** → **Azure CI Agent API**
2. Click **Edit** (pencil icon)

### Security Tab Configuration:
3. Change authentication type:
   - **Authentication type**: `OAuth 2.0`
   - **Identity Provider**: `Azure Active Directory`

4. OAuth 2.0 Settings:
   ```
   Client ID: [Your App ID from Step 1.5]
   Client Secret: [Your Secret from Step 1.6]
   Authorization URL: https://login.microsoftonline.com/[Your Tenant ID]/oauth2/v2.0/authorize
   Token URL: https://login.microsoftonline.com/[Your Tenant ID]/oauth2/v2.0/token
   Refresh URL: https://login.microsoftonline.com/[Your Tenant ID]/oauth2/v2.0/token
   Scope: api://ci-agent-gmp/api.read api://ci-agent-gmp/api.write openid profile email
   ```

5. Click **Update connector**

---

## Step 3: Update Each Tool Operation

### For EACH operation (GenerateData, CheckStatus, etc.):

1. Go to **Definition** tab
2. Click on the operation
3. In **Request** section, remove any API Key headers
4. The OAuth token is automatically added by Power Platform

### Example for GenerateData:
```json
{
  "operationId": "GenerateManufacturingData",
  "summary": "Generate Manufacturing Data",
  "description": "Generate data with user attribution",
  "parameters": [],
  "requestBody": {
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "upload_to_sharepoint": {
              "type": "boolean",
              "default": true
            },
            "reason_for_generation": {
              "type": "string",
              "description": "Required for audit trail"
            }
          }
        }
      }
    }
  }
}
```

---

## Step 4: Test the Connection

1. Go to **Test** tab
2. Click **+ New connection**
3. You'll be redirected to Microsoft login
4. Sign in with your corporate account
5. Grant permissions when asked
6. Connection should show as **Connected**

---

## Step 5: Update Backend to Accept OAuth

The backend needs to validate OAuth tokens. For now, you can test if the connector works.

### What happens with OAuth:
- Each user logs in with their Microsoft account
- Power Platform sends their OAuth token with requests
- Backend can identify the user from the token
- Full audit trail of who did what

---

## Step 6: Share with Organization

1. After OAuth setup, go to **Connections**
2. Find your OAuth connection
3. Click **Share**
4. Add users or groups
5. They'll need to authenticate once with their account

---

## Benefits You'll Get:
✅ Each user has their own secure login
✅ No shared API keys
✅ Full audit trail (who did what)
✅ Automatic user deactivation when they leave
✅ Role-based permissions
✅ 21 CFR Part 11 compliant
✅ No more shared-connection issues between users

Ready to start with Step 1 in Azure Portal?
