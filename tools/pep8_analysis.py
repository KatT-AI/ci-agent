#!/usr/bin/env python3
"""
PEP8 Analysis for CI Project
Analyzes all Python files for PEP8 compliance
"""

import os
import subprocess
from pathlib import Path


def find_python_files(directory):
    """Find all Python files in directory"""
    python_files = []
    for root, dirs, files in os.walk(directory):
        # Skip venv and __pycache__
        dirs[:] = [d for d in dirs if d not in ['venv', '__pycache__']]

        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    return python_files


def check_pep8_compliance(file_path):
    """Check PEP8 compliance for a single file"""
    try:
        result = subprocess.run(
            ['python', '-m', 'pycodestyle', file_path],
            capture_output=True,
            text=True
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error checking {file_path}: {e}"


def main():
    """Main function to analyze PEP8 compliance"""
    print("🔍 PEP8 Analysis for CI Project")
    print("=" * 50)

    # Find all Python files
    python_files = find_python_files('.')

    print(f"Found {len(python_files)} Python files")
    print()

    # Analyze each file
    total_issues = 0
    compliant_files = 0
    non_compliant_files = 0

    for file_path in python_files:
        issues = check_pep8_compliance(file_path)

        if issues:
            print(f"❌ {file_path}")
            print(f"   Issues: {len(issues.splitlines())}")
            non_compliant_files += 1
            total_issues += len(issues.splitlines())
        else:
            print(f"✅ {file_path}")
            compliant_files += 1

    print("\n" + "=" * 50)
    print("📊 PEP8 Analysis Summary")
    print("=" * 50)
    print(f"Total Files: {len(python_files)}")
    print(f"Compliant Files: {compliant_files}")
    print(f"Non-Compliant Files: {non_compliant_files}")
    print(f"Total Issues: {total_issues}")

    if total_issues > 0:
        print(f"\n🔧 To fix issues, run:")
        print("   autopep8 --in-place --aggressive --aggressive <file>")
        print("\n📋 Most Common Issues:")
        print("   - E501: Line too long (>79 characters)")
        print("   - W293: Blank line contains whitespace")
        print("   - E302: Expected 2 blank lines before class/function")
        print("   - W291: Trailing whitespace")
    else:
        print("\n🎉 All files are PEP8 compliant!")


if __name__ == "__main__":
    main()
