"""
Enhanced Deviation Detection Engine for CI Agent
Automatically detects OOS cases and builds complete batch contexts for PDCA analysis.
"""

import pandas as pd
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DeviationDetector:
    """
    Enhanced deviation detection engine that scans LIMS data for OOS results
    and creates comprehensive CI projects with full batch context.
    """
    
    def __init__(self, data_folder_path: str):
        """
        Initialize detector with path to latest data export.
        
        Args:
            data_folder_path: Path to data export folder (e.g., "Data Exports/2025-08-25 1234/")
        """
        self.data_folder_path = data_folder_path
        self.erp_data = {}
        self.mes_data = {}
        self.lims_data = {}
        
        # Load all data on initialization
        self._load_all_data()
        
    def _load_all_data(self) -> None:
        """Load ERP, MES, and LIMS data from the specified folder."""
        try:
            logger.info(f"Loading data from: {self.data_folder_path}")
            
            # Load ERP data
            self.erp_data = self._load_erp_data()
            logger.info(f"Loaded ERP data: {len(self.erp_data.get('products', []))} products, "
                       f"{len(self.erp_data.get('production_orders', []))} orders")
            
            # Load MES data
            self.mes_data = self._load_mes_data()
            logger.info(f"Loaded MES data: {len(self.mes_data.get('electronic_batch_records', []))} batches, "
                       f"{len(self.mes_data.get('batch_execution_log', []))} log entries")
            
            # Load LIMS data
            self.lims_data = self._load_lims_data()
            logger.info(f"Loaded LIMS data: {len(self.lims_data.get('samples', []))} samples, "
                       f"{len(self.lims_data.get('test_results', []))} test results")
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def _load_erp_data(self) -> Dict:
        """Load ERP data files."""
        erp_data = {}
        
        # Find ERP folder (pattern: ERP-products-YYYYMMDD_HHMM)
        erp_folders = [f for f in os.listdir(self.data_folder_path) 
                      if f.startswith('ERP-products-') and os.path.isdir(os.path.join(self.data_folder_path, f))]
        
        if not erp_folders:
            raise FileNotFoundError("No ERP folder found in data export")
        
        erp_folder = os.path.join(self.data_folder_path, erp_folders[0], 'v01')
        
        # Load ERP files
        erp_files = {
            'products': 'ERP-products.csv',
            'materials': 'ERP-materials.csv',
            'bill_of_materials': 'ERP-bill-of-materials.csv',
            'production_orders': 'ERP-production-orders.csv'
        }
        
        for key, filename in erp_files.items():
            file_path = os.path.join(erp_folder, filename)
            if os.path.exists(file_path):
                erp_data[key] = pd.read_csv(file_path)
            else:
                logger.warning(f"ERP file not found: {filename}")
                erp_data[key] = pd.DataFrame()
        
        return erp_data
    
    def _load_mes_data(self) -> Dict:
        """Load MES data files."""
        mes_data = {}
        
        # Find MES folder (pattern: MES-ebr-YYYYMMDD_HHMM)
        mes_folders = [f for f in os.listdir(self.data_folder_path) 
                      if f.startswith('MES-ebr-') and os.path.isdir(os.path.join(self.data_folder_path, f))]
        
        if not mes_folders:
            raise FileNotFoundError("No MES folder found in data export")
        
        mes_folder = os.path.join(self.data_folder_path, mes_folders[0], 'run-001')
        
        # Load MES files
        mes_files = {
            'electronic_batch_records': 'MES-electronic-batch-records.csv',
            'batch_execution_log': 'MES-batch-execution-log.csv'
        }
        
        for key, filename in mes_files.items():
            file_path = os.path.join(mes_folder, filename)
            if os.path.exists(file_path):
                mes_data[key] = pd.read_csv(file_path)
            else:
                logger.warning(f"MES file not found: {filename}")
                mes_data[key] = pd.DataFrame()
        
        return mes_data
    
    def _load_lims_data(self) -> Dict:
        """Load LIMS data files."""
        lims_data = {}
        
        # Find LIMS folder (pattern: LIMS-samples-YYYYMMDD_HHMM)
        lims_folders = [f for f in os.listdir(self.data_folder_path) 
                       if f.startswith('LIMS-samples-') and os.path.isdir(os.path.join(self.data_folder_path, f))]
        
        if not lims_folders:
            raise FileNotFoundError("No LIMS folder found in data export")
        
        lims_folder = os.path.join(self.data_folder_path, lims_folders[0], 'batch-001')
        
        # Load LIMS files
        lims_files = {
            'samples': 'LIMS-samples.csv',
            'test_results': 'LIMS-test-results.csv'
        }
        
        for key, filename in lims_files.items():
            file_path = os.path.join(lims_folder, filename)
            if os.path.exists(file_path):
                lims_data[key] = pd.read_csv(file_path)
            else:
                logger.warning(f"LIMS file not found: {filename}")
                lims_data[key] = pd.DataFrame()
        
        return lims_data
    
    def scan_lims_oos(self) -> List[Dict]:
        """
        Scan LIMS data for OOS results and create CI triggers.
        
        Returns:
            List of OOS cases with basic deviation information
        """
        try:
            test_results = self.lims_data.get('test_results', pd.DataFrame())
            
            if test_results.empty:
                logger.warning("No LIMS test results found")
                return []
            
            # Find all OOS results
            oos_results = test_results[test_results['Status'] == 'OOS'].copy()
            
            if oos_results.empty:
                logger.info("No OOS results found in current data")
                return []
            
            logger.info(f"Found {len(oos_results)} OOS results")
            
            # Group by Sample_ID to create CI projects per batch
            oos_cases = []
            
            for sample_id in oos_results['Sample_ID'].unique():
                sample_oos = oos_results[oos_results['Sample_ID'] == sample_id]
                
                # Get batch ID from samples table
                sample_info = self.lims_data['samples'][
                    self.lims_data['samples']['Sample_ID'] == sample_id
                ]
                
                if sample_info.empty:
                    logger.warning(f"Sample info not found for Sample_ID: {sample_id}")
                    continue
                
                batch_id = sample_info.iloc[0]['Batch_ID']
                
                # Create OOS case summary
                oos_case = {
                    'sample_id': sample_id,
                    'batch_id': batch_id,
                    'oos_count': len(sample_oos),
                    'oos_tests': sample_oos[['Test_Name', 'Result_Value', 'Min_Spec', 'Max_Spec']].to_dict('records'),
                    'detection_timestamp': datetime.now().isoformat(),
                    'severity': self._assess_oos_severity(sample_oos)
                }
                
                oos_cases.append(oos_case)
            
            logger.info(f"Created {len(oos_cases)} OOS cases for CI investigation")
            return oos_cases
            
        except Exception as e:
            logger.error(f"Error scanning LIMS OOS: {str(e)}")
            return []
    
    def _assess_oos_severity(self, oos_results: pd.DataFrame) -> str:
        """
        Assess the severity of OOS results based on deviation magnitude.
        
        Args:
            oos_results: DataFrame of OOS test results for a sample
            
        Returns:
            Severity level: 'Critical', 'Major', 'Minor'
        """
        max_deviation = 0
        
        for _, result in oos_results.iterrows():
            try:
                result_value = float(result['Result_Value'])
                min_spec = float(result['Min_Spec']) if pd.notna(result['Min_Spec']) else None
                max_spec = float(result['Max_Spec']) if pd.notna(result['Max_Spec']) else None
                
                # Calculate percentage deviation from spec limits
                if result_value < min_spec and min_spec is not None:
                    deviation = abs((result_value - min_spec) / min_spec) * 100
                elif result_value > max_spec and max_spec is not None:
                    deviation = abs((result_value - max_spec) / max_spec) * 100
                else:
                    deviation = 0
                
                max_deviation = max(max_deviation, deviation)
                
            except (ValueError, TypeError):
                continue
        
        # Classify severity based on maximum deviation
        if max_deviation > 20:
            return 'Critical'
        elif max_deviation > 10:
            return 'Major'
        else:
            return 'Minor'
    
    def create_ci_project(self, oos_data: Dict) -> str:
        """
        Initialize new CI project from OOS detection.
        
        Args:
            oos_data: OOS case data from scan_lims_oos()
            
        Returns:
            CI project ID
        """
        try:
            # Generate CI project ID
            timestamp = datetime.now().strftime("%Y%m%d")
            ci_id = f"CI-{timestamp}-{oos_data['batch_id']}"
            
            # Get complete batch context
            batch_context = self.trace_batch_history(oos_data['batch_id'])
            
            if not batch_context:
                raise ValueError(f"Could not trace batch history for {oos_data['batch_id']}")
            
            # Create CI project structure
            ci_project = {
                'id': ci_id,
                'created_timestamp': datetime.now().isoformat(),
                'batch_id': oos_data['batch_id'],
                'sample_id': oos_data['sample_id'],
                'product_name': batch_context.get('product_name', 'Unknown'),
                'deviation_type': 'OOS',
                'deviation_details': {
                    'oos_tests': oos_data['oos_tests'],
                    'oos_count': oos_data['oos_count'],
                    'severity': oos_data['severity']
                },
                'pdca_status': 'Plan',
                'batch_context': batch_context,
                'plan_phase': {
                    'ai_hypothesis': None,
                    'confidence_level': None,
                    'investigation_steps': [],
                    'estimated_effort': None,
                    'human_review_status': 'Pending'
                },
                'prioritization': {
                    'safety_score': None,
                    'quality_score': None,
                    'supply_score': None,
                    'cost_score': None,
                    'total_priority': None,
                    'priority_rank': None,
                    'scoring_mode': None
                },
                'do_phase': {
                    'actions_taken': [],
                    'responsible_person': '',
                    'target_completion': '',
                    'status': 'Pending'
                },
                'check_phase': {
                    'results_summary': '',
                    'effectiveness': '',
                    'evidence': [],
                    'outcome': ''
                },
                'act_phase': {
                    'corrective_actions': [],
                    'preventive_actions': [],
                    'sop_updates': [],
                    'closure_notes': ''
                }
            }
            
            # Save CI project (in production, this would go to database)
            project_file = f"ci_system/ci_outputs/ci_project_{ci_id}.json"
            os.makedirs(os.path.dirname(project_file), exist_ok=True)
            
            with open(project_file, 'w') as f:
                json.dump(ci_project, f, indent=2)
            
            logger.info(f"Created CI project: {ci_id}")
            return ci_id
            
        except Exception as e:
            logger.error(f"Error creating CI project: {str(e)}")
            raise
    
    def trace_batch_history(self, batch_id: str) -> Dict:
        """
        Trace complete batch history across ERP, MES, and LIMS systems.
        
        Args:
            batch_id: Batch ID to trace (e.g., "FIN-0001-20250101")
            
        Returns:
            Complete batch context dictionary
        """
        try:
            batch_context = {
                'batch_id': batch_id,
                'erp_order': {},
                'mes_batch': {},
                'mes_alarms': [],
                'lims_sample': {},
                'lims_results': [],
                'timeline': []
            }
            
            # Find MES batch record
            mes_batches = self.mes_data.get('electronic_batch_records', pd.DataFrame())
            if not mes_batches.empty:
                batch_record = mes_batches[mes_batches['Batch_ID'] == batch_id]
                if not batch_record.empty:
                    batch_context['mes_batch'] = batch_record.iloc[0].to_dict()
                    batch_context['product_name'] = batch_record.iloc[0].get('Product_Name', 'Unknown')
                    
                    # Get production order ID
                    production_order_id = batch_record.iloc[0].get('Production_Order_ID')
                    
                    # Find related ERP production order
                    if production_order_id:
                        erp_orders = self.erp_data.get('production_orders', pd.DataFrame())
                        if not erp_orders.empty:
                            order_record = erp_orders[erp_orders['Production_Order_ID'] == production_order_id]
                            if not order_record.empty:
                                batch_context['erp_order'] = order_record.iloc[0].to_dict()
            
            # Find MES execution logs with alarms
            mes_logs = self.mes_data.get('batch_execution_log', pd.DataFrame())
            if not mes_logs.empty:
                batch_logs = mes_logs[mes_logs['Batch_ID'] == batch_id]
                
                # Extract alarms (non-null Alarm_Code entries)
                alarms = batch_logs[batch_logs['Alarm_Code'].notna()]
                if not alarms.empty:
                    batch_context['mes_alarms'] = alarms[
                        ['Step_Name', 'Alarm_Code', 'Operator_Comment', 'Timestamp']
                    ].to_dict('records')
                
                # Build timeline from all log entries
                if not batch_logs.empty:
                    timeline = batch_logs[['Step_Name', 'Status', 'Timestamp']].to_dict('records')
                    batch_context['timeline'] = sorted(timeline, key=lambda x: x['Timestamp'])
            
            # Find LIMS sample and results
            lims_samples = self.lims_data.get('samples', pd.DataFrame())
            if not lims_samples.empty:
                sample_record = lims_samples[lims_samples['Batch_ID'] == batch_id]
                if not sample_record.empty:
                    batch_context['lims_sample'] = sample_record.iloc[0].to_dict()
                    
                    # Get all test results for this sample
                    sample_id = sample_record.iloc[0]['Sample_ID']
                    lims_results = self.lims_data.get('test_results', pd.DataFrame())
                    if not lims_results.empty:
                        test_results = lims_results[lims_results['Sample_ID'] == sample_id]
                        if not test_results.empty:
                            batch_context['lims_results'] = test_results.to_dict('records')
            
            # Calculate derived metrics for prioritization
            batch_context.update(self._calculate_batch_metrics(batch_context))
            
            return batch_context
            
        except Exception as e:
            logger.error(f"Error tracing batch history for {batch_id}: {str(e)}")
            return {}
    
    def _calculate_batch_metrics(self, batch_context: Dict) -> Dict:
        """Calculate derived metrics for automated prioritization."""
        metrics = {
            'alarm_count': len(batch_context.get('mes_alarms', [])),
            'critical_alarms': [],
            'oos_count': 0,
            'max_oos_deviation': 0,
            'delay_hours': 0,
            'yield_loss_pct': 0
        }
        
        try:
            # Analyze alarms
            critical_alarm_codes = ['TEMP_HIGH', 'PRESS_CRITICAL', 'FLOW_STOP', 'TEMP_CRITICAL']
            alarms = batch_context.get('mes_alarms', [])
            metrics['critical_alarms'] = [
                alarm for alarm in alarms 
                if alarm.get('Alarm_Code') in critical_alarm_codes
            ]
            
            # Analyze LIMS results
            lims_results = batch_context.get('lims_results', [])
            oos_results = [r for r in lims_results if r.get('Status') == 'OOS']
            metrics['oos_count'] = len(oos_results)
            
            # Calculate maximum OOS deviation
            for result in oos_results:
                try:
                    result_value = float(result['Result_Value'])
                    min_spec = float(result['Min_Spec']) if pd.notna(result['Min_Spec']) else None
                    max_spec = float(result['Max_Spec']) if pd.notna(result['Max_Spec']) else None
                    
                    if min_spec is not None and result_value < min_spec:
                        deviation = abs((result_value - min_spec) / min_spec) * 100
                    elif max_spec is not None and result_value > max_spec:
                        deviation = abs((result_value - max_spec) / max_spec) * 100
                    else:
                        deviation = 0
                    
                    metrics['max_oos_deviation'] = max(metrics['max_oos_deviation'], deviation)
                    
                except (ValueError, TypeError):
                    continue
            
            # Calculate delays and yield loss from ERP/MES data
            mes_batch = batch_context.get('mes_batch', {})
            erp_order = batch_context.get('erp_order', {})
            
            if mes_batch.get('Expected_Duration_hr') and mes_batch.get('Actual_Start_DateTime') and mes_batch.get('Actual_End_DateTime'):
                try:
                    start_time = pd.to_datetime(mes_batch['Actual_Start_DateTime'])
                    end_time = pd.to_datetime(mes_batch['Actual_End_DateTime'])
                    actual_duration = (end_time - start_time).total_seconds() / 3600
                    expected_duration = float(mes_batch['Expected_Duration_hr'])
                    metrics['delay_hours'] = max(0, actual_duration - expected_duration)
                except:
                    pass
            
            if erp_order.get('Quantity_Planned') and erp_order.get('Quantity_Produced'):
                try:
                    planned = float(erp_order['Quantity_Planned'])
                    produced = float(erp_order['Quantity_Produced'])
                    if planned > 0:
                        metrics['yield_loss_pct'] = max(0, (planned - produced) / planned * 100)
                except:
                    pass
            
        except Exception as e:
            logger.warning(f"Error calculating batch metrics: {str(e)}")
        
        return metrics

    def get_ci_projects(self) -> List[Dict]:
        """
        Get all CI projects from storage.
        
        Returns:
            List of CI projects
        """
        try:
            ci_projects = []
            ci_outputs_dir = "ci_system/ci_outputs"
            
            if not os.path.exists(ci_outputs_dir):
                return []
            
            for filename in os.listdir(ci_outputs_dir):
                if filename.startswith('ci_project_') and filename.endswith('.json'):
                    filepath = os.path.join(ci_outputs_dir, filename)
                    try:
                        with open(filepath, 'r') as f:
                            project = json.load(f)
                            ci_projects.append(project)
                    except Exception as e:
                        logger.warning(f"Error loading CI project {filename}: {str(e)}")
            
            # Sort by priority (highest first) and creation date
            ci_projects.sort(key=lambda x: (
                -(x.get('prioritization', {}).get('total_priority') or 0),
                x.get('created_timestamp', '')
            ))
            
            return ci_projects
            
        except Exception as e:
            logger.error(f"Error getting CI projects: {str(e)}")
            return []

    def process_latest_data_export(self) -> Dict:
        """
        Process the latest data export and detect all OOS cases.
        
        Returns:
            Summary of processing results
        """
        try:
            logger.info("Starting automated OOS detection and CI project creation...")
            
            # Scan for OOS cases
            oos_cases = self.scan_lims_oos()
            
            results = {
                'timestamp': datetime.now().isoformat(),
                'data_source': self.data_folder_path,
                'oos_cases_found': len(oos_cases),
                'ci_projects_created': 0,
                'errors': []
            }
            
            # Create CI projects for each OOS case
            for oos_case in oos_cases:
                try:
                    ci_id = self.create_ci_project(oos_case)
                    results['ci_projects_created'] += 1
                    logger.info(f"Created CI project {ci_id} for batch {oos_case['batch_id']}")
                except Exception as e:
                    error_msg = f"Failed to create CI project for batch {oos_case['batch_id']}: {str(e)}"
                    logger.error(error_msg)
                    results['errors'].append(error_msg)
            
            logger.info(f"Processing complete: {results['ci_projects_created']} CI projects created from {results['oos_cases_found']} OOS cases")
            return results
            
        except Exception as e:
            logger.error(f"Error processing data export: {str(e)}")
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'oos_cases_found': 0,
                'ci_projects_created': 0
            }
