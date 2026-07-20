from flask import Blueprint, request, jsonify, current_app
from app.models.route_check import SafeRoute
from app.utils import verify_token

bp = Blueprint('route', __name__, url_prefix='/api/routes')

def get_user_id_from_request():
    """Extract and verify user ID from request."""
    token = None
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(' ')[1]
        except:
            return None, jsonify({'error': 'Format token tidak valid'}), 401
    
    if not token:
        return None, jsonify({'error': 'Token diperlukan'}), 401
    
    user_id, error = verify_token(token)
    if error:
        return None, jsonify({'error': error}), 401
    
    return user_id, None, None

@bp.route('', methods=['GET'])
def get_all_routes():
    """Get all active safe routes."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    routes = SafeRoute.get_all_routes(current_app.mongo_db)
    
    # Convert ObjectId to string
    for route in routes:
        route['_id'] = str(route['_id'])
        if route.get('created_at'):
            route['created_at'] = route['created_at'].isoformat()
    
    return jsonify({
        'routes': routes,
        'total': len(routes)
    }), 200

@bp.route('/<route_id>', methods=['GET'])
def get_route(route_id):
    """Get route details."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    route = SafeRoute.get_route(current_app.mongo_db, route_id)
    
    if not route:
        return jsonify({'error': 'Rute tidak ditemukan'}), 404
    
    route['_id'] = str(route['_id'])
    if route.get('created_at'):
        route['created_at'] = route['created_at'].isoformat()
    
    return jsonify({'route': route}), 200

@bp.route('/safe-for-weight/<float:weight>', methods=['GET'])
def get_safe_routes_for_weight(weight):
    """Get all safe routes for a given vehicle weight."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    if weight <= 0:
        return jsonify({'error': 'Berat kendaraan harus lebih dari 0'}), 400
    
    routes = SafeRoute.find_safe_routes(current_app.mongo_db, weight)
    
    # Convert ObjectId to string
    for route in routes:
        route['_id'] = str(route['_id'])
        if route.get('created_at'):
            route['created_at'] = route['created_at'].isoformat()
    
    return jsonify({
        'vehicle_weight': weight,
        'safe_routes': routes,
        'total': len(routes)
    }), 200

@bp.route('/create', methods=['POST'])
def create_route():
    """Create a new safe route (admin only - for demonstration, anyone authenticated can do this)."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    data = request.get_json()
    
    # Validation
    required_fields = ['route_name', 'start_location', 'end_location', 'coordinates', 'max_weight']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Semua field diperlukan: ' + ', '.join(required_fields)}), 400
    
    if not isinstance(data['coordinates'], list) or len(data['coordinates']) < 2:
        return jsonify({'error': 'Koordinat harus berisi minimal 2 titik [lat, lng]'}), 400
    
    try:
        max_weight = float(data['max_weight'])
    except:
        return jsonify({'error': 'Max weight harus angka'}), 400
    
    route_id, message = SafeRoute.create_route(
        current_app.mongo_db,
        data['route_name'],
        data['start_location'],
        data['end_location'],
        data['coordinates'],
        max_weight,
        data.get('description', '')
    )
    
    if not route_id:
        return jsonify({'error': message}), 400
    
    return jsonify({
        'message': message,
        'route_id': route_id
    }), 201
