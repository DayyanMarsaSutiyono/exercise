import jwt
from functools import wraps
from flask import request, jsonify, current_app
from datetime import datetime, timedelta
from bson.objectid import ObjectId

def generate_token(user_id):
    """Generate JWT token."""
    payload = {
        'user_id': str(user_id),
        'exp': datetime.utcnow() + timedelta(hours=24),
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
    return token

def verify_token(token):
    """Verify JWT token."""
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload['user_id'], None
    except jwt.ExpiredSignatureError:
        return None, 'Token sudah kadaluarsa'
    except jwt.InvalidTokenError:
        return None, 'Token tidak valid'

def token_required(f):
    """Decorator for protecting routes."""
    @wraps(f)
    def decorated(*args, **kwargs):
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
        
        kwargs['user_id'] = user_id
        return f(*args, **kwargs)
    
    return decorated

def object_id_converter(obj):
    """Convert ObjectId to string for JSON serialization."""
    if isinstance(obj, ObjectId):
        return str(obj)
    raise TypeError(str(type(obj)) + ' is not JSON serializable')
