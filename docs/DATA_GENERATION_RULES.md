# CI Agent Data Generation Rules & Standards

## 📋 **Document Overview**
**Purpose**: Define standardized rules, naming conventions, and quality standards for CI Agent data generation  
**Version**: 1.0  
**Date**: August 14, 2025  
**Scope**: All CI Agent data generation processes (Azure, local, and hybrid)

---

## 🎯 **Core Data Generation Principles**

### **1. Unique Identification Principle**
- ✅ **MANDATORY**: Every file and folder MUST have unique timestamped identifiers
- ✅ **NO DUPLICATES**: Zero tolerance for duplicate file names
- ✅ **TRACEABILITY**: Full audit trail from generation to storage

### **2. Consistency Principle**
- ✅ **STANDARDIZED FORMATS**: All data follows pharmaceutical industry standards
- ✅ **REPEATABLE RESULTS**: Same inputs produce consistent outputs
- ✅ **QUALITY METRICS**: All data meets 95%+ quality standards

### **3. Compliance Principle**
- ✅ **GMP COMPLIANT**: Follows 21 CFR Part 211 requirements
- ✅ **ICH Q10**: Meets International Council for Harmonisation standards
- ✅ **AUDIT READY**: Complete documentation and validation

---

## 📁 **Folder Structure Rules**

### **Primary Structure (MANDATORY)**
```
Data Exports/
  └── YYYY-MM-DD HHmm/          # Timestamp folder (e.g., 2025-08-14 1033)
      ├── ERP-products-YYYYMMDD_HHMM/
      ├── MES-ebr-YYYYMMDD_HHMM/
      ├── LIMS-samples-YYYYMMDD_HHMM/
      └── quality-YYYYMMDD_HHMM/
```

### **Naming Convention Rules**
1. **Main Folder**: `YYYY-MM-DD HHmm` (space separator)
2. **System Folders**: `[SYSTEM]-YYYYMMDD_HHMM` (underscore separator)
3. **Timestamp Format**: `YYYYMMDD_HHMM` (20250814_1033)
4. **Case Sensitivity**: All lowercase except timestamps

### **Examples of Correct Naming**
```
✅ CORRECT:
Data Exports/2025-08-14 1033/
├── ERP-products-20250814_1033/
├── MES-ebr-20250814_1033/
├── LIMS-samples-20250814_1033/
└── quality-20250814_1033/

❌ INCORRECT:
Data Exports/2025-08-14 1033/
├── ERP-products/
├── MES-ebr/
├── LIMS-samples/
└── quality/
```

---

## 📄 **File Naming Rules**

### **Standard File Naming Convention**
**Format**: `[filename]-YYYYMMDD_HHMM.[extension]`

### **System-Specific File Rules**

#### **ERP Products Files**
```
✅ MANDATORY FILES:
- products-YYYYMMDD_HHMM.csv
- materials-YYYYMMDD_HHMM.csv
- bill-of-materials-YYYYMMDD_HHMM.csv
- production-orders-YYYYMMDD_HHMM.csv
- metadata-YYYYMMDD_HHMM.json
```

#### **MES Electronic Batch Records**
```
✅ MANDATORY FILES:
- MES-electronic-batch-records-YYYYMMDD_HHMM.csv
- MES-batch-execution-log-YYYYMMDD_HHMM.csv
```

#### **LIMS Samples & Testing**
```
✅ MANDATORY FILES:
- LIMS-samples-YYYYMMDD_HHMM.csv
- LIMS-test-results-YYYYMMDD_HHMM.csv
- LIMS_Samples.csv (legacy compatibility)
```

#### **Quality Control & Validation**
```
✅ MANDATORY FILES:
- OOS-lims-rows-YYYYMMDD_HHMM.csv
- validate_foreign_keys-YYYYMMDD_HHMM.txt
- validate_uniqueness-YYYYMMDD_HHMM.txt
- validate_time_consistency-YYYYMMDD_HHMM.txt
- analyze_mes_endtime-YYYYMMDD_HHMM.txt
```

---

## 📊 **Data Content Standards**

### **Volume Requirements**

#### **ERP Data Standards**
- **Products**: 200 records per generation
- **Materials**: 100 records per generation
- **Bill of Materials**: 100 records per generation
- **Production Orders**: 200 records per generation

#### **MES Data Standards**
- **Batch Records**: 200 records per generation
- **Execution Logs**: 200 records per generation
- **Time Range**: 30-day lookback period
- **Equipment Coverage**: All production lines

