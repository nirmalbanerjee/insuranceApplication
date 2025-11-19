# Database Documentation

## Database Location

The SQLite database is located at:
```
database/insurance.db
```

## Database Schema

The database contains three main tables:

### Users Table
- `id` - Primary key
- `username` - Unique username
- `email` - Unique email address
- `password_hash` - Hashed password (using Werkzeug)
- `role` - User role ('admin' or 'user')
- `created_at` - Timestamp
- `updated_at` - Timestamp

### Policies Table
- `id` - Primary key
- `policy_number` - Unique policy number
- `policy_type` - Type of policy (Health, Life, Auto, Home, Travel)
- `coverage_amount` - Coverage amount in dollars
- `premium_amount` - Premium amount in dollars
- `start_date` - Policy start date
- `end_date` - Policy end date
- `status` - Policy status (active, inactive, expired)
- `user_id` - Foreign key to users table
- `created_at` - Timestamp
- `updated_at` - Timestamp

### Claims Table
- `id` - Primary key
- `claim_number` - Unique claim number
- `policy_id` - Foreign key to policies table
- `claim_type` - Type of claim (Medical, Accident, Theft, Damage, Other)
- `claim_amount` - Claim amount in dollars
- `claim_date` - Date of claim
- `description` - Claim description
- `status` - Claim status (pending, processing, approved, rejected)
- `user_id` - Foreign key to users table
- `created_at` - Timestamp
- `updated_at` - Timestamp

## Viewing Database Data

### Method 1: Python Script (Easiest)

Run the provided Python script for a formatted view:
```bash
python3 view-db.py
```

This displays:
- All users with their roles
- All policies with user information
- All claims with policy and user information
- Database statistics

### Method 2: Shell Script

Run the shell script for a quick summary:
```bash
./view-db.sh
```

### Method 3: SQLite Command Line

**Basic Commands:**

```bash
# List all tables
sqlite3 database/insurance.db ".tables"

# View schema of a table
sqlite3 database/insurance.db ".schema users"
sqlite3 database/insurance.db ".schema policies"
sqlite3 database/insurance.db ".schema claims"

# View all users
sqlite3 database/insurance.db "SELECT * FROM users;"

# View all policies (formatted)
sqlite3 -header -column database/insurance.db "SELECT * FROM policies;"

# View all claims (formatted)
sqlite3 -header -column database/insurance.db "SELECT * FROM claims;"
```

**Interactive Mode:**

```bash
sqlite3 database/insurance.db
```

Then you can run SQL queries:
```sql
-- View all users
SELECT id, username, email, role FROM users;

-- View policies with user email
SELECT p.policy_number, p.policy_type, p.coverage_amount, u.email 
FROM policies p 
JOIN users u ON p.user_id = u.id;

-- View claims with policy and user info
SELECT c.claim_number, c.claim_type, c.claim_amount, c.status,
       p.policy_number, u.email
FROM claims c
JOIN policies p ON c.policy_id = p.id
JOIN users u ON c.user_id = u.id;

-- Get statistics
SELECT 
    (SELECT COUNT(*) FROM users) as total_users,
    (SELECT COUNT(*) FROM policies) as total_policies,
    (SELECT COUNT(*) FROM claims) as total_claims,
    (SELECT COUNT(*) FROM policies WHERE status = 'active') as active_policies,
    (SELECT COUNT(*) FROM claims WHERE status = 'pending') as pending_claims;

-- Exit
.exit
```

### Method 4: Custom Queries

**Policies with User Information:**
```bash
sqlite3 -header -column database/insurance.db \
  "SELECT p.id, p.policy_number, p.policy_type, p.coverage_amount, 
          p.premium_amount, p.status, u.email as user_email, p.created_at 
   FROM policies p 
   JOIN users u ON p.user_id = u.id 
   ORDER BY p.created_at DESC;"
```

**Claims with Policy and User Information:**
```bash
sqlite3 -header -column database/insurance.db \
  "SELECT c.id, c.claim_number, c.claim_type, c.claim_amount, 
          c.claim_date, c.status, u.email as user_email, 
          p.policy_number, c.created_at 
   FROM claims c 
   JOIN policies p ON c.policy_id = p.id 
   JOIN users u ON c.user_id = u.id 
   ORDER BY c.created_at DESC;"
```

**Get Record Counts:**
```bash
sqlite3 database/insurance.db \
  "SELECT 'Users' as table_name, COUNT(*) as count FROM users 
   UNION ALL 
   SELECT 'Policies', COUNT(*) FROM policies 
   UNION ALL 
   SELECT 'Claims', COUNT(*) FROM claims;"
```

**Filter Queries:**
```bash
# Active policies only
sqlite3 -header -column database/insurance.db \
  "SELECT * FROM policies WHERE status = 'active';"

# Pending claims only
sqlite3 -header -column database/insurance.db \
  "SELECT * FROM claims WHERE status = 'pending';"

# Policies by user
sqlite3 -header -column database/insurance.db \
  "SELECT p.* FROM policies p 
   JOIN users u ON p.user_id = u.id 
   WHERE u.email = 'admin@insurance.com';"
```

### Method 5: GUI Tools

For a visual interface, you can use any SQLite GUI tool:

**DB Browser for SQLite** (Recommended - Free)
- Download: https://sqlitebrowser.org/
- Open `database/insurance.db`

**TablePlus** (Mac/Windows)
- Download: https://tableplus.com/
- Open `database/insurance.db`

**DBeaver** (Cross-platform)
- Download: https://dbeaver.io/
- Create new SQLite connection and point to `database/insurance.db`

## Database Backup

**Create a backup:**
```bash
cp database/insurance.db database/insurance.db.backup
```

**Or using SQLite:**
```bash
sqlite3 database/insurance.db ".backup database/insurance.db.backup"
```

## Adding Sample Data

To populate the database with sample policies and claims for testing:

```bash
python3 backend/add_sample_data.py
```

This script adds:
- **6 Sample Policies**: Various types (Health, Auto, Home, Life, Travel) with different statuses
- **7 Sample Claims**: Different claim types (Medical, Accident, Damage, Theft) with various statuses
- Data for both admin and regular users

The script will skip if sample data already exists (more than 2 policies).

## Database Reset

**⚠️ Warning: This will delete all data!**

```bash
rm database/insurance.db
python3 backend/init_db.py
```

This will:
1. Delete the existing database
2. Create a new database with the schema
3. Create default users (admin and user)

To add sample data after reset:
```bash
python3 backend/add_sample_data.py
```

## Default Users

After initialization, the database contains:
- **Admin**: admin@insurance.com / admin123
- **User**: user@insurance.com / user123

## Database Path

The database path is configured in `backend/shared/database.py`:
```python
DB_PATH = os.path.join(_project_root, 'database', 'insurance.db')
```

This ensures all microservices use the same database file regardless of where they run from.

