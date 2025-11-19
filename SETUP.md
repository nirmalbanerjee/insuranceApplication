# Setup Guide - Step by Step

## Issue: Script runs but services fail

If the script runs but services don't start properly, it's usually because dependencies aren't installed. Follow these steps:

## Step 1: Install Dependencies for Each Service

You need to install Python packages for each microservice. Here's how:

### Option A: Install for each service individually

```bash
# Auth Service
cd backend/auth-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ../..

# Policy Service
cd backend/policy-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ../..

# Claim Service
cd backend/claim-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ../..

# API Gateway
cd backend/api-gateway
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ../..
```

### Option B: Quick install script

Run this in your terminal:

```bash
for service in auth-service policy-service claim-service api-gateway; do
    echo "Setting up $service..."
    cd backend/$service
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    deactivate
    cd ../..
done
echo "All services set up!"
```

## Step 2: Initialize Database

```bash
cd backend
python3 init_db.py
cd ..
```

## Step 3: Run the Start Script

Now you can run:

```bash
./start-services.sh
```

The script will now:
- ✓ Detect python3 automatically
- ✓ Activate virtual environments
- ✓ Show detailed progress
- ✓ Check if services are healthy
- ✓ Display helpful error messages

## Troubleshooting

### If you see "Flask not found" warnings:

The dependencies aren't installed. Go back to Step 1.

### If you see "Port already in use":

Stop existing services:
```bash
./stop-services.sh
```

Or manually:
```bash
lsof -ti:5000 | xargs kill
lsof -ti:5001 | xargs kill
lsof -ti:5002 | xargs kill
lsof -ti:5003 | xargs kill
```

### If services start but fail immediately:

Check the log files:
```bash
cat backend/auth-service/Auth\ Service.log
cat backend/policy-service/Policy\ Service.log
cat backend/claim-service/Claim\ Service.log
cat backend/api-gateway/API\ Gateway.log
```

### Common Issues:

1. **ModuleNotFoundError**: Dependencies not installed - run Step 1
2. **Port in use**: Another service is using the port - stop it first
3. **Database error**: Run `python3 backend/init_db.py`
4. **Permission denied**: Make script executable: `chmod +x start-services.sh`

## Verify Services Are Running

After starting, check:
- http://localhost:5000/health (API Gateway)
- http://localhost:5001/health (Auth Service)
- http://localhost:5002/health (Policy Service)
- http://localhost:5003/health (Claim Service)

All should return: `{"status":"healthy",...}`

