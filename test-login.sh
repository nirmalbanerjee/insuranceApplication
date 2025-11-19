#!/bin/bash
# Test login endpoint

echo "Testing login endpoint..."
echo ""

# Test direct auth service
echo "1. Testing Auth Service directly (port 5001):"
curl -s -X POST http://localhost:5001/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@insurance.com","password":"admin123"}' | python3 -m json.tool

echo ""
echo ""

# Test through API gateway
echo "2. Testing through API Gateway (port 5000):"
curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@insurance.com","password":"admin123"}' | python3 -m json.tool

echo ""
echo ""

# Check database
echo "3. Checking database:"
sqlite3 database/insurance.db "SELECT email, username, role FROM users;" 2>&1

