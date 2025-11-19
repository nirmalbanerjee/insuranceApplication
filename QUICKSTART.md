# Quick Start Guide

## Prerequisites

- Python 3.8+
- Node.js 14+ and npm
- pip (Python package manager)

## Quick Setup

### 1. Initialize Database

```bash
cd backend
python init_db.py
```

This creates the database schema and default users:
- Admin: admin@insurance.com / admin123
- User: user@insurance.com / user123

**Optional: Add Sample Data**
```bash
python3 backend/add_sample_data.py
```
This adds sample policies and claims for testing and demonstration purposes.

### 2. Start Backend Services

You have two options:

**Option A: Use the start script (Linux/Mac)**
```bash
./start-services.sh
```

**Option B: Start each service manually**

Open 4 terminal windows:

**Terminal 1 - Auth Service:**
```bash
cd backend/auth-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

**Terminal 2 - Policy Service:**
```bash
cd backend/policy-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Terminal 3 - Claim Service:**
```bash
cd backend/claim-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Terminal 4 - API Gateway:**
```bash
cd backend/api-gateway
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

### 3. Start Frontend

```bash
cd frontend
npm install
npm start
```

The frontend will open at http://localhost:3000

## Verify Services

Check that all services are running:
- API Gateway: http://localhost:5000/health
- Auth Service: http://localhost:5001/health
- Policy Service: http://localhost:5002/health
- Claim Service: http://localhost:5003/health

## Access API Documentation

- API Gateway: http://localhost:5000/docs
- Auth Service: http://localhost:5001/docs
- Policy Service: http://localhost:5002/docs
- Claim Service: http://localhost:5003/docs

## Test the Application

1. Open http://localhost:3000
2. Login with admin credentials: admin@insurance.com / admin123
3. Explore the dashboard, create policies, and manage claims
4. Logout and login as a regular user to see role-based differences

## Viewing Database Data

### Quick View (Recommended)
```bash
python3 view-db.py
```
This shows all tables in a formatted, easy-to-read format.

### Alternative Methods

**Using shell script:**
```bash
./view-db.sh
```

**Using SQLite directly:**
```bash
# Interactive shell
sqlite3 database/insurance.db

# Or run queries directly
sqlite3 -header -column database/insurance.db "SELECT * FROM users;"
sqlite3 -header -column database/insurance.db "SELECT * FROM policies;"
sqlite3 -header -column database/insurance.db "SELECT * FROM claims;"
```

**View with joins:**
```bash
# Policies with user info
sqlite3 -header -column database/insurance.db "SELECT p.*, u.email FROM policies p JOIN users u ON p.user_id = u.id;"

# Claims with policy and user info
sqlite3 -header -column database/insurance.db "SELECT c.*, p.policy_number, u.email FROM claims c JOIN policies p ON c.policy_id = p.id JOIN users u ON c.user_id = u.id;"
```

For more details, see the "Viewing Database Data" section in the main README.md.

## Troubleshooting

### Port Already in Use
If a port is already in use, you can:
- Stop the process using that port
- Or change the port in the respective `app.py` file

### Database Errors
If you encounter database errors:
- Delete `database/insurance.db` and run `python backend/init_db.py` again

### CORS Errors
Make sure all backend services have CORS enabled (already configured in the code)

### Module Not Found
Make sure you've installed all dependencies:
- Backend: `pip install -r requirements.txt` in each service directory
- Frontend: `npm install` in the frontend directory

