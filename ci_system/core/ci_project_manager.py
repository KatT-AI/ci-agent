"""
CI Project Manager - Enhanced Deviation Trigger System
Week 1, Task 1: Core CI Engine Development

This module handles:
1. OOS case selection and validation
2. CI project creation with all related data
3. PDCA cycle state management
4. Foundation for AI analysis
"""

import json
import pandas as pd
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import uuid


class CIProjectManager:
    def __init__(self, data_export_path: str = None):
        """
        Initialize CI Project Manager

        Args:
            data_export_path: Path to the latest data export folder
        """
        self.data_export_path = (data_export_path or
                                 self._find_latest_data_export())
        self.ci_projects = {}  # In-memory storage for CI projects
        self.projects_file = "ci_system/ci_outputs/ci_projects.json"
        self._load_existing_projects()

    def _find_latest_data_export(self) -> str:
        """Find the latest data export folder"""
        output_dir = "output"
        if not os.path.exists(output_dir):
            raise FileNotFoundError(f"Output directory {output_dir} not found")

        data_exports = [d for d in os.listdir(
            output_dir) if d.startswith("data_exports_")]
        if not data_exports:
            raise FileNotFoundError("No data export folders found")

        latest_export = sorted(data_exports)[-1]
        return os.path.join(output_dir, latest_export)

    def _load_existing_projects(self):
        """Load existing CI projects from JSON file"""
        if os.path.exists(self.projects_file):
            try:
                with open(self.projects_file, 'r') as f:
                    self.ci_projects = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load existing projects: {e}")
                self.ci_projects = {}

    def _save_projects(self):
        """Save CI projects to JSON file"""
        os.makedirs(os.path.dirname(self.projects_file), exist_ok=True)
        with open(self.projects_file, 'w') as f:
            json.dump(self.ci_projects, f, indent=2, default=str)

    def load_manufacturing_data(self) -> Dict[str, pd.DataFrame]:
        """
        Load all manufacturing data from the latest export

        Returns:
            Dictionary containing ERP, MES, and LIMS DataFrames
        """
        print(f"Loading data from: {self.data_export_path}")

        data = {}

        # Load ERP data
        erp_path = os.path.join(self.data_export_path, "ERP_Products_*")
        erp_folders = [
            d for d in os.listdir(
                self.data_export_path) if d.startswith("ERP_Products_")]
        if erp_folders:
            erp_folder = os.path.join(self.data_export_path, erp_folders[0])
            data['products'] = pd.read_csv(
                os.path.join(erp_folder, "products_export.csv"))
            data['materials'] = pd.read_csv(
                os.path.join(erp_folder, "materials.csv"))
            data['bill_of_materials'] = pd.read_csv(
                os.path.join(erp_folder, "bill_of_materials_export.csv"))
            data['production_orders'] = pd.read_csv(
                os.path.join(erp_folder, "production_orders_export.csv"))

        # Load MES data
        mes_path = os.path.join(self.data_export_path, "MES_EBR_*")
        mes_folders = [
            d for d in os.listdir(
                self.data_export_path) if d.startswith("MES_EBR_")]
        if mes_folders:
            mes_folder = os.path.join(self.data_export_path, mes_folders[0])
            data['mes_batch_records'] = pd.read_csv(os.path.join(
                mes_folder, "MES_Electronic_Batch_Records.csv"))
            data['mes_execution_log'] = pd.read_csv(
                os.path.join(mes_folder, "MES_Batch_Execution_Log.csv"))

        # Load LIMS data
        lims_folders = [
            d for d in os.listdir(
                self.data_export_path) if d.startswith("LIMS_Samples_")]
        if lims_folders:
            lims_folder = os.path.join(self.data_export_path, lims_folders[0])
            data['lims_samples'] = pd.read_csv(
                os.path.join(lims_folder, "LIMS_Samples.csv"))
            data['lims_test_results'] = pd.read_csv(
                os.path.join(lims_folder, "LIMS_Test_Results.csv"))

        return data

    def select_recommended_oos_case(
            self, data: Dict[str, pd.DataFrame]) -> Dict:
        """
        Select the recommended OOS case for prototype development

        Returns:
            Dictionary with selected OOS case details
        """
        lims_results = data['lims_test_results']
        lims_samples = data['lims_samples']

        # Find the recommended case: Sample S1023500 with Moisture Content OOS
        recommended_case = lims_results[
            (lims_results['Sample_ID'] == 'S1023500') &
            (lims_results['Test_Name'] == 'Moisture Content') &
            (lims_results['Status'] == 'OOS')
        ]

        if recommended_case.empty:
            # Fallback: find any Moisture Content OOS case
            recommended_case = lims_results[
                (lims_results['Test_Name'] == 'Moisture Content') &
                (lims_results['Status'] == 'OOS')
            ].iloc[0:1]

        if recommended_case.empty:
            raise ValueError("No suitable OOS case found for prototype")

        oos_case = recommended_case.iloc[0]

        # Get sample details
        sample_details = lims_samples[lims_samples['Sample_ID']
                                      == oos_case['Sample_ID']].iloc[0]
        batch_id = sample_details['Batch_ID']

        # Get Product_ID from MES data
        mes_batch_records = data['mes_batch_records']
        batch_record = (mes_batch_records[
            mes_batch_records['Batch_ID'] == batch_id])
        product_id = (batch_record['Product_ID'].iloc[0]
                      if not batch_record.empty else None)

        return {
            'sample_id': oos_case['Sample_ID'],
            'test_name': oos_case['Test_Name'],
            'test_value': oos_case['Result_Value'],
            'test_unit': oos_case['Unit'],
            'min_spec': oos_case['Min_Spec'],
            'max_spec': oos_case['Max_Spec'],
            'status': oos_case['Status'],
            'test_datetime': oos_case['Test_DateTime'],
            'batch_id': batch_id,
            'product_id': product_id
        }

    def consolidate_related_data(
            self, oos_case: Dict, data: Dict[str, pd.DataFrame]) -> Dict:
        """
        Consolidate all related data for the OOS case

        Args:
            oos_case: Selected OOS case details
            data: All manufacturing data

        Returns:
            Consolidated data dictionary
        """
        batch_id = oos_case['batch_id']
        product_id = oos_case['product_id']

        # Get MES batch execution data
        mes_batch_data = (data['mes_batch_records'][
            data['mes_batch_records']['Batch_ID'] == batch_id])

        mes_execution_data = (data['mes_execution_log'][
            data['mes_execution_log']['Batch_ID'] == batch_id])

        # Get ERP production order data
        production_order = (data['production_orders'][
            data['production_orders']['Product_ID'] == product_id])

        # Get all LIMS results for this sample
        sample_results = (data['lims_test_results'][
            data['lims_test_results']['Sample_ID'] == oos_case['sample_id']])

        # Get product details
        product_details = (data['products'][
            data['products']['Product_ID'] == product_id])

        return {
            'oos_case': oos_case,
            'mes_batch_data': mes_batch_data.to_dict('records') if not mes_batch_data.empty else [],
            'mes_execution_data': mes_execution_data.to_dict('records') if not mes_execution_data.empty else [],
            'production_order': production_order.to_dict('records') if not production_order.empty else [],
            'sample_results': sample_results.to_dict('records'),
            'product_details': product_details.to_dict('records') if not product_details.empty else []}

    def create_ci_project(self, consolidated_data: Dict) -> str:
        """
        Create a new CI project with the consolidated data

        Args:
            consolidated_data: All related data for the OOS case

        Returns:
            CI project ID
        """
        project_id = (
            f"CI_{datetime.now().strftime('%Y%m%d_%H%M%S')}_"
            f"{uuid.uuid4().hex[:8]}"
        )

        oos_case = consolidated_data['oos_case']

        # Create CI project structure
        ci_project = {
            'project_id': project_id,
            'created_at': datetime.now().isoformat(),
            'status': 'PLAN',  # PDCA cycle status
            'oos_case': oos_case,
            'consolidated_data': consolidated_data,
            'pdca_cycle': {
                'plan': {
                    'status': 'IN_PROGRESS',
                    'ai_analysis': None,  # To be filled by AI module
                    'root_cause_hypothesis': None,
                    'investigation_plan': None,
                    'created_at': datetime.now().isoformat()
                },
                'do': {
                    'status': 'PENDING',
                    'actions_taken': [],
                    'started_at': None,
                    'completed_at': None
                },
                'check': {
                    'status': 'PENDING',
                    'results_analysis': [],
                    'started_at': None,
                    'completed_at': None
                },
                'act': {
                    'status': 'PENDING',
                    'corrective_actions': [],
                    'preventive_measures': [],
                    'started_at': None,
                    'completed_at': None
                }
            },
            'priority_scores': {
                'safety': None,
                'quality': None,
                'supply': None,
                'cost': None,
                'overall_percentage': None
            },
            'equipment_id': None,  # To be extracted from MES data
            'operator_notes': [],
            'attachments': []
        }

        # Extract equipment ID from MES data
        if consolidated_data['mes_batch_data']:
            ci_project['equipment_id'] = consolidated_data['mes_batch_data'][0].get(
                'Equipment_ID')

        # Store the project
        self.ci_projects[project_id] = ci_project
        self._save_projects()

        return project_id

    def get_ci_project(self, project_id: str) -> Optional[Dict]:
        """Get a specific CI project by ID"""
        return self.ci_projects.get(project_id)

    def list_ci_projects(self) -> List[Dict]:
        """List all CI projects"""
        return [
            {
                'project_id': project['project_id'],
                'status': project['status'],
                'created_at': project['created_at'],
                'oos_case': project['oos_case'],
                'priority_scores': project['priority_scores']
            }
            for project in self.ci_projects.values()
        ]

    def update_ci_project(self, project_id: str, updates: Dict) -> bool:
        """
        Update a CI project

        Args:
            project_id: Project ID to update
            updates: Dictionary of updates to apply

        Returns:
            True if successful, False otherwise
        """
        if project_id not in self.ci_projects:
            return False

        # Update the project
        for key, value in updates.items():
            if key in self.ci_projects[project_id]:
                self.ci_projects[project_id][key] = value

        self._save_projects()
        return True


