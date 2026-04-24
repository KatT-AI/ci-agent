"""
AI Analysis Engine - Root Cause Analysis & Hypothesis Generation
Week 1, Task 2: AI-Powered Root Cause Analysis

This module provides:
1. LLM integration for AI-powered analysis
2. Root cause hypothesis generation
3. Investigation plan creation
4. Data preparation for AI analysis
"""

import json
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime
import os


class AIAnalysisEngine:
    def __init__(self, use_mock_llm: bool = True):
        """
        Initialize AI Analysis Engine

        Args:
            use_mock_llm: If True, use mock responses for testing
        """
        self.use_mock_llm = use_mock_llm
        self.azure_openai_client = None

        if not use_mock_llm:
            self._initialize_azure_openai()

    def _initialize_azure_openai(self):
        """Initialize Azure OpenAI client"""
        try:
            from openai import AzureOpenAI
            from azure.identity import DefaultAzureCredential, get_bearer_token_provider

            # Azure OpenAI configuration
            endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
            api_key = os.getenv("AZURE_OPENAI_API_KEY")
            deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", 
                                       "gpt-5.2")

            if endpoint and api_key:
                self.azure_openai_client = AzureOpenAI(
                    azure_endpoint=endpoint,
                    api_key=api_key,
                    api_version="2024-02-15-preview"
                )
                print("✅ Azure OpenAI client initialized")
            else:
                print("⚠️  Azure OpenAI credentials not found, using mock LLM")
                self.use_mock_llm = True

        except ImportError:
            print("⚠️  Azure OpenAI packages not installed, using mock LLM")
            self.use_mock_llm = True

    def prepare_data_for_analysis(self, consolidated_data: Dict) -> str:
        """
        Prepare consolidated data for AI analysis

        Args:
            consolidated_data: All related data for the OOS case

        Returns:
            Formatted string for AI analysis
        """
        oos_case = consolidated_data['oos_case']

        # Format OOS case details
        oos_summary = f"""
OOS CASE DETAILS:
- Sample ID: {oos_case['sample_id']}
- Test: {oos_case['test_name']}
- Result: {oos_case['test_value']} {oos_case['test_unit']}
- Specification: {oos_case['min_spec']} - {oos_case['max_spec']}
- Status: {oos_case['status']}
- Test Date: {oos_case['test_datetime']}
- Batch ID: {oos_case['batch_id']}
- Product ID: {oos_case['product_id']}
"""

        # Format MES batch data
        mes_summary = "MES BATCH EXECUTION DATA:\n"
        if consolidated_data['mes_batch_data']:
            batch = consolidated_data['mes_batch_data'][0]
            mes_summary += f"""
- Product: {batch.get('Product_Name', 'N/A')}
- Equipment: {batch.get('Equipment_ID', 'N/A')}
- Line: {batch.get('Line_ID', 'N/A')}
- Status: {batch.get('Status', 'N/A')}
- Start Time: {batch.get('Start_Time', 'N/A')}
- End Time: {batch.get('End_Time', 'N/A')}
- Expected Duration: {batch.get('Expected_Duration_min', 'N/A')} minutes
"""

        # Format MES execution logs
        execution_summary = "MES EXECUTION LOGS:\n"
        if consolidated_data['mes_execution_data']:
            # Get failed steps
            failed_steps = [log for log in consolidated_data['mes_execution_data']
                           if log.get('Status') == 'Failure']

            execution_summary += (f"- Total Steps: "
                                f"{len(consolidated_data['mes_execution_data'])}\n")
            execution_summary += f"- Failed Steps: {len(failed_steps)}\n"

            if failed_steps:
                execution_summary += "- Failure Details:\n"
                for step in failed_steps[:3]:  # Show first 3 failures
                    step_id = step.get('MBR_Step_ID', 'N/A')
                    recorded_value = step.get('Recorded_Value', 'N/A')
                    execution_summary += f"  * Step {step_id}: {recorded_value}\n"

        # Format all LIMS results for this sample
        lims_summary = "ALL LIMS RESULTS FOR THIS SAMPLE:\n"
        if consolidated_data['sample_results']:
            for result in consolidated_data['sample_results']:
                status_icon = "❌" if result.get('Status') == 'OOS' else "✅"
                test_name = result.get('Test_Name', 'N/A')
                result_value = result.get('Result_Value', 'N/A')
                unit = result.get('Unit', 'N/A')
                status = result.get('Status', 'N/A')
                lims_summary += (f"{status_icon} {test_name}: "
                               f"{result_value} {unit} ({status})\n")

        # Format product details
        product_summary = "PRODUCT DETAILS:\n"
        if consolidated_data['product_details']:
            product = consolidated_data['product_details'][0]
            product_summary += f"""
- Product ID: {product.get('Product_ID', 'N/A')}
- Product Name: {product.get('Product_Name', 'N/A')}
- Product Type: {product.get('Product_Type', 'N/A')}
- Therapeutic Area: {product.get('Therapeutic_Area', 'N/A')}
"""

        return f"{oos_summary}\n{mes_summary}\n{execution_summary}\n{lims_summary}\n{product_summary}"

    def generate_ai_analysis(self, consolidated_data: Dict) -> Dict:
        """
        Generate AI-powered analysis for the OOS case

        Args:
            consolidated_data: All related data for the OOS case

        Returns:
            Dictionary containing AI analysis results
        """
        # Prepare data for analysis
        analysis_data = self.prepare_data_for_analysis(consolidated_data)

        if self.use_mock_llm:
            return self._generate_mock_analysis(consolidated_data)
        else:
            return self._generate_azure_openai_analysis(analysis_data)

    def _generate_mock_analysis(self, consolidated_data: Dict) -> Dict:
        """Generate mock AI analysis for testing"""
        oos_case = consolidated_data['oos_case']

        # Determine analysis based on test type and data
        test_name = oos_case['test_name']
        if consolidated_data['mes_batch_data']:
            equipment_id = consolidated_data['mes_batch_data'][0].get(
                'Equipment_ID', 'Unknown')
        else:
            equipment_id = 'Unknown'

        if test_name == 'Moisture Content':
            analysis = {
                'summary': (f"Moisture content OOS detected at {oos_case['test_value']}% "
                           f"(spec: {oos_case['min_spec']}-{oos_case['max_spec']}%). "
                           f"This indicates potential issues with drying process or "
                           f"environmental conditions during manufacturing."),
                'root_cause_hypothesis': (f"Hypothesis: Elevated moisture content correlates "
                                         f"with inadequate drying conditions on equipment "
                                         f"{equipment_id}. Possible causes include: 1) "
                                         f"Insufficient drying time, 2) High humidity in "
                                         f"manufacturing area, 3) Equipment temperature "
                                         f"control issues, 4) Raw material moisture content "
                                         f"variation."),
                'investigation_plan': [
                    "1. Review drying process parameters and timing for batch FIN-0004-20251226",
                    "2. Check environmental monitoring data (temperature, humidity) during manufacturing period",
                    "3. Inspect equipment {equipment_id} for temperature control and drying efficiency",
                    "4. Analyze raw material moisture content from supplier certificates",
                    "5. Compare with successful batches to identify process differences",
                    "6. Review operator logs for any process deviations or alarms"
                ],
                'priority_factors': {
                    'safety': 6,
                    'quality': 8,
                    'supply': 7,
                    'cost': 5,
                    'justification': {
                        'safety': 'Moderate safety concern due to potential product stability issues',
                        'quality': 'High quality impact - OOS result affects product release',
                        'supply': 'High supply impact - batch may need to be quarantined',
                        'cost': 'Moderate cost impact - potential batch loss and investigation costs'
                    }
                }
            }
        else:
            # Generic analysis for other test types
            analysis = {
                'summary': (f"{test_name} OOS detected at {oos_case['test_value']} "
                           f"{oos_case['test_unit']} (spec: {oos_case['min_spec']}-"
                           f"{oos_case['max_spec']}). This indicates a quality deviation "
                           f"requiring investigation."),
                'root_cause_hypothesis': (f"Hypothesis: {test_name} deviation may be "
                                         f"related to process parameters, equipment "
                                         f"performance, or raw material quality on "
                                         f"{equipment_id}."),
                'investigation_plan': [
                        "1. Review process parameters for the affected batch",
                        "2. Check equipment performance and calibration",
                        "3. Analyze raw material quality and specifications",
                        "4. Compare with historical data and successful batches",
                        "5. Review operator procedures and training records"],
                'priority_factors': {
                    'safety': 5,
                    'quality': 7,
                    'supply': 6,
                    'cost': 4,
                    'justification': {
                        'safety': 'Standard safety assessment for quality deviation',
                        'quality': 'Quality impact requiring investigation',
                        'supply': 'Supply chain impact assessment needed',
                        'cost': 'Standard cost impact for quality investigation'}}}

        return analysis

    def _generate_azure_openai_analysis(self, analysis_data: str) -> Dict:
        """Generate analysis using Azure OpenAI"""
        if not self.azure_openai_client:
            return self._generate_mock_analysis({})

        try:
            prompt = (
                "You are a manufacturing quality expert analyzing an Out-of-Specification (OOS) result in pharmaceutical manufacturing.\n\n"
                "Please analyze the following data and provide:\n\n"
                "1. A concise summary of the deviation\n"
                "2. A testable root cause hypothesis\n"
                "3. A prioritized investigation plan (5-6 steps)\n"
                "4. Priority scores (1-10) for Safety, Quality, Supply, and Cost with brief justifications\n\n"
                "Respond in JSON format:\n"
                "{\"summary\": \"Brief summary of the OOS case\",\n"
                "    \"root_cause_hypothesis\": \"Testable hypothesis about the root cause\",\n"
                "    \"investigation_plan\": [\"Step 1\", \"Step 2\", \"Step 3\", \"Step 4\", \"Step 5\"],\n"
                "    \"priority_factors\": {\"safety\": 5,\n"
                "        \"quality\": 7,\n"
                "        \"supply\": 6,\n"
                "        \"cost\": 4,\n"
                "        \"justification\": {\"safety\": \"Brief safety justification\",\n"
                "            \"quality\": \"Brief quality justification\",\n"
                "            \"supply\": \"Brief supply justification\",\n"
                "            \"cost\": \"Brief cost justification\"\n"
                "        }\n"
                "    } }\n\n"
                "DATA TO ANALYZE:\n"
                + analysis_data
            )

            response = self.azure_openai_client.chat_completions.create(
                model="gpt-5.2",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1000
            )

            return json.loads(response.choices[0].message.content)

        except Exception as e:
            print(f"Azure OpenAI analysis failed: {e}")
            return self._generate_mock_analysis({})

    def update_ci_project_with_analysis(
            self,
            project_manager,
            project_id: str,
            analysis: Dict) -> bool:
        """
        Update CI project with AI analysis results

        Args:
            project_manager: CI Project Manager instance
            project_id: Project ID to update
            analysis: AI analysis results

        Returns:
            True if successful, False otherwise
        """
        try:
            # Calculate overall priority percentage
            priority_factors = analysis['priority_factors']
            # Calculate overall percentage using Week 4 pharmaceutical weights
            weighted_score = (
                priority_factors['safety'] * 0.0 +    # Safety: 0% weight (future)
                priority_factors['quality'] * 0.5 +   # Quality: 50% weight
                priority_factors['supply'] * 0.3 +    # Supply: 30% weight
                priority_factors['cost'] * 0.2        # Cost: 20% weight
            )
            overall_percentage = round(weighted_score * 10, 2)  # Convert to percentage

            # Prepare updates
            updates = {
                'pdca_cycle': {
                    'plan': {
                        'status': 'COMPLETED',
                        'ai_analysis': analysis['summary'],
                        'root_cause_hypothesis': analysis['root_cause_hypothesis'],
                        'investigation_plan': analysis['investigation_plan'],
                        'completed_at': datetime.now().isoformat()}},
                'priority_scores': {
                    'safety': priority_factors['safety'],
                    'quality': priority_factors['quality'],
                    'supply': priority_factors['supply'],
                    'cost': priority_factors['cost'],
                    'overall_percentage': overall_percentage,
                    'justification': priority_factors['justification']},
                'status': 'PLAN_COMPLETED'}

            return project_manager.update_ci_project(project_id, updates)

        except Exception as e:
            print(f"Failed to update CI project with analysis: {e}")
            return False


