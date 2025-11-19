#!/bin/bash
# Simple test script to verify the start script works

echo "Testing start-services.sh..."
echo ""

# Check if script exists
if [ ! -f "./start-services.sh" ]; then
    echo "ERROR: start-services.sh not found in current directory"
    echo "Current directory: $(pwd)"
    exit 1
fi

# Check if script is executable
if [ ! -x "./start-services.sh" ]; then
    echo "Making script executable..."
    chmod +x ./start-services.sh
fi

echo "Script exists and is executable"
echo "Running: ./start-services.sh"
echo ""

# Run the script
./start-services.sh

