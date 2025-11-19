"""
API Gateway
Routes requests to appropriate microservices
"""
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from flasgger import Swagger
import requests
import sys
import os

# Add shared directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))
from auth_utils import require_auth

app = Flask(__name__)
CORS(app)

# Swagger documentation
swagger = Swagger(app, template={
    "swagger": "2.0",
    "info": {
        "title": "API Gateway",
        "description": "Gateway for routing requests to microservices",
        "version": "1.0.0"
    },
    "basePath": "/api",
    "schemes": ["http", "https"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header"
        }
    }
})

# Microservice URLs
AUTH_SERVICE_URL = os.environ.get('AUTH_SERVICE_URL', 'http://localhost:5001')
POLICY_SERVICE_URL = os.environ.get('POLICY_SERVICE_URL', 'http://localhost:5002')
CLAIM_SERVICE_URL = os.environ.get('CLAIM_SERVICE_URL', 'http://localhost:5003')

def proxy_request(service_url, path, method='GET', data=None, headers=None):
    """Proxy request to microservice"""
    try:
        url = f"{service_url}{path}"
        response = requests.request(
            method=method,
            url=url,
            json=data,
            headers=headers,
            timeout=10
        )
        # Remove content-encoding header to avoid issues
        response_headers = dict(response.headers)
        response_headers.pop('Content-Encoding', None)
        response_headers.pop('content-encoding', None)
        return Response(
            response.content,
            status=response.status_code,
            headers=response_headers,
            mimetype='application/json'
        )
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Service unavailable: {str(e)}'}), 503

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'api-gateway',
        'services': {
            'auth': AUTH_SERVICE_URL,
            'policy': POLICY_SERVICE_URL,
            'claim': CLAIM_SERVICE_URL
        }
    }), 200

# Auth service routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register endpoint"""
    return proxy_request(AUTH_SERVICE_URL, '/register', 'POST', request.get_json())

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login endpoint"""
    return proxy_request(AUTH_SERVICE_URL, '/login', 'POST', request.get_json())

@app.route('/api/auth/users/<int:user_id>', methods=['GET'])
@require_auth
def get_user(user_id):
    """Get user endpoint"""
    headers = {'Authorization': request.headers.get('Authorization')}
    return proxy_request(AUTH_SERVICE_URL, f'/users/{user_id}', 'GET', headers=headers)

# Policy service routes
@app.route('/api/policies', methods=['GET', 'POST'])
@require_auth
def policies():
    """Policy endpoints"""
    headers = {'Authorization': request.headers.get('Authorization')}
    method = request.method
    data = request.get_json() if method == 'POST' else None
    return proxy_request(POLICY_SERVICE_URL, '/policies', method, data, headers)

@app.route('/api/policies/<int:policy_id>', methods=['GET', 'PUT', 'DELETE'])
@require_auth
def policy(policy_id):
    """Policy detail endpoints"""
    headers = {'Authorization': request.headers.get('Authorization')}
    method = request.method
    data = request.get_json() if method == 'PUT' else None
    return proxy_request(POLICY_SERVICE_URL, f'/policies/{policy_id}', method, data, headers)

# Claim service routes
@app.route('/api/claims', methods=['GET', 'POST'])
@require_auth
def claims():
    """Claim endpoints"""
    headers = {'Authorization': request.headers.get('Authorization')}
    method = request.method
    data = request.get_json() if method == 'POST' else None
    return proxy_request(CLAIM_SERVICE_URL, '/claims', method, data, headers)

@app.route('/api/claims/<int:claim_id>', methods=['GET', 'PUT', 'DELETE'])
@require_auth
def claim(claim_id):
    """Claim detail endpoints"""
    headers = {'Authorization': request.headers.get('Authorization')}
    method = request.method
    data = request.get_json() if method == 'PUT' else None
    return proxy_request(CLAIM_SERVICE_URL, f'/claims/{claim_id}', method, data, headers)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5023, debug=True)