#### **LIMS Data Standards**
- **Samples**: 200 records per generation
- **Test Results**: 600 records per generation (3 tests per sample)
- **Test Types**: Minimum 10 different test types
- **OOS Detection**: Target 5-15% OOS rate for realistic testing

### **Quality Metrics (MANDATORY)**
```json
{
  "quality_score": "≥ 96%",
  "oos_detection_rate": "5-15%",
  "data_completeness": "100%",
  "foreign_key_integrity": "100%",
  "timestamp_consistency": "100%",
  "duplicate_prevention": "100%"
}
```

---

## ⚙️ **Technical Implementation Rules**

### **Timestamp Generation Rules**
1. **Source**: Server-side timestamp at generation start
2. **Format**: `YYYYMMDD_HHMM` (20250814_1033)
3. **Consistency**: Same timestamp used across ALL files in one generation
4. **Timezone**: UTC for consistency across deployments

### **File Generation Sequence**
```
1. Generate timestamp suffix
2. Create timestamped directories
3. Generate ERP data → Save with timestamp
4. Generate MES data → Save with timestamp
5. Generate LIMS data → Save with timestamp
6. Run quality validation → Save reports with timestamp
7. Upload to SharePoint with timestamped structure
8. Log generation completion
```

### **Cross-System Dependencies & Temporal Rules**

#### **System Generation Order (MANDATORY)**
```
1. ERP (Enterprise Resource Planning) - FIRST
   ├── products-YYYYMMDD_HHMM.csv
   ├── materials-YYYYMMDD_HHMM.csv
   ├── bill-of-materials-YYYYMMDD_HHMM.csv
   ├── production-orders-YYYYMMDD_HHMM.csv
   └── metadata-YYYYMMDD_HHMM.json

2. MES (Manufacturing Execution System) - SECOND
   ├── Requires: products-YYYYMMDD_HHMM.csv
   ├── Requires: production-orders-YYYYMMDD_HHMM.csv
   ├── Generates: MES-electronic-batch-records-YYYYMMDD_HHMM.csv
   └── Generates: MES-batch-execution-log-YYYYMMDD_HHMM.csv

3. LIMS (Laboratory Information Management) - THIRD
   ├── Requires: MES-electronic-batch-records-YYYYMMDD_HHMM.csv
   ├── Generates: LIMS-samples-YYYYMMDD_HHMM.csv
   └── Generates: LIMS-test-results-YYYYMMDD_HHMM.csv

4. Quality Validation - FINAL
   ├── Requires: All ERP files
   ├── Requires: All MES files
   ├── Requires: All LIMS files
   └── Generates: All quality validation reports
```

#### **Temporal Relationship Rules**

**🕐 ERP → MES Timing Rules**
```
Manufacturing Timeline Logic:
├── Production Order Created (ERP): Day 0, Hour 0
├── Production Start (MES): Day 0, Hour 8 (next business day)
├── Batch Execution (MES): Day 0-2, Hours 8-17 (business hours)
└── Batch Completion (MES): Day 2, Hour 16 (48-hour max cycle)

Time Validation Rules:
✅ MES Start_Time MUST be ≥ ERP Order_Date + 8 hours
✅ MES End_Time MUST be ≥ MES Start_Time + 2 hours (minimum batch time)
✅ MES End_Time MUST be ≤ MES Start_Time + 48 hours (maximum batch time)
```

**🕑 MES → LIMS Timing Rules**
```
Sample Collection Timeline:
├── Batch Completion (MES): Day 2, Hour 16
├── Sample Collection (LIMS): Day 2, Hour 17 (within 1 hour)
├── Sample Testing (LIMS): Day 3, Hours 8-17 (next business day)
└── Results Available (LIMS): Day 3, Hour 17 (same day completion)

Time Validation Rules:
✅ LIMS Sample_Date MUST be ≥ MES End_Time
✅ LIMS Sample_Date MUST be ≤ MES End_Time + 2 hours (collection window)
✅ LIMS Test_DateTime MUST be ≥ Sample_Date + 4 hours (minimum processing)
✅ LIMS Test_DateTime MUST be ≤ Sample_Date + 24 hours (maximum turnaround)
```

