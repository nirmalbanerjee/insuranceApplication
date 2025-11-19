#!/bin/bash
# Script to install all dependencies for all services

echo "=========================================="
echo "Installing Dependencies for All Services"
echo "=========================================="
echo ""

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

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
echo "Python version: $($PYTHON_CMD --version)"
echo ""

# Function to install dependencies for a service
install_service() {
    local service_name=$1
    local service_dir=$2
    
    echo "=========================================="
    echo "Installing: $service_name"
    echo "=========================================="
    
    if [ ! -d "$service_dir" ]; then
        echo "ERROR: Directory $service_dir does not exist!"
        return 1
    fi
    
    cd "$service_dir" || return 1
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        $PYTHON_CMD -m venv venv
    fi
    
    # Activate virtual environment
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    echo "Upgrading pip..."
    pip install --upgrade pip --quiet
    
    # Install requirements
    if [ -f "requirements.txt" ]; then
        echo "Installing dependencies from requirements.txt..."
        pip install -r requirements.txt
        if [ $? -eq 0 ]; then
            echo "✓ $service_name dependencies installed successfully"
        else
            echo "✗ Failed to install dependencies for $service_name"
            deactivate
            cd "$SCRIPT_DIR"
            return 1
        fi
    else
        echo "WARNING: requirements.txt not found in $service_dir"
    fi
    
    deactivate
    cd "$SCRIPT_DIR"
    echo ""
    return 0
}

# Install for each service
install_service "Auth Service" "backend/auth-service"
install_service "Policy Service" "backend/policy-service"
install_service "Claim Service" "backend/claim-service"
install_service "API Gateway" "backend/api-gateway"

echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Initialize database: cd backend && python3 init_db.py"
echo "2. Start services: ./start-services.sh"
echo ""

