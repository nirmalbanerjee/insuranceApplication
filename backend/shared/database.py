"""
Shared database connection module for microservices
"""
import sqlite3
import os
from contextlib import contextmanager

# Calculate database path relative to project root
# __file__ is backend/shared/database.py
# Go up to backend/, then up to project root, then into database/
_shared_dir = os.path.dirname(os.path.abspath(__file__))  # backend/shared (absolute)
_backend_dir = os.path.dirname(_shared_dir)  # backend
_project_root = os.path.dirname(_backend_dir)  # project root
DB_PATH = os.path.join(_project_root, 'database', 'insurance.db')

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_database():
    """Initialize database with schema"""
    db_dir = os.path.dirname(DB_PATH)
    os.makedirs(db_dir, exist_ok=True)
    
    init_sql_path = os.path.join(db_dir, 'init.sql')
    if os.path.exists(init_sql_path):
        with open(init_sql_path, 'r') as f:
            schema = f.read()
        
        with get_db_connection() as conn:
            conn.executescript(schema)

