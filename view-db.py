#!/usr/bin/env python3
"""
Interactive database viewer for Insurance App
"""
import sqlite3
import sys
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'insurance.db')

def print_table(conn, table_name, query=None):
    """Print a table in a formatted way"""
    if query is None:
        query = f"SELECT * FROM {table_name}"
    
    cursor = conn.execute(query)
    columns = [description[0] for description in cursor.description]
    
    # Get all rows
    rows = cursor.fetchall()
    
    if not rows:
        print(f"No data in {table_name}")
        return
    
    # Calculate column widths
    col_widths = [len(col) for col in columns]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val) if val else ''))
    
    # Print header
    header = " | ".join(col.ljust(col_widths[i]) for i, col in enumerate(columns))
    print(header)
    print("-" * len(header))
    
    # Print rows
    for row in rows:
        row_str = " | ".join(str(val if val else '').ljust(col_widths[i]) for i, val in enumerate(row))
        print(row_str)
    print()

def main():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        sys.exit(1)
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    print("=" * 60)
    print("Insurance Database Viewer")
    print("=" * 60)
    print()
    
    # Users
    print("USERS:")
    print("-" * 60)
    print_table(conn, 'users', 
        "SELECT id, username, email, role, created_at FROM users")
    
    # Policies
    print("POLICIES:")
    print("-" * 60)
    print_table(conn, 'policies',
        """SELECT p.id, p.policy_number, p.policy_type, 
                  p.coverage_amount, p.premium_amount, p.status, 
                  u.email as user_email, p.created_at 
           FROM policies p 
           JOIN users u ON p.user_id = u.id 
           ORDER BY p.created_at DESC""")
    
    # Claims
    print("CLAIMS:")
    print("-" * 60)
    print_table(conn, 'claims',
        """SELECT c.id, c.claim_number, c.claim_type, 
                  c.claim_amount, c.claim_date, c.status, 
                  u.email as user_email, p.policy_number, c.created_at 
           FROM claims c 
           JOIN users u ON c.user_id = u.id 
           JOIN policies p ON c.policy_id = p.id 
           ORDER BY c.created_at DESC""")
    
    # Statistics
    print("STATISTICS:")
    print("-" * 60)
    stats = {
        'Users': conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        'Policies': conn.execute("SELECT COUNT(*) FROM policies").fetchone()[0],
        'Claims': conn.execute("SELECT COUNT(*) FROM claims").fetchone()[0],
        'Active Policies': conn.execute("SELECT COUNT(*) FROM policies WHERE status = 'active'").fetchone()[0],
        'Pending Claims': conn.execute("SELECT COUNT(*) FROM claims WHERE status = 'pending'").fetchone()[0],
    }
    
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    conn.close()

if __name__ == '__main__':
    main()

