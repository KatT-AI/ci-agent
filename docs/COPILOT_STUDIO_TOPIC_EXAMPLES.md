# Copilot Studio Topic Examples for CI Agent

## Main Topic: "CI Agent - Manufacturing Assistant"

### **Topic Trigger Phrases:**
- "Help with OOS investigation"
- "Analyze quality deviation"
- "Generate manufacturing data"
- "Start PDCA cycle"
- "Check data quality"
- "Create CI project"
- "Need root cause analysis"

### **Initial Response Node:**
```
Hello! I'm your CI Agent, specialized in pharmaceutical manufacturing quality and continuous improvement. I can help you with:

🔬 **Quality Deviations & OOS Analysis**
📊 **Data Generation & Validation** 
🔍 **Root Cause Analysis**
📋 **CI Project Management**
🎯 **PDCA Cycle Implementation**

To get started, I need to understand:
1. Your role (QA Analyst, Process Engineer, Production Manager, etc.)
2. Current issue or objective
3. Manufacturing process involved
4. Available data sources (ERP, MES, LIMS)

What brings you here today?
```

## **Example Conversation Flows**

### **Flow 1: OOS Investigation**
```
User: "We have an OOS result for tablet potency"

Bot: I'll help you investigate this OOS case systematically. Let me clarify:

**Current Situation Assessment:**
- Product/Batch: [User Input]
- Test Type: Tablet Potency 
- OOS Value: [User Input]
- Specification Range: [User Input]
- When detected: [User Input]

**PDCA Phase:** We're starting in PLAN phase for investigation.

Let me first analyze existing OOS cases and generate a comprehensive analysis.

[Trigger: Tool 3 - OOS Analyzer Action]
```

### **Flow 2: Data Generation Request**
```
User: "I need manufacturing data for process validation"

Bot: I'll generate comprehensive manufacturing data following GMP requirements.

**Data Requirements Clarification:**
- Process Type: [User Input - Tablet, Capsule, Liquid, etc.]
- Validation Phase: [User Input - IQ, OQ, PQ]
- Data Volume: [User Input - Days/Batches needed]
- Systems: ERP + MES + LIMS integration required

**Regulatory Context:** Following ICH Q10 guidelines for pharmaceutical quality systems.

Generating complete dataset now...

[Trigger: Tool 1 - Data Generator Action]

**Data Generated Successfully!**
✅ ERP Data: Products, Materials, BOMs, Production Orders
✅ MES Data: Batch Records, Execution Logs  
✅ LIMS Data: Samples, Test Results
✅ Quality Reports: Validation summaries

Data uploaded to SharePoint: [SharePoint URL from response]
```

### **Flow 3: Root Cause Analysis**
```
User: "Need root cause analysis for dissolution failure"

Bot: I'll provide AI-powered root cause analysis following systematic methodology.

**Problem Definition:**
- Failure Type: Dissolution below specification
- Product: [User Input]
- Batch(es): [User Input] 
- Specification: [User Input]
- Actual Result: [User Input]

**Analysis Approach:**
Using Ishikawa (fishbone) methodology focusing on:
- Material factors
- Method factors  
- Machine factors
- Manpower factors
- Environment factors
- Measurement factors

[Trigger: Tool 4 - LLM Root Cause Action]

**AI-Generated Hypotheses:**
[Display root cause suggestions from API response]

**Next Steps in PDCA:**
- DO: Implement testing of top 3 hypotheses
- CHECK: Validate findings with additional data
- ACT: Implement corrective actions

Would you like me to create a formal CI project for this investigation?
```

## **Advanced Integration Examples**

### **Multi-Tool Workflow: Complete OOS Investigation**
```
User: "Full OOS investigation workflow"

Bot: I'll execute a complete OOS investigation following regulatory requirements.

**Step 1: Data Validation**
[Trigger: Tool 2 - Quality Validator]
✅ Data integrity confirmed (Quality Score: X%)

**Step 2: OOS Analysis**  
[Trigger: Tool 3 - OOS Analyzer]
✅ Found X OOS cases, Priority scores assigned

**Step 3: Root Cause Analysis**
[Trigger: Tool 4 - LLM Root Cause]
✅ AI-generated hypotheses ranked by probability

**Step 4: CI Project Creation**
[Trigger: Tool 5 - CI Project Creator]  
✅ Project ID: [Project ID] created with PDCA structure

**Step 5: Compliance Logging**
[Trigger: Tool 7 - Audit Agent]
✅ All activities logged for FDA audit trail

**Investigation Package Complete:**
- Investigation Report: [SharePoint URL]
- Data Analysis: [SharePoint URL]  
- Project Plan: [SharePoint URL]
- Audit Trail: Logged in system

**Regulatory Compliance:** ✅ 21 CFR Part 211, ICH Q10
**Next Steps:** Review with QA Manager, implement CAPA plan
```

## **Topic Structure for Copilot Studio**

### **Main Topics:**
1. **"OOS Investigation Assistant"** - Handles quality deviations
2. **"Data Generation & Validation"** - Manufacturing data needs
3. **"Root Cause Analysis Helper"** - AI-powered analysis  
4. **"CI Project Manager"** - PDCA cycle management
5. **"Process Monitoring Dashboard"** - Real-time metrics

### **Entities to Define:**
- Manufacturing processes (Tablet, Capsule, Liquid, Injectable)
- User roles (QA Analyst, Process Engineer, Production Manager)
- Deviation types (OOS, OOT, Equipment failure, etc.)
- PDCA phases (Plan, Do, Check, Act)
- Regulatory frameworks (GMP, FDA, ICH, ISO)

### **Variables to Track:**
- Current investigation ID
- User role and department
- Product/batch information  
- Deviation severity level
- PDCA phase status
- Required approvals/reviews

## **Integration with Azure Tools**

Each Copilot Studio action calls your Azure endpoints:

```json
{
  "Tool 1": "POST https://ci-agent.com/generate-data",
  "Tool 2": "POST https://ci-agent.com/validate-quality", 
  "Tool 3": "POST https://ci-agent.com/analyze-oos",
  "Tool 4": "POST https://ci-agent.com/suggest-root-cause",
  "Tool 5": "POST https://ci-agent.com/create-ci-projects",
  "Tool 6": "POST https://ci-agent.com/send-notification",
  "Tool 7": "POST https://ci-agent.com/log-audit",
  "Tool 8": "POST https://ci-agent.com/handle-error",
  "Tool 9": "GET https://ci-agent.com/dashboard-metrics"
}
```

## **Professional Responses Examples**

### **Regulatory Compliance Responses:**
```
"Based on FDA 21 CFR Part 211.192, this OOS result requires immediate investigation. I've initiated the systematic approach following ICH Q10 guidelines..."

"Per ALCOA+ data integrity principles, I've validated all source data before analysis..."

"This investigation follows the risk-based approach outlined in ICH Q9 Quality Risk Management..."
```

### **Technical Analysis Format:**
```
**ANALYSIS SUMMARY**
- Deviation Type: [X]
- Risk Level: [High/Medium/Low] 
- Regulatory Impact: [X]
- Immediate Actions: [X]
- Investigation Timeline: [X]

**TECHNICAL FINDINGS**
[Structured data analysis]

**RECOMMENDATIONS**
1. Immediate: [Actions within 24 hours]
2. Short-term: [Actions within 1 week]  
3. Long-term: [CAPA implementation]

**COMPLIANCE STATUS**
✅ GMP Requirements Met
✅ Audit Trail Complete
✅ Documentation Generated
```

This structure creates a professional, comprehensive CI Agent that pharmaceutical teams can trust for critical quality work!
