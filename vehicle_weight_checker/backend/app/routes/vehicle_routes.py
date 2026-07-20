from flask import Blueprint, request, jsonify, current_app
from app.models.user_vehicle import Vehicle, User
from app.utils import verify_token
from bson.objectid import ObjectId

bp = Blueprint('vehicle', __name__, url_prefix='/api/vehicles')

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

@bp.route('/register', methods=['POST'])
def register_vehicle():
    """Register a new vehicle."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    data = request.get_json()
    
    # Validation
    required_fields = ['plate_number', 'vehicle_type', 'brand', 'year', 'capacity_weight']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Semua field diperlukan: ' + ', '.join(required_fields)}), 400
    
    try:
        capacity_weight = float(data['capacity_weight'])
        year = int(data['year'])
    except:
        return jsonify({'error': 'Kapasitas berat dan tahun harus angka'}), 400
    
    vehicle_id, message = Vehicle.create_vehicle(
        current_app.mongo_db,
        user_id,
        data['plate_number'],
        data['vehicle_type'],
        data['brand'],
        year,
        capacity_weight
    )
    
    if not vehicle_id:
        return jsonify({'error': message}), 400
    
    return jsonify({
        'message': message,
        'vehicle_id': vehicle_id
    }), 201

@bp.route('', methods=['GET'])
def get_user_vehicles():
    """Get all vehicles for current user."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    vehicles = Vehicle.get_user_vehicles(current_app.mongo_db, user_id)
    
    # Convert ObjectId to string
    for vehicle in vehicles:
        vehicle['_id'] = str(vehicle['_id'])
        vehicle['owner_id'] = str(vehicle['owner_id'])
        if vehicle.get('created_at'):
            vehicle['created_at'] = vehicle['created_at'].isoformat()
        if vehicle.get('last_check'):
            vehicle['last_check'] = vehicle['last_check'].isoformat()
    
    return jsonify({
        'vehicles': vehicles,
        'total': len(vehicles)
    }), 200

@bp.route('/<vehicle_id>', methods=['GET'])
def get_vehicle(vehicle_id):
    """Get vehicle details."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    vehicle = Vehicle.get_vehicle(current_app.mongo_db, vehicle_id)
    
    if not vehicle:
        return jsonify({'error': 'Kendaraan tidak ditemukan'}), 404
    
    # Check if user is owner (except for public users who can view any vehicle)
    user = User.get_user(current_app.mongo_db, user_id)
    if user['user_type'] == 'driver' and str(vehicle['owner_id']) != user_id:
        return jsonify({'error': 'Anda tidak memiliki akses ke kendaraan ini'}), 403
    
    vehicle['_id'] = str(vehicle['_id'])
    vehicle['owner_id'] = str(vehicle['owner_id'])
    if vehicle.get('created_at'):
        vehicle['created_at'] = vehicle['created_at'].isoformat()
    if vehicle.get('last_check'):
        vehicle['last_check'] = vehicle['last_check'].isoformat()
    
    return jsonify({'vehicle': vehicle}), 200

@bp.route('/<vehicle_id>', methods=['PUT'])
def update_vehicle(vehicle_id):
    """Update vehicle information."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    vehicle = Vehicle.get_vehicle(current_app.mongo_db, vehicle_id)
    
    if not vehicle:
        return jsonify({'error': 'Kendaraan tidak ditemukan'}), 404
    
    # Check ownership
    if str(vehicle['owner_id']) != user_id:
        return jsonify({'error': 'Anda tidak memiliki akses ke kendaraan ini'}), 403
    
    data = request.get_json()
    
    # Only allow updating certain fields
    allowed_fields = ['brand', 'year', 'capacity_weight', 'status']
    update_data = {field: data[field] for field in allowed_fields if field in data}
    
    if not update_data:
        return jsonify({'error': 'Tidak ada field yang diupdate'}), 400
    
    Vehicle.update_vehicle(current_app.mongo_db, vehicle_id, **update_data)
    
    return jsonify({'message': 'Kendaraan berhasil diupdate'}), 200

@bp.route('/search/<plate_number>', methods=['GET'])
def search_vehicle_by_plate(plate_number):
    """Search vehicle by plate number (accessible to all users)."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    vehicle = Vehicle.get_vehicle_by_plate(current_app.mongo_db, plate_number)
    
    if not vehicle:
        return jsonify({'error': 'Kendaraan tidak ditemukan'}), 404
    
    vehicle['_id'] = str(vehicle['_id'])
    vehicle['owner_id'] = str(vehicle['owner_id'])
    if vehicle.get('created_at'):
        vehicle['created_at'] = vehicle['created_at'].isoformat()
    if vehicle.get('last_check'):
        vehicle['last_check'] = vehicle['last_check'].isoformat()
    
    return jsonify({'vehicle': vehicle}), 200
