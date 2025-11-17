#!/usr/bin/env python3
"""
Database initialization script for Pharmacy Management System
"""
import os
import sys
import pymysql
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'charset': 'utf8mb4',
}

DB_NAME = os.getenv('DB_NAME', 'pharmacy_db')

def create_database():
    """Create the database if it doesn't exist"""
    print("Connecting to MySQL server...")
    connection = pymysql.connect(**DB_CONFIG)
    
    try:
        with connection.cursor() as cursor:
            # Create database
            print(f"Creating database '{DB_NAME}'...")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
            print(f"Database '{DB_NAME}' created successfully!")
            
        connection.commit()
    except Exception as e:
        print(f"Error creating database: {e}")
        sys.exit(1)
    finally:
        connection.close()

def execute_schema():
    """Execute the schema SQL file"""
    print(f"\nConnecting to database '{DB_NAME}'...")
    config = DB_CONFIG.copy()
    config['database'] = DB_NAME
    
    connection = pymysql.connect(**config)
    
    try:
        with connection.cursor() as cursor:
            print("Reading schema.sql file...")
            with open('backend/schema.sql', 'r') as f:
                sql_content = f.read()
            
            # Split by delimiter changes and regular statements
            # This is a simplified approach - for production, use proper SQL parser
            statements = []
            current_statement = []
            in_delimiter = False
            current_delimiter = ';'
            
            for line in sql_content.split('\n'):
                line = line.strip()
                
                # Skip comments
                if line.startswith('--') or not line:
                    continue
                
                # Check for DELIMITER changes
                if line.upper().startswith('DELIMITER'):
                    if current_statement:
                        statements.append('\n'.join(current_statement))
                        current_statement = []
                    current_delimiter = line.split()[1]
                    in_delimiter = current_delimiter != ';'
                    continue
                
                current_statement.append(line)
                
                # Check if statement is complete
                if line.endswith(current_delimiter):
                    stmt = '\n'.join(current_statement)
                    if current_delimiter != ';':
                        stmt = stmt[:-len(current_delimiter)].strip()
                    if stmt:
                        statements.append(stmt)
                    current_statement = []
            
            # Execute each statement
            print(f"Executing {len(statements)} SQL statements...")
            for i, statement in enumerate(statements, 1):
                if statement.strip():
                    try:
                        cursor.execute(statement)
                        print(f"  [{i}/{len(statements)}] Executed successfully")
                    except Exception as e:
                        print(f"  [{i}/{len(statements)}] Warning: {e}")
            
        connection.commit()
        print("\nSchema executed successfully!")
        
    except Exception as e:
        print(f"Error executing schema: {e}")
        connection.rollback()
        sys.exit(1)
    finally:
        connection.close()

def verify_setup():
    """Verify the database setup"""
    print("\nVerifying database setup...")
    config = DB_CONFIG.copy()
    config['database'] = DB_NAME
    
    connection = pymysql.connect(**config)
    
    try:
        with connection.cursor() as cursor:
            # Check tables
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"\nTables created: {len(tables)}")
            for table in tables:
                print(f"  - {table[0]}")
            
            # Check functions
            cursor.execute("SHOW FUNCTION STATUS WHERE Db = %s", (DB_NAME,))
            functions = cursor.fetchall()
            print(f"\nFunctions created: {len(functions)}")
            for func in functions:
                print(f"  - {func[1]}")
            
            # Check procedures
            cursor.execute("SHOW PROCEDURE STATUS WHERE Db = %s", (DB_NAME,))
            procedures = cursor.fetchall()
            print(f"\nProcedures created: {len(procedures)}")
            for proc in procedures:
                print(f"  - {proc[1]}")
            
            # Check triggers
            cursor.execute("SHOW TRIGGERS")
            triggers = cursor.fetchall()
            print(f"\nTriggers created: {len(triggers)}")
            for trigger in triggers:
                print(f"  - {trigger[0]}")
            
    except Exception as e:
        print(f"Error verifying setup: {e}")
    finally:
        connection.close()

def main():
    """Main initialization function"""
    print("=" * 60)
    print("Pharmacy Management System - Database Initialization")
    print("=" * 60)
    
    # Check if .env exists
    if not os.path.exists('.env'):
        print("\nWARNING: .env file not found!")
        print("Please create .env file from .env.example and configure it.")
        print("\nCreating .env from .env.example...")
        
        if os.path.exists('.env.example'):
            import shutil
            shutil.copy('.env.example', '.env')
            print(".env file created. Please update it with your database credentials.")
        
        sys.exit(1)
    
    # Check if schema.sql exists
    if not os.path.exists('backend/schema.sql'):
        print("\nERROR: backend/schema.sql file not found!")
        sys.exit(1)
    
    try:
        # Step 1: Create database
        create_database()
        
        # Step 2: Execute schema
        execute_schema()
        
        # Step 3: Verify setup
        verify_setup()
        
        print("\n" + "=" * 60)
        print("Database initialization completed successfully!")
        print("You can now run the application with: python app.py")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\nInitialization cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