**🕒 Business Hours & Calendar Rules**
```
Operating Schedule:
├── Business Days: Monday - Friday
├── Business Hours: 08:00 - 17:00 (9-hour shifts)
├── Batch Operations: 24/7 (continuous manufacturing)
├── Laboratory Hours: 08:00 - 17:00 (business hours only)

Holiday & Weekend Logic:
✅ Production continues on weekends (MES 24/7)
✅ Sample testing delays to next business day if collected on weekend
✅ Quality results may be delayed by holidays (adjust LIMS timing)
✅ ERP orders can be created 24/7 but processed on business days
```

#### **Time Consistency Validation Rules**

**📅 Date Field Validation (MANDATORY)**
```json
{
  "erp_validation": {
    "Order_Date": "YYYY-MM-DD HH:MM:SS format",
    "Required_Date": "≥ Order_Date + 24 hours",
    "Priority": "High orders can be ≥ Order_Date + 8 hours"
  },
  "mes_validation": {
    "Start_Time": "≥ ERP Order_Date + 8 hours",
    "End_Time": "≥ Start_Time + 2 hours, ≤ Start_Time + 48 hours",
    "Status_Updates": "Chronological order required"
  },
  "lims_validation": {
    "Sample_Date": "≥ MES End_Time, ≤ MES End_Time + 2 hours",
    "Test_DateTime": "≥ Sample_Date + 4 hours, ≤ Sample_Date + 24 hours",
    "Result_DateTime": "≥ Test_DateTime + 1 hour"
  }
}
```

**⏰ Example Timeline Validation**
```
EXAMPLE VALID SEQUENCE:
├── ERP Order Created: 2025-08-14 09:00:00
├── MES Batch Started: 2025-08-14 17:00:00 ✅ (+8 hours)
├── MES Batch Ended:   2025-08-15 15:30:00 ✅ (+22.5 hours total)
├── LIMS Sample Taken: 2025-08-15 16:15:00 ✅ (+45 minutes)
├── LIMS Test Started: 2025-08-16 08:30:00 ✅ (+16.25 hours, next business day)
└── LIMS Test Result:  2025-08-16 14:45:00 ✅ (+6.25 hours)

EXAMPLE INVALID SEQUENCE:
├── ERP Order Created: 2025-08-14 09:00:00
├── MES Batch Started: 2025-08-14 10:00:00 ❌ (Only +1 hour, minimum is +8)
├── MES Batch Ended:   2025-08-14 10:30:00 ❌ (Only 30 minutes, minimum is 2 hours)
├── LIMS Sample Taken: 2025-08-14 08:00:00 ❌ (Before batch ended)
└── LIMS Test Result:  2025-08-14 08:30:00 ❌ (Before sample taken)
```

**🔄 Lookback Period Rules**
```
Data Generation Timeframe:
├── ERP Orders: 30-day lookback period
├── MES Batches: Based on ERP orders (automatic calculation)
├── LIMS Samples: Based on MES batches (automatic calculation)
└── Quality Analysis: Covers all generated data

Time Distribution:
├── 70% of orders: Last 7 days (recent activity)
├── 20% of orders: 8-21 days ago (ongoing batches)
├── 10% of orders: 22-30 days ago (historical reference)
```

**🎯 Quality Time Consistency Checks**
```
MANDATORY VALIDATION CHECKS:
✅ validate_time_consistency-YYYYMMDD_HHMM.txt must verify:
   ├── All ERP orders have valid future Required_Date
   ├── All MES Start_Time ≥ corresponding ERP Order_Date + 8 hours
   ├── All MES End_Time ≥ corresponding Start_Time + 2 hours
   ├── All LIMS Sample_Date ≥ corresponding MES End_Time
   ├── All LIMS Test_DateTime ≥ corresponding Sample_Date + 4 hours
   ├── No future dates beyond generation timestamp
   └── Business hours compliance for LIMS operations

FAILURE CONDITIONS:
❌ Any time relationship violation = QUALITY GATE FAILURE
❌ Future dates beyond generation time = CRITICAL ERROR
❌ Weekend LIMS operations = WARNING (adjust to next business day)
```

---

## 🔐 **Security & Compliance Rules**

### **Access Control Requirements**
- ✅ **API Authentication**: All generation requires valid API key
- ✅ **Audit Logging**: Every generation logged with user/system ID
- ✅ **Data Integrity**: Checksums and validation for all files
- ✅ **Secure Transfer**: HTTPS only for all data transmission

### **Data Privacy Standards**
- ✅ **No PII**: No personally identifiable information in generated data
- ✅ **Anonymized IDs**: All sample/batch IDs are synthetic
- ✅ **Compliance Metadata**: Full regulatory compliance documentation

