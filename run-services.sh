#!/bin/bash
# Alternative simple version that definitely shows output

clear
echo "=========================================="
echo "STARTING INSURANCE APP SERVICES"
echo "=========================================="
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Make sure we're in the right place
cd "$(dirname "$0")"

# Start services one by one with visible output
echo ">>> Starting Auth Service (Port 5001)..."
cd backend/auth-service
if [ -d "venv" ]; then
    source venv/bin/activate
    python app.py &
else
    python3 app.py &
fi
AUTH_PID=$!
echo "Auth Service PID: $AUTH_PID"
cd ../..
sleep 2

echo ""
echo ">>> Starting Policy Service (Port 5002)..."
cd backend/policy-service
if [ -d "venv" ]; then
    source venv/bin/activate
    python app.py &
else
    python3 app.py &
fi
POLICY_PID=$!
echo "Policy Service PID: $POLICY_PID"
cd ../..
sleep 2

echo ""
echo ">>> Starting Claim Service (Port 5003)..."
cd backend/claim-service
if [ -d "venv" ]; then
    source venv/bin/activate
    python app.py &
else
    python3 app.py &
fi
CLAIM_PID=$!
echo "Claim Service PID: $CLAIM_PID"
cd ../..
sleep 2

echo ""
echo ">>> Starting API Gateway (Port 5000)..."
cd backend/api-gateway
if [ -d "venv" ]; then
    source venv/bin/activate
    python app.py &
else
    python3 app.py &
fi
GATEWAY_PID=$!
echo "API Gateway PID: $GATEWAY_PID"
cd ../..

echo ""
echo "=========================================="
echo "ALL SERVICES STARTED!"
echo "=========================================="
echo ""
echo "Service PIDs:"
echo "  Auth Service:    $AUTH_PID (Port 5001)"
echo "  Policy Service:  $POLICY_PID (Port 5002)"
echo "  Claim Service:   $CLAIM_PID (Port 5003)"
echo "  API Gateway:     $GATEWAY_PID (Port 5000)"
echo ""
echo "To stop all services, run:"
echo "  kill $AUTH_PID $POLICY_PID $CLAIM_PID $GATEWAY_PID"
echo ""
echo "Or press Ctrl+C and run: ./stop-services.sh"
echo ""
echo "Waiting... (Press Ctrl+C to stop)"
echo ""

# Wait for user interrupt
trap "echo ''; echo 'Stopping services...'; kill $AUTH_PID $POLICY_PID $CLAIM_PID $GATEWAY_PID 2>/dev/null; exit" INT

# Keep script running
while true; do
    sleep 1
done