def main():
    """Main function to test the AI Analysis Engine"""
    print("🤖 AI Analysis Engine - Root Cause Analysis & Hypothesis Generation")
    print("=" * 70)

    try:
        from ci_project_manager import CIProjectManager

        # Initialize project manager and AI engine
        project_manager = CIProjectManager()
        ai_engine = AIAnalysisEngine(use_mock_llm=True)

        # Get existing CI project
        projects = project_manager.list_ci_projects()
        if not projects:
            print("❌ No CI projects found. Please run ci_project_manager.py first.")
            return False

        project_id = projects[0]['project_id']
        project = project_manager.get_ci_project(project_id)

        print(f"📊 Analyzing CI Project: {project_id}")
        print(f"   OOS Case: {project['oos_case']['sample_id']} - {project['oos_case']['test_name']}")

        # Generate AI analysis
        print("\n🔍 Generating AI Analysis...")
        analysis = ai_engine.generate_ai_analysis(project['consolidated_data'])

        print(f"\n📋 AI Analysis Results:")
        print(f"Summary: {analysis['summary']}")
        print(f"\nHypothesis: {analysis['root_cause_hypothesis']}")
        print(f"\nInvestigation Plan:")
        for i, step in enumerate(analysis['investigation_plan'], 1):
            print(f"  {i}. {step}")

        print(f"\n🎯 Priority Scores:")
        priority = analysis['priority_factors']
        print(f"  Safety: {priority['safety']}/10 - {priority['justification']['safety']}")
        print(f"  Quality: {priority['quality']}/10 - {priority['justification']['quality']}")
        print(f"  Supply: {priority['supply']}/10 - {priority['justification']['supply']}")
        print(f"  Cost: {priority['cost']}/10 - {priority['justification']['cost']}")

        # Update CI project with analysis
        print(f"\n💾 Updating CI Project...")
        success = ai_engine.update_ci_project_with_analysis(
            project_manager, project_id, analysis)

        if success:
            print(f"✅ Successfully updated CI project with AI analysis")

            # Verify update
            updated_project = project_manager.get_ci_project(project_id)
            print(f"\n📊 Updated Project Status:")
            print(f"   Status: {updated_project['status']}")
            print(f"   Plan Status: {updated_project['pdca_cycle']['plan']['status']}")
            print(f"   Overall Priority: {updated_project['priority_scores']['overall_percentage']}%")

            print(f"\n🎉 Week 1, Task 2 Complete!")
            print(f"   Ready for API development in Task 3")
        else:
            print(f"❌ Failed to update CI project")

        return success

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    main()
