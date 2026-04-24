
# Copilot Studio Response Templates for CI Agent

## Overview
These templates transform raw API responses into user-friendly messages for pharmaceutical teams.

## 1. GenerateManufacturingData

### System Prompt Addition:
```
When the user requests to generate manufacturing data, use the GenerateManufacturingData tool and format the response as follows:
```

### Response Template:
```
✅ **Manufacturing Data Generated Successfully**

📁 **Data Location**: {{data_folder}}
📊 **Quality Metrics**:
• Total Samples: {{simulated_data.total_samples}}
• OOS Cases Detected: {{simulated_data.oos_cases}}
• Quality Score: {{simulated_data.quality_score}}%

📤 **SharePoint Upload**:
• Files Uploaded: {{sharepoint_upload.files_uploaded}}/{{files_created.length}}
• Success Rate: {{sharepoint_upload.upload_success_rate}}

{{#if simulated_data.oos_cases > 0}}
⚠️ **Action Required**: {{simulated_data.oos_cases}} out-of-specification cases detected. Run OOS scan to create CI projects for investigation.
{{else}}
✅ **No deviations detected** - All samples within specifications.
{{/if}}

💡 **Next Steps**: 
1. Run "Scan for OOS cases" to create CI projects
2. View data in SharePoint: [{{data_folder}}]
```

## 2. ScanOOSSharePoint

### Response Template:
```
🔍 **OOS Scan Complete**

📂 **Data Source**: {{data_source_folder}}
🚨 **Deviations Found**: {{oos_cases_detected}}
📋 **CI Projects Created**: {{ci_projects_created}}

{{#if ci_projects_created > 0}}
**New CI Projects**:
{{#each ci_project_ids}}
• {{this}}
{{/each}}

✅ **All deviations logged** for PDCA cycle investigation.
{{else}}
✅ **No OOS cases found** - Production quality maintained.
{{/if}}
```

## 3. ListCiProjects

### Response Template:
```
📋 **CI Projects Overview**

**Total Active Projects**: {{total_projects}}

{{#if projects.length > 0}}
**Recent Projects**:
{{#each projects}}
━━━━━━━━━━━━━━━━━━━━
🆔 **{{ci_id}}**
• Test: {{test_name}}
• Severity: {{#if severity === "Major"}}🔴{{else}}🟡{{/if}} {{severity}}
• Priority: {{#if priority_score}}{{priority_score}}%{{else}}Pending{{/if}}
• Status: {{pdca_status}}
{{/each}}

{{#if total_projects > 5}}
*Showing first 5 of {{total_projects}} projects*
{{/if}}
{{else}}
ℹ️ No active CI projects. Generate data and scan for OOS to create projects.
{{/if}}
```

## 4. GetCiProjectDetails

### Response Template:
```
📊 **CI Project Details: {{ci_project.ci_id}}**

**📍 Basic Information**:
• Sample ID: {{ci_project.sample_id}}
• Test: {{ci_project.test_name}}
• Result: {{ci_project.result_value}} (Spec: {{ci_project.expected_range}})
• Severity: {{#if ci_project.severity === "Major"}}🔴 Major{{else}}🟡 Minor{{/if}}

**📈 Priority Scoring**:
• Quality Impact: {{ci_project.prioritization.quality_score}}/10
• Supply Risk: {{ci_project.prioritization.supply_score}}/10
• Cost Impact: {{ci_project.prioritization.cost_score}}/10
• **Total Priority: {{ci_project.prioritization.total_priority}}%**

**🔄 PDCA Status**: {{ci_project.pdca_status}}
• Plan: {{ci_project.plan_phase.status}}
• Do: {{ci_project.do_phase.status}}
• Check: {{ci_project.check_phase.status}}
• Act: {{ci_project.act_phase.status}}

{{#if ci_project.plan_phase.ai_hypothesis}}
**🤖 AI Analysis**:
{{ci_project.plan_phase.ai_hypothesis}}
{{/if}}
```

## 5. AiRootCauseAnalysis

### Response Template:
```
🤖 **AI Root Cause Analysis Complete**

**📊 Analysis Summary**:
{{ai_analysis.hypothesis}}

**🎯 Confidence Level**: {{ai_analysis.confidence_level}}%

**🔍 Investigation Plan**:
{{#each investigation_plan}}
{{@index + 1}}. {{this}}
{{/each}}

**⚠️ Risk Factors**:
{{#each ai_analysis.risk_factors}}
• {{this}}
{{/each}}

**📋 Regulatory Considerations**:
{{#each ai_analysis.regulatory_considerations}}
• {{this}}
{{/each}}

✅ **CI Project Updated** with analysis results.
```

## 6. CheckSystemStatus

