from datetime import datetime
from bson.objectid import ObjectId

class SafeRoute:
    """Safe route model for overload-safe routes."""
    
    @staticmethod
    def create_route(db, route_name, start_location, end_location, coordinates, max_weight, description=''):
        """Create a new safe route.
        coordinates: list of [lat, lng] points
        """
        route = {
            'route_name': route_name,
            'start_location': start_location,
            'end_location': end_location,
            'coordinates': coordinates,  # for map display
            'max_weight': max_weight,  # kg - maximum safe weight for this route
            'description': description,
            'created_at': datetime.utcnow(),
            'is_active': True,
            'distance_km': 0,
            'estimated_time_minutes': 0
        }
        
        result = db.safe_routes.insert_one(route)
        return str(result.inserted_id), 'Rute aman berhasil dibuat'
    
    @staticmethod
    def get_route(db, route_id):
        """Get route by ID."""
        try:
            return db.safe_routes.find_one({'_id': ObjectId(route_id)})
        except:
            return None
    
    @staticmethod
    def get_all_routes(db):
        """Get all active safe routes."""
        return list(db.safe_routes.find({'is_active': True}))
    
    @staticmethod
    def find_safe_routes(db, vehicle_weight):
        """Find all safe routes for a given vehicle weight."""
        return list(db.safe_routes.find({
            'is_active': True,
            'max_weight': {'$gte': vehicle_weight}
        }))
    
    @staticmethod
    def update_route(db, route_id, **kwargs):
        """Update route information."""
        try:
            db.safe_routes.update_one(
                {'_id': ObjectId(route_id)},
                {'$set': kwargs}
            )
            return True
        except:
            return False

class CheckResult:
    """Weight check result model."""
    
    @staticmethod
    def create_check(db, vehicle_id, user_id, actual_weight, capacity_weight, location, is_overload):
        """Create a weight check result."""
        check = {
            'vehicle_id': vehicle_id,
            'user_id': user_id,
            'actual_weight': actual_weight,  # kg
            'capacity_weight': capacity_weight,  # kg
            'timestamp': datetime.utcnow(),
            'location': location,
            'is_overload': is_overload,
            'excess_weight': max(0, actual_weight - capacity_weight),
            'overload_percentage': max(0, ((actual_weight - capacity_weight) / capacity_weight) * 100) if capacity_weight > 0 else 0,
            'status': 'overload' if is_overload else 'normal'
        }
        
        result = db.check_results.insert_one(check)
        
        # Update vehicle last check
        if isinstance(vehicle_id, str):
            db.vehicles.update_one(
                {'_id': ObjectId(vehicle_id)},
                {
                    '$set': {'last_check': datetime.utcnow()},
                    '$inc': {'check_count': 1}
                }
            )
        else:
            db.vehicles.update_one(
                {'_id': vehicle_id},
                {
                    '$set': {'last_check': datetime.utcnow()},
                    '$inc': {'check_count': 1}
                }
            )
        
        return str(result.inserted_id)
    
    @staticmethod
    def get_check(db, check_id):
        """Get check result by ID."""
        try:
            return db.check_results.find_one({'_id': ObjectId(check_id)})
        except:
            return None
    
    @staticmethod
    def get_vehicle_checks(db, vehicle_id):
        """Get all check results for a vehicle."""
        try:
            vehicle_oid = ObjectId(vehicle_id)
        except:
            vehicle_oid = vehicle_id
        
        return list(db.check_results.find({'vehicle_id': vehicle_oid}).sort('timestamp', -1))
    
    @staticmethod
    def get_user_checks(db, user_id):
        """Get all check results for a user."""
        try:
            user_oid = ObjectId(user_id)
        except:
            user_oid = user_id
        
        return list(db.check_results.find({'user_id': user_oid}).sort('timestamp', -1))
    
    @staticmethod
    def get_overload_statistics(db):
        """Get overload statistics."""
        total = db.check_results.count_documents({})
        overloaded = db.check_results.count_documents({'is_overload': True})
        
        return {
            'total_checks': total,
            'overload_count': overloaded,
            'overload_percentage': (overloaded / total * 100) if total > 0 else 0
        }
