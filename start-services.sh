#!/bin/bash

# Script to start all backend services
# Usage: ./start-services.sh

# Ensure output is visible immediately
echo "=========================================="
echo "Insurance App - Service Startup Script"
echo "=========================================="
echo "Started at: $(date)"
echo ""

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Working directory: $SCRIPT_DIR"
echo ""

# Detect Python command
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "ERROR: Python not found. Please install Python 3.8 or higher."
    exit 1
fi

echo "Using Python: $PYTHON_CMD"
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1)
echo "Python version: $PYTHON_VERSION"
echo ""
echo "Starting Insurance App Services..."
echo ""

# Function to start a service
start_service() {
    local service_name=$1
    local service_dir=$2
    local port=$3
    
    echo "=========================================="
    echo "Starting $service_name on port $port..."
    echo "=========================================="
    
    # Check if service directory exists
    if [ ! -d "$SCRIPT_DIR/$service_dir" ]; then
        echo "ERROR: Directory $service_dir does not exist!"
        return 1
    fi
    
    cd "$SCRIPT_DIR/$service_dir" || {
        echo "ERROR: Cannot change to directory $service_dir"
        return 1
    }
    
    # Check if app.py exists
    if [ ! -f "app.py" ]; then
        echo "ERROR: app.py not found in $service_dir"
        cd "$SCRIPT_DIR"
        return 1
    fi
    
    # Check if virtual environment exists and activate it
    if [ -d "venv" ]; then
        echo "Activating virtual environment..."
        source venv/bin/activate
        PYTHON_CMD="python"  # Use python from venv
    else
        echo "No virtual environment found, using system Python"
    fi
    
    # Check if dependencies are installed
    if ! $PYTHON_CMD -c "import flask" 2>/dev/null; then
        echo "WARNING: Flask not found. Dependencies may not be installed for $service_name"
        echo "Run: cd $service_dir && $PYTHON_CMD -m pip install -r requirements.txt"
        echo "Continuing anyway..."
    fi
    
    # Check if port is already in use
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        echo "WARNING: Port $port is already in use!"
        echo "You may need to stop the existing service first."
    fi
    
    # Start the service in background
    echo "Executing: $PYTHON_CMD app.py"
    $PYTHON_CMD app.py > "${service_name}.log" 2>&1 &
    local pid=$!
    local exit_code=$?
    
    # Give it a moment to start
    sleep 1
    
    # Check if process is still running
    if ps -p $pid > /dev/null 2>&1; then
        echo "✓ $service_name started successfully with PID: $pid"
        echo "$pid" > "${service_name}.pid"
        echo "  Log file: ${service_name}.log"
    else
        echo "✗ Failed to start $service_name (process exited immediately)"
        echo "  Exit code: $exit_code"
        echo "  Check ${service_name}.log for errors:"
        if [ -f "${service_name}.log" ]; then
            tail -10 "${service_name}.log" | sed 's/^/    /'
        fi
        cd "$SCRIPT_DIR"
        return 1
    fi
    
    cd "$SCRIPT_DIR"
    return 0
}

# Start Auth Service
if start_service "Auth Service" "backend/auth-service" "5001"; then
    AUTH_PID=$(cat backend/auth-service/Auth\ Service.pid 2>/dev/null)
else
    AUTH_PID=""
    echo "Failed to start Auth Service"
fi

# Wait a moment before starting next service
sleep 2

# Start Policy Service
if start_service "Policy Service" "backend/policy-service" "5002"; then
    POLICY_PID=$(cat backend/policy-service/Policy\ Service.pid 2>/dev/null)
else
    POLICY_PID=""
    echo "Failed to start Policy Service"
fi

sleep 2

# Start Claim Service
if start_service "Claim Service" "backend/claim-service" "5003"; then
    CLAIM_PID=$(cat backend/claim-service/Claim\ Service.pid 2>/dev/null)
else
    CLAIM_PID=""
    echo "Failed to start Claim Service"
fi

sleep 2

# Start API Gateway
if start_service "API Gateway" "backend/api-gateway" "5000"; then
    GATEWAY_PID=$(cat backend/api-gateway/API\ Gateway.pid 2>/dev/null)
else
    GATEWAY_PID=""
    echo "Failed to start API Gateway"
fi

echo ""
echo "=========================================="
echo "Service Startup Summary"
echo "=========================================="
[ ! -z "$AUTH_PID" ] && echo "✓ Auth Service PID: $AUTH_PID (Port 5001)" || echo "✗ Auth Service: FAILED"
[ ! -z "$POLICY_PID" ] && echo "✓ Policy Service PID: $POLICY_PID (Port 5002)" || echo "✗ Policy Service: FAILED"
[ ! -z "$CLAIM_PID" ] && echo "✓ Claim Service PID: $CLAIM_PID (Port 5003)" || echo "✗ Claim Service: FAILED"
[ ! -z "$GATEWAY_PID" ] && echo "✓ API Gateway PID: $GATEWAY_PID (Port 5000)" || echo "✗ API Gateway: FAILED"
echo ""
echo "Service logs are saved in each service directory:"
echo "  - backend/auth-service/Auth Service.log"
echo "  - backend/policy-service/Policy Service.log"
echo "  - backend/claim-service/Claim Service.log"
echo "  - backend/api-gateway/API Gateway.log"
echo ""
if [ ! -z "$AUTH_PID" ] && [ ! -z "$POLICY_PID" ] && [ ! -z "$CLAIM_PID" ] && [ ! -z "$GATEWAY_PID" ]; then
    echo "To stop all services, run:"
    echo "  kill $AUTH_PID $POLICY_PID $CLAIM_PID $GATEWAY_PID"
    echo ""
    echo "Or use the stop script: ./stop-services.sh"
    echo ""
    echo "Waiting for services to initialize..."
    sleep 3
else
    echo "WARNING: Some services failed to start. Check the logs above for details."
    echo ""
fi

# Check if services are running
echo ""
echo "Checking service health..."
for port in 5000 5001 5002 5003; do
    if curl -s http://localhost:$port/health > /dev/null 2>&1; then
        echo "✓ Service on port $port is healthy"
    else
        echo "✗ Service on port $port may not be ready yet"
    fi
done

echo ""
echo "Services are running! Access them at:"
echo "  - API Gateway: http://localhost:5000"
echo "  - Auth Service: http://localhost:5001"
echo "  - Policy Service: http://localhost:5002"
echo "  - Claim Service: http://localhost:5003"
echo ""
echo "API Documentation:"
echo "  - API Gateway: http://localhost:5000/docs"
echo "  - Auth Service: http://localhost:5001/docs"
echo "  - Policy Service: http://localhost:5002/docs"
echo "  - Claim Service: http://localhost:5003/docs"

