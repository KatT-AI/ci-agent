#!/usr/bin/env python3
"""
System Test - CI Agent
Comprehensive test of all system components
"""

import os
import sys
import subprocess
import json
from datetime import datetime

def run_command(command, description):
    """Run a command and return success status"""
    print(f"\n🔧 {description}")
    print(f"Command: {command}")
    print("-" * 50)
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ SUCCESS")
            if result.stdout.strip():
                print(f"Output: {result.stdout.strip()}")
            return True
        else:
            print("❌ FAILED")
            print(f"Error: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def test_data_generation():
    """Test data generation system"""
    print("\n" + "="*60)
    print("📊 TESTING DATA GENERATION SYSTEM")
    print("="*60)
    
    # Test plant_wisdom.py
    success = run_command("python plant_wisdom.py", "Generating ERP, MES, and LIMS data")
    
    # Check if output directory was created
    if success:
        output_dirs = [d for d in os.listdir("output") if d.startswith("data_exports_")]
        if output_dirs:
            latest_dir = sorted(output_dirs)[-1]
            print(f"✅ Latest data export: {latest_dir}")
            return True
        else:
            print("❌ No data export directories found")
            return False
    return False

def test_ci_system():
    """Test CI system components"""
    print("\n" + "="*60)
    print("🔧 TESTING CI SYSTEM COMPONENTS")
    print("="*60)
    
    # Test OOS detection
    success1 = run_command("python ci_system/core/ci_oos_detector.py", "OOS Detection")
    
    # Test CI project manager
    success2 = run_command("python ci_system/core/ci_project_manager.py", "CI Project Manager")
    
    # Test AI analysis engine
    success3 = run_command("python ci_system/core/ai_analysis_engine.py", "AI Analysis Engine")
    
    return success1 and success2 and success3

def test_analysis_tools():
    """Test analysis and validation tools"""
    print("\n" + "="*60)
    print("📈 TESTING ANALYSIS TOOLS")
    print("="*60)
    
    # Test OOS analysis
    success1 = run_command("python ci_system/analysis/analyze_oos_cases.py", "OOS Cases Analysis")
    
    # Test data validation
    success2 = run_command("python data_validated_test_for_quality/validate_foreign_keys.py", "Foreign Key Validation")
    
    return success1 and success2

def test_api_system():
    """Test API system"""
    print("\n" + "="*60)
    print("🌐 TESTING API SYSTEM")
    print("="*60)
    
    # Test API endpoints
    success = run_command("python ci_system/api/simple_test.py", "API Endpoint Testing")
    
    return success

def test_code_quality():
    """Test code quality tools"""
    print("\n" + "="*60)
    print("🎯 TESTING CODE QUALITY")
    print("="*60)
    
    # Test PEP8 analysis
    success = run_command("python pep8_analysis.py", "PEP8 Compliance Analysis")
    
    return success

def check_file_structure():
    """Check if all required files exist"""
    print("\n" + "="*60)
    print("📁 CHECKING FILE STRUCTURE")
    print("="*60)
    
    required_files = [
        "plant_wisdom.py",
        "requirements.txt",
        "README.md",
        "ci_system/core/ci_project_manager.py",
        "ci_system/core/ai_analysis_engine.py",
        "ci_system/core/ci_oos_detector.py",
        "ci_system/api/ci_api.py",
        "ci_system/analysis/analyze_oos_cases.py",
        "generators/materials.py",
        "generators/lims_test_results.py",
        "data_validated_test_for_quality/validate_foreign_keys.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️  Missing {len(missing_files)} files")
        return False
    else:
        print(f"\n✅ All {len(required_files)} required files present")
        return True

def generate_test_report(results):
    """Generate a test report"""
    print("\n" + "="*60)
    print("📋 SYSTEM TEST REPORT")
    print("="*60)
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    failed_tests = total_tests - passed_tests
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests} ✅")
    print(f"Failed: {failed_tests} ❌")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    print("\nDetailed Results:")
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {test_name}: {status}")
    
    if failed_tests == 0:
        print("\n🎉 ALL TESTS PASSED! System is ready for Week 2 development.")
    else:
        print(f"\n⚠️  {failed_tests} test(s) failed. Please review and fix issues.")
    
    return failed_tests == 0

def main():
    """Main test function"""
    print("🚀 CI AGENT SYSTEM TEST")
    print("="*60)
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Run all tests
    results = {
        "File Structure": check_file_structure(),
        "Data Generation": test_data_generation(),
        "CI System Components": test_ci_system(),
        "Analysis Tools": test_analysis_tools(),
        "API System": test_api_system(),
        "Code Quality": test_code_quality()
    }
    
    # Generate report
    all_passed = generate_test_report(results)
    
    # Final status
    if all_passed:
        print("\n" + "="*60)
        print("🎉 SYSTEM READY FOR WEEK 2 DEVELOPMENT!")
        print("="*60)
        print("✅ All components tested and working")
        print("✅ Data generation functional")
        print("✅ CI system operational")
        print("✅ API endpoints accessible")
        print("✅ Code quality improved")
        print("\n🚀 Ready to proceed with:")
        print("   - Web interface development")
        print("   - Copilot Studio integration")
        print("   - Power Automate flows")
        print("   - Production deployment")
    else:
        print("\n" + "="*60)
        print("⚠️  SYSTEM NEEDS ATTENTION")
        print("="*60)
        print("Please fix the failed tests before proceeding.")
    
    return all_passed

if __name__ == "__main__":
    main() 