# Simple Insurance Application

A three-tier microservices-based insurance application with React frontend and Python backend.

## Architecture

### Microservices
- **auth-service**: Handles authentication, registration, and JWT token management
- **policy-service**: Manages insurance policy CRUD operations
- **claim-service**: Manages insurance claims CRUD operations
- **api-gateway**: Routes requests to appropriate microservices

### Technology Stack
- **Frontend**: React with React Router
- **Backend**: Python (Flask/FastAPI)
- **Database**: SQLite (easily switchable to PostgreSQL/MySQL)
- **Authentication**: JWT tokens
- **Documentation**: OpenAPI/Swagger

## Project Structure

```
aSimpleInsuranceApp/
├── backend/
│   ├── auth-service/
│   ├── policy-service/
│   ├── claim-service/
│   └── api-gateway/
├── frontend/
│   └── src/
├── database/
│   └── init.sql
└── README.md
```

## Setup Instructions

### Backend Setup

1. Navigate to each microservice directory
2. Create virtual environment: `python -m venv venv`
3. Activate virtual environment: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run each service:
   - `python auth-service/app.py` (Port 5001)
   - `python policy-service/app.py` (Port 5002)
   - `python claim-service/app.py` (Port 5003)
   - `python api-gateway/app.py` (Port 5000)

### Frontend Setup

1. Navigate to frontend directory: `cd frontend`
2. Install dependencies: `npm install`
3. Start development server: `npm start`

## API Documentation

Once services are running, access Swagger documentation at:
- Auth Service: http://localhost:5001/docs
- Policy Service: http://localhost:5002/docs
- Claim Service: http://localhost:5003/docs
- API Gateway: http://localhost:5000/docs

## Default Credentials

After running the database initialization script:
- **Admin**: admin@insurance.com / admin123
- **User**: user@insurance.com / user123

To create default users, run:
```bash
cd backend
python init_db.py
```

To add sample data (policies and claims) for testing:
```bash
python3 backend/add_sample_data.py
```

This will add:
- 6 sample policies (Health, Auto, Home, Life, Travel)
- 7 sample claims with various statuses
- Data for both admin and regular users

## Features

- User registration and authentication
- Role-based access control (Admin & User)
- Insurance policy management (CRUD)
- Claims management (CRUD)
- RESTful API with OpenAPI documentation
- Loosely coupled microservices architecture

## Viewing Database Data

There are several ways to view the data in the SQLite database:

### Method 1: Python Script (Recommended)
```bash
python3 view-db.py
```
This displays all tables (users, policies, claims) in a formatted, easy-to-read format with statistics.

### Method 2: Shell Script
```bash
./view-db.sh
```
Shows a formatted summary of all database contents.

### Method 3: SQLite Command Line

**View all tables:**
```bash
sqlite3 database/insurance.db ".tables"
```

**View users:**
```bash
sqlite3 database/insurance.db "SELECT * FROM users;"
```

**View policies (formatted):**
```bash
sqlite3 -header -column database/insurance.db "SELECT * FROM policies;"
```

**View claims (formatted):**
```bash
sqlite3 -header -column database/insurance.db "SELECT * FROM claims;"
```

**Interactive SQLite shell:**
```bash
sqlite3 database/insurance.db
```
Then run SQL queries:
```sql
SELECT * FROM users;
SELECT * FROM policies;
SELECT * FROM claims;
.exit
```

### Method 4: Custom Queries

**View policies with user information:**
```bash
sqlite3 -header -column database/insurance.db "SELECT p.*, u.email, u.username FROM policies p JOIN users u ON p.user_id = u.id;"
```

**View claims with policy and user information:**
```bash
sqlite3 -header -column database/insurance.db "SELECT c.*, p.policy_number, u.email FROM claims c JOIN policies p ON c.policy_id = p.id JOIN users u ON c.user_id = u.id;"
```

**Get record counts:**
```bash
sqlite3 database/insurance.db "SELECT 'Users' as table_name, COUNT(*) as count FROM users UNION SELECT 'Policies', COUNT(*) FROM policies UNION SELECT 'Claims', COUNT(*) FROM claims;"
```

### Method 5: GUI Tools

For a visual interface, you can use:
- **DB Browser for SQLite** (free, cross-platform)
- **TablePlus** (Mac/Windows, free trial)
- **DBeaver** (free, cross-platform)

Simply open `database/insurance.db` with any of these tools.

For more detailed database documentation, see [DATABASE.md](DATABASE.md).

