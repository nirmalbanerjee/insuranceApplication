"""
Script to add sample data to the database
Adds sample policies and claims for testing and demonstration
"""
import sys
import os
from datetime import datetime, timedelta

# Add shared directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'shared'))
from database import get_db_connection, init_database

try:
    from werkzeug.security import generate_password_hash
except ImportError:
    # Try to import from one of the service virtual environments
    import glob
    
    base_dir = os.path.dirname(__file__)
    venv_site_packages = glob.glob(os.path.join(base_dir, '*', 'venv', 'lib', 'python*', 'site-packages'))
    
    if venv_site_packages:
        sys.path.insert(0, venv_site_packages[0])
        try:
            from werkzeug.security import generate_password_hash
        except ImportError:
            print("Error: werkzeug not found. Please run: ./install-dependencies.sh")
            sys.exit(1)
    else:
        print("Error: werkzeug not found. Please run: ./install-dependencies.sh")
        sys.exit(1)

def add_sample_data():
    """Add sample policies and claims to the database"""
    # Initialize database if needed
    init_database()
    
    with get_db_connection() as conn:
        # Get user IDs
        admin_user = conn.execute(
            'SELECT id FROM users WHERE email = ?',
            ('admin@insurance.com',)
        ).fetchone()
        
        regular_user = conn.execute(
            'SELECT id FROM users WHERE email = ?',
            ('user@insurance.com',)
        ).fetchone()
        
        if not admin_user or not regular_user:
            print("Error: Default users not found. Please run init_db.py first.")
            return
        
        admin_id = admin_user['id']
        user_id = regular_user['id']
        
        # Check if sample data already exists
        existing_policies = conn.execute('SELECT COUNT(*) as count FROM policies').fetchone()
        if existing_policies['count'] > 2:  # More than the default 2
            print("Sample data already exists. Skipping...")
            print("To reset, delete the database and run init_db.py again.")
            return
        
        print("Adding sample data...")
        
        # Sample policies
        policies = [
            {
                'policy_number': 'POL-HEALTH-001',
                'policy_type': 'Health',
                'coverage_amount': 500000,
                'premium_amount': 5000,
                'start_date': '2024-01-01',
                'end_date': '2025-12-31',
                'status': 'active',
                'user_id': admin_id
            },
            {
                'policy_number': 'POL-AUTO-002',
                'policy_type': 'Auto',
                'coverage_amount': 100000,
                'premium_amount': 1200,
                'start_date': '2024-06-01',
                'end_date': '2025-05-31',
                'status': 'active',
                'user_id': admin_id
            },
            {
                'policy_number': 'POL-HOME-003',
                'policy_type': 'Home',
                'coverage_amount': 750000,
                'premium_amount': 3000,
                'start_date': '2024-03-15',
                'end_date': '2025-03-14',
                'status': 'active',
                'user_id': user_id
            },
            {
                'policy_number': 'POL-LIFE-004',
                'policy_type': 'Life',
                'coverage_amount': 1000000,
                'premium_amount': 8000,
                'start_date': '2023-01-01',
                'end_date': '2024-12-31',
                'status': 'expired',
                'user_id': admin_id
            },
            {
                'policy_number': 'POL-TRAVEL-005',
                'policy_type': 'Travel',
                'coverage_amount': 50000,
                'premium_amount': 500,
                'start_date': '2024-12-01',
                'end_date': '2025-11-30',
                'status': 'active',
                'user_id': user_id
            },
            {
                'policy_number': 'POL-HEALTH-006',
                'policy_type': 'Health',
                'coverage_amount': 300000,
                'premium_amount': 3500,
                'start_date': '2024-09-01',
                'end_date': '2025-08-31',
                'status': 'active',
                'user_id': user_id
            }
        ]
        
        policy_ids = []
        for policy in policies:
            try:
                cursor = conn.execute(
                    '''INSERT INTO policies 
                       (policy_number, policy_type, coverage_amount, premium_amount, 
                        start_date, end_date, status, user_id) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                    (policy['policy_number'], policy['policy_type'], 
                     policy['coverage_amount'], policy['premium_amount'],
                     policy['start_date'], policy['end_date'], 
                     policy['status'], policy['user_id'])
                )
                policy_ids.append(cursor.lastrowid)
                print(f"  ✓ Added policy: {policy['policy_number']}")
            except Exception as e:
                print(f"  ✗ Failed to add policy {policy['policy_number']}: {e}")
        
        # Sample claims
        claims = [
            {
                'claim_number': 'CLM-MED-001',
                'policy_id': policy_ids[0] if len(policy_ids) > 0 else 1,  # Health policy
                'claim_type': 'Medical',
                'claim_amount': 15000,
                'claim_date': '2024-08-15',
                'description': 'Emergency room visit and treatment for appendicitis',
                'status': 'approved',
                'user_id': admin_id
            },
            {
                'claim_number': 'CLM-ACC-002',
                'policy_id': policy_ids[1] if len(policy_ids) > 1 else 2,  # Auto policy
                'claim_type': 'Accident',
                'claim_amount': 8500,
                'claim_date': '2024-09-20',
                'description': 'Vehicle collision - rear bumper damage',
                'status': 'approved',
                'user_id': admin_id
            },
            {
                'claim_number': 'CLM-DAM-003',
                'policy_id': policy_ids[2] if len(policy_ids) > 2 else 3,  # Home policy
                'claim_type': 'Damage',
                'claim_amount': 12000,
                'claim_date': '2024-10-05',
                'description': 'Water damage from burst pipe in kitchen',
                'status': 'processing',
                'user_id': user_id
            },
            {
                'claim_number': 'CLM-THEFT-004',
                'policy_id': policy_ids[1] if len(policy_ids) > 1 else 2,  # Auto policy
                'claim_type': 'Theft',
                'claim_amount': 2500,
                'claim_date': '2024-11-10',
                'description': 'Stolen car stereo and GPS system',
                'status': 'pending',
                'user_id': admin_id
            },
            {
                'claim_number': 'CLM-MED-005',
                'policy_id': policy_ids[5] if len(policy_ids) > 5 else 6,  # Health policy
                'claim_type': 'Medical',
                'claim_amount': 3200,
                'claim_date': '2024-11-18',
                'description': 'Dental procedure - root canal treatment',
                'status': 'pending',
                'user_id': user_id
            },
            {
                'claim_number': 'CLM-ACC-006',
                'policy_id': policy_ids[0] if len(policy_ids) > 0 else 1,  # Health policy
                'claim_type': 'Medical',
                'claim_amount': 850,
                'claim_date': '2024-07-22',
                'description': 'X-ray and consultation for back pain',
                'status': 'approved',
                'user_id': admin_id
            },
            {
                'claim_number': 'CLM-DAM-007',
                'policy_id': policy_ids[2] if len(policy_ids) > 2 else 3,  # Home policy
                'claim_type': 'Damage',
                'claim_amount': 5500,
                'claim_date': '2024-09-30',
                'description': 'Storm damage to roof shingles',
                'status': 'approved',
                'user_id': user_id
            }
        ]
        
        for claim in claims:
            try:
                conn.execute(
                    '''INSERT INTO claims 
                       (claim_number, policy_id, claim_type, claim_amount, 
                        claim_date, description, status, user_id) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                    (claim['claim_number'], claim['policy_id'], 
                     claim['claim_type'], claim['claim_amount'],
                     claim['claim_date'], claim['description'], 
                     claim['status'], claim['user_id'])
                )
                print(f"  ✓ Added claim: {claim['claim_number']}")
            except Exception as e:
                print(f"  ✗ Failed to add claim {claim['claim_number']}: {e}")
        
        print("\n" + "="*50)
        print("Sample data added successfully!")
        print("="*50)
        
        # Show summary
        stats = {
            'Users': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
            'Policies': conn.execute('SELECT COUNT(*) FROM policies').fetchone()[0],
            'Claims': conn.execute('SELECT COUNT(*) FROM claims').fetchone()[0],
            'Active Policies': conn.execute("SELECT COUNT(*) FROM policies WHERE status = 'active'").fetchone()[0],
            'Pending Claims': conn.execute("SELECT COUNT(*) FROM claims WHERE status = 'pending'").fetchone()[0],
        }
        
        print("\nDatabase Statistics:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print("\nYou can view the data using:")
        print("  python3 view-db.py")
        print("  or")
        print("  ./view-db.sh")

if __name__ == '__main__':
    add_sample_data()

