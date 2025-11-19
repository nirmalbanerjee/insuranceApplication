"""
Policy Microservice
Handles insurance policy CRUD operations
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
        "title": "Policy Service API",
        "description": "API for insurance policy CRUD operations",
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
    return jsonify({'status': 'healthy', 'service': 'policy-service'}), 200

@app.route('/policies', methods=['GET'])
@require_auth
def get_policies():
    """Get all policies (admin) or user's policies"""
    try:
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        with get_db_connection() as conn:
            if role == 'admin':
                policies = conn.execute(
                    '''SELECT p.*, u.username, u.email 
                       FROM policies p 
                       JOIN users u ON p.user_id = u.id 
                       ORDER BY p.created_at DESC'''
                ).fetchall()
            else:
                policies = conn.execute(
                    'SELECT * FROM policies WHERE user_id = ? ORDER BY created_at DESC',
                    (user_id,)
                ).fetchall()
            
            return jsonify({
                'policies': [dict(policy) for policy in policies]
            }), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/policies/<int:policy_id>', methods=['GET'])
@require_auth
def get_policy(policy_id):
    """Get a specific policy"""
    try:
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        with get_db_connection() as conn:
            if role == 'admin':
                policy = conn.execute(
                    '''SELECT p.*, u.username, u.email 
                       FROM policies p 
                       JOIN users u ON p.user_id = u.id 
                       WHERE p.id = ?''',
                    (policy_id,)
                ).fetchone()
            else:
                policy = conn.execute(
                    'SELECT * FROM policies WHERE id = ? AND user_id = ?',
                    (policy_id, user_id)
                ).fetchone()
            
            if not policy:
                return jsonify({'error': 'Policy not found'}), 404
            
            return jsonify(dict(policy)), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/policies', methods=['POST'])
@require_auth
def create_policy():
    """Create a new policy"""
    try:
        data = request.get_json()
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        # Admin can create policies for any user, users can only create for themselves
        policy_user_id = data.get('user_id', user_id)
        if role != 'admin' and policy_user_id != user_id:
            return jsonify({'error': 'Cannot create policy for another user'}), 403
        
        policy_number = data.get('policy_number')
        policy_type = data.get('policy_type')
        coverage_amount = data.get('coverage_amount')
        premium_amount = data.get('premium_amount')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        status = data.get('status', 'active')
        
        if not all([policy_number, policy_type, coverage_amount, premium_amount, start_date, end_date]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        with get_db_connection() as conn:
            # Check if policy number already exists
            existing = conn.execute(
                'SELECT id FROM policies WHERE policy_number = ?',
                (policy_number,)
            ).fetchone()
            
            if existing:
                return jsonify({'error': 'Policy number already exists'}), 400
            
            cursor = conn.execute(
                '''INSERT INTO policies 
                   (policy_number, policy_type, coverage_amount, premium_amount, 
                    start_date, end_date, status, user_id) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (policy_number, policy_type, coverage_amount, premium_amount,
                 start_date, end_date, status, policy_user_id)
            )
            
            policy_id = cursor.lastrowid
            policy = conn.execute(
                'SELECT * FROM policies WHERE id = ?',
                (policy_id,)
            ).fetchone()
            
            return jsonify(dict(policy)), 201
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/policies/<int:policy_id>', methods=['PUT'])
@require_auth
def update_policy(policy_id):
    """Update a policy"""
    try:
        data = request.get_json()
        user_id = request.current_user['user_id']
        role = request.current_user['role']
        
        with get_db_connection() as conn:
            # Check if policy exists and user has permission
            if role == 'admin':
                policy = conn.execute(
                    'SELECT * FROM policies WHERE id = ?',
                    (policy_id,)
                ).fetchone()
            else:
                policy = conn.execute(
                    'SELECT * FROM policies WHERE id = ? AND user_id = ?',
                    (policy_id, user_id)
                ).fetchone()
            
            if not policy:
                return jsonify({'error': 'Policy not found'}), 404
            
            # Update fields
            policy_number = data.get('policy_number', policy['policy_number'])
            policy_type = data.get('policy_type', policy['policy_type'])
            coverage_amount = data.get('coverage_amount', policy['coverage_amount'])
            premium_amount = data.get('premium_amount', policy['premium_amount'])
            start_date = data.get('start_date', policy['start_date'])
            end_date = data.get('end_date', policy['end_date'])
            status = data.get('status', policy['status'])
            
            # Check policy number uniqueness if changed
            if policy_number != policy['policy_number']:
                existing = conn.execute(
                    'SELECT id FROM policies WHERE policy_number = ? AND id != ?',
                    (policy_number, policy_id)
                ).fetchone()
                if existing:
                    return jsonify({'error': 'Policy number already exists'}), 400
            
            conn.execute(
                '''UPDATE policies 
                   SET policy_number = ?, policy_type = ?, coverage_amount = ?, 
                       premium_amount = ?, start_date = ?, end_date = ?, 
                       status = ?, updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?''',
                (policy_number, policy_type, coverage_amount, premium_amount,
                 start_date, end_date, status, policy_id)
            )
            
            updated_policy = conn.execute(
                'SELECT * FROM policies WHERE id = ?',
                (policy_id,)
            ).fetchone()
            
            return jsonify(dict(updated_policy)), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/policies/<int:policy_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_policy(policy_id):
    """Delete a policy (admin only)"""
    try:
        with get_db_connection() as conn:
            policy = conn.execute(
                'SELECT * FROM policies WHERE id = ?',
                (policy_id,)
            ).fetchone()
            
            if not policy:
                return jsonify({'error': 'Policy not found'}), 404
            
            conn.execute('DELETE FROM policies WHERE id = ?', (policy_id,))
            
            return jsonify({'message': 'Policy deleted successfully'}), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)

