#!/usr/bin/env python3
"""
Fix PEP8 Issues in CI Project
Automatically fixes common PEP8 violations
"""

import os
import re
import subprocess
from pathlib import Path


def fix_pep8_issues(file_path):
    """Fix PEP8 issues in a single file"""
    print(f"Fixing PEP8 issues in: {file_path}")

    with open(file_path, 'r') as f:
        content = f.read()

    # Fix 1: Remove trailing whitespace
    content = re.sub(r'[ \t]+$', '', content, flags=re.MULTILINE)

    # Fix 2: Remove blank lines with whitespace
    content = re.sub(r'^[ \t]+\n', '\n', content, flags=re.MULTILINE)

    # Fix 3: Ensure proper spacing around class/function definitions
    content = re.sub(r'\nclass ', '\n\nclass ', content)
    content = re.sub(r'\ndef ', '\n\ndef ', content)

    # Fix 4: Ensure 2 blank lines after class/function definitions
    content = re.sub(r'(\n    return.*\n)(\nclass )', r'\1\n\2', content)
    content = re.sub(r'(\n    return.*\n)(\ndef )', r'\1\n\2', content)

    # Fix 5: Break long lines (basic approach)
    lines = content.split('\n')
    fixed_lines = []

    for line in lines:
        if len(line) > 79 and not line.startswith('#'):
            # Try to break long lines at logical points
            if ' = ' in line and len(line) > 79:
                # Break assignment statements
                parts = line.split(' = ', 1)
                if len(parts) == 2:
                    indent = len(line) - len(line.lstrip())
                    new_indent = ' ' * (indent + 4)
                    fixed_lines.append(parts[0] + ' = ')
                    fixed_lines.append(new_indent + parts[1])
                    continue
            elif 'if ' in line and len(line) > 79:
                # Break if statements
                if ' and ' in line:
                    parts = line.split(' and ', 1)
                    indent = len(line) - len(line.lstrip())
                    new_indent = ' ' * (indent + 4)
                    fixed_lines.append(parts[0])
                    fixed_lines.append(new_indent + 'and ' + parts[1])
                    continue
        fixed_lines.append(line)

    content = '\n'.join(fixed_lines)

    # Fix 6: Ensure file ends with newline
    if not content.endswith('\n'):
        content += '\n'

    # Write back to file
    with open(file_path, 'w') as f:
        f.write(content)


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


def main():
    """Main function to fix PEP8 issues"""
    print("🔧 Fixing PEP8 Issues in CI Project")
    print("=" * 50)

    # Find all Python files
    python_files = find_python_files('.')

    print(f"Found {len(python_files)} Python files")

    # Fix each file
    for file_path in python_files:
        try:
            fix_pep8_issues(file_path)
        except Exception as e:
            print(f"Error fixing {file_path}: {e}")

    print("\n✅ PEP8 fixes completed!")
    print("\nChecking remaining issues...")

    # Check remaining issues
    for file_path in python_files:
        try:
            result = subprocess.run(
                ['python', '-m', 'pycodestyle', file_path],
                capture_output=True,
                text=True
            )
            if result.stdout:
                print(f"\n⚠️  Remaining issues in {file_path}:")
                print(result.stdout)
            else:
                print(f"✅ {file_path} - PEP8 compliant")
        except Exception as e:
            print(f"Error checking {file_path}: {e}")


if __name__ == "__main__":
    main()
