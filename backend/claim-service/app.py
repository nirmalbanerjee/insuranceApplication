"""
Claim Microservice
Handles insurance claim CRUD operations
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from flasgger import Swagger
import sys
import os
from datetime import datetime

# Add shared directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))
from database import get_db_connection, init_database
from auth_utils import require_auth, require_role

app = Flask(__name__)
CORS(app)

# Swagger documentation
swagger = Swagger(app, template={
    "swagger": "2.0",
    "info": {
        "title": "Claim Service API",
        "description": "API for insurance claim CRUD operations",
        "version": "1.0.0"
    },
    "basePath": "/",
    "schemes": ["http", "https"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header"
        }
    }
})

# Initialize database
init_database()

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'claim-service'}), 200

@app.route('/claims', methods=['GET'])
@require_auth
def get_claims():
    """Get all claims (admin) or user's claims"""
    try:
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        with get_db_connection() as conn:
            if role == 'admin':
                claims = conn.execute(
                    '''SELECT c.*, u.username, u.email, p.policy_number 
                       FROM claims c 
                       JOIN users u ON c.user_id = u.id 
                       JOIN policies p ON c.policy_id = p.id 
                       ORDER BY c.created_at DESC'''
                ).fetchall()
            else:
                claims = conn.execute(
                    '''SELECT c.*, p.policy_number 
                       FROM claims c 
                       JOIN policies p ON c.policy_id = p.id 
                       WHERE c.user_id = ? 
                       ORDER BY c.created_at DESC''',
                    (user_id,)
                ).fetchall()
            
            return jsonify({
                'claims': [dict(claim) for claim in claims]
            }), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/claims/<int:claim_id>', methods=['GET'])
@require_auth
def get_claim(claim_id):
    """Get a specific claim"""
    try:
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        with get_db_connection() as conn:
            if role == 'admin':
                claim = conn.execute(
                    '''SELECT c.*, u.username, u.email, p.policy_number 
                       FROM claims c 
                       JOIN users u ON c.user_id = u.id 
                       JOIN policies p ON c.policy_id = p.id 
                       WHERE c.id = ?''',
                    (claim_id,)
                ).fetchone()
            else:
                claim = conn.execute(
                    '''SELECT c.*, p.policy_number 
                       FROM claims c 
                       JOIN policies p ON c.policy_id = p.id 
                       WHERE c.id = ? AND c.user_id = ?''',
                    (claim_id, user_id)
                ).fetchone()
            
            if not claim:
                return jsonify({'error': 'Claim not found'}), 404
            
            return jsonify(dict(claim)), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/claims', methods=['POST'])
@require_auth
def create_claim():
    """Create a new claim"""
    try:
        data = request.get_json()
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        # Admin can create claims for any user, users can only create for themselves
        claim_user_id = data.get('user_id', user_id)
        if role != 'admin' and claim_user_id != user_id:
            return jsonify({'error': 'Cannot create claim for another user'}), 403
        
        claim_number = data.get('claim_number')
        policy_id = data.get('policy_id')
        claim_type = data.get('claim_type')
        claim_amount = data.get('claim_amount')
        claim_date = data.get('claim_date')
        description = data.get('description', '')
        status = data.get('status', 'pending')
        
        if not all([claim_number, policy_id, claim_type, claim_amount, claim_date]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        with get_db_connection() as conn:
            # Verify policy exists and belongs to user (if not admin)
            policy = conn.execute(
                'SELECT * FROM policies WHERE id = ?',
                (policy_id,)
            ).fetchone()
            
            if not policy:
                return jsonify({'error': 'Policy not found'}), 404
            
            if role != 'admin' and policy['user_id'] != user_id:
                return jsonify({'error': 'Policy does not belong to user'}), 403
            
            # Check if claim number already exists
            existing = conn.execute(
                'SELECT id FROM claims WHERE claim_number = ?',
                (claim_number,)
            ).fetchone()
            
            if existing:
                return jsonify({'error': 'Claim number already exists'}), 400
            
            cursor = conn.execute(
                '''INSERT INTO claims 
                   (claim_number, policy_id, claim_type, claim_amount, 
                    claim_date, description, status, user_id) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (claim_number, policy_id, claim_type, claim_amount,
                 claim_date, description, status, claim_user_id)
            )
            
            claim_id = cursor.lastrowid
            claim = conn.execute(
                '''SELECT c.*, p.policy_number 
                   FROM claims c 
                   JOIN policies p ON c.policy_id = p.id 
                   WHERE c.id = ?''',
                (claim_id,)
            ).fetchone()
            
            return jsonify(dict(claim)), 201
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/claims/<int:claim_id>', methods=['PUT'])
@require_auth
def update_claim(claim_id):
    """Update a claim"""
    try:
        data = request.get_json()
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        with get_db_connection() as conn:
            # Check if claim exists and user has permission
            if role == 'admin':
                claim = conn.execute(
                    'SELECT * FROM claims WHERE id = ?',
                    (claim_id,)
                ).fetchone()
            else:
                claim = conn.execute(
                    'SELECT * FROM claims WHERE id = ? AND user_id = ?',
                    (claim_id, user_id)
                ).fetchone()
            
            if not claim:
                return jsonify({'error': 'Claim not found'}), 404
            
            # Update fields
            claim_number = data.get('claim_number', claim['claim_number'])
            claim_type = data.get('claim_type', claim['claim_type'])
            claim_amount = data.get('claim_amount', claim['claim_amount'])
            claim_date = data.get('claim_date', claim['claim_date'])
            description = data.get('description', claim['description'])
            status = data.get('status', claim['status'])
            
            # Only admin can change status
            if role != 'admin' and 'status' in data:
                return jsonify({'error': 'Only admin can change claim status'}), 403
            
            # Check claim number uniqueness if changed
            if claim_number != claim['claim_number']:
                existing = conn.execute(
                    'SELECT id FROM claims WHERE claim_number = ? AND id != ?',
                    (claim_number, claim_id)
                ).fetchone()
                if existing:
                    return jsonify({'error': 'Claim number already exists'}), 400
            
            conn.execute(
                '''UPDATE claims 
                   SET claim_number = ?, claim_type = ?, claim_amount = ?, 
                       claim_date = ?, description = ?, status = ?, 
                       updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?''',
                (claim_number, claim_type, claim_amount, claim_date,
                 description, status, claim_id)
            )
            
            updated_claim = conn.execute(
                '''SELECT c.*, p.policy_number 
                   FROM claims c 
                   JOIN policies p ON c.policy_id = p.id 
                   WHERE c.id = ?''',
                (claim_id,)
            ).fetchone()
            
            return jsonify(dict(updated_claim)), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/claims/<int:claim_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_claim(claim_id):
    """Delete a claim (admin only)"""
    try:
        with get_db_connection() as conn:
            claim = conn.execute(
                'SELECT * FROM claims WHERE id = ?',
                (claim_id,)
            ).fetchone()
            
            if not claim:
                return jsonify({'error': 'Claim not found'}), 404
            
            conn.execute('DELETE FROM claims WHERE id = ?', (claim_id,))
            
            return jsonify({'message': 'Claim deleted successfully'}), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)

