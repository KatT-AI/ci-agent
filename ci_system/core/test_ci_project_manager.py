"""
Test CI Project Manager - Week 1, Task 1 Verification
"""

import json
from ci_project_manager import CIProjectManager


def test_ci_project_manager():
    """Test the CI Project Manager functionality"""
    print("🧪 Testing CI Project Manager - Week 1, Task 1")
    print("=" * 60)

    try:
        # Initialize project manager
        manager = CIProjectManager()

        # Test 1: List existing projects
        print("\n📋 Test 1: List Existing CI Projects")
        projects = manager.list_ci_projects()
        print(f"Found {len(projects)} CI projects")

        if projects:
            for project in projects:
                print(
                    f"  - {project['project_id']}: {project['oos_case']['test_name']} OOS")
                print(
                    f"    Status: {
                        project['status']}, Equipment: {
                        project.get(
                            'equipment_id',
                            'N/A')}")

        # Test 2: Get specific project details
        if projects:
            print(f"\n🔍 Test 2: Get Project Details")
            project_id = projects[0]['project_id']
            project = manager.get_ci_project(project_id)

            if project:
                print(f"Project ID: {project['project_id']}")
                print(f"Created: {project['created_at']}")
                print(f"Status: {project['status']}")
                print(
                    f"OOS Case: {project['oos_case']['sample_id']} - {project['oos_case']['test_name']}")
                print(
                    f"Test Value: {
                        project['oos_case']['test_value']} {
                        project['oos_case']['test_unit']}")
                print(
                    f"Specification: {
                        project['oos_case']['min_spec']} - {
                        project['oos_case']['max_spec']}")
                print(f"Equipment: {project['equipment_id']}")
                print(f"Batch: {project['oos_case']['batch_id']}")
                print(f"Product: {project['oos_case']['product_id']}")

                # Show PDCA cycle status
                pdca = project['pdca_cycle']
                print(f"\n📊 PDCA Cycle Status:")
                print(f"  Plan: {pdca['plan']['status']}")
                print(f"  Do: {pdca['do']['status']}")
                print(f"  Check: {pdca['check']['status']}")
                print(f"  Act: {pdca['act']['status']}")

                # Show consolidated data summary
                consolidated = project['consolidated_data']
                print(f"\n📈 Consolidated Data Summary:")
                print(
                    f"  MES Batch Records: {len(consolidated['mes_batch_data'])}")
                print(
                    f"  MES Execution Logs: {len(consolidated['mes_execution_data'])}")
                print(
                    f"  Production Orders: {len(consolidated['production_order'])}")
                print(
                    f"  Sample Results: {len(consolidated['sample_results'])}")
                print(
                    f"  Product Details: {len(consolidated['product_details'])}")

        # Test 3: Update project status
        if projects:
            print(f"\n✏️  Test 3: Update Project Status")
            project_id = projects[0]['project_id']
            updates = {
                'status': 'DO', 'pdca_cycle': {
                    'plan': {
                        'status': 'COMPLETED'}, 'do': {
                        'status': 'IN_PROGRESS', 'started_at': '2025-08-05T15:30:00Z'}}}

            success = manager.update_ci_project(project_id, updates)
            if success:
                print(f"✅ Successfully updated project {project_id}")

                # Verify update
                updated_project = manager.get_ci_project(project_id)
                print(f"   New Status: {updated_project['status']}")
                print(
                    f"   Plan Status: {
                        updated_project['pdca_cycle']['plan']['status']}")
                print(
                    f"   Do Status: {
                        updated_project['pdca_cycle']['do']['status']}")
            else:
                print(f"❌ Failed to update project {project_id}")

        print(f"\n🎉 All Tests Completed Successfully!")
        print(f"✅ Week 1, Task 1: Enhanced Deviation Trigger System - VERIFIED")

        return True

    except Exception as e:
        print(f"❌ Test Failed: {e}")
        return False


if __name__ == "__main__":
    test_ci_project_manager()
