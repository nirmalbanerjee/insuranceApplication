"""
Database initialization script
Creates default admin and user accounts
"""
import sys
import os

# Add shared directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'shared'))
from database import get_db_connection, init_database

try:
    from werkzeug.security import generate_password_hash
except ImportError:
    # Try to import from one of the service virtual environments
    import os
    import glob
    
    # Find any venv with werkzeug
    base_dir = os.path.dirname(__file__)
    venv_site_packages = glob.glob(os.path.join(base_dir, '*', 'venv', 'lib', 'python*', 'site-packages'))
    
    if venv_site_packages:
        # Add the first found venv to path
        sys.path.insert(0, venv_site_packages[0])
        try:
            from werkzeug.security import generate_password_hash
        except ImportError:
            print("Error: werkzeug not found. Please run: ./install-dependencies.sh")
            sys.exit(1)
    else:
        print("Error: werkzeug not found. Please run: ./install-dependencies.sh")
        print("This will install dependencies in virtual environments for each service.")
        sys.exit(1)

def init_default_users():
    """Initialize database with default users"""
    # Initialize database schema
    init_database()
    
    with get_db_connection() as conn:
        # Check if users already exist
        existing = conn.execute('SELECT COUNT(*) as count FROM users').fetchone()
        
        if existing['count'] > 0:
            print("Users already exist. Skipping default user creation.")
            return
        
        # Create default admin user
        admin_password = generate_password_hash('admin123')
        conn.execute(
            'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
            ('admin', 'admin@insurance.com', admin_password, 'admin')
        )
        
        # Create default regular user
        user_password = generate_password_hash('user123')
        conn.execute(
            'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
            ('user', 'user@insurance.com', user_password, 'user')
        )
        
        print("Default users created successfully!")
        print("\nDefault Credentials:")
        print("Admin: admin@insurance.com / admin123")
        print("User: user@insurance.com / user123")

if __name__ == '__main__':
    init_default_users()

