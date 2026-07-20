from flask import Blueprint, request, jsonify, current_app
from app.models.route_check import CheckResult
from app.models.user_vehicle import Vehicle, User
from app.utils import verify_token
from config import config

bp = Blueprint('check', __name__, url_prefix='/api/checks')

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

@bp.route('/vehicle/<vehicle_id>', methods=['POST'])
def check_vehicle_weight(vehicle_id):
    """Check weight of a vehicle."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    data = request.get_json()
    
    # Validation
    if 'actual_weight' not in data or 'location' not in data:
        return jsonify({'error': 'actual_weight dan location diperlukan'}), 400
    
    try:
        actual_weight = float(data['actual_weight'])
    except:
        return jsonify({'error': 'actual_weight harus angka'}), 400
    
    if actual_weight <= 0:
        return jsonify({'error': 'Berat harus lebih dari 0'}), 400
    
    # Get vehicle
    vehicle = Vehicle.get_vehicle(current_app.mongo_db, vehicle_id)
    if not vehicle:
        return jsonify({'error': 'Kendaraan tidak ditemukan'}), 404
    
    # Check if overload
    capacity = vehicle['capacity_weight']
    is_overload = actual_weight > capacity
    
    # Create check result
    check_id = CheckResult.create_check(
        current_app.mongo_db,
        vehicle_id,
        user_id,
        actual_weight,
        capacity,
        data['location'],
        is_overload
    )
    
    # Get the created check result
    check = CheckResult.get_check(current_app.mongo_db, check_id)
    
    # Convert ObjectId to string
    check['_id'] = str(check['_id'])
    check['vehicle_id'] = str(check['vehicle_id'])
    check['user_id'] = str(check['user_id'])
    if check.get('timestamp'):
        check['timestamp'] = check['timestamp'].isoformat()
    
    # Prepare response
    response = {
        'message': 'Pemeriksaan berhasil',
        'check_id': check_id,
        'check_result': check,
        'vehicle_info': {
            'plate_number': vehicle['plate_number'],
            'vehicle_type': vehicle['vehicle_type'],
            'capacity_weight': capacity
        },
        'status': 'overload' if is_overload else 'normal'
    }
    
    if is_overload:
        response['warning'] = {
            'message': 'KENDARAAN OVERLOAD!',
            'excess_weight': actual_weight - capacity,
            'overload_percentage': ((actual_weight - capacity) / capacity) * 100,
            'recommendation': 'Kurangi beban atau gunakan rute yang disetujui untuk kendaraan overload'
        }
    
    return jsonify(response), 200

@bp.route('/vehicle/<vehicle_id>/history', methods=['GET'])
def get_vehicle_check_history(vehicle_id):
    """Get check history for a vehicle."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    vehicle = Vehicle.get_vehicle(current_app.mongo_db, vehicle_id)
    if not vehicle:
        return jsonify({'error': 'Kendaraan tidak ditemukan'}), 404
    
    checks = CheckResult.get_vehicle_checks(current_app.mongo_db, vehicle_id)
    
    # Convert ObjectId to string
    for check in checks:
        check['_id'] = str(check['_id'])
        check['vehicle_id'] = str(check['vehicle_id'])
        check['user_id'] = str(check['user_id'])
        if check.get('timestamp'):
            check['timestamp'] = check['timestamp'].isoformat()
    
    return jsonify({
        'vehicle_plate': vehicle['plate_number'],
        'checks': checks,
        'total': len(checks)
    }), 200

@bp.route('/my-checks', methods=['GET'])
def get_my_checks():
    """Get all checks for current user."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    checks = CheckResult.get_user_checks(current_app.mongo_db, user_id)
    
    # Convert ObjectId to string
    for check in checks:
        check['_id'] = str(check['_id'])
        check['vehicle_id'] = str(check['vehicle_id'])
        check['user_id'] = str(check['user_id'])
        if check.get('timestamp'):
            check['timestamp'] = check['timestamp'].isoformat()
    
    return jsonify({
        'checks': checks,
        'total': len(checks)
    }), 200

@bp.route('/plate/<plate_number>/check', methods=['POST'])
def check_by_plate(plate_number):
    """Check vehicle by plate number (for public users)."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    data = request.get_json()
    
    # Validation
    if 'actual_weight' not in data or 'location' not in data:
        return jsonify({'error': 'actual_weight dan location diperlukan'}), 400
    
    try:
        actual_weight = float(data['actual_weight'])
    except:
        return jsonify({'error': 'actual_weight harus angka'}), 400
    
    if actual_weight <= 0:
        return jsonify({'error': 'Berat harus lebih dari 0'}), 400
    
    # Get vehicle by plate
    vehicle = Vehicle.get_vehicle_by_plate(current_app.mongo_db, plate_number)
    if not vehicle:
        return jsonify({'error': 'Kendaraan dengan plat tersebut tidak ditemukan'}), 404
    
    # Check if overload
    capacity = vehicle['capacity_weight']
    is_overload = actual_weight > capacity
    
    # Create check result
    check_id = CheckResult.create_check(
        current_app.mongo_db,
        str(vehicle['_id']),
        user_id,
        actual_weight,
        capacity,
        data['location'],
        is_overload
    )
    
    # Get the created check result
    check = CheckResult.get_check(current_app.mongo_db, check_id)
    
    # Convert ObjectId to string
    check['_id'] = str(check['_id'])
    check['vehicle_id'] = str(check['vehicle_id'])
    check['user_id'] = str(check['user_id'])
    if check.get('timestamp'):
        check['timestamp'] = check['timestamp'].isoformat()
    
    # Prepare response
    response = {
        'message': 'Pemeriksaan berhasil',
        'check_id': check_id,
        'check_result': check,
        'vehicle_info': {
            'plate_number': vehicle['plate_number'],
            'vehicle_type': vehicle['vehicle_type'],
            'capacity_weight': capacity
        },
        'status': 'overload' if is_overload else 'normal'
    }
    
    if is_overload:
        response['warning'] = {
            'message': 'KENDARAAN OVERLOAD!',
            'excess_weight': actual_weight - capacity,
            'overload_percentage': ((actual_weight - capacity) / capacity) * 100,
            'recommendation': 'Kurangi beban atau gunakan rute yang disetujui untuk kendaraan overload'
        }
    
    return jsonify(response), 200

@bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Get overload statistics."""
    user_id, error_response, status_code = get_user_id_from_request()
    if error_response:
        return error_response, status_code
    
    stats = CheckResult.get_overload_statistics(current_app.mongo_db)
    
    return jsonify(stats), 200
