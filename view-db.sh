#!/bin/bash
# Script to view database contents

DB_PATH="database/insurance.db"

if [ ! -f "$DB_PATH" ]; then
    echo "Database not found at $DB_PATH"
    exit 1
fi

echo "=========================================="
echo "Insurance Database Contents"
echo "=========================================="
echo ""

echo "--- USERS ---"
sqlite3 -header -column "$DB_PATH" "SELECT id, username, email, role, created_at FROM users;"
echo ""

echo "--- POLICIES ---"
sqlite3 -header -column "$DB_PATH" "SELECT p.id, p.policy_number, p.policy_type, p.coverage_amount, p.premium_amount, p.status, u.email as user_email FROM policies p JOIN users u ON p.user_id = u.id ORDER BY p.created_at DESC;"
echo ""

echo "--- CLAIMS ---"
sqlite3 -header -column "$DB_PATH" "SELECT c.id, c.claim_number, c.claim_type, c.claim_amount, c.claim_date, c.status, u.email as user_email, p.policy_number FROM claims c JOIN users u ON c.user_id = u.id JOIN policies p ON c.policy_id = p.id ORDER BY c.created_at DESC;"
echo ""

echo "=========================================="
echo "Database Statistics"
echo "=========================================="
echo "Total Users: $(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM users;")"
echo "Total Policies: $(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM policies;")"
echo "Total Claims: $(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM claims;")"
echo ""

