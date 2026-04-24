# Copilot Studio Simple Response Configuration

## For Power Automate Responses

When Power Automate returns JSON data to Copilot Studio, you need to parse and format it properly.

## 1. GenerateManufacturingData

### Power Automate Response Processing:
```
Compose action: Parse JSON response
Expression: 
outputs('GenerateManufacturingData')?['body']
```

### Copilot Studio Message:
```
✅ Manufacturing data generated successfully!

📁 Folder: ${outputs('GenerateManufacturingData')?['body']?['data_folder']}
📊 OOS Cases: ${outputs('GenerateManufacturingData')?['body']?['simulated_data']?['oos_cases']}
📈 Quality Score: ${outputs('GenerateManufacturingData')?['body']?['simulated_data']?['quality_score']}%
📤 Files Uploaded: ${outputs('GenerateManufacturingData')?['body']?['sharepoint_upload']?['files_uploaded']}

Next: Run "Scan for OOS cases" to create CI projects.
```

## 2. ListCiProjects (WITH PRIORITY SCORES)

### Power Automate Parse JSON Schema:
```json
{
  "type": "object",
  "properties": {
    "status": {"type": "string"},
    "total_projects": {"type": "integer"},
    "projects": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "ci_id": {"type": "string"},
          "test_name": {"type": "string"},
          "severity": {"type": "string"},
          "priority_score": {"type": ["number", "null"]},
          "prioritization": {
            "type": "object",
            "properties": {
              "quality_score": {"type": "integer"},
              "supply_score": {"type": "integer"},
              "cost_score": {"type": "integer"},
              "total_priority": {"type": "number"}
            }
          }
        }
      }
    }
  }
}
```

### Copilot Studio Response:
```
📋 CI Projects (${body('Parse_JSON')?['total_projects']} total)

${join(take(body('Parse_JSON')?['projects'], 5), '
')}
```

### For Each Project Format:
```
🆔 ${item()?['ci_id']}
Test: ${item()?['test_name']} | Severity: ${item()?['severity']}
Priority: ${coalesce(item()?['priority_score'], 'Not scored')}%
Quality: ${item()?['prioritization']?['quality_score']}/10
Supply: ${item()?['prioritization']?['supply_score']}/10
Cost: ${item()?['prioritization']?['cost_score']}/10
━━━━━━━━━━━━━━━━━━━━
```

## 3. GetCiProjectDetails (FULL PRIORITY DATA)

### Copilot Studio Topic Configuration:

1. **Create Topic**: "Show CI project details"
2. **Trigger phrases**: 
   - Show CI project *
   - Get details of CI-*
   - Display project CI-*

3. **Actions**:
   - Call Power Automate flow
   - Parse response
   - Display formatted message

### Simple Response Template:
```
📊 CI Project: ${body('GetCiProjectDetails')?['ci_project']?['ci_id']}

Test: ${body('GetCiProjectDetails')?['ci_project']?['test_name']}
Result: ${body('GetCiProjectDetails')?['ci_project']?['result_value']}
Spec: ${body('GetCiProjectDetails')?['ci_project']?['expected_range']}
Severity: ${body('GetCiProjectDetails')?['ci_project']?['severity']}

📈 Priority Scores:
• Quality Impact: ${body('GetCiProjectDetails')?['ci_project']?['prioritization']?['quality_score']}/10
• Supply Risk: ${body('GetCiProjectDetails')?['ci_project']?['prioritization']?['supply_score']}/10  
• Cost Impact: ${body('GetCiProjectDetails')?['ci_project']?['prioritization']?['cost_score']}/10
• Total Priority: ${body('GetCiProjectDetails')?['ci_project']?['prioritization']?['total_priority']}%

Status: ${body('GetCiProjectDetails')?['ci_project']?['pdca_status']}
```

## 4. ScanOOSSharePoint

### Response with Priority Info:
```
🔍 OOS Scan Complete

Found: ${body('ScanOOS')?['oos_cases_detected']} deviations
Created: ${body('ScanOOS')?['ci_projects_created']} CI projects

New projects created with automatic priority scoring.
View details with "Show CI project [ID]"
```

## 5. CheckSystemStatus

### Simple Status Message:
```
System Status: ${if(equals(body('CheckSystemStatus')?['status'], 'success'), '✅ Online', '❌ Error')}

All ${length(body('CheckSystemStatus')?['tools'])} tools operational.
Last updated: ${body('CheckSystemStatus')?['timestamp']}
```

## Power Automate Best Practices

### 1. Always Parse JSON
```
Action: Parse JSON
Content: body('YourAPICall')
Schema: Use "Generate from sample" with actual response
```

### 2. Handle Null Values
```
Expression: coalesce(body('Parse_JSON')?['priority_score'], 'Not calculated')
```

### 3. Format Numbers
```
Expression: formatNumber(body('Parse_JSON')?['prioritization']?['total_priority'], 'N1')
```

## Copilot Studio Configuration

### 1. System Topic
```yaml
Name: System Message
Trigger: Conversation Start
Message: |
  Hello! I'm your CI Agent assistant. I help manage pharmaceutical quality deviations and continuous improvement projects.
  
  I can:
  • Generate manufacturing data
  • Scan for quality deviations
  • Show CI projects with priority scores
  • Analyze root causes
  • Check system status
  
  What would you like to do?
```

### 2. Variable Setup
For each API response, create variables:
- `varAPIResponse` (Record type)
- `varTotalProjects` (Number)  
- `varPriorityScore` (Number)

### 3. Conditions for Priority Display
```
Condition: varPriorityScore is greater than 0
  Yes: Show "Priority: {varPriorityScore}%"
  No: Show "Priority: Pending calculation"
```

## Testing Your Implementation

### Test Sequence:
1. "Generate manufacturing data"
   - Should show folder, OOS count, upload status
   
2. "Scan for OOS cases"  
   - Should create projects with scores
   
3. "List all CI projects"
   - Should show projects WITH priority scores
   
4. "Show CI project CI-20250905-001-110557"
   - Should display full prioritization details

## Troubleshooting

### If Priority Scores Don't Show:
1. Check Power Automate is parsing the JSON correctly
2. Verify the API is returning prioritization data
3. Use coalesce() to handle null values
4. Check deployment completed (~3-5 minutes)

### If Responses Are Too Complex:
1. Simplify to key metrics only
2. Use "Show more details" as follow-up
3. Create separate topics for detailed views

## Quick Copy-Paste Templates

### For Any Tool with Priority:
```
${if(empty(body('Parse_JSON')?['prioritization']), 'Priority not calculated', concat('Priority: ', body('Parse_JSON')?['prioritization']?['total_priority'], '%'))}
```

### For Score Display:
```
Quality: ${coalesce(body('Parse_JSON')?['prioritization']?['quality_score'], '-')}/10
```

### For Severity with Emoji:
```
${if(equals(body('Parse_JSON')?['severity'], 'Major'), '🔴 Major', '🟡 Minor')}
```
