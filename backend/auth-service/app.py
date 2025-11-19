"""
Authentication Microservice
Handles user registration, login, and JWT token management
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from flasgger import Swagger
import sys
import os

# Add shared directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))
from database import get_db_connection, init_database
from auth_utils import generate_token

app = Flask(__name__)
CORS(app)

# Swagger documentation
swagger = Swagger(app, template={
    "swagger": "2.0",
    "info": {
        "title": "Authentication Service API",
        "description": "API for user authentication and registration",
        "version": "1.0.0"
    },
    "basePath": "/",
    "schemes": ["http", "https"]
})

# Initialize database
init_database()

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'auth-service'}), 200

@app.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - username
            - email
            - password
          properties:
            username:
              type: string
              description: Username
            email:
              type: string
              description: Email address
            password:
              type: string
              description: Password
            role:
              type: string
              enum: [user, admin]
              default: user
              description: User role
    responses:
      201:
        description: User registered successfully
      400:
        description: Bad request
      500:
        description: Server error
    """
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'user')  # Default to 'user', only admin can create admins
        
        if not username or not email or not password:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Validate role
        if role not in ['user', 'admin']:
            return jsonify({'error': 'Invalid role'}), 400
        
        with get_db_connection() as conn:
            # Check if user already exists
            existing = conn.execute(
                'SELECT id FROM users WHERE email = ? OR username = ?',
                (email, username)
            ).fetchone()
            
            if existing:
                return jsonify({'error': 'User already exists'}), 400
            
            # Create new user
            password_hash = generate_password_hash(password)
            cursor = conn.execute(
                'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
                (username, email, password_hash, role)
            )
            user_id = cursor.lastrowid
            
            return jsonify({
                'message': 'User registered successfully',
                'user_id': user_id,
                'username': username,
                'email': email,
                'role': role
            }), 201
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    """
    Login user and return JWT token
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - email
            - password
          properties:
            email:
              type: string
              description: Email address
            password:
              type: string
              description: Password
    responses:
      200:
        description: Login successful
      401:
        description: Invalid credentials
      400:
        description: Bad request
    """
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        with get_db_connection() as conn:
            user = conn.execute(
                'SELECT id, username, email, password_hash, role FROM users WHERE email = ?',
                (email,)
            ).fetchone()
            
            if not user or not check_password_hash(user['password_hash'], password):
                return jsonify({'error': 'Invalid credentials'}), 401
            
            token = generate_token(user['id'], user['username'], user['role'])
            
            return jsonify({
                'message': 'Login successful',
                'token': token,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'email': user['email'],
                    'role': user['role']
                }
            }), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get user information"""
    try:
        with get_db_connection() as conn:
            user = conn.execute(
                'SELECT id, username, email, role, created_at FROM users WHERE id = ?',
                (user_id,)
            ).fetchone()
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            return jsonify({
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'role': user['role'],
                'created_at': user['created_at']
            }), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)

