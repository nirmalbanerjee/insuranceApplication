# Backend Services

This directory contains the microservices for the Insurance Application.

## Services

### 1. Auth Service (Port 5001)
- User registration
- User login
- JWT token generation
- User profile retrieval

**Endpoints:**
- `POST /register` - Register new user
- `POST /login` - Login user
- `GET /users/<id>` - Get user by ID
- `GET /health` - Health check
- `GET /docs` - Swagger documentation

### 2. Policy Service (Port 5002)
- Insurance policy CRUD operations
- Role-based access control

**Endpoints:**
- `GET /policies` - Get all policies (user's policies or all if admin)
- `GET /policies/<id>` - Get policy by ID
- `POST /policies` - Create new policy
- `PUT /policies/<id>` - Update policy
- `DELETE /policies/<id>` - Delete policy (admin only)
- `GET /health` - Health check
- `GET /docs` - Swagger documentation

### 3. Claim Service (Port 5003)
- Insurance claim CRUD operations
- Role-based access control

**Endpoints:**
- `GET /claims` - Get all claims (user's claims or all if admin)
- `GET /claims/<id>` - Get claim by ID
- `POST /claims` - Create new claim
- `PUT /claims/<id>` - Update claim
- `DELETE /claims/<id>` - Delete claim (admin only)
- `GET /health` - Health check
- `GET /docs` - Swagger documentation

### 4. API Gateway (Port 5000)
- Routes requests to appropriate microservices
- Centralized authentication

**Endpoints:**
- All routes prefixed with `/api`
- `GET /health` - Health check
- `GET /docs` - Swagger documentation

## Setup

1. Create virtual environment for each service:
```bash
cd auth-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Repeat for each service (policy-service, claim-service, api-gateway)

3. Run services:
```bash
# Terminal 1
cd auth-service
python app.py

# Terminal 2
cd policy-service
python app.py

# Terminal 3
cd claim-service
python app.py

# Terminal 4
cd api-gateway
python app.py
```

## Environment Variables

You can set these environment variables:
- `JWT_SECRET_KEY` - Secret key for JWT tokens (default: 'your-secret-key-change-in-production')
- `AUTH_SERVICE_URL` - Auth service URL (default: http://localhost:5001)
- `POLICY_SERVICE_URL` - Policy service URL (default: http://localhost:5002)
- `CLAIM_SERVICE_URL` - Claim service URL (default: http://localhost:5003)

## Database

The database is automatically initialized on first run. The SQLite database file will be created at `database/insurance.db`.

To use PostgreSQL or MySQL, modify `backend/shared/database.py` to use the appropriate database adapter.

