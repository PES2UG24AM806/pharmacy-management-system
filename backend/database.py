import pymysql
from contextlib import contextmanager
import os

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'pharmacy_db'),
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    connection = pymysql.connect(**DB_CONFIG)
    try:
        yield connection
        connection.commit()
    except Exception as e:
        connection.rollback()
        raise e
    finally:
        connection.close()

def get_current_database():
    """Get the current database name being used"""
    return DB_CONFIG.get('database', 'pharmacy_db')

def init_database():
    """Initialize the database with schema"""
    # Connect without database to create it
    config = DB_CONFIG.copy()
    db_name = config.pop('database')
    
    connection = pymysql.connect(**config)
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        connection.commit()
    finally:
        connection.close()
    
    # Execute schema
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            # Read and execute schema file
            with open('backend/schema.sql', 'r') as f:
                # Split by delimiter changes and execute
                sql_content = f.read()
                # Execute schema (simplified - in production, use proper SQL parser)
                # For now, we'll create tables individually
                pass

def execute_query(query, params=None, fetch_one=False, fetch_all=True):
    """Execute a query and return results"""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, params or ())
            if fetch_one:
                return cursor.fetchone()
            elif fetch_all:
                return cursor.fetchall()
            return cursor.lastrowid

def call_procedure(proc_name, params):
    """Call a stored procedure"""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.callproc(proc_name, params)
            return cursor.fetchall()