def main():
    """Main function to test the CI Project Manager"""
    print("🔧 CI Project Manager - Enhanced Deviation Trigger System")
    print("=" * 60)

    try:
        # Initialize project manager
        manager = CIProjectManager()

        # Load manufacturing data
        print("📊 Loading manufacturing data...")
        data = manager.load_manufacturing_data()
        print(f"✅ Loaded {len(data)} data sources")

        # Select recommended OOS case
        print("🎯 Selecting recommended OOS case...")
        oos_case = manager.select_recommended_oos_case(data)
        print(
            f"✅ Selected: {oos_case['sample_id']} - {oos_case['test_name']} OOS")
        print(f"   Value: {oos_case['test_value']} {oos_case['test_unit']}")
        print(f"   Spec: {oos_case['min_spec']} - {oos_case['max_spec']}")

        # Consolidate related data
        print("🔗 Consolidating related data...")
        consolidated_data = manager.consolidate_related_data(oos_case, data)
        print(f"✅ Consolidated data for batch {oos_case['batch_id']}")

        # Create CI project
        print("🚀 Creating CI project...")
        project_id = manager.create_ci_project(consolidated_data)
        print(f"✅ Created CI project: {project_id}")

        # Display project summary
        project = manager.get_ci_project(project_id)
        print(f"\n📋 Project Summary:")
        print(f"   ID: {project['project_id']}")
        print(f"   Status: {project['status']}")
        print(f"   Equipment: {project['equipment_id']}")
        print(f"   PDCA Phase: {project['pdca_cycle']['plan']['status']}")

        print(f"\n🎉 Week 1, Task 1 Complete!")
        print(f"   Ready for AI analysis in Task 2")

    except Exception as e:
        print(f"❌ Error: {e}")
        return False

    return True


if __name__ == "__main__":
    main()