### Response Template:
```
🟢 **System Status: {{status}}**

**🕐 Last Check**: {{timestamp}}
**🔧 Deployment**: {{deployment_version}}

**📊 Tool Status** ({{tools.length}} tools):
{{#each tools}}
• {{@key}}: {{#if status === "online"}}✅{{else}}❌{{/if}} {{status}}
  Last Activity: {{#if last_activity}}{{last_activity}}{{else}}Never{{/if}}
{{/each}}

{{#if status === "success"}}
✅ **All systems operational** - Ready for manufacturing data processing.
{{else}}
⚠️ **System issues detected** - Contact support if problems persist.
{{/if}}
```

## 7. ValidateDataQuality

### Response Template:
```
✅ **Data Quality Validation Complete**

**📊 Quality Score**: {{quality_score}}/100

**🔍 Validation Results**:
• Foreign Key Consistency: {{#if quality_checks.foreign_key_consistency}}✅ Passed{{else}}❌ Failed{{/if}}
• Uniqueness Validation: {{#if quality_checks.uniqueness_validation}}✅ Passed{{else}}❌ Failed{{/if}}
• Time Consistency: {{#if quality_checks.time_consistency}}✅ Passed{{else}}❌ Failed{{/if}}
• MES End Time Analysis: {{#if quality_checks.mes_endtime_analysis}}✅ Passed{{else}}❌ Failed{{/if}}

{{#if quality_score >= 95}}
✅ **Excellent data quality** - Proceed with confidence.
{{else if quality_score >= 80}}
⚠️ **Good data quality** - Minor issues detected, review recommended.
{{else}}
❌ **Poor data quality** - Significant issues require attention.
{{/if}}
```

## 8. AnalyzeQualityIssues

### Response Template:
```
📊 **Quality Analysis Results**

**🔍 Analysis Summary**:
Found {{oos_cases_found}} quality deviations requiring attention.

{{#if analysis_details.length > 0}}
**📋 Top Priority Issues**:
{{#each analysis_details}}
━━━━━━━━━━━━━━━━━━━━
• **{{Test_Type}}** ({{Equipment}})
  Result: {{Result}} (Spec: {{Specification}})
  Priority: {{Priority_Score}}/10 ({{Priority_Percentage}}%)
  Status: {{#if Status === "OOS"}}🔴 OOS{{else}}✅ In Spec{{/if}}
{{/each}}
{{else}}
✅ No quality issues detected in current data.
{{/if}}

💡 **Recommendation**: Focus on highest priority deviations first.
```

## 9. AnalyzeCiProject

### Response Template:
```
🔬 **CI Project Analysis: {{ci_id}}**

**📊 Deviation Analysis**:
• Type: {{batch_context.deviation_type}}
• Product: {{batch_context.product_name}}
• Test: {{batch_context.test_name}}

**🤖 AI Hypothesis** ({{ai_analysis.confidence_level}}% confidence):
{{ai_analysis.hypothesis}}

**🔍 Investigation Steps**:
{{#each investigation_plan}}
✓ {{this}}
{{/each}}

**⚠️ Risk Assessment**:
{{#each ai_analysis.risk_factors}}
• {{this}}
{{/each}}

✅ **Analysis saved** to CI project record.
```

## 10. ReloadCiProjects

### Response Template:
```
🔄 **CI Projects Reloaded**

• Projects Loaded: {{projects_loaded}}
• Total in Memory: {{total_projects_in_memory}}
• Timestamp: {{timestamp}}

{{#if projects_loaded > 0}}
✅ **{{projects_loaded}} new projects** loaded from SharePoint.
{{else}}
ℹ️ **System up to date** - No new projects since last reload.
{{/if}}
```

## Implementation in Copilot Studio

### Step 1: Update System Message
Add to your Copilot Studio system message:
```
You are a pharmaceutical CI (Continuous Improvement) assistant helping teams manage quality deviations and PDCA cycles. Format all tool responses using clear headers, bullet points, and emojis for better readability. Always highlight priority scores and required actions.
```

### Step 2: Create Topics for Each Tool
For each tool, create a topic that:
1. Triggers on relevant user phrases
2. Calls the appropriate Power Automate flow
3. Formats the response using the template

### Step 3: Add Adaptive Cards (Optional)
For richer formatting, use adaptive cards:
```json
{
  "type": "AdaptiveCard",
  "body": [
    {
      "type": "TextBlock",
      "text": "✅ Manufacturing Data Generated",
      "size": "Large",
      "weight": "Bolder"
    },
    {
      "type": "FactSet",
      "facts": [
        {"title": "OOS Cases", "value": "{{oos_cases}}"},
        {"title": "Quality Score", "value": "{{quality_score}}%"}
      ]
    }
  ]
}
```

## Best Practices

1. **Use Conditional Logic**: Show different messages based on results
2. **Highlight Key Metrics**: Priority scores, OOS counts, quality scores
3. **Provide Next Steps**: Guide users on what to do next
4. **Use Visual Indicators**: ✅ ❌ 🔴 🟡 🟢 for quick status recognition
5. **Keep It Concise**: Show summary first, details on request
