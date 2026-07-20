from flask import Blueprint, request, jsonify, current_app
from app.models.user_vehicle import User
from app.utils import generate_token, object_id_converter
import json

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/register', methods=['POST'])
def register():
    """Register a new user."""
    data = request.get_json()
    
    # Validation
    required_fields = ['email', 'password', 'name']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Email, password, dan name diperlukan'}), 400
    
    if len(data['password']) < 6:
        return jsonify({'error': 'Password minimal 6 karakter'}), 400
    
    # Create user
    user_id, message = User.create_user(
        current_app.mongo_db,
        data['email'],
        data['password'],
        data['name'],
        data.get('user_type', 'public')
    )
    
    if not user_id:
        return jsonify({'error': message}), 400
    
    return jsonify({
        'message': message,
        'user_id': user_id
    }), 201

@bp.route('/login', methods=['POST'])
def login():
    """Login user."""
    data = request.get_json()
    
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email dan password diperlukan'}), 400
    
    user, error = User.authenticate(current_app.mongo_db, data['email'], data['password'])
    
    if error:
        return jsonify({'error': error}), 401
    
    # Generate token
    token = generate_token(user['_id'])
    
    return jsonify({
        'message': 'Login berhasil',
        'token': token,
        'user': {
            'user_id': str(user['_id']),
            'email': user['email'],
            'name': user['name'],
            'user_type': user['user_type']
        }
    }), 200

@bp.route('/profile', methods=['GET'])
def get_profile():
    """Get user profile."""
    from app.utils import token_required, verify_token
    
    token = None
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(' ')[1]
        except:
            return jsonify({'error': 'Format token tidak valid'}), 401
    
    if not token:
        return jsonify({'error': 'Token diperlukan'}), 401
    
    user_id, error = verify_token(token)
    if error:
        return jsonify({'error': error}), 401
    
    user = User.get_user(current_app.mongo_db, user_id)
    if not user:
        return jsonify({'error': 'User tidak ditemukan'}), 404
    
    return jsonify({
        'user_id': str(user['_id']),
        'email': user['email'],
        'name': user['name'],
        'user_type': user['user_type'],
        'phone': user.get('phone', ''),
        'company': user.get('company', ''),
        'created_at': user['created_at'].isoformat()
    }), 200

@bp.route('/profile', methods=['PUT'])
def update_profile():
    """Update user profile."""
    from app.utils import token_required, verify_token
    
    token = None
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(' ')[1]
        except:
            return jsonify({'error': 'Format token tidak valid'}), 401
    
    if not token:
        return jsonify({'error': 'Token diperlukan'}), 401
    
    user_id, error = verify_token(token)
    if error:
        return jsonify({'error': error}), 401
    
    data = request.get_json()
    
    # Only allow updating certain fields
    allowed_fields = ['name', 'phone', 'company']
    update_data = {field: data[field] for field in allowed_fields if field in data}
    
    if not update_data:
        return jsonify({'error': 'Tidak ada field yang diupdate'}), 400
    
    User.update_user_profile(current_app.mongo_db, user_id, **update_data)
    
    return jsonify({'message': 'Profil berhasil diupdate'}), 200
