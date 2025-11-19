#!/bin/bash

# Script to stop all backend services

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Stopping Insurance App Services..."
echo ""

# Function to stop a service
stop_service() {
    local service_name=$1
    local service_dir=$2
    local pid_file="$SCRIPT_DIR/$service_dir/${service_name}.pid"
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p $pid > /dev/null 2>&1; then
            kill $pid 2>/dev/null
            echo "Stopped $service_name (PID: $pid)"
            rm "$pid_file"
        else
            echo "$service_name was not running"
            rm "$pid_file"
        fi
    else
        # Try to find and kill by port
        local port=$3
        local pid=$(lsof -ti:$port 2>/dev/null)
        if [ ! -z "$pid" ]; then
            kill $pid 2>/dev/null
            echo "Stopped $service_name on port $port"
        else
            echo "$service_name was not running"
        fi
    fi
}

# Stop all services
stop_service "Auth Service" "backend/auth-service" "5001"
stop_service "Policy Service" "backend/policy-service" "5002"
stop_service "Claim Service" "backend/claim-service" "5003"
stop_service "API Gateway" "backend/api-gateway" "5000"

echo ""
echo "All services stopped!"