### **Retention Policy**
- **Azure Storage**: 90 days minimum retention
- **SharePoint**: Unlimited retention with versioning
- **Local Copies**: 30 days automatic cleanup
- **Audit Logs**: 7 years retention (regulatory requirement)

---

## ☁️ **SharePoint Integration Rules**

### **Upload Requirements**
- ✅ **Automatic Upload**: All generated files MUST upload to SharePoint
- ✅ **Success Validation**: 100% upload success rate required
- ✅ **Folder Structure**: Maintain exact timestamp hierarchy
- ✅ **Error Handling**: Retry mechanism for failed uploads

### **SharePoint Naming Conventions**
```
SharePoint Path Structure:
/sites/YOUR_SITE/Shared Documents/
  └── Data Exports/
      └── YYYY-MM-DD HHmm/
          ├── ERP-products-YYYYMMDD_HHMM/
          ├── MES-ebr-YYYYMMDD_HHMM/
          ├── LIMS-samples-YYYYMMDD_HHMM/
          └── quality-YYYYMMDD_HHMM/
```

### **Metadata Requirements**
```json
{
  "generation_timestamp": "2025-08-14T10:33:39.786891",
  "files_generated": 15,
  "upload_success_rate": "100.0%",
  "quality_score": 96,
  "oos_cases_detected": 211,
  "compliance_validated": true
}
```

---

## 🚨 **Error Handling & Validation Rules**

### **Pre-Generation Validation**
```
✅ BEFORE GENERATION:
1. Verify API authentication
2. Check system resources
3. Validate timestamp uniqueness
4. Confirm SharePoint connectivity
5. Initialize temporary directories
```

### **Post-Generation Validation**
```
✅ AFTER GENERATION:
1. Verify all 15 files created
2. Confirm timestamp consistency across all files
3. Validate data quality metrics (≥96%)
4. Check file sizes within expected ranges
5. Confirm SharePoint upload success (100%)
6. Run foreign key validation
7. Execute uniqueness checks
8. Verify time consistency
```

### **Error Recovery Procedures**
```
IF file generation fails:
  → Cleanup partial files
  → Log error details
  → Return descriptive error message
  → Maintain system state integrity

IF SharePoint upload fails:
  → Retry up to 3 times
  → Log upload attempt details
  → Fallback to local storage
  → Alert administrator

IF quality validation fails:
  → Generate error report with timestamp
  → Save diagnostic information
  → Continue with file generation
  → Flag for manual review
```

---

## 📈 **Performance Standards**

### **Generation Time Requirements**
- **Total Generation Time**: ≤ 60 seconds
- **ERP Data**: ≤ 10 seconds
- **MES Data**: ≤ 15 seconds
- **LIMS Data**: ≤ 20 seconds
- **Quality Validation**: ≤ 10 seconds
- **SharePoint Upload**: ≤ 15 seconds

### **Resource Usage Limits**
- **Memory**: ≤ 512MB during generation
- **CPU**: ≤ 80% utilization
- **Storage**: ≤ 100MB per generation
- **Network**: ≤ 50MB upload bandwidth

---

## 🔄 **Version Control & Change Management**

### **Data Schema Versioning**
```
Version Format: v[MAJOR].[MINOR].[PATCH]
- MAJOR: Breaking changes to data structure
- MINOR: New fields or enhancements
- PATCH: Bug fixes or minor adjustments

Current Version: v1.0.0
Next Version: v1.1.0 (planned enhancements)
```

### **Change Approval Process**
1. **Propose Change**: Document impact and rationale
2. **Technical Review**: Validate implementation approach
3. **Quality Assurance**: Test with sample data
4. **Stakeholder Approval**: Get business sign-off
5. **Implementation**: Deploy with version update
6. **Documentation**: Update all relevant documentation

---

## 📚 **Documentation Requirements**

### **Generation Reports**
Every data generation MUST produce:
```
✅ MANDATORY REPORTS:
- Generation Summary (JSON)
- Quality Metrics Report
- File Inventory List
- SharePoint Upload Log
- Error/Warning Log (if any)
- Compliance Validation Report
```

### **Audit Trail Requirements**
```json
{
  "generation_id": "gen_20250814_1033_uuid",
  "timestamp": "2025-08-14T10:33:39.786891Z",
  "user_context": "azure_ci_agent",
  "files_generated": ["list of all files"],
  "quality_metrics": {"score": 96, "oos_cases": 211},
  "sharepoint_status": "success",
  "compliance_check": "passed"
}
```

