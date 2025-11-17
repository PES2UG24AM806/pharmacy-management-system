#!/usr/bin/env python3
"""
Simple validation script to check the Pharmacy Management System setup
"""
import os
import sys

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✓ {description}: {filepath}")
        return True
    else:
        print(f"✗ {description} MISSING: {filepath}")
        return False

def validate_project_structure():
    """Validate the project structure"""
    print("=" * 60)
    print("Pharmacy Management System - Structure Validation")
    print("=" * 60)
    
    all_valid = True
    
    print("\n[Backend Files]")
    all_valid &= check_file_exists("app.py", "Main Application")
    all_valid &= check_file_exists("backend/database.py", "Database Module")
    all_valid &= check_file_exists("backend/auth.py", "Authentication Module")
    all_valid &= check_file_exists("backend/schema.sql", "Database Schema")
    
    print("\n[Frontend Templates]")
    all_valid &= check_file_exists("frontend/templates/index.html", "Login Page")
    all_valid &= check_file_exists("frontend/templates/dashboard.html", "Dashboard Page")
    
    print("\n[Frontend Assets]")
    all_valid &= check_file_exists("frontend/static/css/style.css", "Stylesheet")
    all_valid &= check_file_exists("frontend/static/js/auth.js", "Auth JavaScript")
    all_valid &= check_file_exists("frontend/static/js/dashboard.js", "Dashboard JavaScript")
    
    print("\n[Configuration Files]")
    all_valid &= check_file_exists("requirements.txt", "Python Dependencies")
    all_valid &= check_file_exists(".env.example", "Environment Template")
    all_valid &= check_file_exists(".gitignore", "Git Ignore")
    all_valid &= check_file_exists("README.md", "Documentation")
    all_valid &= check_file_exists("init_db.py", "DB Init Script")
    
    print("\n" + "=" * 60)
    if all_valid:
        print("✓ All files are present!")
    else:
        print("✗ Some files are missing!")
    print("=" * 60)
    
    return all_valid

def count_lines_of_code():
    """Count lines of code in the project"""
    print("\n[Lines of Code]")
    
    files = {
        "Python Backend": ["app.py", "backend/database.py", "backend/auth.py", "init_db.py"],
        "SQL": ["backend/schema.sql"],
        "HTML": ["frontend/templates/index.html", "frontend/templates/dashboard.html"],
        "CSS": ["frontend/static/css/style.css"],
        "JavaScript": ["frontend/static/js/auth.js", "frontend/static/js/dashboard.js"]
    }
    
    total = 0
    for category, file_list in files.items():
        category_lines = 0
        for filepath in file_list:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    lines = len(f.readlines())
                    category_lines += lines
        print(f"  {category}: {category_lines} lines")
        total += category_lines
    
    print(f"  Total: {total} lines")

def check_requirements():
    """Check if requirements can be parsed"""
    print("\n[Python Dependencies]")
    try:
        with open('requirements.txt', 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    print(f"  - {line}")
    except Exception as e:
        print(f"  Error reading requirements: {e}")

def check_sql_features():
    """Check for database features in schema"""
    print("\n[Database Features]")
    
    try:
        with open('backend/schema.sql', 'r') as f:
            content = f.read()
            
            # Count tables
            tables = content.count('CREATE TABLE')
            print(f"  Tables: {tables}")
            
            # Count functions
            functions = content.count('CREATE FUNCTION')
            print(f"  Functions: {functions}")
            
            # Count procedures
            procedures = content.count('CREATE PROCEDURE')
            print(f"  Procedures: {procedures}")
            
            # Count triggers
            triggers = content.count('CREATE TRIGGER')
            print(f"  Triggers: {triggers}")
            
    except Exception as e:
        print(f"  Error reading schema: {e}")

def check_api_endpoints():
    """Check for API endpoints in app.py"""
    print("\n[API Endpoints]")
    
    try:
        with open('app.py', 'r') as f:
            content = f.read()
            
            endpoints = []
            for line in content.split('\n'):
                if '@app.route(' in line:
                    # Extract the route
                    parts = line.split("'")
                    if len(parts) > 1:
                        route = parts[1]
                        # Get methods if specified
                        methods = "GET"
                        if 'methods=' in line:
                            if 'POST' in line:
                                methods = "POST"
                            elif 'PUT' in line:
                                methods = "PUT"
                            elif 'DELETE' in line:
                                methods = "DELETE"
                        endpoints.append(f"{methods} {route}")
            
            for endpoint in endpoints:
                print(f"  {endpoint}")
            print(f"  Total: {len(endpoints)} endpoints")
            
    except Exception as e:
        print(f"  Error reading app.py: {e}")

def main():
    """Main validation function"""
    os.chdir('/home/runner/work/temp-Pharmacy-Management-System/temp-Pharmacy-Management-System')
    
    # Validate structure
    if not validate_project_structure():
        sys.exit(1)
    
    # Additional checks
    count_lines_of_code()
    check_requirements()
    check_sql_features()
    check_api_endpoints()
    
    print("\n" + "=" * 60)
    print("Validation Complete!")
    print("=" * 60)
    print("\nNext Steps:")
    print("1. Copy .env.example to .env and configure database credentials")
    print("2. Run: python3 init_db.py")
    print("3. Run: python3 app.py")
    print("4. Open browser: http://localhost:5000")
    print("=" * 60)

if __name__ == '__main__':
    main()
