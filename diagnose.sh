#!/bin/bash
# Diagnostic script to help identify why start-services.sh isn't working

echo "=== DIAGNOSTIC SCRIPT ==="
echo ""
echo "1. Checking current directory:"
pwd
echo ""

echo "2. Checking if start-services.sh exists:"
if [ -f "./start-services.sh" ]; then
    echo "   ✓ Found start-services.sh"
    ls -la start-services.sh
else
    echo "   ✗ start-services.sh NOT FOUND"
    echo "   Current directory contents:"
    ls -la
    exit 1
fi
echo ""

echo "3. Checking script permissions:"
if [ -x "./start-services.sh" ]; then
    echo "   ✓ Script is executable"
else
    echo "   ✗ Script is NOT executable"
    echo "   Fixing permissions..."
    chmod +x start-services.sh
fi
echo ""

echo "4. Checking Python:"
if command -v python3 &> /dev/null; then
    echo "   ✓ python3 found: $(which python3)"
    python3 --version
else
    echo "   ✗ python3 NOT FOUND"
fi
echo ""

echo "5. Checking if services directories exist:"
for dir in backend/auth-service backend/policy-service backend/claim-service backend/api-gateway; do
    if [ -d "$dir" ]; then
        echo "   ✓ $dir exists"
        if [ -f "$dir/app.py" ]; then
            echo "      ✓ app.py found"
        else
            echo "      ✗ app.py NOT FOUND"
        fi
    else
        echo "   ✗ $dir NOT FOUND"
    fi
done
echo ""

echo "6. Testing script execution (first 10 lines):"
echo "   Running: head -20 start-services.sh"
head -20 start-services.sh
echo ""

echo "7. Attempting to run start-services.sh with verbose output:"
echo "   (This will show what's happening)"
echo ""
bash -x ./start-services.sh 2>&1 | head -30 &
DIAG_PID=$!
sleep 3
kill $DIAG_PID 2>/dev/null
wait $DIAG_PID 2>/dev/null
echo ""
echo "=== END DIAGNOSTIC ==="

