# Power Apps Check Phase HTML Template

## Simplified HTML for HtmlText Control

Power Apps HtmlText supports only basic HTML/CSS. No flexbox, no gradients, no modern CSS.

### Working Formula:

```
If(
    SelectedPhase = "Check" && !IsEditMode && !IsBlank(varReport),
    
    "<div style='font-family: Segoe UI, sans-serif; padding: 15px;'>
    
    <table width='100%' cellpadding='10' style='background: #107C10; color: white; border-radius: 8px;'>
        <tr>
            <td><h2 style='margin: 0;'>🧠 CHECK PHASE SUMMARY</h2>
            <p style='margin: 5px 0 0 0;'>CI ID: <b>" & varReport.ci_id & "</b> | Type: " & varReport.report_type & "</p></td>
        </tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='8' cellspacing='5'>
        <tr>
            <td width='33%' style='background: #f5f5f5; border-left: 4px solid #107C10;'>
                <small style='color: #666;'>TASKS COMPLETED</small><br/>
                <b style='font-size: 20px;'>" & Text(varReport.tasks_summary.total_completed) & " / " & Text(varReport.tasks_summary.total_tasks) & "</b>
            </td>
            <td width='33%' style='background: #f5f5f5; border-left: 4px solid #0078D4;'>
                <small style='color: #666;'>CRITERIA MET</small><br/>
                <b style='font-size: 20px;'>" & Text(varReport.criteria_met_percentage) & "%</b>
            </td>
            <td width='33%' style='background: #f5f5f5; border-left: 4px solid #D83B01;'>
                <small style='color: #666;'>CONFIDENCE</small><br/>
                <b style='font-size: 20px;'>" & Text(Round(varReport.confidence_score * 100, 0)) & "%</b>
            </td>
        </tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #FFF3E0; border: 1px solid #FF9800; border-radius: 8px;'>
        <tr><td>
            <h3 style='margin: 0 0 10px 0; color: #E65100;'>🔍 Root Cause Analysis</h3>
            <p style='margin: 0; color: #666;'><small>PRIMARY CAUSE:</small></p>
            <p style='margin: 5px 0 10px 0;'><b>" & varReport.root_cause_primary & "</b></p>
            <p style='margin: 0; color: #666;'><small>CONTRIBUTING FACTORS:</small></p>
            <p style='margin: 5px 0 0 0;'>" & varReport.root_cause_factors_text & "</p>
        </td></tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #E3F2FD; border: 1px solid #2196F3; border-radius: 8px;'>
        <tr><td>
            <h3 style='margin: 0 0 10px 0; color: #1565C0;'>🔧 Corrective Actions</h3>
            <p style='margin: 0;'>" & varReport.corrective_actions_text & "</p>
        </td></tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #E8F5E9; border: 1px solid #4CAF50; border-radius: 8px;'>
        <tr><td>
            <h3 style='margin: 0 0 10px 0; color: #2E7D32;'>🛡️ Preventive Actions</h3>
            <p style='margin: 0;'>" & varReport.preventive_actions_text & "</p>
        </td></tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #f5f5f5; border: 1px solid #ddd; border-radius: 8px;'>
        <tr><td>
            <h3 style='margin: 0 0 10px 0; color: #333;'>✅ Completed Tasks</h3>
            <p style='margin: 0;'>" & varReport.completed_tasks_text & "</p>
        </td></tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #E6F2FB; border: 1px solid #0078D4; border-radius: 8px;'>
        <tr><td>
            <h3 style='margin: 0 0 10px 0; color: #0078D4;'>💡 AI Recommendations</h3>
            <p style='margin: 0;'>" & varReport.recommendations_text & "</p>
        </td></tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #F3E5F5; border: 1px solid #9C27B0; border-radius: 8px;'>
        <tr><td>
            <h3 style='margin: 0 0 10px 0; color: #7B1FA2;'>📋 Compliance Status</h3>
            <p style='margin: 0;'><b>GMP:</b> " & varReport.compliance_status.gmp_compliance & "</p>
            <p style='margin: 5px 0;'><b>Documentation:</b> " & varReport.compliance_status.documentation_adequate & "</p>
            <p style='margin: 5px 0;'><b>Investigation:</b> " & varReport.compliance_status.investigation_complete & "</p>
            <p style='margin: 5px 0 0 0;'><b>Regulatory:</b> " & varReport.compliance_status.regulatory_requirements & "</p>
        </td></tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #DFF6DD; border-left: 4px solid #107C10; border-radius: 8px;'>
        <tr><td>
            <h3 style='margin: 0 0 10px 0; color: #107C10;'>🎯 Overall Assessment</h3>
            <p style='margin: 0; font-size: 16px;'><b>" & varReport.overall_status & "</b></p>
            <p style='margin: 5px 0 0 0; color: #666;'>Investigation Quality: " & varReport.investigation_quality & "</p>
        </td></tr>
    </table>
    
    <br/>
    
    <table width='100%' cellpadding='12' style='background: #FFF8E1; border: 2px solid #F57C00; border-radius: 8px; text-align: center;'>
        <tr><td>
            <p style='margin: 0; color: #F57C00;'><b>⚠️ AWAITING QA DECISION</b></p>
            <p style='margin: 5px 0 0 0; color: #666;'><small>Approve to proceed to Act phase or Return to Plan</small></p>
        </td></tr>
    </table>
    
    <p style='text-align: center; color: #999; margin-top: 15px;'><small>Report ID: " & varReport.report_id & " | Generated: " & varReport.report_timestamp & "</small></p>
    
    </div>",
    
    "<div style='padding: 40px; text-align: center; color: #666;'>⏳ Loading report...</div>"
)
```

## Key Changes from Original:

| ❌ Not Supported | ✅ Use Instead |
|-----------------|----------------|
| `display: flex` | `<table>` with `<tr><td>` |
| `gap: 15px` | `cellspacing` or `<br/>` |
| `linear-gradient()` | Solid `background` color |
| `flex: 1` | `width='33%'` on `<td>` |
| `white-space: pre-wrap` | Remove (not needed) |

## Bug Fix:

Original had error:
```
Text(varReport * 100)  ❌ Wrong
```

Should be:
```
Text(Round(varReport.confidence_score * 100, 0))  ✅ Correct
```
