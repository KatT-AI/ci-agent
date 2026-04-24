"""
SharePoint Data Loader for CI Agent
Handles loading and correlation of ERP, MES, and LIMS data from timestamped SharePoint exports.
"""

import os
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging
import glob

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SharePointDataLoader:
    """
    Data loader for SharePoint exports with timestamped folder structure.
    Handles the specific naming convention: Data Exports/YYYY-MM-DD HHMM/
    """
    
    def __init__(self, base_path: str = "ci_system/Data Exports"):
        """
        Initialize loader with base SharePoint export path.
        
        Args:
            base_path: Base path to SharePoint data exports
        """
        self.base_path = base_path
        
    def get_latest_export_folder(self) -> Optional[str]:
        """
        Find the most recent data export folder.
        
        Returns:
            Path to latest export folder or None if not found
        """
        try:
            if not os.path.exists(self.base_path):
                logger.error(f"Base path does not exist: {self.base_path}")
                return None
            
            # Find all timestamped folders (pattern: YYYY-MM-DD HHMM)
            export_folders = []
            for item in os.listdir(self.base_path):
                item_path = os.path.join(self.base_path, item)
                if os.path.isdir(item_path) and self._is_valid_timestamp_folder(item):
                    export_folders.append(item)
            
            if not export_folders:
                logger.warning("No timestamped export folders found")
                return None
            
            # Sort by timestamp (newest first)
            export_folders.sort(reverse=True)
            latest_folder = os.path.join(self.base_path, export_folders[0])
            
            logger.info(f"Found latest export folder: {export_folders[0]}")
            return latest_folder
            
        except Exception as e:
            logger.error(f"Error finding latest export folder: {str(e)}")
            return None
    
    def _is_valid_timestamp_folder(self, folder_name: str) -> bool:
        """
        Check if folder name matches the expected timestamp pattern.
        
        Args:
            folder_name: Folder name to validate
            
        Returns:
            True if valid timestamp folder
        """
        try:
            # Expected pattern: YYYY-MM-DD HHMM
            if len(folder_name) == 16 and folder_name[10] == ' ':
                date_part = folder_name[:10]  # YYYY-MM-DD
                time_part = folder_name[11:]  # HHMM
                
                # Validate date part
                datetime.strptime(date_part, '%Y-%m-%d')
                
                # Validate time part (4 digits)
                if len(time_part) == 4 and time_part.isdigit():
                    return True
            
            return False
            
        except ValueError:
            return False
    
    def load_latest_data(self) -> Dict:
        """
        Load the most recent data export from SharePoint.
        
        Returns:
            Dictionary containing all loaded data
        """
        latest_folder = self.get_latest_export_folder()
        
        if not latest_folder:
            raise FileNotFoundError("No valid data export folder found")
        
        return self.load_data_from_folder(latest_folder)
    
    def load_data_from_folder(self, folder_path: str) -> Dict:
        """
        Load data from a specific export folder.
        
        Args:
            folder_path: Path to the export folder
            
        Returns:
            Dictionary containing ERP, MES, and LIMS data
        """
        try:
            logger.info(f"Loading data from folder: {folder_path}")
            
            data = {
                'export_timestamp': os.path.basename(folder_path),
                'erp': self._load_erp_files(folder_path),
                'mes': self._load_mes_files(folder_path),
                'lims': self._load_lims_files(folder_path)
            }
            
            self._log_data_summary(data)
            return data
            
        except Exception as e:
            logger.error(f"Error loading data from folder {folder_path}: {str(e)}")
            raise
    
    def _load_erp_files(self, folder_path: str) -> Dict:
        """Load ERP files from export folder."""
        erp_data = {}
        
        try:
            # Find ERP subfolder (pattern: ERP-products-YYYYMMDD_HHMM)
            erp_pattern = os.path.join(folder_path, "ERP-products-*")
            erp_folders = glob.glob(erp_pattern)
            
            if not erp_folders:
                logger.warning("No ERP folder found")
                return erp_data
            
            erp_folder = os.path.join(erp_folders[0], "v01")
            
            if not os.path.exists(erp_folder):
                logger.warning(f"ERP v01 folder not found: {erp_folder}")
                return erp_data
            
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
                    logger.debug(f"Loaded {key}: {len(erp_data[key])} rows")
                else:
                    logger.warning(f"ERP file not found: {filename}")
                    erp_data[key] = pd.DataFrame()
            
        except Exception as e:
            logger.error(f"Error loading ERP files: {str(e)}")
        
        return erp_data
    
    def _load_mes_files(self, folder_path: str) -> Dict:
        """Load MES files from export folder."""
        mes_data = {}
        
        try:
            # Find MES subfolder (pattern: MES-ebr-YYYYMMDD_HHMM)
            mes_pattern = os.path.join(folder_path, "MES-ebr-*")
            mes_folders = glob.glob(mes_pattern)
            
            if not mes_folders:
                logger.warning("No MES folder found")
                return mes_data
            
            mes_folder = os.path.join(mes_folders[0], "run-001")
            
            if not os.path.exists(mes_folder):
                logger.warning(f"MES run-001 folder not found: {mes_folder}")
                return mes_data
            
            # Load MES files
            mes_files = {
                'electronic_batch_records': 'MES-electronic-batch-records.csv',
                'batch_execution_log': 'MES-batch-execution-log.csv'
            }
            
            for key, filename in mes_files.items():
                file_path = os.path.join(mes_folder, filename)
                if os.path.exists(file_path):
                    mes_data[key] = pd.read_csv(file_path)
                    logger.debug(f"Loaded {key}: {len(mes_data[key])} rows")
                else:
                    logger.warning(f"MES file not found: {filename}")
                    mes_data[key] = pd.DataFrame()
            
        except Exception as e:
            logger.error(f"Error loading MES files: {str(e)}")
        
        return mes_data
    
    def _load_lims_files(self, folder_path: str) -> Dict:
        """Load LIMS files from export folder."""
        lims_data = {}
        
        try:
            # Find LIMS subfolder (pattern: LIMS-samples-YYYYMMDD_HHMM)
            lims_pattern = os.path.join(folder_path, "LIMS-samples-*")
            lims_folders = glob.glob(lims_pattern)
            
            if not lims_folders:
                logger.warning("No LIMS folder found")
                return lims_data
            
            lims_folder = os.path.join(lims_folders[0], "batch-001")
            
            if not os.path.exists(lims_folder):
                logger.warning(f"LIMS batch-001 folder not found: {lims_folder}")
                return lims_data
            
            # Load LIMS files (check for both possible names)
            lims_files = {
                'samples': ['LIMS-samples.csv', 'LIMS_Samples.csv'],
                'test_results': ['LIMS-test-results.csv', 'LIMS_Test_Results.csv']
            }
            
            for key, possible_filenames in lims_files.items():
                loaded = False
                for filename in possible_filenames:
                    file_path = os.path.join(lims_folder, filename)
                    if os.path.exists(file_path):
                        lims_data[key] = pd.read_csv(file_path)
                        logger.debug(f"Loaded {key}: {len(lims_data[key])} rows from {filename}")
                        loaded = True
                        break
                
                if not loaded:
                    logger.warning(f"LIMS file not found: {possible_filenames}")
                    lims_data[key] = pd.DataFrame()
            
        except Exception as e:
            logger.error(f"Error loading LIMS files: {str(e)}")
        
        return lims_data
    
    def _log_data_summary(self, data: Dict) -> None:
        """Log summary of loaded data."""
        try:
            summary = f"Data loading summary for {data['export_timestamp']}:\n"
            
            # ERP summary
            erp = data.get('erp', {})
            summary += f"  ERP: {len(erp.get('products', []))} products, "
            summary += f"{len(erp.get('production_orders', []))} orders, "
            summary += f"{len(erp.get('materials', []))} materials\n"
            
            # MES summary
            mes = data.get('mes', {})
            summary += f"  MES: {len(mes.get('electronic_batch_records', []))} batches, "
            summary += f"{len(mes.get('batch_execution_log', []))} log entries\n"
            
            # LIMS summary
            lims = data.get('lims', {})
            summary += f"  LIMS: {len(lims.get('samples', []))} samples, "
            summary += f"{len(lims.get('test_results', []))} test results"
            
            logger.info(summary)
            
        except Exception as e:
            logger.warning(f"Error creating data summary: {str(e)}")
    
    def get_batch_context(self, batch_id: str, data: Optional[Dict] = None) -> Dict:
        """
        Get complete batch context by correlating ERP, MES, and LIMS data.
        
        Args:
            batch_id: Batch ID to trace (e.g., "FIN-0001-20250101")
            data: Optional pre-loaded data, if None will load latest
            
        Returns:
            Complete batch context dictionary
        """
        if data is None:
            data = self.load_latest_data()
        
        try:
            batch_context = {
                'batch_id': batch_id,
                'product_name': 'Unknown',
                'erp_order': {},
                'mes_batch': {},
                'lims_sample': {},
                'lims_results': [],
                'mes_alarms': [],
                'timeline': [],
                'metrics': {}
            }
            
            # Find MES batch record
            mes_batches = data['mes'].get('electronic_batch_records', pd.DataFrame())
            if not mes_batches.empty:
                batch_record = mes_batches[mes_batches['Batch_ID'] == batch_id]
                if not batch_record.empty:
                    batch_record_dict = batch_record.iloc[0].to_dict()
                    batch_context['mes_batch'] = batch_record_dict
                    batch_context['product_name'] = batch_record_dict.get('Product_Name', 'Unknown')
                    
                    # Find related ERP production order
                    production_order_id = batch_record_dict.get('Production_Order_ID')
                    if production_order_id:
                        erp_orders = data['erp'].get('production_orders', pd.DataFrame())
                        if not erp_orders.empty:
                            order_record = erp_orders[erp_orders['Production_Order_ID'] == production_order_id]
                            if not order_record.empty:
                                batch_context['erp_order'] = order_record.iloc[0].to_dict()
            
            # Find MES execution logs and alarms
            mes_logs = data['mes'].get('batch_execution_log', pd.DataFrame())
            if not mes_logs.empty:
                batch_logs = mes_logs[mes_logs['Batch_ID'] == batch_id]
                
                if not batch_logs.empty:
                    # Extract alarms (non-null Alarm_Code entries)
                    alarms = batch_logs[batch_logs['Alarm_Code'].notna()]
                    if not alarms.empty:
                        batch_context['mes_alarms'] = alarms[
                            ['Step_Name', 'Alarm_Code', 'Operator_Comment', 'Timestamp']
                        ].to_dict('records')
                    
                    # Build timeline
                    timeline = batch_logs[['Step_Name', 'Status', 'Timestamp']].to_dict('records')
                    batch_context['timeline'] = sorted(timeline, key=lambda x: x.get('Timestamp', ''))
            
            # Find LIMS sample and results
            lims_samples = data['lims'].get('samples', pd.DataFrame())
            if not lims_samples.empty:
                sample_record = lims_samples[lims_samples['Batch_ID'] == batch_id]
                if not sample_record.empty:
                    batch_context['lims_sample'] = sample_record.iloc[0].to_dict()
                    
                    # Get all test results for this sample
                    sample_id = sample_record.iloc[0]['Sample_ID']
                    lims_results = data['lims'].get('test_results', pd.DataFrame())
                    if not lims_results.empty:
                        test_results = lims_results[lims_results['Sample_ID'] == sample_id]
                        if not test_results.empty:
                            batch_context['lims_results'] = test_results.to_dict('records')
            
            # Calculate derived metrics
            batch_context['metrics'] = self._calculate_batch_metrics(batch_context)
            
            return batch_context
            
        except Exception as e:
            logger.error(f"Error getting batch context for {batch_id}: {str(e)}")
            return {'batch_id': batch_id, 'error': str(e)}
    
    def _calculate_batch_metrics(self, batch_context: Dict) -> Dict:
        """Calculate derived metrics for the batch."""
        metrics = {
            'alarm_count': 0,
            'critical_alarm_count': 0,
            'oos_count': 0,
            'max_oos_deviation_pct': 0,
            'delay_hours': 0,
            'yield_loss_pct': 0,
            'has_critical_alarms': False
        }
        
        try:
            # Alarm analysis
            alarms = batch_context.get('mes_alarms', [])
            metrics['alarm_count'] = len(alarms)
            
            critical_alarm_codes = ['TEMP_HIGH', 'PRESS_CRITICAL', 'FLOW_STOP', 'TEMP_CRITICAL']
            critical_alarms = [
                alarm for alarm in alarms 
                if alarm.get('Alarm_Code') in critical_alarm_codes
            ]
            metrics['critical_alarm_count'] = len(critical_alarms)
            metrics['has_critical_alarms'] = len(critical_alarms) > 0
            
            # LIMS OOS analysis
            lims_results = batch_context.get('lims_results', [])
            oos_results = [r for r in lims_results if r.get('Status') == 'OOS']
            metrics['oos_count'] = len(oos_results)
            
            # Calculate maximum OOS deviation
            for result in oos_results:
                try:
                    result_value = float(result['Result_Value'])
                    min_spec = float(result['Min_Spec']) if pd.notna(result['Min_Spec']) else None
                    max_spec = float(result['Max_Spec']) if pd.notna(result['Max_Spec']) else None
                    
                    deviation_pct = 0
                    if min_spec is not None and result_value < min_spec:
                        deviation_pct = abs((result_value - min_spec) / min_spec) * 100
                    elif max_spec is not None and result_value > max_spec:
                        deviation_pct = abs((result_value - max_spec) / max_spec) * 100
                    
                    metrics['max_oos_deviation_pct'] = max(metrics['max_oos_deviation_pct'], deviation_pct)
                    
                except (ValueError, TypeError):
                    continue
            
            # Timing and yield analysis
            mes_batch = batch_context.get('mes_batch', {})
            erp_order = batch_context.get('erp_order', {})
            
            # Calculate delay
            if (mes_batch.get('Expected_Duration_hr') and 
                mes_batch.get('Actual_Start_DateTime') and 
                mes_batch.get('Actual_End_DateTime')):
                try:
                    start_time = pd.to_datetime(mes_batch['Actual_Start_DateTime'])
                    end_time = pd.to_datetime(mes_batch['Actual_End_DateTime'])
                    actual_duration = (end_time - start_time).total_seconds() / 3600
                    expected_duration = float(mes_batch['Expected_Duration_hr'])
                    metrics['delay_hours'] = max(0, actual_duration - expected_duration)
                except Exception:
                    pass
            
            # Calculate yield loss
            if erp_order.get('Quantity_Planned') and erp_order.get('Quantity_Produced'):
                try:
                    planned = float(erp_order['Quantity_Planned'])
                    produced = float(erp_order['Quantity_Produced'])
                    if planned > 0:
                        metrics['yield_loss_pct'] = max(0, (planned - produced) / planned * 100)
                except Exception:
                    pass
            
        except Exception as e:
            logger.warning(f"Error calculating batch metrics: {str(e)}")
        
        return metrics
    
    def list_available_exports(self) -> List[Dict]:
        """
        List all available data exports with timestamps.
        
        Returns:
            List of export information dictionaries
        """
        exports = []
        
        try:
            if not os.path.exists(self.base_path):
                return exports
            
            for item in os.listdir(self.base_path):
                item_path = os.path.join(self.base_path, item)
                if os.path.isdir(item_path) and self._is_valid_timestamp_folder(item):
                    # Get folder stats
                    stat = os.stat(item_path)
                    
                    export_info = {
                        'timestamp': item,
                        'path': item_path,
                        'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        'size_mb': sum(
                            os.path.getsize(os.path.join(dirpath, filename))
                            for dirpath, dirnames, filenames in os.walk(item_path)
                            for filename in filenames
                        ) / (1024 * 1024)
                    }
                    
                    exports.append(export_info)
            
            # Sort by timestamp (newest first)
            exports.sort(key=lambda x: x['timestamp'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error listing exports: {str(e)}")
        
        return exports