---

## 🎯 **Quality Gates**

### **Mandatory Quality Gates**
Before any data can be considered valid:

#### **Gate 1: Structure Validation**
- ✅ All required folders created with timestamp
- ✅ All required files present with timestamp
- ✅ Naming conventions 100% compliant

#### **Gate 2: Content Validation**
- ✅ Record counts meet minimum requirements
- ✅ Data types and formats correct
- ✅ Foreign key relationships intact
- ✅ No duplicate records within files

#### **Gate 3: Quality Validation**
- ✅ Overall quality score ≥ 96%
- ✅ OOS detection rate 5-15%
- ✅ **Time consistency validated** (ERP→MES→LIMS sequence)
- ✅ **Temporal relationships verified** (all timing rules followed)
- ✅ Data completeness 100%

#### **Gate 4: Integration Validation**
- ✅ SharePoint upload 100% successful
- ✅ All files accessible via URLs
- ✅ Metadata correctly populated
- ✅ Audit trail complete

---

## 🚀 **Continuous Improvement Rules**

### **Performance Monitoring**
- **Weekly Reviews**: Analyze generation metrics
- **Monthly Optimization**: Identify improvement opportunities
- **Quarterly Upgrades**: Implement enhancements
- **Annual Assessment**: Comprehensive system review

### **Feedback Integration**
- **User Feedback**: Collect and prioritize enhancement requests
- **System Metrics**: Monitor and optimize performance
- **Quality Trends**: Track and improve data quality over time
- **Technology Updates**: Stay current with best practices

---

## 📞 **Support & Escalation**

### **Issue Classification**
```
🔴 CRITICAL (P1): Generation completely fails
🟡 HIGH (P2): Quality gates fail or performance issues  
🟢 MEDIUM (P3): Minor data inconsistencies
🔵 LOW (P4): Enhancement requests or documentation
```

### **Escalation Contacts**
- **Technical Issues**: CI Agent Development Team
- **Quality Concerns**: QA/Validation Team  
- **Compliance Questions**: Regulatory Affairs
- **SharePoint Issues**: IT Infrastructure Team

---

## ✅ **Compliance Checklist**

Before any data generation deployment:

### **Technical Compliance**
- [ ] Timestamp uniqueness verified
- [ ] File naming conventions implemented
- [ ] Quality gates configured
- [ ] Error handling tested
- [ ] SharePoint integration validated

### **Regulatory Compliance**
- [ ] 21 CFR Part 211 requirements met
- [ ] ICH Q10 guidelines followed
- [ ] **Pharmaceutical timing requirements validated**
- [ ] **ERP→MES→LIMS temporal sequence compliance**
- [ ] Audit trail documentation complete
- [ ] Data integrity controls in place
- [ ] Change control procedures followed

### **Operational Compliance**
- [ ] User training completed
- [ ] Standard operating procedures updated
- [ ] Performance monitoring configured
- [ ] Backup and recovery tested
- [ ] Support procedures documented

---

---

## 📋 **Quick Reference: ERP→MES→LIMS Timing Rules**

### **⚡ Critical Timing Requirements**
```
🕐 ERP → MES:
   • MES Start ≥ ERP Order + 8 hours (minimum)
   • MES Duration: 2-48 hours (batch time range)

🕑 MES → LIMS:
   • Sample Collection ≤ MES End + 2 hours (collection window)
   • Sample Testing ≥ Sample Date + 4 hours (minimum processing)
   • Test Results ≤ Sample Date + 24 hours (maximum turnaround)

🕒 Business Rules:
   • ERP: 24/7 order creation
   • MES: 24/7 continuous manufacturing
   • LIMS: Business hours only (08:00-17:00, Mon-Fri)
```

### **✅ Validation Checklist**
- [ ] All timestamps follow YYYY-MM-DD HH:MM:SS format
- [ ] MES starts ≥ 8 hours after ERP order creation
- [ ] MES batch duration between 2-48 hours
- [ ] LIMS samples collected within 2 hours of batch completion
- [ ] LIMS testing completed within 24 hours of sampling
- [ ] No future dates beyond data generation timestamp
- [ ] Weekend LIMS operations adjusted to next business day

**Document Status**: ✅ **APPROVED FOR IMPLEMENTATION**  
**Effective Date**: August 14, 2025  
**Next Review**: November 14, 2025  
**Document Owner**: CI Agent Development Team  
**Approval Authority**: Quality Assurance & Regulatory Affairs
